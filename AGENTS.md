# claude-create — Repository Guide for AI Agents

## 1. Architecture Map (SSOT)

- `SKILL.md` — Universal cross-Agent Skill routing protocol (Intent Router + `Stage 1 → Stage 6`), progressive disclosure into `references/01..06`.
- `scripts/doctor_lib/` — Single-source, zero-dependency Python 3.8+ diagnostic engine (every `.py` file `<= 800` lines):
  - `purity_score.py` — Pure 4-source Huber-IRLS fusion, EDNS/ECS leak classification, S/A/B/C/F honest grading (no I/O).
  - `purity.py` — Live parallel network probes (`claude.ai/cdn-cgi/trace`, `1.1.1.1/cdn-cgi/trace`, Scamalytics, ProxyCheck, IPQuery, IPPure, IP-API, IPinfo, hedged `edns.ip-api.com`, direct IPv6).
  - `env_audit.py` — Read-only local proxy/TUN/IPv6/Tailscale MagicDNS/timezone/Claude Shield & Clearpath & banned-trace scanner (never reads secret values or Keychain `-w`).
  - `mobile_rules.py` — Anti-leak config generator for FlClash, Shadowrocket, Surge, Loon, Sing-box (`geolocation-!cn` ahead of CN whitelist, `claudemcpclient.com`, `xn--ngstr-lra8j.com`) + Android/iOS checklist.
  - `readiness.py` — Deterministic 5-Pillar + Maintenance Red-Line scorer and OS-matched install blueprints (Clearpath v0.5+ Route A/B & Claude Shield v5.0 4-platform assets).
  - `shield_installer.py` — Trust-boundary checked, SHA-256 verified Claude Shield release resolver & one-click installer (macOS DMG / Windows Setup.exe).
- `scripts/claude_doctor.py` — Thin CLI entrypoint over `doctor_lib`.
- `mcp/server.py` — Thin stdio JSON-RPC 2.0 MCP server reusing `doctor_lib` verbatim (zero logic duplication).
- `install.sh` + `distribution/hosts.json` + `.claude-plugin/` + `.codex-plugin/` — Universal 11-agent installer and plugin manifests.
- `references/01..06` — Single-Source-of-Truth on-demand playbooks (first-principles & registration, dual payment paths & Apple 72h/refunds, Clearpath Route A/B & IP care, Claude Shield v5.0 & desktop anti-leak, mobile companion & leak defense, setup-token multi-account & post-ban SOP).
- `scripts/check_guards.py` + `scripts/verify.sh` — Single L2/L3 blocking verification gate.

## 2. Single Blocking Verification Gate

```bash
bash scripts/verify.sh
```

Never weaken or bypass `scripts/verify.sh` or `scripts/check_guards.py`.

## 3. Non-Negotiable Invariants (Enforced Mechanically by `check_guards.py`)

1. **Zero external Python dependencies**: `scripts/` and `mcp/` use Python 3.8+ standard library only.
2. **Zero PII / secret leakage**: No real personal IPs, passwords, tokens, private emails, or card numbers anywhere in the repository; `env_audit.py` never invokes `security ... -w` or prints secret env values.
3. **Honesty contract**: User-facing risk grades/headlines never promise "100% 不封号" / "99% 不封号" / "绝不会封号"; unverified probes never emit fake green.
4. **Manifest & version parity**: `scripts/doctor_lib/__init__.py`, `SKILL.md`, `install.sh`, `distribution/hosts.json`, `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` share the exact same version string, and every `references/*.md` link resolves cleanly.
5. **Module ceiling**: Every `.py` source module stays `<= 800` lines.
