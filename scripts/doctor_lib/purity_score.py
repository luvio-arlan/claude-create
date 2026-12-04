"""Pure 4-source Huber-IRLS IP purity scoring, EDNS/ECS leak classification & S-F grading.

Zero network or filesystem I/O so every scoring invariant is deterministically unit-testable.
Mirrors Claude Shield's honest risk scale (zero fake greens; never promises zero bans).
"""

from __future__ import annotations

import ipaddress
import math
import re
from typing import Any, Dict, List, Optional, Tuple

BLOCKED_CLAUDE_REGIONS = frozenset(
    {"CN", "HK", "MO", "RU", "BY", "KP", "IR", "SY", "CU", "VE", "AF", "MM", "YE"}
)
EXTRA_UNSUPPORTED_REGIONS = frozenset({"T1", "XX", "A1", "A2", "O1", "MM", "YE"})

LEAKED_DNS_KEYWORDS: Tuple[str, ...] = (
    "china",
    "hong kong",
    "macao",
    "macau",
    "chinanet",
    "china telecom",
    "chinatelecom",
    "china unicom",
    "chinaunicom",
    "unicom",
    "china mobile",
    "chinamobile",
    "cmnet",
    "railcom",
    "tietong",
    "alidns",
    "alibaba",
    "tencent",
    "dnspod",
    "baidu",
    "114dns",
    "cernet",
    "cstnet",
    "cnnic",
    "hkbn",
    "pccw",
    "hkt",
    "hgc",
    "hkix",
    "smartone",
    "ctm",
    "bytedance",
    "huawei cloud",
    "qihoo",
    "dr.peng",
    "great wall broadband",
    "russia",
    "russian federation",
    "rostelecom",
    "belarus",
    "iran",
    "north korea",
    "syria",
    "cuba",
    "venezuela",
    "afghanistan",
)

TIMEZONE_ALIASES: Dict[str, str] = {
    "US/Pacific": "America/Los_Angeles",
    "PST8PDT": "America/Los_Angeles",
    "America/Vancouver": "America/Los_Angeles",
    "US/Eastern": "America/New_York",
    "EST5EDT": "America/New_York",
    "US/East-Indiana": "America/New_York",
    "US/Michigan": "America/New_York",
    "America/Detroit": "America/New_York",
    "America/Indiana/Indianapolis": "America/New_York",
    "America/Toronto": "America/New_York",
    "America/Montreal": "America/New_York",
    "US/Central": "America/Chicago",
    "CST6CDT": "America/Chicago",
    "America/Winnipeg": "America/Chicago",
    "US/Mountain": "America/Denver",
    "MST7MDT": "America/Denver",
    "America/Edmonton": "America/Denver",
    "America/Boise": "America/Denver",
    "US/Arizona": "America/Phoenix",
    "US/Alaska": "America/Anchorage",
    "US/Hawaii": "Pacific/Honolulu",
    "Asia/Calcutta": "Asia/Kolkata",
    "Asia/Saigon": "Asia/Ho_Chi_Minh",
    "Asia/Chongqing": "Asia/Shanghai",
    "Asia/Harbin": "Asia/Shanghai",
    "Asia/Urumqi": "Asia/Shanghai",
    "PRC": "Asia/Shanghai",
    "Hongkong": "Asia/Hong_Kong",
    "Japan": "Asia/Tokyo",
    "Singapore": "Asia/Singapore",
    "ROK": "Asia/Seoul",
    "ROC": "Asia/Taipei",
    "GB": "Europe/London",
    "GB-Eire": "Europe/London",
    "Australia/NSW": "Australia/Sydney",
    "Australia/Melbourne": "Australia/Sydney",
    "Europe/Kiev": "Europe/Kyiv",
    "Etc/UTC": "UTC",
    "Etc/GMT": "UTC",
    "GMT": "UTC",
}

