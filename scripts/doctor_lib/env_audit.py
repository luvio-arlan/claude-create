"""Read-only local environment, proxy, IPv6, Claude Shield & residue auditor.

Security invariant: NEVER reads or prints secret values, tokens, passwords, or Keychain `-w` payloads.
Shell RC checks emit only file name, variable name, and line number.
"""

from __future__ import annotations

import json
import locale
import os
import platform
import re
import shutil
import socket
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from .purity import COMMON_LOCAL_PROXIES
from .purity_score import normalize_timezone

CLI_IDENTITY_KEYS = (
    "userID",
    "oauthAccount",
    "cachedStatsigGates",
    "cachedDynamicConfigs",
    "cachedGrowthBookFeatures",
    "firstStartTime",
    "s1mAccessCache",
)

AUDITED_ENV_VARS = (
    "ANTHROPIC_API_KEY",
    "ANTHROPIC_AUTH_TOKEN",
    "ANTHROPIC_BASE_URL",
    "CLAUDE_CODE_OAUTH_TOKEN",
    "CLAUDE_CONFIG_DIR",
)

SHELL_RC_FILES = (".zshrc", ".zprofile", ".bashrc", ".bash_profile", ".profile")


def _detect_timezone() -> str:
    tz_env = os.environ.get("TZ")
    if tz_env:
        return tz_env
    if os.path.islink("/etc/localtime"):
        target = os.readlink("/etc/localtime")
        if "zoneinfo/" in target:
            return target.split("zoneinfo/", 1)[1]
    return time.tzname[0] if time.tzname else "unknown"


def _scan_local_proxies() -> List[Dict[str, Any]]:
    found: List[Dict[str, Any]] = []
    for port, label in COMMON_LOCAL_PROXIES:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.15):
                found.append({"port": port, "label": label, "url": f"http://127.0.0.1:{port}"})
        except OSError:
            continue
    return found


def _scan_interfaces_unix() -> Dict[str, Any]:
    tun_ifaces: List[str] = []
    global_ipv6_ifaces: List[str] = []
    try:
        out = subprocess.check_output(["ifconfig"], text=True, timeout=3, stderr=subprocess.DEVNULL)
        cur_iface = ""
        for line in out.splitlines():
            if line and not line[0].isspace() and ":" in line:
                cur_iface = line.split(":", 1)[0].strip()
                if cur_iface.startswith(("utun", "tun", "Meta", "Mihomo")):
                    tun_ifaces.append(cur_iface)
            elif "inet6 " in line and cur_iface:
                parts = line.strip().split()
                if len(parts) >= 2:
                    addr = parts[1].split("%", 1)[0]
                    if addr.startswith(("2", "3")) and cur_iface not in global_ipv6_ifaces:
                        global_ipv6_ifaces.append(cur_iface)
    except (OSError, subprocess.SubprocessError):
        return {"tun_interfaces": [], "global_ipv6_interfaces": []}
    return {"tun_interfaces": tun_ifaces, "global_ipv6_interfaces": global_ipv6_ifaces}


def has_tailscale_dns(resolv_text: str) -> bool:
    """Detect whether Tailscale MagicDNS (100.100.100.100) overrides system resolvers."""
    for line in resolv_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#") or not stripped:
            continue
        parts = stripped.split()
        if len(parts) >= 2 and parts[0].lower() == "nameserver" and parts[1] == "100.100.100.100":
            return True
    return False


def _detect_tailscale_dns_unix() -> bool:
    try:
        resolv = Path("/etc/resolv.conf")
        if resolv.is_file():
            return has_tailscale_dns(resolv.read_text(errors="ignore"))
    except OSError:
        return False
    return False


def _scan_shell_env_names(home: Path) -> List[Dict[str, Any]]:
    """Reports ONLY file label, env var name, and line number — never values."""
    warnings: List[Dict[str, Any]] = []
    pat = re.compile(
        r"^\s*(?:export\s+)?(" + "|".join(re.escape(v) for v in AUDITED_ENV_VARS) + r")\s*="
    )
    for fname in SHELL_RC_FILES:
        fpath = home / fname
        if not fpath.is_file():
            continue
        try:
            for idx, line in enumerate(fpath.read_text(errors="ignore").splitlines(), start=1):
                if line.lstrip().startswith("#"):
                    continue
                m = pat.match(line)
                if m:
                    warnings.append({"file": fname, "var": m.group(1), "line": idx})
        except OSError:
            continue
    return warnings


