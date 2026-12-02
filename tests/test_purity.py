"""T0/T1/T2 tests for 4-source Huber-IRLS purity scoring, EDNS/ECS & honest grading."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from doctor_lib.purity_score import (
    GRADE_THRESHOLDS,
    classify_edns,
    classify_ip_profile,
    evaluate_purity,
    fuse_fraud_scores,
    is_dns_leaked,
    is_region_supported,
    parse_cf_trace,
    parse_scamalytics_html,
    risk_level_for,
    timezones_match,
)


class PurityScoreTests(unittest.TestCase):
    def test_huber_irls_damps_single_outlier_and_respects_critical_floors(self) -> None:
        # Clean dual-ISP IP with one noisy outlier (50) is damped well below simple mean.
        damped = fuse_fraud_scores(scamalytics=5, proxycheck=0, ipquery=8, ippure=50)
        self.assertIsNotNone(damped)
        self.assertLessEqual(damped, 14)

        # External blacklist enforces critical floor >= 70 even when individual scores are low.
        bl = fuse_fraud_scores(scamalytics=5, proxycheck=0, ipquery=5, ippure=0, is_blacklisted=True)
        self.assertGreaterEqual(bl, 70)

        # Authoritative source >= 75 cannot be averaged down below 0.75 * max_auth.
        auth_high = fuse_fraud_scores(scamalytics=88, proxycheck=0, ipquery=0, ippure=0)
        self.assertGreaterEqual(auth_high, 66)

    def test_edns_leak_and_zero_fake_green_contract(self) -> None:
        self.assertTrue(is_dns_leaked("China - China Telecom"))
        self.assertTrue(is_dns_leaked("Hong Kong - HKBN"))
        self.assertFalse(is_dns_leaked("United States - Cloudflare, Inc."))

        ecs_leak = classify_edns(
            "104.22.194.86", "United States - Cloudflare, Inc.", "China - China Mobile"
        )
        self.assertTrue(ecs_leak["leaked"])
        self.assertTrue(ecs_leak["ecs_leaked"])
        self.assertIn("ECS:", ecs_leak["geo"])

        # Clean ECS without resolver geo MUST stay unverified (geo=None), never fake green.
        ecs_only_clean = classify_edns(None, None, "United States - Example")
        self.assertIsNotNone(ecs_only_clean)
        self.assertFalse(ecs_only_clean["leaked"])
        self.assertIsNone(ecs_only_clean["geo"])

    def test_evaluate_purity_routes_clean_dual_isp_vs_dirty_datacenter(self) -> None:
        clean_profile = classify_ip_profile(
            {"ippure_res": True, "pc_type": "Residential", "info_asn_type": "isp"}
        )
        self.assertTrue(clean_profile["is_residential"])
        self.assertFalse(clean_profile["is_hosting"])

        clean = evaluate_purity(
            {
                "country_code": "US",
                "country": "United States",
                "city": "Los Angeles",
                "isp": "NTT America, Inc.",
                "asn": "AS2914",
                "claude_edge_ip": "203.0.113.10",
                "tun_ip": "203.0.113.10",
                "dns": {"ip": "1.1.1.1", "geo": "United States - Cloudflare", "leaked": False, "ecs_leaked": False},
                "ipv6_leak": False,
                "profile": clean_profile,
                "scamalytics_score": 7,
                "proxycheck_risk": 0,
                "ipquery_risk": 5,
                "ippure_fraud_score": 8,
                "combined_fraud_score": 5,
                "ip_timezone": "America/Los_Angeles",
                "local_timezone": "US/Pacific",
            }
        )
        self.assertEqual(clean["level"]["grade"], "S")
        self.assertEqual(clean["recommendation"]["action"], "PASS_TO_ENVIRONMENT")

        dirty_profile = classify_ip_profile(
            {"ipapi_hosting": True, "pc_type": "Hosting", "pc_proxy": True}
        )
        dirty = evaluate_purity(
            {
                "country_code": "HK",
                "country": "Hong Kong",
                "city": "Hong Kong",
                "isp": "Cloud Host",
                "asn": "AS64500",
                "claude_edge_ip": "198.51.100.7",
                "tun_ip": "198.51.100.7",
                "dns": {"ip": "202.96.128.86", "geo": "China - China Telecom", "leaked": True, "ecs_leaked": False},
                "ipv6_leak": True,
                "ipv6_exposed_ip": "2001:db8::1",
                "profile": dirty_profile,
                "scamalytics_score": 78,
                "proxycheck_risk": 80,
                "combined_fraud_score": 79,
                "ip_timezone": "Asia/Hong_Kong",
                "local_timezone": "Asia/Shanghai",
            }
        )
        self.assertEqual(dirty["level"]["grade"], "F")
        self.assertEqual(dirty["recommendation"]["action"], "RECOMMEND_NATIVE_ISP_VPS")

    def test_parsers_region_timezones_and_honesty_contract(self) -> None:
        self.assertFalse(is_region_supported("CN"))
        self.assertFalse(is_region_supported("HK"))
        self.assertTrue(is_region_supported("US"))
        self.assertTrue(timezones_match("America/Los_Angeles", "US/Pacific"))

        trace = parse_cf_trace("ip=203.0.113.10\nloc=US\ncolo=LAX\n")
        self.assertEqual(trace["loc"], "US")

        html = (
            '<pre class="json">"score":"8","is_blacklisted_external": false</pre>'
            "<tr><th>Anonymizing VPN</th><td>No</td></tr>"
            "<tr><th>Server</th><td>Yes</td></tr>"
        )
        parsed = parse_scamalytics_html(html)
        self.assertEqual(parsed["score"], 8)
        self.assertTrue(parsed["is_server"])
        self.assertFalse(parsed["is_vpn"])

        self.assertEqual(risk_level_for(None)["grade"], "?")
        for _floor, _g, label, _t, headline in GRADE_THRESHOLDS:
            self.assertNotIn("不会封", headline)
            self.assertNotIn("100%", headline + label)


if __name__ == "__main__":
    unittest.main()