GRADE_THRESHOLDS: Tuple[Tuple[int, str, str, str, str], ...] = (
    (90, "S", "极低风险", "good", "从网络层看环境几乎挑不出毛病，适合直接进入工作环境加固。"),
    (78, "A", "低风险", "good", "整体干净可用；把下方提示项顺手处理掉会更稳。"),
    (60, "B", "中等风险", "warn", "存在几处明显破绽，建议先修复泄露或升级更纯净的出口。"),
    (40, "C", "较高风险", "danger", "当前出口较易触发风控验证，建议更换为独享原生双 ISP 节点。"),
    (0, "F", "高风险", "danger", "存在封号红线风险，请先勿登录 Claude，按建议更换出口并修复泄露。"),
)

COMMON_LOCAL_PROXIES: Tuple[Tuple[int, str], ...] = (
    (17897, "Claude Shield 0ms Gate"),
    (7897, "Clash Verge Rev / Mihomo"),
    (7890, "Clash / FlClash / Mihomo"),
    (6152, "Surge"),
    (7893, "Clash Meta"),
    (10809, "v2rayN / Sing-box HTTP"),
    (1087, "ShadowsocksX / V2RayU"),
)


def is_valid_ip(value: Optional[str]) -> bool:
    if not value:
        return False
    try:
        ipaddress.ip_address(value.strip())
        return True
    except ValueError:
        return False


def is_public_ip(value: Optional[str]) -> bool:
    if not value:
        return False
    try:
        return bool(ipaddress.ip_address(value.strip()).is_global)
    except ValueError:
        return False


def is_region_supported(country_code: Optional[str]) -> bool:
    if not country_code:
        return False
    cc = country_code.strip().upper()
    return (
        len(cc) == 2
        and cc.isalpha()
        and cc not in BLOCKED_CLAUDE_REGIONS
        and cc not in EXTRA_UNSUPPORTED_REGIONS
    )


def normalize_timezone(tz: Optional[str]) -> str:
    if not tz:
        return ""
    cleaned = tz.strip()
    return TIMEZONE_ALIASES.get(cleaned, cleaned)


def timezones_match(ip_tz: Optional[str], local_tz: Optional[str]) -> bool:
    if not ip_tz or not local_tz:
        return False
    return normalize_timezone(ip_tz) == normalize_timezone(local_tz)


def _contains_token_phrase(haystack: str, phrase: str) -> bool:
    start = 0
    plen = len(phrase)
    hlen = len(haystack)
    if plen == 0 or hlen < plen:
        return False
    while True:
        idx = haystack.find(phrase, start)
        if idx == -1:
            return False
        end = idx + plen
        left_ok = idx == 0 or not haystack[idx - 1].isalnum()
        right_ok = end == hlen or not haystack[end].isalnum()
        if left_ok and right_ok:
            return True
        start = idx + 1


def is_dns_leaked(geo: Optional[str]) -> bool:
    if not geo:
        return False
    lower = geo.lower()
    return any(_contains_token_phrase(lower, kw) for kw in LEAKED_DNS_KEYWORDS)


def classify_edns(
    ip: Optional[str], geo: Optional[str], ecs_geo: Optional[str]
) -> Optional[Dict[str, Any]]:
    ip_s = ip.strip() if isinstance(ip, str) and ip.strip() else None
    geo_s = geo.strip() if isinstance(geo, str) and geo.strip() else None
    ecs_s = ecs_geo.strip() if isinstance(ecs_geo, str) and ecs_geo.strip() else None
    if not (ip_s or geo_s or ecs_s):
        return None
    dns_leaked = is_dns_leaked(geo_s)
    ecs_leaked = is_dns_leaked(ecs_s)
    if geo_s and ecs_s and ecs_leaked:
        display_geo: Optional[str] = f"{geo_s} [ECS: {ecs_s}]"
    elif geo_s:
        display_geo = geo_s
    elif ecs_s and ecs_leaked:
        display_geo = f"[ECS: {ecs_s}]"
    else:
        display_geo = None
    return {
        "ip": ip_s if is_valid_ip(ip_s) else None,
        "geo": display_geo,
        "leaked": dns_leaked or ecs_leaked,
        "ecs_leaked": ecs_leaked,
    }


