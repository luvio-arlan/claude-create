#!/usr/bin/env python3
"""claude-doctor: Zero-dependency CLI diagnostic engine for claude-create.

Subcommands:
  ip-audit        4-source Huber-IRLS IP purity + EDNS/ECS DNS leak + IPv6 leak + S-F verdict
  env-audit       Read-only local proxy/TUN/IPv6/Tailscale/timezone/Claude Shield & trace scanner
  mobile-config   Generate anti-leak configs for FlClash/Shadowrocket/Surge/Loon/Sing-box
  readiness       5-Pillar + Maintenance Red-Line readiness evaluator
  install-guide   OS-matched installation blueprints for Claude Shield v5.0 & Clearpath
  install-shield  SHA-256 verified Claude Shield release resolver & one-click installer
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from doctor_lib import __version__
from doctor_lib.env_audit import run_env_audit
from doctor_lib.mobile_rules import generate_mobile_config
from doctor_lib.purity import run_ip_audit
from doctor_lib.readiness import build_install_blueprint, evaluate_readiness
from doctor_lib.shield_installer import install_claude_shield


def _print_markdown_ip(report: Dict[str, Any]) -> None:
    if not report.get("ok"):
        print(f"## IP 体检失败\n- 原因: {report.get('error')}")
        return
    lv = report["level"]
    geo = report["geo"]
    prof = report["profile"]
    fraud = report["fraud_sources"]
    leaks = report["leaks"]
    rec = report["recommendation"]
    print(f"## Claude 网络纯净度体检 · {lv['grade']} 级（{report['purity_score']}/100 · {lv['label']}）")
    print(f"> {lv['headline']}\n")
    print(f"- **出口 IP**: `{report['exit_ip']}` ({geo['country']} · {geo['city']} · `{geo['country_code']}`)")
    print(f"- **IP 属性**: {prof['ip_type']} | `{geo['asn']}` ({geo['isp']})")
    print(
        f"- **4 源欺诈融合**: `{fraud['combined']}` "
        f"(Scamalytics={fraud['scamalytics']}, ProxyCheck={fraud['proxycheck']}, "
        f"IPQuery={fraud['ipquery']}, IPPure={fraud['ippure']})"
    )
    if report["mode"] == "live_exit":
        dns = leaks["dns"]
        dns_state = "泄露" if dns.get("leaked") else ("正常" if dns.get("geo") else "未完成")
        v6_state = f"泄露 ({leaks['ipv6_exposed_ip']})" if leaks["ipv6_leak"] else "无泄露"
        print(f"- **DNS / IPv6 泄露**: DNS={dns_state} ({dns.get('geo') or '未知'}) | IPv6={v6_state}")
    print(f"- **时区对齐**: 出口 `{geo['ip_timezone']}` vs 本机 `{geo['local_timezone']}`")
    print("\n### 扣分与核验明细")
    for f in report["factors"]:
        icon = {"good": "✅", "warn": "⚠️", "critical": "❌"}.get(f["severity"], "•")
        pen = f" ({f['penalty']})" if f["penalty"] else ""
        print(f"- {icon} **{f['title']}**{pen}: {f['detail']}")
    print(f"\n### 决策建议 (`{rec['action']}`)")
    print(f"{rec['summary']}")
    for idx, step in enumerate(rec["next_steps"], 1):
        print(f"{idx}. {step}")
    print(f"\n> {report['honesty_boundary']}")


def _print_markdown_env(report: Dict[str, Any]) -> None:
    apps = report["apps"]
    res = report["residue_scan"]
    print(f"## 本机 Claude 运行环境只读体检 ({report['os']} {report['arch']})")
    print(f"- **系统时区 / 语言**: `{report['timezone']}` / `{report['locale']}`")
    proxies = ", ".join(f"{p['label']}(:{p['port']})" for p in report["proxies_detected"]) or "未检测到"
    print(f"- **本地代理端口**: {proxies}")
    print(f"- **TUN 网卡**: {', '.join(report['tun_interfaces']) or '未检测到'}")
    print(f"- **公网 IPv6 网卡**: {', '.join(report['global_ipv6_interfaces']) or '无'}")
    print(
        f"- **已装套件**: Claude Shield={'✅' if apps['claude_shield'] else '❌'} | "
        f"Aegis={'✅' if apps['aegis_browser'] else '❌'} | "
        f"Clearpath={'✅' if apps['clearpath'] else '❌'} | "
        f"Claude CLI={'✅' if apps['claude_cli'] else '❌'}"
    )
    if report["findings"]:
        print("\n### 需关注项")
        for f in report["findings"]:
            icon = "❌" if f["severity"] == "critical" else "⚠️"
            print(f"- {icon} **{f['title']}**: {f['detail']}")
    print(
        f"\n### 本机登录态与残留扫描（只读 · 检出 {res['trace_count']} 项，Shell 变量告警 {len(res['shell_env_warnings'])} 项；"
        "正常在用主力号切勿误清，仅旧号被封换新前需净尘）"
    )
    for t in res["traces"]:
        print(f"- `{t['path']}` ({t['surface']}): {t['detail']}")
    for w in res["shell_env_warnings"]:
        print(f"- `{w['file']}:{w['line']}` 定义了 `{w['var']}`（已脱敏，未读取值）")


def _print_markdown_readiness(report: Dict[str, Any]) -> None:
    lv = report["level"]
    print(f"## Claude 五维订阅与防封就绪度评估 · {lv['grade']} 级（{report['readiness_score']}/100 · {lv['label']}）")
    print(f"- **首要短板（限制性瓶颈）**: {report['limiting_bottleneck'].get('title')}")
    print("\n### 风险明细")
    for f in report["findings"]:
        icon = {"good": "✅", "warn": "⚠️", "critical": "❌"}.get(f["severity"], "•")
        pen = f" ({f['penalty']})" if f["penalty"] else ""
        ref = f" → `{f['reference']}`" if f.get("reference") else ""
        print(f"- {icon} [{f['pillar_label']}] **{f['title']}**{pen}: {f['detail']}{ref}")
    print("\n### 按优先级排序的落地行动清单")
    for i, act in enumerate(report["ordered_action_plan"], 1):
        print(f"{i}. {act}")
    print(f"\n> {report['honesty_boundary']}")


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="claude-doctor",
        description="Zero-dependency Claude subscription & anti-ban diagnostic CLI",
    )
    parser.add_argument("--version", action="version", version=f"claude-create {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ip = sub.add_parser("ip-audit", help="4-source IP purity + EDNS DNS leak + IPv6 leak audit")
    p_ip.add_argument("--ip", dest="target_ip", help="Inspect a specific public IP instead of live exit")
    p_ip.add_argument("--proxy", dest="proxy_url", help="Explicit HTTP proxy URL, e.g. http://127.0.0.1:7897")
    p_ip.add_argument("--tz", dest="local_tz", help="Override local timezone for alignment check")
    p_ip.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")

    p_env = sub.add_parser("env-audit", help="Read-only local proxy, TUN, IPv6, Shield & trace audit")
    p_env.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")

    p_mob = sub.add_parser("mobile-config", help="Generate mobile anti-leak rules & DNS/IPv6 checklist")
    p_mob.add_argument(
        "--client",
        default="all",
        help="Target client: flclash | shadowrocket | surge | loon | singbox | all",
    )
    p_mob.add_argument("--proxy-group", default="PROXY", help="Proxy group name in rules (default: PROXY)")
    p_mob.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")

    p_ready = sub.add_parser("readiness", help="5-Pillar + Maintenance Red-Line readiness score")
    p_ready.add_argument("--profile-json", help="JSON object describing user's 5-pillar setup")
    p_ready.add_argument("--email-type", default="gmail")
    p_ready.add_argument("--account-age-months", type=int, default=18)
    p_ready.add_argument("--no-purchase-history", action="store_true")
    p_ready.add_argument("--phone-type", default="overseas_real")
    p_ready.add_argument("--payment-method", default="google_pay_physical")
    p_ready.add_argument("--ip-type", default="dual_isp")
    p_ready.add_argument("--work-env", default="claude_shield")
    p_ready.add_argument("--dns-leak", action="store_true")
    p_ready.add_argument("--ipv6-leak", action="store_true")
    p_ready.add_argument("--oauth-third-party-proxy", action="store_true")
    p_ready.add_argument("--account-sharing", action="store_true")
    p_ready.add_argument("--previous-ban-uncleaned", action="store_true")
    p_ready.add_argument("--frequent-country-hopping", action="store_true")
    p_ready.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")

    p_inst = sub.add_parser("install-guide", help="OS-matched Claude Shield & Clearpath blueprints")
    p_inst.add_argument("--os", dest="target_os", default="macos", help="macos | windows | linux")
    p_inst.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")

    p_shield = sub.add_parser("install-shield", help="Download, SHA-256 verify & install latest Claude Shield")
    p_shield.add_argument("--os", dest="target_os", help="Override OS: macos | windows | linux")
    p_shield.add_argument("--apply", action="store_true", help="Actually download, verify SHA-256, and install")
    p_shield.add_argument("--no-open", action="store_true", help="Download & verify only without launching installer")
    p_shield.add_argument("--dest", dest="dest_dir", help="Download directory (default: ~/Downloads)")
    p_shield.add_argument("--proxy", dest="proxy_url", help="Optional HTTP proxy URL")
    p_shield.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")

    args = parser.parse_args(argv)

    if args.cmd == "ip-audit":
        res = run_ip_audit(
            target_ip=args.target_ip,
            proxy_url=args.proxy_url,
            local_timezone=args.local_tz,
        )
        if args.as_json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            _print_markdown_ip(res)
        return 0 if res.get("ok") else 1

    if args.cmd == "env-audit":
        res = run_env_audit()
        if args.as_json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            _print_markdown_env(res)
        return 0

    if args.cmd == "mobile-config":
        res = generate_mobile_config(client=args.client, proxy_group=args.proxy_group)
        if args.as_json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        elif not res.get("ok"):
            print(res.get("error"), file=sys.stderr)
            return 2
        else:
            print("## 手机端防 IPv6 / DNS 泄露配置与检查清单\n")
            print(f"> **全局模式 vs 远程 DNS**：{res['why_global_stops_dns_leak']}\n")
            for step in res["mobile_checklist"]:
                print(f"- **{step['step']}**：{step['detail']}")
            for cname, snippet in res["configs"].items():
                print(f"\n### {cname}\n```text\n{snippet}\n```")
        return 0 if res.get("ok") else 2

    if args.cmd == "readiness":
        if args.profile_json:
            profile = json.loads(args.profile_json)
        else:
            profile = {
                "email_type": args.email_type,
                "account_age_months": args.account_age_months,
                "has_purchase_history": not args.no_purchase_history,
                "phone_type": args.phone_type,
                "payment_method": args.payment_method,
                "ip_type": args.ip_type,
                "work_env": args.work_env,
                "dns_leak": args.dns_leak,
                "ipv6_leak": args.ipv6_leak,
                "oauth_third_party_proxy": args.oauth_third_party_proxy,
                "account_sharing": args.account_sharing,
                "previous_ban_uncleaned": args.previous_ban_uncleaned,
                "frequent_country_hopping": args.frequent_country_hopping,
            }
        res = evaluate_readiness(profile)
        if args.as_json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            _print_markdown_readiness(res)
        return 0

    if args.cmd == "install-guide":
        res = build_install_blueprint(target_os=args.target_os)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "install-shield":
        res = install_claude_shield(
            target_os=args.target_os,
            apply=args.apply,
            open_installer=not args.no_open,
            dest_dir=args.dest_dir,
            proxy_url=args.proxy_url,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res.get("ok") else 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
