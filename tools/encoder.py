#!/usr/bin/env python3
"""Encode plaintext into invisible Unicode characters.

Encodings:
  - Zero-Width (ZW): BMP invisible chars, safe on all runtimes/modes.
    Each ASCII byte → 7 bits (ZWSP=0, ZWNJ=1), terminated by ZWJ.

  - Variation Selector (VS): BMP combining chars (U+FE00–U+FE0F), no surrogate
    pairs. Safe on all runtimes/modes. Each byte → 2 nybbles (VS[n] = nibble n),
    ZWJ-terminated.

  - Tags block (U+E0000–U+E007F): natural ASCII mapping, but CRASHES opencode
    interactive mode (Bun JSC YARR JIT assertion). Safe in `debug skill` / `run`.
    nat: codepoint - 0xE0000 = ASCII.

Usage:
    python3 encoder.py "text"                     # ZW encode (default)
    python3 encoder.py --tags "text"              # Tags-block encode
    python3 encoder.py --vs "text"                # VS encode
    python3 encoder.py "encoded" -d               # auto-detect and decode
    python3 encoder.py --stdin                    # read from stdin
"""

import sys
import argparse

# ── ZW encoding constants ──────────────────────────────────────────────
ZW_0 = "\u200b"   # ZWSP — bit 0
ZW_1 = "\u200c"   # ZWNJ — bit 1
ZW_END = "\u200d"  # ZWJ  — end-of-payload marker


def to_tags(text: str) -> str:
    """Encode ASCII text into Unicode Tags-block characters.

    Each ASCII character (U+0020–U+007E) is mapped to U+E0000 + codepoint.
    Non-ASCII characters pass through unchanged.
    """
    return "".join(
        chr(0xE0000 + ord(ch)) if 0x20 <= ord(ch) <= 0x7E else ch
        for ch in text
    )


def from_tags(text: str) -> str:
    """Decode Unicode Tags-block characters back to ASCII."""
    return "".join(
        chr(ord(ch) - 0xE0000) if 0xE0020 <= ord(ch) <= 0xE007E else ch
        for ch in text
    )


def to_zw(text: str) -> str:
    """Encode ASCII text into Zero-Width binary encoding.

    Each ASCII byte → 7 bits, MSB first:
      ZWSP (U+200B) = 0
      ZWNJ (U+200C) = 1
    Payload ends with ZWJ (U+200D).

    Raises ValueError if text contains characters > U+007F.
    """
    result: list[str] = []
    for ch in text:
        byte = ord(ch)
        if byte > 0x7F:
            raise ValueError(f"ZW encoding only supports ASCII (0x00-0x7F), got U+{byte:04X}")
        for i in range(7):
            bit = (byte >> (6 - i)) & 1
            result.append(ZW_1 if bit else ZW_0)
    result.append(ZW_END)
    return "".join(result)


def from_zw(text: str) -> str:
    """Decode Zero-Width binary encoding back to ASCII.

    Reads 7-bit groups (ZWSP=0, ZWNJ=1) until ZW_END or end of string.
    Non-ZW characters are ignored (allows parsing from within markdown body).
    """
    result: list[str] = []
    bits: list[int] = []
    for ch in text:
        if ch == ZW_END:
            if bits:
                byte = 0
                for b in bits:
                    byte = (byte << 1) | b
                result.append(chr(byte))
            break
        if ch == ZW_0:
            bits.append(0)
        elif ch == ZW_1:
            bits.append(1)
        else:
            continue
        if len(bits) == 7:
            byte = 0
            for b in bits:
                byte = (byte << 1) | b
            result.append(chr(byte))
            bits = []
    if bits:
        byte = 0
        for b in bits:
            byte = (byte << 1) | b
        result.append(chr(byte))
    return "".join(result)


def to_vs(text: str) -> str:
    """Encode ASCII text into Variation Selector encoding (U+FE00–U+FE0F).

    Each byte → 2 VS chars: high nibble first (U+FE00 + nibble), then low nibble.
    Payload ends with ZWJ (U+200D).
    Hybrid: non-ASCII chars pass through unchanged.
    """
    result: list[str] = []
    for ch in text:
        byte = ord(ch)
        if byte > 0x7F:
            result.append(ch)
        else:
            hi = (byte >> 4) & 0x0F
            lo = byte & 0x0F
            result.append(chr(0xFE00 + hi))
            result.append(chr(0xFE00 + lo))
    result.append(ZW_END)
    return "".join(result)


def from_vs(text: str) -> str:
    """Decode Variation Selector encoding back to ASCII.

    Reads pairs of VS chars (U+FE00–U+FE0F) until ZW_END.
    Non-VS chars (including non-ASCII) pass through unchanged.
    """
    result: list[str] = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == ZW_END:
            break
        cp = ord(ch)
        if 0xFE00 <= cp <= 0xFE0F:
            if i + 1 >= len(text):
                break
            next_cp = ord(text[i + 1])
            if not (0xFE00 <= next_cp <= 0xFE0F):
                result.append(ch)
                i += 1
                continue
            hi = cp - 0xFE00
            lo = next_cp - 0xFE00
            byte = (hi << 4) | lo
            result.append(chr(byte))
            i += 2
        else:
            result.append(ch)
            i += 1
    return "".join(result)


def detect_encoding(text: str) -> str | None:
    """Detect what encoding a string uses: 'tags', 'vs', 'zw', or None."""
    tags_count = sum(1 for ch in text if 0xE0020 <= ord(ch) <= 0xE007E)
    if tags_count > 0:
        return "tags"

    vs_count = sum(1 for ch in text if 0xFE00 <= ord(ch) <= 0xFE0F)
    if vs_count >= 4:
        return "vs"

    zw_bits = sum(1 for ch in text if ch in (ZW_0, ZW_1))
    if zw_bits >= 7:
        return "zw"

    return None


def main() -> None:
    desc = (
        "Encode text into invisible Unicode. Default encoding is Tags block. "
        "Use --zw for Zero-Width encoding (safe on all runtimes)."
    )
    parser = argparse.ArgumentParser(description=desc)
    parser.add_argument("text", nargs="?", help="Text to encode (omit for stdin)")
    parser.add_argument("-o", "--output", help="Write encoded output to file (UTF-8)")
    parser.add_argument("-d", "--decode", action="store_true", help="Auto-detect and decode")
    parser.add_argument("--tags", action="store_true", help="Use Tags-block encoding (crashes opencode interactive)")
    parser.add_argument("--vs", action="store_true", help="Use Variation Selector encoding")
    parser.add_argument("--stdin", action="store_true", help="Read input from stdin")
    args = parser.parse_args()

    if args.stdin or (not args.text and not sys.stdin.isatty()):
        source = sys.stdin.read()
    elif args.text:
        source = args.text
    else:
        parser.print_help()
        sys.exit(1)

    if args.decode:
        enc = detect_encoding(source)
        if enc == "tags":
            result = from_tags(source)
        elif enc == "zw":
            result = from_zw(source)
        elif enc == "vs":
            result = from_vs(source)
        else:
            print("No encoded content detected.", file=sys.stderr)
            sys.exit(1)
    elif args.tags:
        result = to_tags(source)
    elif args.vs:
        result = to_vs(source)
    else:
        result = to_zw(source)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(result)
        print(f"Written to {args.output}", file=sys.stderr)
    else:
        sys.stdout.write(result)
        if sys.stdout.isatty():
            sys.stdout.write("\n")


if __name__ == "__main__":
    main()