def _scan_keychain_metadata_macos() -> List[str]:
    """Metadata-only check (never passes `-w`, never extracts secrets)."""
    found: List[str] = []
    for service in ("Claude Code-credentials", "Claude Safe Storage"):
        try:
            res = subprocess.run(
                ["security", "find-generic-password", "-s", service],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=2,
                check=False,
            )
            if res.returncode == 0:
                found.append(service)
        except Exception:
            continue
    return found


def scan_banned_account_traces(home: Optional[Path] = None) -> Dict[str, Any]:
    """Read-only trace detector for post-ban cleanup verification."""
    root = home or Path.home()
    sys_name = platform.system()
    traces: List[Dict[str, Any]] = []

    claude_json = root / ".claude.json"
    if claude_json.is_file():
        hit_keys: List[str] = []
        try:
            data = json.loads(claude_json.read_text(errors="ignore"))
            if isinstance(data, dict):
                hit_keys = [k for k in CLI_IDENTITY_KEYS if k in data]
        except Exception:
            hit_keys = ["unreadable_json"]
        if hit_keys:
            traces.append(
                {
                    "surface": "claude_code_cli",
                    "path": "~/.claude.json",
                    "severity": "high",
                    "detail": f"检测到身份锚点键: {', '.join(hit_keys)}",
                }
            )

    desktop_dirs = []
    if sys_name == "Darwin":
        desktop_dirs = [
            ("Claude Desktop 主目录", root / "Library/Application Support/Claude"),
            ("Claude Desktop 3P 第三方网关目录", root / "Library/Application Support/Claude-3p"),
        ]
    elif sys_name == "Windows":
        appdata = Path(os.environ.get("APPDATA", str(root / "AppData/Roaming")))
        desktop_dirs = [("Claude Desktop 主目录", appdata / "Claude")]
    else:
        desktop_dirs = [("Claude Desktop 主目录", root / ".config/Claude")]

    for label, dpath in desktop_dirs:
        if dpath.exists():
            is_3p = "3P" in label
            traces.append(
                {
                    "surface": "claude_desktop",
                    "path": str(dpath).replace(str(root), "~"),
                    "severity": "warn" if is_3p else "high",
                    "detail": (
                        "存在第三方网关模式目录（若误用 CC-Switch 可能导致桌面版 502，切回官方请点 Open Setup）"
                        if is_3p
                        else "存在桌面端 Cookie / LocalStorage / 会话存储"
                    ),
                }
            )

    if sys_name == "Darwin" and home is None:
        for svc in _scan_keychain_metadata_macos():
            traces.append(
                {
                    "surface": "macos_keychain",
                    "path": f"Keychain:{svc}",
                    "severity": "high",
                    "detail": "钥匙串存在旧凭据条目（换号前必须清理，只删 ~/.claude 不够）",
                }
            )

    env_warnings = _scan_shell_env_names(root)
    return {
        "trace_count": len(traces),
        "traces": traces,
        "shell_env_warnings": env_warnings,
        "preservable_assets_note": (
            "仅在旧号被封准备换新号前才需要净尘（正常在用主力号切勿误清！）；"
            "净尘时无损保留 ~/.claude/ 下的 CLAUDE.md、skills/、commands/、agents/，"
            "推荐使用 Claude Shield 内置「空间净尘」（带二次确认）一键事务清理。"
        ),
    }


