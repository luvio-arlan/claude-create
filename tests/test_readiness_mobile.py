"""T0/T1/T2 tests for 5-pillar readiness, mobile rules & secret-redacted residue scanning."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from doctor_lib.env_audit import has_tailscale_dns, scan_banned_account_traces
from doctor_lib.mobile_rules import SUPPORTED_CLIENTS, generate_mobile_config
from doctor_lib.readiness import build_install_blueprint, evaluate_readiness


class ReadinessAndMobileTests(unittest.TestCase):
    def test_five_pillar_readiness_golden_vs_redlines(self) -> None:
        ideal = evaluate_readiness(
            {
                "email_type": "gmail",
                "account_age_months": 24,
                "has_purchase_history": True,
                "regular_username": True,
                "phone_type": "overseas_real",
                "payment_method": "google_pay_physical",
                "ip_type": "dual_isp",
                "work_env": "claude_shield",
            }
        )
        self.assertEqual(ideal["level"]["grade"], "S")
        self.assertEqual(ideal["critical_count"], 0)

        # 2026 top red line: OAuth token in third-party proxy caps score <= 20 (F).
        oauth_ban = evaluate_readiness(
            {
                "email_type": "gmail",
                "account_age_months": 24,
                "has_purchase_history": True,
                "phone_type": "overseas_real",
                "payment_method": "google_pay_physical",
                "ip_type": "dual_isp",
                "work_env": "claude_shield",
                "oauth_third_party_proxy": True,
            }
        )
        self.assertLessEqual(oauth_ban["readiness_score"], 20)
        self.assertEqual(oauth_ban["level"]["grade"], "F")
        self.assertEqual(oauth_ban["limiting_bottleneck"]["pillar"], "habits")

        # Cheap HK small VPS + China card triggers multiple criticals.
        risky = evaluate_readiness(
            {
                "email_type": "temp",
                "phone_type": "google_voice",
                "payment_method": "cn_card",
                "ip_type": "cheap_hk",
                "dns_leak": True,
                "ipv6_leak": True,
                "work_env": "bare",
            }
        )
        self.assertEqual(risky["level"]["grade"], "F")
        self.assertGreaterEqual(risky["critical_count"], 5)

        # Proton + US App Store gift card + Clearpath Route B decoupled evaluates cleanly.
        alt_clean = evaluate_readiness(
            {
                "email_type": "proton",
                "account_age_months": 18,
                "has_purchase_history": True,
                "regular_username": True,
                "phone_type": "overseas_real",
                "payment_method": "apple_iap_giftcard",
                "ip_type": "route_b_decoupled",
                "work_env": "claude_shield",
            }
        )
        self.assertEqual(alt_clean["level"]["grade"], "S")
        self.assertEqual(alt_clean["critical_count"], 0)

        # Broadcast IP used directly without Route B exit caps readiness <= 45.
        broadcast = evaluate_readiness(
            {
                "email_type": "gmail",
                "account_age_months": 24,
                "has_purchase_history": True,
                "phone_type": "overseas_real",
                "payment_method": "google_pay_physical",
                "ip_type": "broadcast_ip_direct",
                "work_env": "claude_shield",
            }
        )
        self.assertLessEqual(broadcast["readiness_score"], 45)
        self.assertEqual(broadcast["limiting_bottleneck"]["pillar"], "network")

    def test_mobile_config_all_clients_and_error_handling(self) -> None:
        res = generate_mobile_config(client="all", proxy_group="US_ISP")
        self.assertTrue(res["ok"])
        for c in SUPPORTED_CLIENTS:
            self.assertIn(c, res["configs"])
            text = res["configs"][c]
            self.assertIn("claude.ai", text)
            self.assertIn("claudemcpclient.com", text)
            self.assertIn("US_ISP", text)
            self.assertIn("ipv6" if c != "singbox" else "ipv4_only", text)

        flclash = res["configs"]["flclash"]
        self.assertIn("xn--ngstr-lra8j.com", flclash)
        self.assertLess(
            flclash.index("GEOSITE,geolocation-!cn,US_ISP"),
            flclash.index("GEOSITE,CN,DIRECT"),
        )
        self.assertIn("始终开启", res["configs"]["shadowrocket"])
        self.assertIn("睡眠时断开", res["configs"]["shadowrocket"])
        self.assertNotIn("fallback-dns-server = system", res["configs"]["shadowrocket"])
        self.assertNotIn("dns-server = system", res["configs"]["loon"])
        # Sing-box config must remain valid JSON.
        parsed_sb = json.loads(res["configs"]["singbox"])
        self.assertEqual(parsed_sb["route"]["final"], "US_ISP")
        checklist_blob = json.dumps(res["mobile_checklist"], ensure_ascii=False)
        self.assertIn("始终开启", checklist_blob)
        self.assertIn("睡眠时断开", checklist_blob)
        self.assertIn("+86", checklist_blob)

        bad = generate_mobile_config(client="nonexistent")
        self.assertFalse(bad["ok"])

    def test_residue_scanner_redacts_secrets_in_hermetic_home(self) -> None:
        """T2 negative-control: scanner detects env var line without leaking secret value."""
        fake_secret = "DUMMY_TEST_TOKEN_DO_NOT_LEAK_9999"
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            (home / ".claude.json").write_text(
                json.dumps({"userID": "anon-1", "oauthAccount": {"id": "x"}}), encoding="utf-8"
            )
            (home / ".zshrc").write_text(
                f"# comment\nexport ANTHROPIC_API_KEY={fake_secret}\n", encoding="utf-8"
            )
            report = scan_banned_account_traces(home=home)
            serialized = json.dumps(report, ensure_ascii=False)
            self.assertEqual(report["trace_count"], 1)
            self.assertEqual(len(report["shell_env_warnings"]), 1)
            self.assertEqual(report["shell_env_warnings"][0]["var"], "ANTHROPIC_API_KEY")
            self.assertEqual(report["shell_env_warnings"][0]["line"], 2)
            self.assertNotIn(fake_secret, serialized)

    def test_install_blueprints_cover_all_os(self) -> None:
        for target in ("macos", "windows", "linux"):
            bp = build_install_blueprint(target)
            self.assertTrue(bp["ok"])
            self.assertIn("claude_shield", bp["ecosystem"])
            self.assertIn("clearpath", bp["ecosystem"])
            self.assertEqual(
                bp["ecosystem"]["clearpath"]["repo"],
                "https://github.com/luvio-arlan/clearpath",
            )
            mobile_assets = bp["ecosystem"]["claude_shield"]["mobile_assets"]
            self.assertTrue(mobile_assets["android_apk"].endswith("Claude-Shield-Android.apk"))
            self.assertTrue(mobile_assets["ios_unsigned_ipa"].endswith("Claude-Shield-iOS-unsigned.ipa"))

    def test_tailscale_magicdns_detection(self) -> None:
        self.assertTrue(has_tailscale_dns("nameserver 100.100.100.100\nnameserver 1.1.1.1\n"))
        self.assertFalse(has_tailscale_dns("# nameserver 100.100.100.100\nnameserver 1.1.1.1\n"))
        self.assertFalse(has_tailscale_dns("nameserver 223.5.5.5\n"))


if __name__ == "__main__":
    unittest.main()
