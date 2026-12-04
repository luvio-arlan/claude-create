#!/usr/bin/env python3
"""Zero-dependency stdio MCP server for claude-create.

Reuses scripts/doctor_lib directly so CLI and MCP stay 100% single-source.
Supports both standard MCP newline-delimited JSON-RPC 2.0 and Content-Length framing.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from doctor_lib import __version__
from doctor_lib.env_audit import run_env_audit
from doctor_lib.mobile_rules import generate_mobile_config
from doctor_lib.purity import run_ip_audit
from doctor_lib.readiness import build_install_blueprint, evaluate_readiness
from doctor_lib.shield_installer import install_claude_shield

PROTOCOL_VERSION = "2024-11-05"

TOOLS: List[Dict[str, Any]] = [
    {
        "name": "claude_ip_audit",
        "description": (
            "Run 4-source Huber-IRLS IP purity audit (Scamalytics/ProxyCheck/IPQuery/IPPure) + "
            "EDNS/ECS DNS leak + IPv6 leak + claude.ai/cdn-cgi/trace + timezone alignment. "
            "Returns honest S/A/B/C/F grade and routes unsuitable exits to self-hosted Dual-ISP VPS (Clearpath / luvio-arlan/clearpath)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_ip": {
                    "type": "string",
                    "description": "Optional public IPv4/IPv6 to evaluate before buying/deploying a VPS. Omit to audit live egress.",
                },
                "proxy_url": {
                    "type": "string",
                    "description": "Optional local HTTP proxy URL (e.g. http://127.0.0.1:7897). Auto-detected when omitted.",
                },
                "local_timezone": {
                    "type": "string",
                    "description": "Optional IANA timezone override for alignment check.",
                },
            },
        },
    },
    {
        "name": "claude_env_audit",
        "description": (
            "Read-only audit of local proxy ports, TUN interfaces, global IPv6 interfaces, Tailscale MagicDNS override, "
            "timezone/locale, Claude Shield/Aegis/Clearpath/CLI/Desktop installation state, and banned-account residue (never reads secret values)."
        ),
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "claude_mobile_config",
        "description": (
            "Generate mobile IPv6 & DNS anti-leak rule configs for FlClash, Shadowrocket, Surge, Loon, or Sing-box, "
            "plus Android/iOS Private DNS, Secure DNS, Global-vs-Remote DNS, and Claude Shield QR phone-check checklist."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "client": {
                    "type": "string",
                    "enum": ["all", "flclash", "shadowrocket", "surge", "loon", "singbox"],
                    "default": "all",
                },
                "proxy_group": {
                    "type": "string",
                    "default": "PROXY",
                    "description": "Proxy group name used in generated rules.",
                },
            },
        },
    },
    {
        "name": "claude_readiness_audit",
        "description": (
            "Score a user's 5-Pillar Claude setup (Account, Overseas Identity, Payment [Google Pay / US App Store IAP], "
            "Network [Dual-ISP / Clearpath Route B], Work Environment) plus Maintenance Red-Lines (OAuth proxy ban, sharing, uncleaned prior ban) "
            "and return the limiting bottleneck with an ordered remediation plan."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "email_type": {"type": "string", "description": "gmail | outlook | proton | tuta | cn_mail | temp"},
                "account_age_months": {"type": "integer", "description": "Account age in months (>=12 recommended)"},
                "has_purchase_history": {"type": "boolean"},
                "regular_username": {"type": "boolean"},
                "phone_type": {"type": "string", "description": "overseas_real | voip | google_voice | sms_pool | cn"},
                "payment_method": {
                    "type": "string",
                    "description": "google_pay_physical | apple_iap | apple_iap_giftcard | stripe_physical | virtual_card | cn_card | reseller",
                },
                "ip_type": {
                    "type": "string",
                    "description": "dual_isp | route_b_decoupled | residential | idc | broadcast_ip_direct | airport | cheap_hk | tor",
                },
                "work_env": {
                    "type": "string",
                    "description": "claude_shield | claude_cage | remote_vps_ssh | adspower | bare",
                },
                "dns_leak": {"type": "boolean"},
                "ipv6_leak": {"type": "boolean"},
                "oauth_third_party_proxy": {"type": "boolean"},
                "account_sharing": {"type": "boolean"},
                "previous_ban_uncleaned": {"type": "boolean"},
                "frequent_country_hopping": {"type": "boolean"},
            },
        },
    },
    {
        "name": "claude_install_blueprint",
        "description": (
            "Return OS-matched installation & deployment blueprints for Claude Shield v5.0 (macOS/Windows/Android/iOS/Linux), "
            "Clearpath v0.5+ (Route A/B, luvio-arlan/clearpath), and isolation route comparisons."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_os": {
                    "type": "string",
                    "enum": ["macos", "windows", "linux"],
                    "default": "macos",
                }
            },
        },
    },
    {
        "name": "claude_install_shield",
        "description": (
            "Resolve the latest official Claude Shield release from github.com/luvio-arlan/claude-shield. "
            "Default apply=false previews version, URL & SHA-256; apply=true downloads, verifies SHA-256, "
            "and installs/launches Claude Shield (macOS DMG -> /Applications + xattr -cr; Windows Setup.exe)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_os": {"type": "string", "enum": ["macos", "windows", "linux"]},
                "apply": {"type": "boolean", "default": False},
                "open_installer": {"type": "boolean", "default": True},
                "proxy_url": {"type": "string"},
            },
        },
    },
]


def _dispatch_tool(name: str, args: Dict[str, Any]) -> Tuple[Dict[str, Any], bool]:
    if name == "claude_ip_audit":
        res = run_ip_audit(
            target_ip=args.get("target_ip"),
            proxy_url=args.get("proxy_url"),
            local_timezone=args.get("local_timezone"),
        )
        return res, not bool(res.get("ok"))
    if name == "claude_env_audit":
        return run_env_audit(), False
    if name == "claude_mobile_config":
        res = generate_mobile_config(
            client=str(args.get("client") or "all"),
            proxy_group=str(args.get("proxy_group") or "PROXY"),
        )
        return res, not bool(res.get("ok"))
    if name == "claude_readiness_audit":
        return evaluate_readiness(args), False
    if name == "claude_install_blueprint":
        return build_install_blueprint(target_os=str(args.get("target_os") or "macos")), False
    if name == "claude_install_shield":
        res = install_claude_shield(
            target_os=args.get("target_os"),
            apply=bool(args.get("apply", False)),
            open_installer=bool(args.get("open_installer", True)),
            proxy_url=args.get("proxy_url"),
        )
        return res, not bool(res.get("ok"))
    return {"ok": False, "error": f"Unknown tool: {name}"}, True


def handle_request(msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    req_id = msg.get("id")
    method = msg.get("method")
    params = msg.get("params") if isinstance(msg.get("params"), dict) else {}

    if method == "notifications/initialized" or (method and method.startswith("notifications/")):
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "claude-create", "version": __version__},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = str(params.get("name") or "")
        args = params.get("arguments") if isinstance(params.get("arguments"), dict) else {}
        payload, is_err = _dispatch_tool(name, args)
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False, indent=2)}],
                "isError": is_err,
            },
        }
    if req_id is None:
        return None
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def _read_message(stream: Any) -> Tuple[Optional[Dict[str, Any]], bool]:
    """Read either newline-delimited JSON or Content-Length framed JSON."""
    while True:
        raw_line = stream.readline()
        if not raw_line:
            return None, False
        line = raw_line.decode("utf-8", errors="replace").strip()
        if not line:
            continue
        if line.lower().startswith("content-length:"):
            length = int(line.split(":", 1)[1].strip())
            while True:
                hdr = stream.readline()
                if not hdr or hdr in (b"\r\n", b"\n"):
                    break
            body = stream.read(length).decode("utf-8", errors="replace")
            return json.loads(body), True
        return json.loads(line), False


def _write_message(stream: Any, payload: Dict[str, Any], use_content_length: bool) -> None:
    encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    if use_content_length:
        header = f"Content-Length: {len(encoded)}\r\n\r\n".encode("ascii")
        stream.write(header + encoded)
    else:
        stream.write(encoded + b"\n")
    stream.flush()


def main() -> int:
    stdin = sys.stdin.buffer
    stdout = sys.stdout.buffer
    while True:
        try:
            msg, framed = _read_message(stdin)
        except json.JSONDecodeError as exc:
            _write_message(
                stdout,
                {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}},
                False,
            )
            continue
        except EOFError:
            break
        if msg is None:
            break
        resp = handle_request(msg)
        if resp is not None:
            _write_message(stdout, resp, framed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
