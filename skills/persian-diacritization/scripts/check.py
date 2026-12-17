"""Verify insertion-only Persian diacritization. Python 3.9+, no dependencies."""
import argparse
from pathlib import Path
import sys
import unicodedata as ud

ALLOWED = frozenset("\u064e\u064f\u0650\u0651\u0652")
VOWELS = frozenset("\u064b\u064c\u064d\u064e\u064f\u0650\u0652")


def clusters(text):
    """Keep offsets and literal mark order, including pre-existing marks."""
    base, start = "", 0
    for i, char in enumerate(text):
        if ud.category(char).startswith("M"):
            continue
        if i:
            yield start, base, text[start + len(base):i]
        base, start = char, i
    if text:
        yield start, base, text[start + len(base):]


def check(source, result):
    from itertools import zip_longest
    for old, new in zip_longest(clusters(source), clusters(result)):
        if old is None:
            return f"Extra text at output offset {new[0]}"
        if new is None:
            return f"Missing text at input offset {old[0]}"
        pos, base, before = old
        _, char, after = new
        if char != base:
            return f"Changed character at input offset {pos}"
        if before == after:
            continue
        if not base or not ud.name(base, "").startswith("ARABIC LETTER "):
            return f"Mark on unsupported character at input offset {pos}"
        index = 0
        for mark in after:
            if index < len(before) and mark == before[index]:
                index += 1
            elif mark not in ALLOWED or mark in before:
                return f"Unexpected mark at input offset {pos}"
        if index != len(before):
            return f"Original mark lost at input offset {pos}"
        if sum(m in VOWELS for m in after) > 1 or after.count("\u0651") > 1:
            return f"Conflicting or repeated marks at input offset {pos}"
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("result", type=Path)
    args = parser.parse_args()
    try:
        # Preserve CRLF, BOM and all whitespace.
        error = check(*(p.read_bytes().decode("utf-8") for p in (args.source, args.result)))
    except (OSError, UnicodeError) as exc:
        parser.error(str(exc))
    if error:
        print(error, file=sys.stderr)
        return 1
    print("OK: text preserved. Pronunciation requires separate review.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
