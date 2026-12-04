"""Mobile IPv6 & DNS anti-leak rule generator for 5 major clients + diagnostic checklist."""

from __future__ import annotations

from typing import Any, Dict, List

SUPPORTED_CLIENTS = ("flclash", "shadowrocket", "surge", "loon", "singbox")

CLAUDE_DOMAINS = (
    "anthropic.com",
    "claude.ai",
    "claude.com",
    "claudeusercontent.com",
    "claudemcpclient.com",
    "clau.de",
)

GOOGLE_PLAY_CDN_DOMAINS = (
    "gvt1.com",
    "gvt2.com",
    "gvt3.com",
    "xn--ngstr-lra8j.com",
    "dl.google.com",
    "googleapis.com",
    "googleapis.cn",
    "play.google.com",
    "ggpht.com",
    "googleusercontent.com",
)


def _flclash_snippet(proxy_group: str) -> str:
    rules = [
        "# === 1. 禁代理内 QUIC UDP/443（治手机 5G/Google Play 卡顿与 UDP 旁路）===",
        "AND,((NETWORK,UDP),(DST-PORT,443)),REJECT",
        "# === 2. Claude / Anthropic 最高优先级防泄露 ===",
    ]
    rules += [f"DOMAIN-SUFFIX,{d},{proxy_group}" for d in CLAUDE_DOMAINS]
    rules += [
        f"DOMAIN-KEYWORD,anthropic,{proxy_group}",
        f"DOMAIN-KEYWORD,claude,{proxy_group}",
        "# === 3. Google Play 下载 CDN 强走代理（防广播 IP 送中卡等待 / 安卓 5G 卡 12%）===",
    ]
    rules += [f"DOMAIN-SUFFIX,{d},{proxy_group}" for d in GOOGLE_PLAY_CDN_DOMAINS]
    rules += [
        "# === 4. 海外域名集排在国内白名单之前（拦住混在国内名单里的海外遥测/统计域名）===",
        f"GEOSITE,geolocation-!cn,{proxy_group}",
        "# === 5. 仅纯国内白名单直连，其余一律锁死海外出口（proxy_group 严禁包含 DIRECT）===",
        "DOMAIN-SUFFIX,cn,DIRECT",
        "GEOSITE,CN,DIRECT",
        "GEOIP,PRIVATE,DIRECT,no-resolve",
        "GEOIP,CN,DIRECT,no-resolve",
        f"MATCH,{proxy_group}",
    ]
    dns_block = """# FlClash / Clash Verge Rev / Mihomo 防 DNS & IPv6 泄露核心配置
ipv6: false
dns:
  enable: true
  ipv6: false
  enhanced-mode: fake-ip
  fake-ip-range: 198.18.0.1/16
  respect-rules: true
  prefer-h3: false
  default-nameserver:
    - 223.5.5.5
    - 119.29.29.29
  proxy-server-nameserver:
    - https://dns.alidns.com/dns-query
    - https://doh.pub/dns-query
  direct-nameserver:
    - https://dns.alidns.com/dns-query
    - https://doh.pub/dns-query
  nameserver:
    - https://cloudflare-dns.com/dns-query
    - https://dns.google/dns-query
  nameserver-policy:
    'geosite:cn,private':
      - https://dns.alidns.com/dns-query
      - https://doh.pub/dns-query

rules:
"""
    return dns_block + "\n".join(f"  - {r}" for r in rules)


def _shadowrocket_snippet(proxy_group: str) -> str:
    lines = [
        "# Shadowrocket（iOS 小火箭）防 IPv6 / DNS 泄露配置片段",
        "# ⚠️ iPhone 防掉线必改：小火箭 → 设置 → 按需求连接 → 打开「始终开启」，并确认「睡眠时断开」保持关闭（防锁屏/切网静默断连裸连）",
        "[General]",
        "ipv6 = false",
        "bypass-system = true",
        "dns-server = https://1.1.1.1/dns-query, https://8.8.8.8/dns-query",
        "fallback-dns-server = 1.1.1.1, 8.8.8.8",
        "prefer-ipv6 = false",
        "",
        "[Rule]",
        "AND,((PROTOCOL,UDP),(DEST-PORT,443)),REJECT",
    ]
    lines += [f"DOMAIN-SUFFIX,{d},{proxy_group}" for d in CLAUDE_DOMAINS]
    lines += [
        f"DOMAIN-KEYWORD,anthropic,{proxy_group}",
        f"DOMAIN-KEYWORD,claude,{proxy_group}",
        "GEOIP,LAN,DIRECT,no-resolve",
        "GEOIP,CN,DIRECT,no-resolve",
        f"FINAL,{proxy_group}",
    ]
    return "\n".join(lines)


