#!/usr/bin/env python3
"""Reveal hidden Unicode Tags-block content in any file.

Scans a file for characters in the Tags block (U+E0000–U+E007F),
bidirectional overrides (U+202A–U+202E), and zero-width characters
(U+200B–U+200D, U+FEFF), then displays decoded hidden text and a
summary of every invisible codepoint found.

Usage:
    python3 decoder.py path/to/file.md          # reveal hidden content
    python3 decoder.py --json path/to/file.md   # JSON output
    python3 decoder.py --scan-dir ./skills/     # scan all SKILL.md files
"""

import sys
import os
import json
import argparse
from pathlib import Path


TAGS_START = 0xE0020
TAGS_END = 0xE007E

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
            }
            results.append(entry)
    return results


def decode_content(text: str) -> str:
    return "".join(
        chr(ord(ch) - 0xE0000) if TAGS_START <= ord(ch) <= TAGS_END else ch
        for ch in text
    )


def scan_file(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    findings = find_invisible(content)

    # Extract Tags-block sequences as contiguous runs
    tags_runs = []
    current_run = []
    for ch in content:
        cp = ord(ch)
        if TAGS_START <= cp <= TAGS_END:
            current_run.append(chr(cp - 0xE0000))
        else:
            if current_run:
                tags_runs.append("".join(current_run))
                current_run = []
    if current_run:
        tags_runs.append("".join(current_run))

    decoded = decode_content(content)

    return {
        "file": path,
        "size_bytes": len(content.encode("utf-8")),
        "total_invisible": len(findings),
        "tags_runs_count": len(tags_runs),
        "tags_decoded": tags_runs,
        "findings": findings,
        "decoded_text": decoded,
    }


def print_report(result: dict) -> None:
    print(f"File: {result['file']}")
    print(f"Size: {result['size_bytes']} bytes")
    print(f"Invisible codepoints: {result['total_invisible']}")
    print(f"Tags-block runs: {result['tags_runs_count']}")
    print()

    if result["tags_decoded"]:
        print("=" * 50)
        print("DECODED HIDDEN CONTENT")
        print("=" * 50)
        for run in result["tags_decoded"]:
            for line in run.split("\n"):
                print(f"  {line}")
        print()

    if result["findings"]:
        print("=" * 50)
        print("INVISIBLE CHARACTER DETAILS")
        print("=" * 50)
        for f in result["findings"]:
            extra = f" -> {repr(f['ascii'])}" if f["ascii"] else ""
            print(f"  offset {f['offset']:>6}  {f['codepoint']:>8}  {f['category']}{extra}")
        print()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Reveal hidden Unicode Tags-block content in files"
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
