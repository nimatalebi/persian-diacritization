"""Score insertion-only outputs against one reference. Run from repository root."""
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys
import unicodedata

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "skills/persian-diacritization"))
from scripts import diacritize, check, TOKEN
from scripts.check import clusters


def score(text, gold, prediction):
    for value in (gold, prediction):
        error = check(text, value)
        if error:
            raise ValueError(error)
    ref = [sorted(m) for _, char, m in clusters(gold) if unicodedata.name(char, "").startswith("ARABIC LETTER")]
    pred = [sorted(m) for _, char, m in clusters(prediction) if unicodedata.name(char, "").startswith("ARABIC LETTER")]
    words = lambda s: [unicodedata.normalize("NFD", w) for w in TOKEN.findall(s)
                       if any("\u0621" <= c <= "\u06cc" and c.isalpha() for c in w)]
    return Counter(letters=len(ref), letter_errors=sum(a != b for a, b in zip(ref, pred)),
                   words=len(words(gold)), word_errors=sum(a != b for a, b in zip(words(gold), words(prediction))))


def main(path):
    totals = defaultdict(Counter)
    for line in Path(path).read_text("utf8").splitlines():
        row = json.loads(line)
        result = row["prediction"] if "prediction" in row else diacritize(row["text"])
        counts = score(row["text"], row["gold"], result)
        totals[row["group"]].update(counts)
        totals["all"].update(counts)
    for group, c in totals.items():
        print(group, "DER", c["letter_errors"], "/", c["letters"],
              "WER", c["word_errors"], "/", c["words"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "datasets/smoke.jsonl")
