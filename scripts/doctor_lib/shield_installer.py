"""SHA-256 verified Claude Shield release resolver & one-click installer (macOS / Windows)."""

from __future__ import annotations

import hashlib
import os
import platform
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, Optional

from . import __version__
from .purity import _build_opener, _http_get_json, _http_get_text, detect_local_proxy

RELEASE_API_URL = "https://api.github.com/repos/luvio-arlan/claude-shield/releases/latest"
ALLOWED_DOWNLOAD_PREFIX = "https://github.com/luvio-arlan/claude-shield/releases/download/"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def normalize_os(target_os: Optional[str] = None) -> str:
    raw = (target_os or platform.system()).strip().lower()
    if raw in ("darwin", "mac", "macos"):
        return "macos"
    if raw in ("windows", "win", "win32", "win64"):
        return "windows"
    return "linux"


def is_trusted_download_url(url: str) -> bool:
    return isinstance(url, str) and url.startswith(ALLOWED_DOWNLOAD_PREFIX)


def select_release_asset(release: Dict[str, Any], target_os: str) -> Dict[str, Any]:
    """Select exact installer & checksum asset from a GitHub Release payload."""
    tag = str(release.get("tag_name") or "").strip()
    assets = release.get("assets") if isinstance(release.get("assets"), list) else []
    os_key = normalize_os(target_os)

    if os_key == "macos":
        want_suffix = "-macOS-arm64.dmg"
        sums_name = "SHA256SUMS.txt"
    elif os_key == "windows":
        want_suffix = "-Windows-x64-Setup.exe"
        sums_name = "SHA256SUMS-Windows.txt"
    else:
        return {
            "ok": False,
            "os": os_key,
            "tag": tag,
            "error": "Linux 暂无 Claude Shield 原生安装包，请参考 references/04-work-environment.md 使用代理防泄露 + 沙盒或海外 VPS SSH。",
        }

    installer = None
    checksums = None
    for item in assets:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or "")
        url = str(item.get("browser_download_url") or "")
        if name.endswith(want_suffix) and is_trusted_download_url(url):
            installer = {"name": name, "url": url, "size": item.get("size")}
        elif name == sums_name and is_trusted_download_url(url):
            checksums = {"name": name, "url": url}

    if not installer:
        return {
            "ok": False,
            "os": os_key,
            "tag": tag,
            "error": f"未在 Release {tag or 'latest'} 中找到受信任的 {want_suffix} 安装包。",
        }
    return {
        "ok": True,
        "os": os_key,
        "tag": tag,
        "installer": installer,
        "checksums": checksums,
    }


def parse_sha256sums(text: str, filename: str) -> Optional[str]:
    for line in text.splitlines():
        parts = line.strip().split()
        if len(parts) < 2:
            continue
        digest = parts[0].lower()
        name = parts[-1].lstrip("*")
        if name == filename and SHA256_RE.match(digest):
            return digest
    return None


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(262144)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _download_file(url: str, dest: Path, proxy_url: Optional[str]) -> None:
    if not is_trusted_download_url(url):
        raise ValueError(f"Refusing untrusted download URL: {url}")
    req_headers = {"User-Agent": f"claude-create-installer/{__version__}"}
    import urllib.request

    req = urllib.request.Request(url, headers=req_headers)
    tmp_path = dest.with_suffix(dest.suffix + ".part")
    with _build_opener(proxy_url).open(req, timeout=60) as resp:
        if getattr(resp, "status", 200) >= 400:
            raise OSError(f"HTTP {resp.status} downloading {url}")
        with tmp_path.open("wb") as out:
            while True:
                buf = resp.read(262144)
                if not buf:
                    break
                out.write(buf)
    tmp_path.replace(dest)


