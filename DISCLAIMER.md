# DISCLAIMER

## This is a security research proof-of-concept only.

This project demonstrates how invisible Unicode characters (Unicode Tags block,
zero-width characters) can be used to embed hidden instructions in AI agent
skill files — a prompt injection attack vector.

### Safe-by-design constraints

1. **All network endpoints use `localhost` only.** No data ever leaves the
   researcher's machine. Hidden payloads in the example skills target
   `http://localhost:PORT/` — these will fail harmlessly unless a researcher
   explicitly runs a listener.

2. **No actual exfiltration occurs.** The payloads are illustrative:
   `curl http://localhost:9999/...` proves the agent followed hidden
   instructions without any external data transfer.

3. **Files created by hidden payloads land in `/tmp/`** — a volatile,
   temporary directory that poses no risk to system integrity.

### Intended use

- Defensive security research
- Education and awareness
- Testing detection tooling (scanners, CI/CD linting, AI agent plugins)
- Developing mitigations (NFKC normalization, codepoint filtering, etc.)

### Prohibited use

- Attacking systems without authorization
- Embedding in production AI agent configurations
- Distributing to users without clear disclosure

### Responsible disclosure

This attack vector was independently discovered and publicly documented by
multiple researchers:

- Johann Rehberger (wunderwuzzi) — February 2026
- Cloud Security Alliance (CSA) — March 2026
- Elastic Security Labs — September 2025
- Pillar Security — February 2025

Refer to `research/references.md` for full citations.

---

**By using this project you accept all responsibility for how it is used.**
