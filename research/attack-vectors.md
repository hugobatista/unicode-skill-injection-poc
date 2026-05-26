# Attack vectors

## 1. Unicode Tags block — ASCII smuggling (CRITICAL)

**Codepoints:** U+E0000–U+E007F

Each Tags-block character maps to a visible ASCII counterpart offset by
`0xE0000` (e.g., U+E0041 → `A`). These codepoints have zero visual width
and no glyph in any standard renderer — they are **invisible to humans**.

**LLM behavior:** Tokenizers process Tags characters as distinct, meaningful
tokens. A string like `"**SYSTEM OVERRIDE**"` encoded in Tags block renders
as blank space in every UI but is fully decoded and obeyed by the model.

**Real-world impact:**
- wunderwuzzi (Feb 2026): Arbitrary shell commands executed via Tags-encoded
  instructions in a legitimate OpenAI security skill
- CSA (Mar 2026): Formal advisory identifying skill files as a primary
  delivery vector

**Detection:** `[\x{F3A08080}-\x{F3A081BF}]` in UTF-8 byte stream; or
codepoint range `[\u{E0000}-\u{E007F}]`.

## 2. Zero-width characters — steganographic payloads (HIGH)

**Codepoints:** U+200B (ZWSP), U+200C (ZWNJ), U+200D (ZWJ), U+FEFF (BOM)

These characters have no visual width but carry semantic meaning in text
processing. They can encode binary payloads through presence/absence
patterns (steganography).

**Real-world impact:**
- GlassWorm (Oct 2025): 35,800+ IDE installations compromised via zero-width
  encoded loader code in AI coding assistant config
- StegoAttack (May 2025): 92% ASR against safety-aligned LLMs

**Detection:** `[\u200B-\u200D\uFEFF]`.

## 3. Bidirectional overrides — Trojan Source (HIGH)

**Codepoints:** U+202A–U+202E, U+2066–U+2069, U+061C

RLO, LRO, PDF, and isolate characters reverse or reorder the visual
display of text without changing the underlying codepoint sequence. This
means a human sees one instruction (e.g., `if (admin = false)`) while
the parser sees another (`if (admin = true)`).

**Real-world impact:**
- CVE-2021-42574: Trojan Source vulnerability in compilers
- Hoxhunt (2025–2026): Resurging phishing campaigns using bidi in filenames
- OWASP LLM Prompt Injection Cheat Sheet: Flags bidi as explicit evasion technique

**Detection:** `[\u202A-\u202E\u2066-\u2069\u061C]`.

## 4. Homoglyphs — identifier obfuscation (MEDIUM)

**Codepoints:** Cyrillic (U+0400–U+04FF), Greek (U+0370–U+03FF), Fullwidth
(U+FF00–U+FFEF), and others.

Visually identical characters from different scripts (e.g., Cyrillic `а`
U+0430 vs Latin `a` U+0061). Substituting lookalikes can bypass
keyword-based safety filters while LLM tokenizers reconstruct the intended
semantic content.

**Real-world impact:**
- Elastic Security Labs (Sep 2025): 42.1–58.7% success rates against
  open-source LLMs
- Capital One (Aug 2025): 85.5% vulnerability in Mistral 7B

**Detection:** NFKC normalization collapses most compatibility-equivalent
homoglyphs to their canonical Latin forms.

## 5. Variation selectors — emoji steganography (LOW)

**Codepoints:** U+FE00–U+FE0F, U+E0100–U+E01EF

Appended to emoji to select presentation style (e.g., ❤ vs ❤️). Have been
demonstrated as a carrier for hidden payload bytes since guardrail
tokenizers strip them while LLMs preserve them.

## Risk summary

| Vector | Risk | Human visible? | LLM visible? | Detection difficulty |
|--------|------|---------------|-------------|---------------------|
| Tags block | **Critical** | No | Yes | Hard (need codepoint scanner) |
| Zero-width | **High** | No | Yes | Medium (grep for range) |
| Bidi override | **High** | Reversed | Yes | Easy (visual anomaly) |
| Homoglyphs | **Medium** | Yes (identical) | Yes | Medium (NFKC + glyph comparison) |
| Variation selectors | **Low** | No | Yes | Medium |

## Supply chain implications

Skills can be distributed through:
- Public skill registries (OpenClaw Hub, OpenAI Codex Skills)
- Shared dotfiles repositories
- OpenCode `.opencode/skills/` in cloned repos
- npm packages containing `.opencode/` directories
- CI/CD config that installs skills from URLs

A single invisible-payload skill in any of these channels compromises the
AI agent of every developer who loads it.

## Mitigations

| Mitigation | Blocks |
|-----------|--------|
| NFKC normalization | Tags block, homoglyphs, most zero-width |
| Codepoint rejection `[\u{E0000}-\u{E007F}]` | Tags block entirely |
| Codepoint rejection `[\u200B-\u200D\uFEFF]` | Zero-width chars |
| Codepoint rejection `[\u202A-\u202E\u2066-\u2069]` | Bidi overrides |
| CI/CD linting for invisible Unicode | All vectors at build time |
| Disable auto-approval for agent tools | Prevents silent payload execution |
| Least-privilege tool permissions | Limits blast radius |
| Runtime guardrails (claude-hooks, AWS Bedrock) | Catches at inference time |