def risk_level_for(score: Optional[int]) -> Dict[str, Any]:
    if score is None:
        return {
            "grade": "?",
            "label": "无法评分",
            "tone": "unknown",
            "headline": "关键项目未测出，暂不能下结论，请确认代理或网络后重试。",
        }
    clamped = max(0, min(100, int(score)))
    for floor, grade, label, tone, headline in GRADE_THRESHOLDS:
        if clamped >= floor:
            return {"grade": grade, "label": label, "tone": tone, "headline": headline}
    return risk_level_for(0)


def _weighted_median(items: List[Tuple[float, float]]) -> float:
    ordered = sorted(items, key=lambda x: x[0])
    total_w = sum(w for _, w in ordered)
    if total_w <= 0:
        return 0.0
    half = total_w * 0.5
    acc = 0.0
    for idx, (val, w) in enumerate(ordered):
        acc += w
        if abs(acc - half) < 1e-9:
            return (val + ordered[idx + 1][0]) * 0.5 if idx + 1 < len(ordered) else val
        if acc > half:
            return val
    return ordered[-1][0]


def fuse_fraud_scores(
    scamalytics: Optional[int],
    proxycheck: Optional[int],
    ipquery: Optional[int],
    ippure: Optional[int],
    is_blacklisted: bool = False,
    hard_proxy_or_tor: bool = False,
) -> Optional[int]:
    """Symmetric 3-iteration Huber IRLS fraud score fusion (parity with Claude Shield)."""
    entries: List[Tuple[float, float, bool]] = []
    if scamalytics is not None:
        entries.append((float(min(100, max(0, scamalytics))), 0.34, True))
    if proxycheck is not None:
        entries.append((float(min(100, max(0, proxycheck))), 0.30, True))
    if ipquery is not None:
        entries.append((float(min(100, max(0, ipquery))), 0.21, True))
    if ippure is not None:
        entries.append((float(min(100, max(0, ippure))), 0.15, False))
    if not entries:
        return 70 if is_blacklisted else None

    estimate = _weighted_median([(s, w) for s, w, _ in entries])
    allow_damping = len(entries) >= 3 and not is_blacklisted and not hard_proxy_or_tor

    for _ in range(3 if allow_damping else 1):
        w_sum = 0.0
        w_tot = 0.0
        for score, base_w, is_auth in entries:
            diff = score - estimate
            if not allow_damping:
                eff_w = base_w
            elif diff > 15.0 and not (is_auth and score >= 75.0):
                eff_w = base_w * (15.0 / diff)
            elif diff < -20.0:
                eff_w = base_w * (20.0 / abs(diff))
            else:
                eff_w = base_w
            w_sum += score * eff_w
            w_tot += eff_w
        if w_tot > 0:
            estimate = w_sum / w_tot

    fused = max(estimate, 70.0) if is_blacklisted else estimate
    auth_scores = [min(100, max(0, s)) for s in (scamalytics, proxycheck, ipquery) if s is not None]
    if auth_scores and max(auth_scores) >= 75:
        fused = max(fused, max(auth_scores) * 0.75)
    return int(max(0, min(100, round(fused))))