def _surge_snippet(proxy_group: str) -> str:
    lines = [
        "# Surge (iOS / macOS) 防 IPv6 / DNS 泄露配置片段",
        "[General]",
        "ipv6 = false",
        "ipv6-vif = disabled",
        "dns-server = 223.5.5.5, 119.29.29.29",
        "encrypted-dns-server = https://dns.alidns.com/dns-query",
        "hijack-dns = *:53",
        "",
        "[Rule]",
        "AND,((PROTOCOL,UDP),(DEST-PORT,443)),REJECT-NO-DROP",
    ]
    lines += [f"DOMAIN-SUFFIX,{d},{proxy_group}" for d in CLAUDE_DOMAINS]
    lines += [
        f"DOMAIN-KEYWORD,anthropic,{proxy_group}",
        f"DOMAIN-KEYWORD,claude,{proxy_group}",
        "GEOIP,PRIVATE,DIRECT,no-resolve",
        "GEOIP,CN,DIRECT,no-resolve",
        f"FINAL,{proxy_group},dns-failed",
    ]
    return "\n".join(lines)


def _loon_snippet(proxy_group: str) -> str:
    lines = [
        "# Loon (iOS) 防 IPv6 / DNS 泄露配置片段",
        "[General]",
        "ipv6 = false",
        "dns-server = 223.5.5.5, 119.29.29.29",
        "doh-server = https://1.1.1.1/dns-query, https://8.8.8.8/dns-query",
        "",
        "[Rule]",
        "AND,((PROTOCOL,UDP),(DEST-PORT,443)),REJECT",
    ]
    lines += [f"DOMAIN-SUFFIX,{d},{proxy_group}" for d in CLAUDE_DOMAINS]
    lines += [
        f"DOMAIN-KEYWORD,anthropic,{proxy_group}",
        f"DOMAIN-KEYWORD,claude,{proxy_group}",
        "GEOIP,LAN,DIRECT,no-resolve",
        "GEOIP,CN,DIRECT,no-resolve",
        f"FINAL,{proxy_group}",
    ]
    return "\n".join(lines)


def _singbox_snippet(proxy_group: str) -> str:
    return f"""{{
  "dns": {{
    "servers": [
      {{"tag": "remote", "address": "https://1.1.1.1/dns-query", "detour": "{proxy_group}"}},
      {{"tag": "local", "address": "https://dns.alidns.com/dns-query", "detour": "direct"}},
      {{"tag": "fakeip", "address": "fakeip"}}
    ],
    "rules": [
      {{"domain_suffix": ["anthropic.com", "claude.ai", "claude.com", "claudeusercontent.com", "claudemcpclient.com", "clau.de"], "server": "fakeip"}},
      {{"geosite": "geolocation-!cn", "server": "fakeip"}},
      {{"geosite": "cn", "server": "local"}},
      {{"query_type": ["A", "AAAA"], "server": "fakeip"}}
    ],
    "strategy": "ipv4_only",
    "fakeip": {{"enabled": true, "inet4_range": "198.18.0.0/15"}}
  }},
  "route": {{
    "rules": [
      {{"protocol": "quic", "outbound": "block"}},
      {{"domain_suffix": ["anthropic.com", "claude.ai", "claude.com", "claudeusercontent.com", "claudemcpclient.com", "clau.de"], "outbound": "{proxy_group}"}},
      {{"domain_suffix": ["gvt1.com", "gvt2.com", "xn--ngstr-lra8j.com", "dl.google.com", "googleapis.com", "googleapis.cn", "play.google.com"], "outbound": "{proxy_group}"}},
      {{"geosite": "geolocation-!cn", "outbound": "{proxy_group}"}},
      {{"geoip": ["private", "cn"], "outbound": "direct"}}
    ],
    "final": "{proxy_group}"
  }}
}}"""


