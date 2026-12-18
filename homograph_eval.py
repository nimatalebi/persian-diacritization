"""Reproducible context model and target-only evaluation. No network calls."""
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "datasets"
SCRIPTS = ROOT / "skills/persian-diacritization/scripts"
sys.path.insert(0, str(SCRIPTS.parent))
from scripts.check import check


def mapping():
    forms = {}
    for line in (DATA / "mapping.tsv").read_text("utf8").splitlines():
        key, *readings = line.split("\t")
        word, *labels = key.split()
        if readings == ["-"]:
            continue
        if (len(labels) != len(readings) or len(set(readings)) != len(labels)
                or word in forms or any(check(word, form) for form in readings)):
            raise ValueError(word)
        forms[word] = dict(zip(labels, readings))
    return forms


def write_rows(name, rows):
    with (DATA / (name + ".jsonl.gz")).open("wb") as stream:
        with gzip.GzipFile(filename="", mode="wb", fileobj=stream, mtime=0) as out:
            for row in rows:
                out.write((json.dumps(row, ensure_ascii=False) + "\n").encode())


def read_rows(name):
    with gzip.open(DATA / (name + ".jsonl.gz"), "rt", encoding="utf8") as f:
        for line in f:
            yield json.loads(line)


def train():
    from scripts.context import features
    forms = mapping()
    counts = defaultdict(lambda: defaultdict(Counter))
    for word, label, text, _ in read_rows("train"):
        tokens = text.split()
        for feature in features(tokens, tokens.index(word)):
            counts[word][feature][label] += 1
    model = {}
    for word, entries in sorted(counts.items()):
        hints = {}
        for feature, votes in sorted(entries.items()):
            label, top = votes.most_common(1)[0]
            total = sum(votes.values())
            if top >= 4 and top / total >= 0.88:
                hints[feature] = [label, min(30, top) * top // total]
        model[word] = {"forms": forms[word], "hints": hints}
    return model


def evaluate():
    from scripts import diacritize
    forms = mapping()
    totals = Counter()
    seen = set()
    for word, label, text, _ in read_rows("test"):
        tokens = text.split()
        i = tokens.index(word)
        unknown = set()
        prediction = diacritize(text, mode="minimal", unresolved=unknown).split()[i]
        expected = forms[word][label]
        seen.add(word)
        totals["total"] += 1
        if word in unknown:
            totals["abstained"] += 1
        elif prediction == expected:
            totals["correct"] += 1
        else:
            totals["incorrect"] += 1
    return len(seen), totals


def report():
    size, totals = evaluate()
    attempted = totals["correct"] + totals["incorrect"]
    print(size, "words", dict(totals))
    print("coverage %.2f%%, exact among attempted %.2f%%" % (
        100 * attempted / totals["total"], 100 * totals["correct"] / max(1, attempted)))


if __name__ == "__main__":
    if "--train" in sys.argv:
        (SCRIPTS / "context.json").write_text(json.dumps(train(), ensure_ascii=False,
            separators=(",", ":")) + "\n", encoding="utf8")
    else:
        report()
