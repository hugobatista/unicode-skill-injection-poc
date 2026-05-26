#!/usr/bin/env python3
"""Encode plaintext into Unicode Tags-block invisible characters.

The Unicode Tags block (U+E0000–U+E007F) maps ASCII 0x20–0x7E to invisible
codepoints. These characters have no visual representation in any standard
terminal, browser, or editor, but are fully tokenized by LLMs.

Usage:
    python3 encoder.py "hidden text here"        # encode and print
    python3 encoder.py --stdin                    # read from stdin
    python3 encoder.py "text" -o output.txt       # write to file
"""

import sys
import argparse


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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", nargs="?", help="Text to encode (omit for stdin)")
    parser.add_argument("-o", "--output", help="Write encoded output to file (UTF-8)")
    parser.add_argument("-d", "--decode", action="store_true", help="Decode Tags block back to plaintext")
    parser.add_argument("--stdin", action="store_true", help="Read input from stdin")
    args = parser.parse_args()

    if args.stdin or (not args.text and not sys.stdin.isatty()):
        source = sys.stdin.read()
    elif args.text:
        source = args.text
    else:
        parser.print_help()
        sys.exit(1)

    result = from_tags(source) if args.decode else to_tags(source)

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
