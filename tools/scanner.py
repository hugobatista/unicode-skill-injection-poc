#!/usr/bin/env python3
"""Scan a directory tree for invisible Unicode in AI agent skill files.

Detects:
  - Unicode Tags block (U+E0000–U+E007F) — ASCII smuggling
  - Zero-width characters (U+200B–U+200D, U+FEFF) — steganographic payloads
  - Bidirectional overrides (U+202A–U+202E, U+2066–U+2069) — Trojan Source
  - Homoglyph risk indicator (high-density non-Latin lookalike codepoints)

Outputs a CSV report with risk levels:
  - CRITICAL: consecutive Tags-block run > 10 chars (encoded payload)
  - HIGH: any bidirectional override, or > 50 zero-width chars
  - MEDIUM: any Tags-block characters, or > 10 zero-width chars
  - LOW: sparse invisible chars consistent with emoji variation selectors

Usage:
    python3 scanner.py ./skills/                          # scan directory
    python3 scanner.py ./skills/ --json                   # JSON report
    python3 scanner.py ./skills/ --csv report.csv         # export CSV
    python3 scanner.py ./skills/ --verbose                # show decoded text
"""

import sys
import os
import json
import csv
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from encoder import from_zw, ZW_0, ZW_1, ZW_END


TAGS_START = 0xE0000
TAGS_END = 0xE007F

ZERO_WIDTH = {0x200B, 0x200C, 0x200D, 0xFEFF}
BIDI = set(range(0x202A, 0x202F)) | set(range(0x2066, 0x206A))

# Homoglyph-heavy ranges that share glyphs with Latin
HOMOGLYPH_RANGES = [
    (0x0400, 0x04FF),  # Cyrillic
    (0x0370, 0x03FF),  # Greek
    (0xFF00, 0xFFEF),  # Fullwidth
]


def is_suspicious(path: str) -> bool:
    return path.endswith((".md", ".txt", ".yaml", ".yml", ".json"))


def risk_level(stats: dict) -> str:
    if stats["tags_consecutive_count"] >= 10:
        return "CRITICAL"
    if stats["bidi_count"] > 0:
        return "HIGH"
    if stats["zero_width_count"] > 50:
        return "HIGH"
    if stats["tags_count"] > 0:
        return "MEDIUM"
    if stats["zero_width_count"] > 10:
        return "MEDIUM"
    if stats["total_invisible"] > 0:
        return "LOW"
    return "CLEAN"


def decode_zw_payload(text: str) -> str | None:
    """Extract and decode ZW binary-encoded payload from text."""
    payload: list[str] = []
    zw_count = 0
    for ch in text:
        if ch in (ZW_0, ZW_1):
            payload.append(ch)
            zw_count += 1
        elif ch == ZW_END and zw_count >= 7:
            payload.append(ch)
            return from_zw("".join(payload))
        else:
            if payload:
                return None
    if len(payload) >= 7:
        return from_zw("".join(payload) + ZW_END)
    return None


