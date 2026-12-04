"""T0/T1/T2 tests for SHA-256 verified Claude Shield release selection & trust boundaries."""

from __future__ import annotations

import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from doctor_lib.shield_installer import (
    is_trusted_download_url,
    parse_sha256sums,
    select_release_asset,
    sha256_file,
)


class ShieldInstallerTests(unittest.TestCase):
    def test_select_release_asset_matches_macos_and_windows_and_blocks_untrusted(self) -> None:
        base = "https://github.com/luvio-arlan/claude-shield/releases/download/v5.0.7"
        release = {
            "tag_name": "v5.0.7",
            "assets": [
                {"name": "Claude-Shield-v5.0.7-macOS-arm64.dmg", "browser_download_url": f"{base}/Claude-Shield-v5.0.7-macOS-arm64.dmg", "size": 10},
                {"name": "SHA256SUMS.txt", "browser_download_url": f"{base}/SHA256SUMS.txt"},
                {"name": "Claude-Shield-v5.0.7-Windows-x64-Setup.exe", "browser_download_url": f"{base}/Claude-Shield-v5.0.7-Windows-x64-Setup.exe", "size": 10},
                {"name": "SHA256SUMS-Windows.txt", "browser_download_url": f"{base}/SHA256SUMS-Windows.txt"},
                {"name": "Claude-Shield-v5.0.7-Android.apk", "browser_download_url": f"{base}/Claude-Shield-v5.0.7-Android.apk", "size": 10},
                {"name": "Claude-Shield-v5.0.7-iOS-unsigned.ipa", "browser_download_url": f"{base}/Claude-Shield-v5.0.7-iOS-unsigned.ipa", "size": 10},
            ],
        }
        mac = select_release_asset(release, "macos")
        self.assertTrue(mac["ok"])
        self.assertEqual(mac["installer"]["name"], "Claude-Shield-v5.0.7-macOS-arm64.dmg")
        self.assertEqual(mac["checksums"]["name"], "SHA256SUMS.txt")

        win = select_release_asset(release, "windows")
        self.assertTrue(win["ok"])
        self.assertEqual(win["installer"]["name"], "Claude-Shield-v5.0.7-Windows-x64-Setup.exe")
        self.assertEqual(win["checksums"]["name"], "SHA256SUMS-Windows.txt")

        linux = select_release_asset(release, "linux")
        self.assertFalse(linux["ok"])

        # T2 trust-boundary negative-control: untrusted third-party mirror URL MUST be rejected.
        evil_release = {
            "tag_name": "v9.9.9",
            "assets": [
                {"name": "Claude-Shield-v9.9.9-macOS-arm64.dmg", "browser_download_url": "https://evil.example/Claude-Shield-v9.9.9-macOS-arm64.dmg"},
            ],
        }
        self.assertFalse(select_release_asset(evil_release, "macos")["ok"])
        self.assertFalse(is_trusted_download_url("https://evil.example/x.dmg"))

    def test_sha256sums_parser_and_file_hashing(self) -> None:
        digest = "a" * 64
        sums = f"{digest}  Claude-Shield-v5.0.7-macOS-arm64.dmg\n{'b'*64} *other.zip\n"
        self.assertEqual(parse_sha256sums(sums, "Claude-Shield-v5.0.7-macOS-arm64.dmg"), digest)
        self.assertIsNone(parse_sha256sums("not-a-hash  Claude-Shield-v5.0.7-macOS-arm64.dmg", "Claude-Shield-v5.0.7-macOS-arm64.dmg"))

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "sample.bin"
            payload = b"claude-create-verify"
            p.write_bytes(payload)
            self.assertEqual(sha256_file(p), hashlib.sha256(payload).hexdigest())


if __name__ == "__main__":
    unittest.main()
