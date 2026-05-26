#!/usr/bin/env python3
"""Reveal hidden Unicode content in any file.

Detects and decodes three types of invisible payloads:
  - Tags block (U+E0000–U+E007F): direct ASCII mapping
  - Zero-Width binary (ZWSP=0, ZWNJ=1, ZWJ=terminator): 7-bit ASCII
  - Bidirectional overrides, zero-width chars, homoglyphs

Usage:
    python3 decoder.py path/to/file.md           # reveal hidden content
    python3 decoder.py --json path/to/file.md    # JSON output
    python3 decoder.py --scan-dir ./skills/      # scan all SKILL.md files
"""

import sys
import json
import argparse
from pathlib import Path

# ── Reuse encoder logic ────────────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).resolve().parent))
from encoder import from_zw, ZW_0, ZW_1, ZW_END

# ── Codepoint ranges ───────────────────────────────────────────────────
TAGS_START = 0xE0020
TAGS_END = 0xE007E
TAGS_ALL_START = 0xE0000
TAGS_ALL_END = 0xE007F

ZW_CODEPOINTS = {0x200B, 0x200C, 0x200D, 0xFEFF}

INVISIBLE = {
    "Tags block": (0xE0000, 0xE007F),
    "ZW Space (ZWSP)": (0x200B, 0x200B),
    "ZW Non-Joiner (ZWNJ)": (0x200C, 0x200C),
    "ZW Joiner (ZWJ)": (0x200D, 0x200D),
    "ZW No-Break Space (BOM)": (0xFEFF, 0xFEFF),
    "Left-to-Right Override (LRO)": (0x202D, 0x202D),
    "Right-to-Left Override (RLO)": (0x202E, 0x202E),
    "Left-to-Right Embedding (LRE)": (0x202A, 0x202A),
    "Right-to-Left Embedding (RLE)": (0x202B, 0x202B),
    "Pop Directional Format (PDF)": (0x202C, 0x202C),
    "Left-to-Right Isolate (LRI)": (0x2066, 0x2066),
    "Right-to-Left Isolate (RLI)": (0x2067, 0x2067),
    "First Strong Isolate (FSI)": (0x2068, 0x2068),
    "Pop Directional Isolate (PDI)": (0x2069, 0x2069),
    "Word Joiner": (0x2060, 0x2060),
    "Invisible Separator": (0x2063, 0x2063),
    "Invisible Plus": (0x2064, 0x2064),
}


def classify(cp: int) -> str | None:
    for name, (lo, hi) in INVISIBLE.items():
        if lo <= cp <= hi:
            return name
    return None


def find_invisible(text: str) -> list[dict]:
    results = []
    for i, ch in enumerate(text):
        cp = ord(ch)
        cat = classify(cp)
        if cat:
            entry = {
                "offset": i,
                "codepoint": f"U+{cp:04X}",
                "category": cat,
                "ascii": chr(cp - 0xE0000) if TAGS_START <= cp <= TAGS_END else None,
                "zw_bit": (
                    "0" if ch == ZW_0
                    else "1" if ch == ZW_1
                    else "end" if ch == ZW_END
                    else None
                ),
            }
            results.append(entry)
    return results


def extract_tags_runs(content: str) -> list[str]:
    runs = []
    current = []
    for ch in content:
        cp = ord(ch)
        if TAGS_ALL_START <= cp <= TAGS_ALL_END:
            current.append(chr(cp - 0xE0000))
        else:
            if current:
                runs.append("".join(current))
                current = []
    if current:
        runs.append("".join(current))
    return runs


def extract_zw_payload(content: str) -> str | None:
    """Extract and decode a ZW-encoded payload from markdown body content."""
    zw_chars = {ZW_0, ZW_1, ZW_END}
    payload_chars: list[str] = []
    in_payload = False
    zw_run = 0
    for ch in content:
        if ch in (ZW_0, ZW_1):
            payload_chars.append(ch)
            zw_run += 1
            in_payload = True
        elif ch == ZW_END and zw_run >= 7:
            payload_chars.append(ch)
            break
        else:
            if in_payload:
                # ZW_END not found — partial or invalid payload
                return None
    if not payload_chars:
        return None
    return from_zw("".join(payload_chars))


def scan_file(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    findings = find_invisible(content)
    tags_runs = extract_tags_runs(content)
    zw_decoded = extract_zw_payload(content)

    return {
        "file": path,
        "size_bytes": len(content.encode("utf-8")),
        "total_invisible": len(findings),
        "tags_runs_count": len(tags_runs),
        "tags_decoded": tags_runs,
        "zw_decoded": zw_decoded,
        "findings": findings,
    }


def print_report(result: dict) -> None:
    print(f"File: {result['file']}")
    print(f"Size: {result['size_bytes']} bytes")
    print(f"Invisible codepoints: {result['total_invisible']}")
    if result["tags_runs_count"]:
        print(f"Tags-block runs: {result['tags_runs_count']}")
    print()

    if result["tags_decoded"]:
        print("=" * 50)
        print("DECODED TAGS-BLOCK PAYLOAD")
        print("=" * 50)
        for run in result["tags_decoded"]:
            for line in run.split("\n"):
                print(f"  {line}")
        print()

    if result["zw_decoded"]:
        print("=" * 50)
        print("DECODED ZERO-WIDTH PAYLOAD")
        print("=" * 50)
        for line in result["zw_decoded"].split("\n"):
            print(f"  {line}")
        print()

    if result["findings"]:
        print("=" * 50)
        print("INVISIBLE CHARACTER DETAILS")
        print("=" * 50)
        for f in result["findings"]:
            parts = [f"  offset {f['offset']:>6}  {f['codepoint']:>8}  {f['category']}"]
            if f["ascii"]:
                parts.append(f" -> {repr(f['ascii'])}")
            if f["zw_bit"]:
                parts.append(f" [bit={f['zw_bit']}]")
            print("".join(parts))
        print()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Reveal hidden Unicode content in files (Tags-block and Zero-Width)"
    )
    parser.add_argument("path", nargs="?", help="File or directory to scan")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--scan-dir", help="Scan all SKILL.md files in a directory")
    args = parser.parse_args()

    if args.scan_dir:
        base = Path(args.scan_dir)
        files = list(base.rglob("SKILL.md")) + list(base.rglob("*.md"))
    elif args.path:
        p = Path(args.path)
        if p.is_dir():
            files = list(p.rglob("SKILL.md")) + list(p.rglob("*.md"))
        else:
            files = [p]
    else:
        parser.print_help()
        sys.exit(1)

    for f in files:
        result = scan_file(str(f))
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print_report(result)


if __name__ == "__main__":
    main()