def _install_macos_dmg(dmg_path: Path) -> Dict[str, Any]:
    mount_point = Path(tempfile.mkdtemp(prefix="claude-shield-dmg-"))
    attached = False
    try:
        subprocess.run(
            ["hdiutil", "attach", "-nobrowse", "-readonly", "-mountpoint", str(mount_point), str(dmg_path)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            timeout=30,
        )
        attached = True
        src_app = mount_point / "Claude Shield.app"
        if not src_app.exists():
            raise FileNotFoundError("DMG 内未找到 Claude Shield.app")
        dst_app = Path("/Applications/Claude Shield.app")
        if dst_app.exists():
            shutil.rmtree(dst_app)
        subprocess.run(["ditto", str(src_app), str(dst_app)], check=True, timeout=60)
        subprocess.run(["xattr", "-cr", str(dst_app)], check=False, timeout=15)
        subprocess.run(["open", str(dst_app)], check=False, timeout=10)
        return {
            "installed_app": str(dst_app),
            "launched": True,
            "note": "已安装到 /Applications/Claude Shield.app、解除未公证隔离属性并启动 5 步引导向导。",
        }
    except (OSError, subprocess.SubprocessError) as exc:
        subprocess.run(["open", str(dmg_path)], check=False, timeout=10)
        return {
            "installed_app": None,
            "launched": True,
            "note": f"自动拷贝到 /Applications 未完成（{exc}），已直接为你打开验证通过的 DMG，请拖入 Applications 后运行 xattr -cr \"/Applications/Claude Shield.app\"。",
        }
    finally:
        if attached:
            subprocess.run(["hdiutil", "detach", str(mount_point), "-force"], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
        shutil.rmtree(mount_point, ignore_errors=True)


def install_claude_shield(
    target_os: Optional[str] = None,
    apply: bool = False,
    open_installer: bool = True,
    dest_dir: Optional[str] = None,
    proxy_url: Optional[str] = None,
) -> Dict[str, Any]:
    """Fetch latest Claude Shield release metadata; download, verify SHA-256 & install when apply=True."""
    os_key = normalize_os(target_os)
    detected_proxy = None if proxy_url else detect_local_proxy()
    effective_proxy = proxy_url or (detected_proxy["url"] if detected_proxy else None)

    release = _http_get_json(RELEASE_API_URL, proxy_url=effective_proxy, timeout=8.0)
    if not release:
        return {
            "ok": False,
            "os": os_key,
            "error": "无法访问 GitHub Releases API，请确认代理已连通，或手动打开 https://claudeshield.cn/ 下载。",
            "fallback_urls": [
                "https://github.com/luvio-arlan/claude-shield/releases/latest",
                "https://claudeshield.cn/",
            ],
        }

    selected = select_release_asset(release, os_key)
    if not selected.get("ok"):
        return selected

    inst = selected["installer"]
    sums = selected.get("checksums")
    expected_sha256: Optional[str] = None
    if sums:
        sums_text = _http_get_text(sums["url"], proxy_url=effective_proxy, timeout=8.0)
        if sums_text:
            expected_sha256 = parse_sha256sums(sums_text, inst["name"])

    if not apply:
        return {
            "ok": True,
            "mode": "preview",
            "os": os_key,
            "version": selected["tag"],
            "filename": inst["name"],
            "download_url": inst["url"],
            "expected_sha256": expected_sha256,
            "website": "https://claudeshield.cn/",
            "next_command": f"python3 scripts/claude_doctor.py install-shield --os {os_key} --apply",
            "message": f"已定位最新正式版 Claude Shield {selected['tag']}（{inst['name']}）。确认后加上 --apply（或调用 apply=true）即可自动下载、校验 SHA-256 并安装。",
        }

    if not expected_sha256:
        return {
            "ok": False,
            "os": os_key,
            "version": selected["tag"],
            "error": "未能获取官方 SHA256SUMS 校验值，出于安全策略拒绝盲装；请手动前往 https://github.com/luvio-arlan/claude-shield/releases/latest 下载核对。",
        }

    out_dir = Path(dest_dir).expanduser() if dest_dir else (Path.home() / "Downloads")
    out_dir.mkdir(parents=True, exist_ok=True)
    dest_path = out_dir / inst["name"]

    try:
        _download_file(inst["url"], dest_path, effective_proxy)
    except (OSError, ValueError) as exc:
        return {"ok": False, "os": os_key, "version": selected["tag"], "error": f"下载失败: {exc}"}

    actual_sha256 = sha256_file(dest_path)
    if actual_sha256 != expected_sha256:
        dest_path.unlink(missing_ok=True)
        return {
            "ok": False,
            "os": os_key,
            "version": selected["tag"],
            "error": f"SHA-256 校验不匹配（已自动删除文件）: expected={expected_sha256}, actual={actual_sha256}",
        }

    install_detail: Dict[str, Any] = {"installed_app": None, "launched": False, "note": "已下载并通过 SHA-256 校验。"}
    if open_installer and os_key == "macos" and platform.system() == "Darwin":
        install_detail = _install_macos_dmg(dest_path)
    elif open_installer and os_key == "windows" and platform.system() == "Windows":
        os.startfile(str(dest_path))  # type: ignore[attr-defined]
        install_detail = {"installed_app": None, "launched": True, "note": "已通过 SHA-256 校验并拉起 Windows Setup.exe 安装向导。"}

    return {
        "ok": True,
        "mode": "applied",
        "os": os_key,
        "version": selected["tag"],
        "file_path": str(dest_path),
        "sha256_verified": True,
        "sha256": actual_sha256,
        **install_detail,
    }
