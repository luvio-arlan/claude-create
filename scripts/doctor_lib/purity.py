"""Live parallel network probes for 4-source IP purity, EDNS/ECS DNS leak & IPv6 leak."""

from __future__ import annotations

import concurrent.futures
import json
import os
import secrets
import socket
import time
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

from .purity_score import (
    COMMON_LOCAL_PROXIES,
    classify_edns,
    classify_ip_profile,
    evaluate_purity,
    fuse_fraud_scores,
    is_public_ip,
    is_valid_ip,
    parse_cf_trace,
    parse_scamalytics_html,
    risk_level_for,
    timezones_match,
)

BROWSER_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def _build_opener(proxy_url: Optional[str]) -> urllib.request.OpenerDirector:
    proxies = {"http": proxy_url, "https": proxy_url} if proxy_url else {}
    return urllib.request.build_opener(urllib.request.ProxyHandler(proxies))


def _http_get_text(
    url: str,
    proxy_url: Optional[str] = None,
    timeout: float = 6.0,
    headers: Optional[Dict[str, str]] = None,
) -> Optional[str]:
    req_headers = {"User-Agent": BROWSER_UA, "Accept": "*/*"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    try:
        with _build_opener(proxy_url).open(req, timeout=timeout) as resp:
            if getattr(resp, "status", 200) >= 400:
                return None
            return resp.read(262144).decode("utf-8", errors="replace")
    except Exception:
        return None


def _http_get_json(
    url: str,
    proxy_url: Optional[str] = None,
    timeout: float = 6.0,
    headers: Optional[Dict[str, str]] = None,
) -> Optional[Dict[str, Any]]:
    raw = _http_get_text(url, proxy_url=proxy_url, timeout=timeout, headers=headers)
    if not raw:
        return None
    try:
        val = json.loads(raw)
        return val if isinstance(val, dict) else None
    except Exception:
        return None


def detect_local_proxy() -> Optional[Dict[str, Any]]:
    env_proxy = (
        os.environ.get("HTTPS_PROXY")
        or os.environ.get("https_proxy")
        or os.environ.get("HTTP_PROXY")
        or os.environ.get("http_proxy")
    )
    if env_proxy and env_proxy.startswith(("http://", "https://")):
        return {"url": env_proxy, "label": "环境变量代理", "port": None}
    for port, label in COMMON_LOCAL_PROXIES:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.18):
                return {"url": f"http://127.0.0.1:{port}", "label": label, "port": port}
        except OSError:
            continue
    return None


def probe_edns_leak(proxy_url: Optional[str] = None, timeout: float = 6.5) -> Dict[str, Any]:
    """2-attempt EDNS/ECS DNS leak probe against edns.ip-api.com (32-char hex nonce)."""
    for attempt in range(2):
        nonce = secrets.token_hex(16)
        data = _http_get_json(
            f"http://{nonce}.edns.ip-api.com/json",
            proxy_url=proxy_url,
            timeout=timeout if attempt == 0 else 4.5,
        )
        if data:
            dns_obj = data.get("dns") if isinstance(data.get("dns"), dict) else {}
            edns_obj = data.get("edns") if isinstance(data.get("edns"), dict) else {}
            classified = classify_edns(dns_obj.get("ip"), dns_obj.get("geo"), edns_obj.get("geo"))
            if classified:
                return classified
    return {"ip": None, "geo": None, "leaked": False, "ecs_leaked": False}


def probe_ipv6_leak(timeout: float = 2.5) -> Tuple[bool, Optional[str]]:
    """Checks whether a direct global IPv6 route escapes outside IPv4 proxy control."""
    sock: Optional[socket.socket] = None
    try:
        sock = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect(("2606:4700:4700::1111", 80))
        sock.sendall(b"GET /cdn-cgi/trace HTTP/1.1\r\nHost: 1.1.1.1\r\nConnection: close\r\n\r\n")
        chunks: List[bytes] = []
        while True:
            buf = sock.recv(4096)
            if not buf:
                break
            chunks.append(buf)
        body = b"".join(chunks).decode("utf-8", errors="replace")
        if "\r\n\r\n" in body:
            body = body.split("\r\n\r\n", 1)[1]
        ip = parse_cf_trace(body).get("ip", "")
        if ":" in ip and is_public_ip(ip):
            return True, ip
    except OSError:
        return False, None
    finally:
        if sock is not None:
            sock.close()
    return False, None


