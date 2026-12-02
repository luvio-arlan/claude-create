"""T1/T2 protocol tests for the zero-dependency stdio MCP server and CLI."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MCP_SERVER = ROOT / "mcp" / "server.py"
CLI_SCRIPT = ROOT / "scripts" / "claude_doctor.py"
INSTALL_SH = ROOT / "install.sh"


class McpServerAndCliTests(unittest.TestCase):
    def test_mcp_newline_jsonrpc_lifecycle_and_tools(self) -> None:
        requests = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": "claude_readiness_audit",
                    "arguments": {
                        "payment_method": "google_pay_physical",
                        "ip_type": "dual_isp",
                        "work_env": "claude_shield",
                        "account_age_months": 18,
                        "has_purchase_history": True,
                    },
                },
            },
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {"name": "claude_mobile_config", "arguments": {"client": "flclash"}},
            },
            {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {"name": "no_such_tool", "arguments": {}},
            },
        ]
        stdin_blob = "\n".join(json.dumps(r) for r in requests) + "\n"
        proc = subprocess.run(
            [sys.executable, "-B", str(MCP_SERVER)],
            input=stdin_blob,
            text=True,
            capture_output=True,
            timeout=10,
            check=True,
        )
        lines = [json.loads(line) for line in proc.stdout.strip().splitlines() if line.strip()]
        self.assertEqual([m["id"] for m in lines], [1, 2, 3, 4, 5])
        self.assertEqual(lines[0]["result"]["serverInfo"]["name"], "claude-create")
        tool_names = [t["name"] for t in lines[1]["result"]["tools"]]
        self.assertEqual(
            tool_names,
            [
                "claude_ip_audit",
                "claude_env_audit",
                "claude_mobile_config",
                "claude_readiness_audit",
                "claude_install_blueprint",
                "claude_install_shield",
            ],
        )
        readiness_payload = json.loads(lines[2]["result"]["content"][0]["text"])
        self.assertEqual(readiness_payload["level"]["grade"], "S")
        self.assertFalse(lines[2]["result"]["isError"])

        mobile_payload = json.loads(lines[3]["result"]["content"][0]["text"])
        self.assertIn("flclash", mobile_payload["configs"])
        self.assertTrue(lines[4]["result"]["isError"])

    def test_mcp_content_length_framing(self) -> None:
        req = json.dumps({"jsonrpc": "2.0", "id": 9, "method": "ping"}).encode("utf-8")
        framed = f"Content-Length: {len(req)}\r\n\r\n".encode("ascii") + req
        proc = subprocess.run(
            [sys.executable, "-B", str(MCP_SERVER)],
            input=framed,
            capture_output=True,
            timeout=10,
            check=True,
        )
        self.assertIn(b"Content-Length:", proc.stdout)
        body = proc.stdout.split(b"\r\n\r\n", 1)[1]
        resp = json.loads(body.decode("utf-8"))
        self.assertEqual(resp["id"], 9)
        self.assertEqual(resp["result"], {})

    def test_cli_offline_subcommands_and_installer_dry_run(self) -> None:
        r_ver = subprocess.run(
            [sys.executable, "-B", str(CLI_SCRIPT), "--version"],
            text=True,
            capture_output=True,
            timeout=10,
            check=True,
        )
        self.assertIn("claude-create", r_ver.stdout)

        r_inst = subprocess.run(
            ["sh", str(INSTALL_SH), "--dry-run", "--all"],
            text=True,
            capture_output=True,
            timeout=10,
            check=True,
        )
        self.assertIn("[dry-run] copy", r_inst.stdout)
        self.assertIn("antigravity" if False else "claude-create", r_inst.stdout)


if __name__ == "__main__":
    unittest.main()