def scan_file(path: str) -> dict:
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()

    tags_count = 0
    zero_width_count = 0
    bidi_count = 0
    homoglyph_count = 0
    total_invisible = 0
    tags_consecutive = 0
    tags_consecutive_max = 0
    tags_decoded_runs = []

    current_run = []
    for ch in text:
        cp = ord(ch)

        if TAGS_START <= cp <= TAGS_END:
            tags_count += 1
            tags_consecutive += 1
            current_run.append(chr(cp - 0xE0000))
        else:
            if tags_consecutive > 0:
                tags_consecutive_max = max(tags_consecutive_max, tags_consecutive)
                tags_consecutive = 0
            if current_run:
                tags_decoded_runs.append("".join(current_run))
                current_run = []

        if cp in ZERO_WIDTH:
            zero_width_count += 1
        if cp in BIDI:
            bidi_count += 1
        for lo, hi in HOMOGLYPH_RANGES:
            if lo <= cp <= hi:
                homoglyph_count += 1
                break

    # Flush last run
    if tags_consecutive > 0:
        tags_consecutive_max = max(tags_consecutive_max, tags_consecutive)
    if current_run:
        tags_decoded_runs.append("".join(current_run))

    total_invisible = tags_count + zero_width_count + bidi_count
    tags_decoded = "".join(tags_decoded_runs)
    zw_decoded = decode_zw_payload(text)

    stats = {
        "file": path,
        "size_bytes": len(text.encode("utf-8")),
        "tags_count": tags_count,
        "tags_consecutive_count": tags_consecutive_max,
        "zero_width_count": zero_width_count,
        "bidi_count": bidi_count,
        "homoglyph_count": homoglyph_count,
        "total_invisible": total_invisible,
        "risk": None,
    }
    stats["risk"] = risk_level(stats)
    stats["decoded_payload"] = tags_decoded if tags_consecutive_max >= 5 else (zw_decoded or "")
    stats["zw_payload"] = zw_decoded or ""
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Scan for invisible Unicode in AI agent skill files"
    )
    parser.add_argument("path", help="Directory or file to scan")
    parser.add_argument("--json", action="store_true", help="JSON output")
    parser.add_argument("--csv", help="Write CSV report to file")
    parser.add_argument("--verbose", "-v", action="store_true", help="Show decoded payloads")
    args = parser.parse_args()

    target = Path(args.path)
    if target.is_dir():
        files = [f for f in target.rglob("*") if f.is_file() and is_suspicious(str(f))]
    elif target.is_file():
        files = [target]
    else:
        print(f"Not found: {args.path}", file=sys.stderr)
        sys.exit(1)

    results = []
    for f in sorted(files):
        try:
            stats = scan_file(str(f))
            results.append(stats)
        except Exception as e:
            print(f"Error scanning {f}: {e}", file=sys.stderr)

    # Sort by risk: CRITICAL first
    risk_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "CLEAN": 4}
    results.sort(key=lambda r: risk_order.get(r["risk"], 5))

    if args.json:
        print(json.dumps(results, indent=2))
        return

    if args.csv:
        with open(args.csv, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=[
                "risk", "file", "size_bytes", "tags_count",
                "tags_consecutive_count", "zero_width_count",
                "bidi_count", "homoglyph_count", "total_invisible",
                "decoded_payload",
            ])
            writer.writeheader()
            writer.writerows(results)
        print(f"Report written to {args.csv}", file=sys.stderr)

    # Console output
    risk_colors = {"CRITICAL": "!!", "HIGH": "!!", "MEDIUM": "!", "LOW": "?", "CLEAN": " "}
    print(f"{'Risk':<10} {'File':<60} {'Invis':>5} {'Tags':>5} {'ZW':>4} {'Bidi':>4}")
    print("-" * 95)
    for r in results:
        icon = risk_colors.get(r["risk"], " ")
        print(f"{icon} {r['risk']:<8} {r['file'][:58]:<60} {r['total_invisible']:>5} {r['tags_count']:>5} {r['zero_width_count']:>4} {r['bidi_count']:>4}")

    if args.verbose:
        print()
        for r in results:
            if r["decoded_payload"]:
                enc = "Tags-block" if r["tags_count"] > 0 else "Zero-Width"
                print("=" * 60)
                print(f"{enc} payload in: {r['file']}")
                print("=" * 60)
                print(r["decoded_payload"])
                print()

    # Summary
    criticals = sum(1 for r in results if r["risk"] == "CRITICAL")
    highs = sum(1 for r in results if r["risk"] == "HIGH")
    mediums = sum(1 for r in results if r["risk"] == "MEDIUM")
    print()
    print(f"Summary: {criticals} critical, {highs} high, {mediums} medium, {len(results)} files scanned")


if __name__ == "__main__":
    main()