def _detect_local_tz() -> str:
    if os.environ.get("TZ"):
        return os.environ["TZ"]
    if os.path.islink("/etc/localtime"):
        target = os.readlink("/etc/localtime")
        if "zoneinfo/" in target:
            return target.split("zoneinfo/", 1)[1]
    return time.tzname[0] if time.tzname else "UTC"


def _dig(obj: Optional[Dict[str, Any]], *keys: str) -> Any:
    cur: Any = obj
    for k in keys:
        if not isinstance(cur, dict):
            return None
        cur = cur.get(k)
    return cur


def run_ip_audit(
    target_ip: Optional[str] = None,
    proxy_url: Optional[str] = None,
    local_timezone: Optional[str] = None,
) -> Dict[str, Any]:
    """Run live 4-source purity + dual-channel DNS/IPv6 audit (or target IP lookup)."""
    checked_at = time.strftime("%Y-%m-%d %H:%M:%S")
    detected_proxy = None if proxy_url else detect_local_proxy()
    effective_proxy = proxy_url or (detected_proxy["url"] if detected_proxy else None)
    tz_local = local_timezone or _detect_local_tz()

    target_ip_mode = bool(target_ip)
    claude_trace: Dict[str, str] = {}
    tun_trace: Dict[str, str] = {}
    ippure_val: Optional[Dict[str, Any]] = None
    dns_info: Dict[str, Any] = {"ip": None, "geo": None, "leaked": False, "ecs_leaked": False}
    ipv6_leak, ipv6_exposed = False, None

    if target_ip_mode:
        if not is_public_ip(target_ip):
            return {"ok": False, "error": f"无效或非公网 IP: {target_ip}", "checked_at": checked_at}
        exit_ip = str(target_ip).strip()
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            f_claude = pool.submit(_http_get_text, "https://claude.ai/cdn-cgi/trace", effective_proxy, 6.0)
            f_tun = pool.submit(_http_get_text, "https://1.1.1.1/cdn-cgi/trace", None, 5.0)
            f_ippure = pool.submit(_http_get_json, "https://my.ippure.com/v1/info", effective_proxy, 6.0)
            f_dns = pool.submit(probe_edns_leak, effective_proxy, 6.5)
            f_v6 = pool.submit(probe_ipv6_leak, 2.5)
            claude_raw, tun_raw = f_claude.result(), f_tun.result()
            ippure_val, dns_info = f_ippure.result(), f_dns.result()
            ipv6_leak, ipv6_exposed = f_v6.result()

        if claude_raw:
            claude_trace = parse_cf_trace(claude_raw)
        if tun_raw:
            tun_trace = parse_cf_trace(tun_raw)
        exit_ip = (
            claude_trace.get("ip")
            or (_dig(ippure_val, "ip") if isinstance(ippure_val, dict) else None)
            or tun_trace.get("ip")
            or ""
        )
        if not is_valid_ip(exit_ip):
            return {
                "ok": False,
                "error": "无法获取当前公网出口 IP，请检查本机网络或代理客户端是否已启动。",
                "checked_at": checked_at,
                "detected_proxy": detected_proxy,
                "level": risk_level_for(None),
            }

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        f_scam = pool.submit(_http_get_text, f"https://scamalytics.com/ip/{exit_ip}", effective_proxy, 6.0)
        f_pc = pool.submit(_http_get_json, f"https://proxycheck.io/v2/{exit_ip}?vpn=1&asn=1&risk=1", effective_proxy, 6.0)
        f_ipapi = pool.submit(
            _http_get_json,
            f"http://ip-api.com/json/{exit_ip}?fields=status,country,countryCode,regionName,city,timezone,isp,org,as,asname,mobile,proxy,hosting,query",
            effective_proxy,
            6.0,
        )
        f_ipinfo = pool.submit(
            _http_get_json,
            f"https://ipinfo.io/widget/demo/{exit_ip}",
            effective_proxy,
            6.0,
            {"Referer": "https://ipinfo.io/"},
        )
        f_ipq = pool.submit(_http_get_json, f"https://api.ipquery.io/{exit_ip}", effective_proxy, 6.0)
        scam_raw, pc_val, ipapi_raw, ipinfo_val, ipq_val = (
            f_scam.result(),
            f_pc.result(),
            f_ipapi.result(),
            f_ipinfo.result(),
            f_ipq.result(),
        )

    scam = parse_scamalytics_html(scam_raw) if scam_raw else None
    ipapi = ipapi_raw if (ipapi_raw and ipapi_raw.get("status") == "success") else None
    pc_entry = pc_val.get(exit_ip) if (pc_val and isinstance(pc_val.get(exit_ip), dict)) else None
    info_data = ipinfo_val.get("data") if (ipinfo_val and isinstance(ipinfo_val.get("data"), dict)) else None

    cc = (
        claude_trace.get("loc")
        or _dig(ipapi, "countryCode")
        or _dig(ippure_val, "countryCode")
        or _dig(pc_entry, "isocode")
        or _dig(ipq_val, "location", "country_code")
        or _dig(info_data, "country")
        or "??"
    ).upper()
    country = _dig(ipapi, "country") or _dig(ippure_val, "country") or _dig(pc_entry, "country") or _dig(ipq_val, "location", "country") or "Unknown"
    city = _dig(ipapi, "city") or _dig(ippure_val, "city") or _dig(info_data, "city") or _dig(ipq_val, "location", "city") or "Unknown"
    isp = (
        _dig(ipapi, "isp")
        or _dig(ippure_val, "asOrganization")
        or _dig(pc_entry, "provider")
        or _dig(info_data, "asn", "name")
        or _dig(ipq_val, "isp", "isp")
        or _dig(info_data, "org")
        or "Unknown ISP"
    )
    asn = (
        _dig(pc_entry, "asn")
        or _dig(info_data, "asn", "asn")
        or (str(_dig(ipapi, "as") or "").split(" ", 1)[0] or None)
        or (f"AS{_dig(ippure_val, 'asn')}" if _dig(ippure_val, "asn") else None)
        or "AS?"
    )
    ip_tz = _dig(ipapi, "timezone") or _dig(pc_entry, "timezone") or _dig(ipq_val, "location", "timezone") or _dig(info_data, "timezone")

    profile = classify_ip_profile(
        {
            "ippure_res": bool(_dig(ippure_val, "isResidential")),
            "pc_proxy": str(_dig(pc_entry, "proxy") or "").lower() == "yes",
            "pc_type": _dig(pc_entry, "type") or "",
            "ipapi_hosting": bool(_dig(ipapi, "hosting")),
            "ipapi_proxy": bool(_dig(ipapi, "proxy")),
            "ipapi_mobile": bool(_dig(ipapi, "mobile")),
            "info_asn_type": _dig(info_data, "asn", "type") or "",
            "info_company_type": _dig(info_data, "company", "type") or "",
            "info_vpn": bool(_dig(info_data, "privacy", "vpn")),
            "info_proxy": bool(_dig(info_data, "privacy", "proxy")),
            "info_relay": bool(_dig(info_data, "privacy", "relay")),
            "info_tor": bool(_dig(info_data, "privacy", "tor")),
            "info_hosting": bool(_dig(info_data, "privacy", "hosting")),
            "ipquery_vpn": bool(_dig(ipq_val, "risk", "is_vpn")),
            "ipquery_proxy": bool(_dig(ipq_val, "risk", "is_proxy")),
            "ipquery_tor": bool(_dig(ipq_val, "risk", "is_tor")),
            "ipquery_datacenter": bool(_dig(ipq_val, "risk", "is_datacenter")),
            "ipquery_mobile": bool(_dig(ipq_val, "risk", "is_mobile")),
            "scam_vpn": bool(scam and scam.get("is_vpn")),
            "scam_proxy": bool(scam and scam.get("is_proxy")),
            "scam_tor": bool(scam and scam.get("is_tor")),
            "scam_server": bool(scam and scam.get("is_server")),
        }
    )

    scam_score = scam.get("score") if scam else None
    pc_risk = _dig(pc_entry, "risk")
    pc_risk_int = int(pc_risk) if isinstance(pc_risk, (int, float)) else None
    ipq_risk = _dig(ipq_val, "risk", "risk_score")
    ipq_risk_int = int(ipq_risk) if isinstance(ipq_risk, (int, float)) else None
    ippure_score = _dig(ippure_val, "fraudScore")
    ippure_score_int = int(ippure_score) if isinstance(ippure_score, (int, float)) else None
    is_blacklisted = bool(scam and scam.get("is_blacklisted_external"))

    combined = fuse_fraud_scores(
        scam_score,
        pc_risk_int,
        ipq_risk_int,
        ippure_score_int,
        is_blacklisted=is_blacklisted,
        hard_proxy_or_tor=bool(profile["is_proxy_or_vpn"] or profile["is_tor"]),
    )

    eval_res = evaluate_purity(
        {
            "target_ip_mode": target_ip_mode,
            "country_code": cc,
            "country": country,
            "city": city,
            "isp": isp,
            "asn": asn,
            "claude_edge_ip": claude_trace.get("ip"),
            "tun_ip": tun_trace.get("ip"),
            "dns": dns_info,
            "ipv6_leak": ipv6_leak,
            "ipv6_exposed_ip": ipv6_exposed,
            "profile": profile,
            "is_blacklisted": is_blacklisted,
            "scamalytics_score": scam_score,
            "proxycheck_risk": pc_risk_int,
            "ipquery_risk": ipq_risk_int,
            "ippure_fraud_score": ippure_score_int,
            "combined_fraud_score": combined,
            "ip_timezone": ip_tz,
            "local_timezone": tz_local,
        }
    )

    return {
        "ok": True,
        "checked_at": checked_at,
        "mode": "target_ip" if target_ip_mode else "live_exit",
        "exit_ip": exit_ip,
        "claude_edge_ip": claude_trace.get("ip"),
        "claude_colo": claude_trace.get("colo"),
        "tun_ip": tun_trace.get("ip"),
        "detected_proxy": detected_proxy or ({"url": effective_proxy} if effective_proxy else None),
        "geo": {
            "country_code": cc,
            "country": country,
            "city": city,
            "isp": isp,
            "asn": asn,
            "ip_timezone": ip_tz,
            "local_timezone": tz_local,
            "timezone_aligned": timezones_match(ip_tz, tz_local),
        },
        "profile": profile,
        "fraud_sources": {
            "scamalytics": scam_score,
            "proxycheck": pc_risk_int,
            "ipquery": ipq_risk_int,
            "ippure": ippure_score_int,
            "combined": combined,
            "blacklisted": is_blacklisted,
        },
        "leaks": {"dns": dns_info, "ipv6_leak": ipv6_leak, "ipv6_exposed_ip": ipv6_exposed},
        "purity_score": eval_res["purity_score"],
        "level": eval_res["level"],
        "factors": eval_res["factors"],
        "recommendation": eval_res["recommendation"],
        "honesty_boundary": (
            "本检测仅评估网络出口与泄露层风险，不代表账号权重、支付卡或行为风控状态，"
            "绝不承诺零封号。"
        ),
    }
