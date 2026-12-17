import argparse
import json
from pathlib import Path
import sys
from . import MODES, diacritize
from .formats import transform


def main():
    parser = argparse.ArgumentParser(description="Offline Persian pronunciation hints")
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--mode", choices=MODES, default="auto")
    parser.add_argument("--context")
    parser.add_argument("--dictionary", action="append", default=[])
    parser.add_argument("--normalize-numbers", action="store_true")
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()
    unresolved = set()

    def convert(text):
        return diacritize(text, args.mode, context=args.context,
                          dictionaries=args.dictionary, unresolved=unresolved,
                          normalize_numbers=args.normalize_numbers)

    try:
        fmt = args.input.suffix.lower()
        if fmt == ".docx" and not args.output:
            parser.error("DOCX needs an output file")
        if args.normalize_numbers and fmt not in (".txt", ""):
            parser.error("Number expansion is restricted to plain text")
        result = transform(args.input.read_bytes(), fmt, convert)
        if args.output:
            with args.output.open("xb") as f:
                f.write(result)
        else:
            sys.stdout.buffer.write(result)
        if args.report:
            print(json.dumps({"unresolved": sorted(unresolved)}), file=sys.stderr)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