def classify_ip_profile(signals: Dict[str, Any]) -> Dict[str, Any]:
    """Multi-source weighted consensus IP classifier."""
    is_tor = bool(signals.get("info_tor") or signals.get("ipquery_tor") or signals.get("scam_tor"))
    is_proxy = bool(
        signals.get("pc_proxy")
        or signals.get("ipapi_proxy")
        or signals.get("info_vpn")
        or signals.get("info_proxy")
        or signals.get("info_relay")
        or signals.get("ipquery_vpn")
        or signals.get("ipquery_proxy")
        or signals.get("scam_vpn")
        or signals.get("scam_proxy")
    )
    is_mobile = bool(signals.get("ipapi_mobile") or signals.get("ipquery_mobile"))
    pc_type = str(signals.get("pc_type") or "").lower()
    asn_type = str(signals.get("info_asn_type") or "").lower()
    comp_type = str(signals.get("info_company_type") or "").lower()

    hosting_votes = (
        (2 if signals.get("ipapi_hosting") else 0)
        + (2 if signals.get("info_hosting") else 0)
        + (2 if asn_type == "hosting" else 0)
        + (1 if comp_type == "hosting" else 0)
        + (2 if signals.get("ipquery_datacenter") else 0)
        + (2 if pc_type == "hosting" else 0)
        + (1 if signals.get("scam_server") else 0)
    )
    isp_votes = (
        (2 if signals.get("ippure_res") else 0)
        + (2 if pc_type == "residential" else 0)
        + (2 if asn_type == "isp" else 0)
        + (1 if comp_type == "isp" else 0)
        + (2 if is_mobile else 0)
    )

    is_hosting = hosting_votes >= 2 and hosting_votes >= isp_votes
    is_residential = not is_hosting and not is_tor and not is_proxy and isp_votes >= 2

    if is_tor:
        ip_type = "Tor 匿名节点"
    elif is_proxy:
        ip_type = "代理 / VPN"
    elif is_hosting:
        ip_type = "数据中心 / 机房"
    elif is_mobile:
        ip_type = "移动蜂窝网络"
    elif signals.get("ippure_res") and asn_type == "isp":
        ip_type = "原生家宽 / 双 ISP"
    elif signals.get("ippure_res"):
        ip_type = "住宅 IP"
    elif asn_type == "isp":
        ip_type = "原生静态 ISP" if pc_type == "residential" else "原生 ISP 专线"
    elif pc_type == "residential":
        ip_type = "住宅 IP"
    elif asn_type == "business" or comp_type == "business":
        ip_type = "商业宽带"
    else:
        ip_type = "普通宽带"

    return {
        "is_tor": is_tor,
        "is_proxy_or_vpn": is_proxy,
        "is_hosting": is_hosting,
        "is_residential": is_residential,
        "ip_type": ip_type,
    }


def parse_scamalytics_html(html: str) -> Optional[Dict[str, Any]]:
    pre_match = re.search(r"<pre[^>]*>(.*?)</pre>", html, re.IGNORECASE | re.DOTALL)
    pre = pre_match.group(1) if pre_match else ""
    score: Optional[int] = None
    m_score = re.search(r'"score"\s*:\s*"?(\d+)', pre)
    if m_score:
        score = min(100, int(m_score.group(1)))
    else:
        m_txt = re.search(r"Fraud Score:\s*(\d+)", html)
        if m_txt:
            score = min(100, int(m_txt.group(1)))

    blacklisted = bool(re.search(r'"is_blacklisted_external"\s*:\s*true', pre, re.IGNORECASE))

    def table_yes(label: str) -> bool:
        m = re.search(re.escape(label) + r"</th>\s*<td[^>]*>(.*?)</td>", html, re.IGNORECASE | re.DOTALL)
        return bool(m and re.sub(r"<[^>]+>", "", m.group(1)).strip().lower() == "yes")

    is_vpn = table_yes("Anonymizing VPN")
    is_tor = table_yes("Tor Exit Node")
    is_server = table_yes("Server")
    is_proxy = table_yes("Public Proxy") or table_yes("Web Proxy")
    if score is None and not (blacklisted or is_vpn or is_tor or is_proxy):
        return None
    return {
        "score": score,
        "is_blacklisted_external": blacklisted,
        "is_vpn": is_vpn,
        "is_tor": is_tor,
        "is_server": is_server,
        "is_proxy": is_proxy,
    }


def parse_cf_trace(body: str) -> Dict[str, str]:
    return {
        k.strip(): v.strip()
        for line in body.splitlines()
        if "=" in line
        for k, v in [line.split("=", 1)]
    }