def generate_mobile_config(client: str = "all", proxy_group: str = "PROXY") -> Dict[str, Any]:
    key = client.strip().lower()
    generators = {
        "flclash": _flclash_snippet,
        "clash": _flclash_snippet,
        "mihomo": _flclash_snippet,
        "shadowrocket": _shadowrocket_snippet,
        "surge": _surge_snippet,
        "loon": _loon_snippet,
        "singbox": _singbox_snippet,
    }
    if key == "all":
        configs = {c: generators[c](proxy_group) for c in SUPPORTED_CLIENTS}
    elif key in generators:
        configs = {key: generators[key](proxy_group)}
    else:
        return {
            "ok": False,
            "error": f"不支持的客户端: {client}。可选值: {', '.join(SUPPORTED_CLIENTS)}, all",
        }

    checklist: List[Dict[str, str]] = [
        {
            "step": "1. 关闭手机系统「私人 DNS / 加密 DNS」",
            "detail": (
                "Android 设置搜索「私人 DNS」（华为/荣耀搜「加密 DNS」）设为「关闭」；"
                "iPhone 进入 设置 → Apple ID → iCloud → 关闭「专用代理」。"
            ),
        },
        {
            "step": "2. 关闭手机浏览器自带「安全 DNS」",
            "detail": "Chrome / Edge → 设置 → 隐私和安全 → 关闭「使用安全 DNS」，避免浏览器绕过代理直连 DoH。",
        },
        {
            "step": "3. 关闭代理客户端 IPv6 并开启 Fake-IP / 远程 DNS",
            "detail": (
                "FlClash 需在「网络/VPN」与「DNS」两处均关闭 IPv6，并关闭「访问控制」白名单或勾选浏览器/Claude/Google Play；"
                "切全局时务必确认 GLOBAL 组选中海外节点而非 DIRECT。"
            ),
        },
        {
            "step": "4. 开启 iPhone（iOS）代理「始终开启 / 按需求连接」（防锁屏与切网静默掉线裸连）",
            "detail": (
                "Shadowrocket（小火箭）→ 设置 → 按需求连接 → 打开「始终开启」（默认关闭！），"
                "确认「睡眠时断开」保持关闭，且按需求规则包含蜂窝数据与 Wi-Fi；"
                "并在 iOS 设置 → 通用 → VPN 与设备管理 → VPN 中确认「按需连接」已开启（Surge/Loon/Stash 同理）。"
            ),
        },
        {
            "step": "5. 安卓 SIM 卡与模拟器红线 + 对齐时区语言",
            "detail": (
                "安卓端 Claude App 会读取本地 +86 SIM 卡国家码，用安卓走 Google Play 订阅时务必拔掉国内 SIM 卡（纯 Wi-Fi + 代理）且严禁使用安卓模拟器；"
                "同时关闭「自动设置时区」设为出口城市（如 Los Angeles），首选语言建议设 English (US)。"
            ),
        },
        {
            "step": "6. 实测验收零泄露（首选 Claude Shield v5.0 手机伴侣 / 电脑扫码体检）",
            "detail": (
                "可选安装 Claude Shield v5.0 手机端（Android APK / iOS 17 IPA，不抢 VPN 槽位，支持一键生成保留原有节点的托管配置、三态 IPv6 探针与移动 Aegis 隔离浏览器），"
                "或直接使用电脑端 Claude Shield「扫码给手机体检」（支持局域网与 check.claudeshield.cn 云端易失中转，一次测完 9 项指标）；"
                "亦可配合 browserleaks.com/dns 与 ipleak.net 交叉验真。"
            ),
        },
    ]

    return {
        "ok": True,
        "client": key,
        "proxy_group": proxy_group,
        "why_global_stops_dns_leak": (
            "全局模式管「流量去哪」，远程 DNS / Fake-IP 管「域名在哪解析」。"
            "规则模式下若 GEOIP,CN 未带 no-resolve，手机会先问国内 DNS 查 IP 导致泄露；"
            "切全局后主流客户端直接把域名交给海外节点解析，相当于顺手做了远程 DNS。"
            "但在规则模式下想兼顾国内 App 速度，仍必须配置 Fake-IP + 远程加密 DoH + GEOIP,no-resolve。"
        ),
        "configs": configs,
        "mobile_checklist": checklist,
    }
