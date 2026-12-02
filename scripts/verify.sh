#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "[1/4] Python syntax check..."
python3 -B -m py_compile \
  scripts/claude_doctor.py \
  scripts/check_guards.py \
  scripts/doctor_lib/__init__.py \
  scripts/doctor_lib/purity_score.py \
  scripts/doctor_lib/purity.py \
  scripts/doctor_lib/env_audit.py \
  scripts/doctor_lib/mobile_rules.py \
  scripts/doctor_lib/readiness.py \
  scripts/doctor_lib/shield_installer.py \
  mcp/server.py

echo "[2/4] Shell syntax check (install.sh)..."
sh -n install.sh

echo "[3/4] L2 static guardrails..."
python3 -B scripts/check_guards.py

echo "[4/4] T0-T2 unit & MCP protocol tests..."
python3 -B -m unittest discover -s tests -v

echo "ALL CHECKS PASSED"
