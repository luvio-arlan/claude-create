#!/usr/bin/env python3
"""L2 deterministic guardrails for claude-create (ai-native-garden discipline)."""

from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path
from typing import List, Set

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from doctor_lib import __version__
from doctor_lib.purity_score import GRADE_THRESHOLDS

LINE_CEILING = 800
LOCAL_MODULES = {"doctor_lib"}

# Personal/sensitive patterns that must NEVER enter this public repository.
FORBIDDEN_PATTERNS = [
    (re.compile(r"\b192\.220\.27\.\d+\b"), "Personal VPS IP leaked"),
    (re.compile(r"\b103\.103\.245\.\d+\b"), "Personal HK VPS IP leaked"),
    (re.compile(r"\b120\.26\.147\.\d+\b"), "Personal ECS IP leaked"),
    (re.compile(r"\b156\.59\.149\.\d+\b"), "Company exit IP leaked"),
    (re.compile(r"\b119\.147\.184\.\d+\b"), "Personal ISP IP leaked"),
    (re.compile(r"arlancai\w*@gmail\.com", re.I), "Personal email leaked"),
    (re.compile(r"luvio8888@gmail\.com", re.I), "Personal email leaked"),
    (re.compile(r"\bai37\.net\b", re.I), "Internal company domain leaked"),
    (re.compile(r"0Cgf69zp7G|l6Za3m9eG423STiIFz|OG198pE1GuU5qLno3c|aZR9JeEeEV"), "Password leaked"),
    (re.compile(r"\bsk-ant-[A-Za-z0-9_-]{16,}\b"), "Anthropic API key leaked"),
]


def _stdlib_names() -> Set[str]:
    names = set(getattr(sys, "stdlib_module_names", ()))
    if not names:
        names = {
            "__future__", "argparse", "ast", "concurrent", "hashlib", "ipaddress", "json", "locale", "math",
            "os", "pathlib", "platform", "re", "secrets", "shutil", "socket",
            "subprocess", "sys", "tempfile", "time", "typing", "unittest", "urllib",
        }
    return names | {"__future__"}


def check_zero_external_deps(errors: List[str]) -> None:
    allowed = _stdlib_names() | LOCAL_MODULES
    for base in (ROOT / "scripts", ROOT / "mcp"):
        for py in sorted(base.rglob("*.py")):
            tree = ast.parse(py.read_text(encoding="utf-8"), filename=str(py))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split(".", 1)[0]
                        if top not in allowed:
                            errors.append(f"[ZERO_EXTERNAL_DEPS] {py.relative_to(ROOT)}: disallowed import `{top}`")
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    top = node.module.split(".", 1)[0]
                    if top not in allowed:
                        errors.append(f"[ZERO_EXTERNAL_DEPS] {py.relative_to(ROOT)}: disallowed import `{top}`")


def check_module_line_ceiling(errors: List[str]) -> None:
    for base in (ROOT / "scripts", ROOT / "mcp"):
        for py in sorted(base.rglob("*.py")):
            lines = len(py.read_text(encoding="utf-8").splitlines())
            if lines > LINE_CEILING:
                errors.append(
                    f"[MODULE_LINE_CEILING] {py.relative_to(ROOT)} has {lines} lines (limit {LINE_CEILING})"
                )


def check_zero_secrets(errors: List[str]) -> None:
    scan_exts = {".md", ".py", ".sh", ".json", ".yaml", ".yml"}
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.suffix not in scan_exts:
            continue
        if ".git" in path.parts or "__pycache__" in path.parts:
            continue
        if path.resolve() == Path(__file__).resolve():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        rel = path.relative_to(ROOT)
        for pat, desc in FORBIDDEN_PATTERNS:
            if pat.search(text):
                errors.append(f"[ZERO_SECRETS_OR_PII] {rel}: {desc}")
        if path.name == "env_audit.py" and re.search(r"find-generic-password[^\n]*-w", text):
            errors.append(f"[ZERO_SECRETS_OR_PII] {rel}: Keychain `-w` secret extraction is forbidden")


def check_honesty_contract(errors: List[str]) -> None:
    for _floor, grade, label, _tone, headline in GRADE_THRESHOLDS:
        for bad in ("不会封", "100%", "99%", "绝对安全", "零封号保证"):
            if bad in headline or bad in label:
                errors.append(f"[HONESTY_CONTRACT] Grade {grade} promises `{bad}` in user copy")


def check_version_and_links(errors: List[str]) -> None:
    ver = __version__
    for jpath in (
        ROOT / "distribution/hosts.json",
        ROOT / ".claude-plugin/plugin.json",
        ROOT / ".codex-plugin/plugin.json",
    ):
        data = json.loads(jpath.read_text(encoding="utf-8"))
        if data.get("version") != ver:
            errors.append(f"[VERSION_PARITY] {jpath.relative_to(ROOT)} has {data.get('version')} != {ver}")

    skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    if f'version: "{ver}"' not in skill_text:
        errors.append(f"[VERSION_PARITY] SKILL.md metadata.version != {ver}")

    install_text = (ROOT / "install.sh").read_text(encoding="utf-8")
    if f'VERSION="{ver}"' not in install_text:
        errors.append(f"[VERSION_PARITY] install.sh VERSION != {ver}")

    readme_text = (ROOT / "README.md").read_text(encoding="utf-8")
    if f"Agent%20Skill-v{ver}" not in readme_text:
        errors.append(f"[VERSION_PARITY] README.md badge version != {ver}")

    md_files = [ROOT / "SKILL.md", ROOT / "README.md"] + sorted((ROOT / "references").glob("*.md"))
    for doc in md_files:
        content = doc.read_text(encoding="utf-8")
        if "github.com/luvio-arlan/native-isp-vps" in content:
            errors.append(f"[STALE_REPO_URL] {doc.relative_to(ROOT)} still references old native-isp-vps repo URL")
        for m in re.finditer(r"\]\((\./[^)#]+)", content):
            target = (doc.parent / m.group(1)).resolve()
            if not target.is_file():
                errors.append(f"[BROKEN_LINK] {doc.relative_to(ROOT)} links to missing {m.group(1)}")


def main() -> int:
    errors: List[str] = []
    check_zero_external_deps(errors)
    check_module_line_ceiling(errors)
    check_zero_secrets(errors)
    check_honesty_contract(errors)
    check_version_and_links(errors)
    if errors:
        for e in errors:
            print(e, file=sys.stderr)
        return 1
    print(f"OK: all L2 guardrails passed (version={__version__})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
