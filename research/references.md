# References

## Research papers

| Title | Authors | Date | Link |
|-------|---------|------|------|
| Hidden Unicode Instruction Injection in AI Agent Skills | Cloud Security Alliance (CSA) | Mar 2026 | [PDF](https://labs.cloudsecurityalliance.org/wp-content/uploads/2026/03/CSA_research_note_unicode_instruction_injection_ai_skills_20260310-csa-styled.pdf) |
| StegoAttack: Steganographic Jailbreak Attacks | Geng et al. | May 2025 | — |
| Bypassing Prompt Injection and Jailbreak Detection in LLM Guardrails | Hackett et al. | Apr 2025 | — |
| MCPTox: Tool Poisoning Attack | Invariant Labs | Aug 2025 | — |
| Trojan Source: Invisible Vulnerabilities (CVE-2021-42574) | Boucher & Anderson | 2021 | [trojansource.codes](https://trojansource.codes/) |
| Reverse CAPTCHA: Tool Use Amplifies Compliance | Graves | Mar 2026 | — |

## Industry reports & disclosures

| Title | Source | Date | Notes |
|-------|--------|------|-------|
| Scary Agent Skills: Hidden Unicode Instructions in Skills | Embrace The Red (wunderwuzzi) | Feb 2026 | [blog](https://embracethered.com/blog/posts/2026/scary-agent-skills/) — First public demo of Tags-block injection in agent skills |
| GlassWorm Campaign | Knostic | Oct 2025 | 35,800+ IDE installs compromised via zero-width Unicode |
| Pillar Security Rules File Backdoor | Pillar Security | Feb 2025 | Hidden instructions in `.cursorrules`, `.mdc`, `.clinerules` |
| Elastic Security Labs Homoglyph Research | Elastic | Sep 2025 | 42.1–58.7% attack success rates |
| Operation Pale Fire (Block/Jack Dorsey) | Block | Jan 2026 | Red-teamed `goose` AI agent via Unicode prompt injection in Calendar invite |
| Invisible Text Plugin | Datawizz AI | — | [docs](https://docs.datawizz.ai/public-plugins/invisible-text) — MCP-level Unicode detector |
| OpenClaw PR #13012 — Unicode detection in skills | wunderwuzzi / OpenClaw | Feb 2026 | [PR](https://github.com/openclaw/openclaw/pull/13012) |
| Unicode obfuscation detection hardening | OpenClaw | Mar 2026 | [PR #44091](https://github.com/openclaw/openclaw/pull/44091) |

## CVEs

| CVE | Date | Description |
|-----|------|-------------|
| CVE-2025-53773 | Aug 2025 | GitHub Copilot RCE via prompt injection + auto-approval |
| CVE-2025-32711 (EchoLeak) | Jun 2025 | Microsoft 365 Copilot zero-click data exfiltration |
| CVE-2026-2256 | Mar 2026 | MS-Agent command injection via prompt-derived input |
| CVE-2026-40351/40352 | Apr 2026 | FastGPT NoSQL injection |
| CVE-2026-5483 | Apr 2026 | Red Hat OpenShift AI SA token disclosure |

## Tools

| Tool | Author | Description |
|------|--------|-------------|
| [ASCII Smuggler](https://embracethered.com/blog/posts/2026/scary-agent-skills/) | wunderwuzzi | Online decoder for Tags-block payloads |
| [reveal-unicode-poisoning](https://github.com/resatcaner-sp/reveal-unicode-poisoning) | resatcaner-sp | VS Code extension for invisible Unicode detection |
| [garak](https://github.com/NVIDIA/garak) | NVIDIA | LLM vulnerability scanner |
| [claude-hooks](https://lasso.security) | Lasso Security | Runtime guardrails for Claude Code |

## MCP & protocol

| Resource | Date | Notes |
|----------|------|-------|
| Model Context Protocol specification | — | [spec](https://modelcontextprotocol.io/) |
| Tool Poisoning Attacks on MCP | Invariant Labs, Apr 2025 | Formal characterization of MCP tool poisoning |
| Unicode Tags block (U+E0000–U+E007F) | Unicode Standard | [chart](https://www.unicode.org/charts/PDF/UE0000.pdf) |