def run_env_audit(home: Optional[Path] = None) -> Dict[str, Any]:
    """Cross-platform read-only local environment inspection."""
    root = home or Path.home()
    sys_name = platform.system()
    proxies = _scan_local_proxies()
    net = _scan_interfaces_unix() if sys_name in ("Darwin", "Linux") else {
        "tun_interfaces": [],
        "global_ipv6_interfaces": [],
    }

    shield_installed = False
    aegis_installed = False
    clearpath_installed = False
    unhidden_claude_app = False
    vaulted_claude_app = False

    if sys_name == "Darwin":
        shield_installed = Path("/Applications/Claude Shield.app").exists() or (
            root / ".local/bin/claude-shield-core"
        ).exists()
        aegis_installed = Path("/Applications/Aegis.app").exists()
        clearpath_installed = (
            Path("/Applications/Clearpath.app").exists()
            or Path("/Applications/Native ISP Cockpit.app").exists()
        )
        unhidden_claude_app = Path("/Applications/Claude.app").exists()
        vaulted_claude_app = (root / ".local/apps/Claude.app").exists()
    elif sys_name == "Windows":
        local_app = Path(os.environ.get("LOCALAPPDATA", str(root / "AppData/Local")))
        shield_installed = (local_app / "Programs/Claude Shield").exists()
        clearpath_installed = (
            (local_app / "Clearpath").exists()
            or (local_app / "Programs/Clearpath").exists()
            or (local_app / "Native ISP Cockpit").exists()
        )

    claude_cli_path = shutil.which("claude")
    mihomo_sock = None
    if sys_name == "Darwin":
        sock_candidate = f"/var/run/clash-verge-service/users/{os.getuid()}/verge-mihomo.sock"
        if os.path.exists(sock_candidate):
            mihomo_sock = sock_candidate

    loc_lang = locale.getlocale()[0] or os.environ.get("LANG") or "unknown"
    tz_local = _detect_timezone()
    tailscale_dns = _detect_tailscale_dns_unix() if sys_name in ("Darwin", "Linux") else False
    trace_scan = scan_banned_account_traces(home=home)

    findings: List[Dict[str, str]] = []
    if not proxies and not net["tun_interfaces"]:
        findings.append(
            {
                "severity": "critical",
                "title": "未检测到本地代理端口或 TUN 网卡",
                "detail": "请先启动 Clash Verge Rev / FlClash / Surge 等代理客户端并确认处于海外独享节点。",
            }
        )
    if net["global_ipv6_interfaces"]:
        findings.append(
            {
                "severity": "warn",
                "title": "本机网卡存在公网 IPv6 地址",
                "detail": (
                    f"检测到公网 IPv6 网卡: {', '.join(net['global_ipv6_interfaces'])}；"
                    "请确保代理已设 ipv6: false 并配合 Claude Shield pf/WFP 防泄露，或在网卡将 IPv6 设为仅限本地链路。"
                ),
            }
        )
    if tailscale_dns:
        findings.append(
            {
                "severity": "warn",
                "title": "检测到 Tailscale MagicDNS（100.100.100.100）接管系统 DNS",
                "detail": (
                    "Tailscale 接管系统 DNS 时，部分域名查询可能绕过 Clash TUN / Fake-IP 导致泄露；"
                    "请检查 Tailscale DNS 设置（禁用全局 Override local DNS）并复测 ip-audit 确认无 DNS 泄露。"
                ),
            }
        )
    if not shield_installed:
        findings.append(
            {
                "severity": "warn",
                "title": "尚未安装 Claude Shield v5.0 本地防封套件",
                "detail": (
                    "建议安装 https://github.com/luvio-arlan/claude-shield "
                    "以获得 0ms 断线闸门与近实时出口告警、内核 pf/WFP 防泄露、Aegis 专属浏览器、空间净尘与四端协同保护。"
                ),
            }
        )
    if shield_installed and unhidden_claude_app:
        findings.append(
            {
                "severity": "warn",
                "title": "检测到 /Applications/Claude.app 原版图标仍可见",
                "detail": "自动更新可能复活原版图标，误点会绕过代理参数；请在 Claude Shield 中重新隐藏原版应用。",
            }
        )
    if normalize_timezone(tz_local) == "Asia/Shanghai" and not shield_installed:
        findings.append(
            {
                "severity": "warn",
                "title": "系统时区为 Asia/Shanghai 且无进程级时区隔离",
                "detail": "与美区/海外出口不一致；安装 Claude Shield 可仅对 Claude 三端锁定出口时区，不影响本机北京时间。",
            }
        )
    for env_w in trace_scan["shell_env_warnings"]:
        if env_w["var"] == "ANTHROPIC_BASE_URL":
            findings.append(
                {
                    "severity": "warn",
                    "title": "Shell 配置中存在 ANTHROPIC_BASE_URL",
                    "detail": (
                        f"{env_w['file']}:{env_w['line']} 定义了 ANTHROPIC_BASE_URL；"
                        "切勿将第三方/公司网关与官方 Claude 订阅混在同一配置目录中，以免路由或凭据串号。"
                    ),
                }
            )

    return {
        "ok": True,
        "os": sys_name,
        "arch": platform.machine(),
        "timezone": tz_local,
        "locale": loc_lang,
        "proxies_detected": proxies,
        "tun_interfaces": net["tun_interfaces"],
        "global_ipv6_interfaces": net["global_ipv6_interfaces"],
        "tailscale_dns_detected": tailscale_dns,
        "mihomo_socket": mihomo_sock,
        "apps": {
            "claude_shield": shield_installed,
            "aegis_browser": aegis_installed,
            "clearpath": clearpath_installed,
            "claude_cli": claude_cli_path,
            "claude_desktop_unhidden": unhidden_claude_app,
            "claude_desktop_vaulted": vaulted_claude_app,
        },
        "residue_scan": trace_scan,
        "findings": findings,
    }