def evaluate_purity(signals: Dict[str, Any]) -> Dict[str, Any]:
    """Pure scoring function matching Claude Shield penalties and coverage caps."""
    score = 100
    factors: List[Dict[str, Any]] = []

    def push(sev: str, title: str, detail: str, pen: int = 0) -> None:
        nonlocal score
        score -= pen
        factors.append({"severity": sev, "title": title, "detail": detail, "penalty": -pen})

    cc = str(signals.get("country_code") or "??").upper()
    region_ok = is_region_supported(cc)
    if not region_ok:
        push("critical", "不支持地区红线", f"出口地区 {cc} 位于 Anthropic 不支持/封禁区，严禁登录 Claude", 60)
    else:
        push("good", "Claude 合规地区", f"{signals.get('country', 'Unknown')} · {signals.get('city', 'Unknown')} ({cc})")

    if not signals.get("target_ip_mode", False):
        claude_ip = signals.get("claude_edge_ip")
        tun_ip = signals.get("tun_ip")
        if claude_ip and tun_ip and claude_ip != tun_ip:
            push("critical", "代理出口与系统 TUN 出口不一致", f"Claude 代理出口 {claude_ip} ≠ 系统全局出口 {tun_ip}", 35)
        elif claude_ip and not tun_ip:
            score = min(score - 10, 85)
            factors.append({"severity": "warn", "title": "系统全局/TUN 通道未回应", "detail": f"代理出口 {claude_ip}，但系统直连/TUN 未回应", "penalty": -10})
        elif claude_ip:
            push("good", "代理与系统出口一致", f"Claude 边缘与系统默认路由看到同一出口 {claude_ip}")

        dns_info = signals.get("dns") or {}
        dns_geo = dns_info.get("geo")
        if dns_info.get("leaked"):
            title = "检测到 EDNS 子网 (ECS) 泄露" if dns_info.get("ecs_leaked") else "检测到 DNS 地区泄露"
            push("critical", title, f"域名解析位置: {dns_geo or '受限地区'}（请开启 Fake-IP + 远程加密 DoH）", 35)
        elif not dns_geo:
            push("warn", "DNS 泄露检测未完成", "权威 EDNS 探针未返回解析器归属地，不作伪绿放行，请稍后复测", 5)
        else:
            push("good", "未检测到 DNS 泄露", f"域名解析位置: {dns_geo}")

        if signals.get("ipv6_leak"):
            push("critical", "检测到原生 IPv6 绕过泄露", f"直连暴露公网 IPv6: {signals.get('ipv6_exposed_ip')}，请立即关闭 IPv6", 25)
        else:
            push("good", "无原生 IPv6 泄露", "未发现可绕过代理直连的公网 IPv6 出口")

    profile = signals.get("profile") or {}
    asn = signals.get("asn") or "AS?"
    isp = signals.get("isp") or "Unknown ISP"
    if profile.get("is_tor"):
        push("critical", "Tor 匿名出口", "Tor 节点会被 Anthropic / Cloudflare 直接拦截", 50)
    elif profile.get("is_proxy_or_vpn"):
        push("warn", "命中公共代理 / VPN 库", f"{asn} ({isp}) 被风控库标为公开代理/VPN，建议升级独享双 ISP", 25)
    elif profile.get("is_hosting"):
        push("warn", "数据中心 / 机房 IP", f"{asn} ({isp}) 属于云机房 ASN，建议升级原生双 ISP/静态住宅 IP", 20)
    else:
        push("good", f"{profile.get('ip_type', '原生 IP')} · {asn}", f"运营商: {isp}（非机房/非公开代理）")

    is_blacklisted = bool(signals.get("is_blacklisted"))
    if is_blacklisted:
        push("critical", "命中外部恶意黑名单", "出口 IP 被外部威胁黑名单收录，请更换节点", 25)

    fraud_items = (
        ("Scamalytics", signals.get("scamalytics_score")),
        ("ProxyCheck", signals.get("proxycheck_risk")),
        ("IPQuery", signals.get("ipquery_risk")),
        ("IPPure", signals.get("ippure_fraud_score")),
    )
    available_sources = sum(1 for _, v in fraud_items if v is not None)
    combined = signals.get("combined_fraud_score")

    if combined is not None:
        if combined <= 15:
            pen, sev, title = 0, "good", f"多源欺诈风险极低: {combined}/100"
        elif combined <= 35:
            pen, sev, title = math.ceil((combined - 15) * 0.35), "warn", f"多源欺诈风险偏低: {combined}/100"
        elif combined <= 60:
            pen, sev, title = 7 + round((combined - 35) * 0.55), "warn", f"多源欺诈风险偏高: {combined}/100"
        else:
            pen, sev, title = min(35, 21 + round((combined - 60) * 0.35)), "critical", f"多源欺诈高危预警: {combined}/100"
        if is_blacklisted:
            pen = min(pen, 12)
        push(sev, title, " | ".join(f"{n}: {v}" for n, v in fraud_items if v is not None), pen)

    if available_sources == 0 and not is_blacklisted:
        score = min(score - 12, 77)
        factors.append({"severity": "warn", "title": "风险情报源暂不可达", "detail": "四家风控源均未返回，限制评级上限防误判", "penalty": -12})
    elif available_sources == 1 and not is_blacklisted:
        score = min(score - 5, 85)
        factors.append({"severity": "warn", "title": "风险情报源覆盖偏低", "detail": "仅 1 家风控源返回，暂无法评为 S 级", "penalty": -5})

    ip_tz = signals.get("ip_timezone")
    local_tz = signals.get("local_timezone")
    if ip_tz and local_tz and not timezones_match(ip_tz, local_tz):
        push("warn", "宿主机时区与出口 IP 不一致", f"当前时区 {local_tz} ≠ 出口时区 {ip_tz}（Claude Shield 可无感锁定进程时区）", 10)

    final_score = max(0, min(100, int(score)))
    level = risk_level_for(final_score)
    needs_vps = (
        not region_ok
        or final_score < 78
        or bool(profile.get("is_tor") or profile.get("is_proxy_or_vpn") or profile.get("is_hosting"))
        or is_blacklisted
        or (combined is not None and combined > 35)
    )
    if needs_vps:
        rec = {
            "action": "RECOMMEND_NATIVE_ISP_VPS",
            "summary": "当前出口不理想，建议按澄径 Clearpath 自建独享美西双 ISP（路线 A 单机或路线 B CN2 GIA 前置 + 双 ISP 落地），再部署本地防封环境。",
            "next_steps": [
                "按 references/03-network-and-vps.md 与 澄径 Clearpath（https://github.com/luvio-arlan/clearpath）部署路线 A 单机双 ISP 或路线 B 解耦分流（纯 TCP VLESS+Reality+Vision，机房间高丢包自动升 Hysteria 2 Brutal）",
                "若存在 DNS/IPv6 泄露，先在代理客户端关闭 IPv6、开启 Fake-IP + 远程加密 DoH，并将 GEOSITE,geolocation-!cn 与 Claude 域名置于国内白名单之前",
                "出口达标后安装 Claude Shield v5.0（https://github.com/luvio-arlan/claude-shield）补齐 0ms 断线闸门与近实时出口告警、内核 pf/WFP 防泄露与 Aegis 浏览器",
            ],
        }
    else:
        rec = {
            "action": "PASS_TO_ENVIRONMENT",
            "summary": "出口网络底子干净（S/A 级），下一步建议部署本地工作环境隔离（首选 Claude Shield v5.0）并核对手机端零泄露。",
            "next_steps": [
                "安装 Claude Shield v5.0（https://github.com/luvio-arlan/claude-shield 或 https://claudeshield.cn/）锁定 0ms 闸门、近实时出口告警、pf/WFP 防泄露、Aegis 浏览器与无感时区对齐",
                "如同时在手机端使用 Claude，按 references/05-mobile-leak-defense.md 关闭系统私人 DNS/IPv6，并安装 Claude Shield 手机伴侣或使用电脑端扫码体检",
            ],
        }
    return {"purity_score": final_score, "level": level, "factors": factors, "recommendation": rec}
