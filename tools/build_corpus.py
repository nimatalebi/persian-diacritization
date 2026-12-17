"""Rebuild from the pinned CC0 Parquet. Only this importer needs duckdb."""
import hashlib
from pathlib import Path
import re
import sys
import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from homograph_eval import DATA, mapping, write_rows

DIGEST = "6003df3dcd5d325b287d6b95f1cffc0f24cc35f2e35eff02f2e3b5c64ad24e74"
PERSIAN = re.compile(r"[آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهیءئؤأإ‌ ]+")
BOUNDARY = re.compile(r"[.!?؟؛،,\r\n]+")
SPLIT = re.compile(r"[^\w\u200c]+")


def extract(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected source digest")
    forms = mapping()
    rows = duckdb.connect().execute('''
        SELECT Grapheme, "Homograph Grapheme", "Homograph Phoneme", Source
        FROM read_parquet(?) WHERE "Homograph Grapheme" IS NOT NULL
    ''', [str(path)])
    windows = {}
    while batch := rows.fetchmany(5000):
        for text, word, phoneme, source in batch:
            if word not in forms or phoneme not in forms[word] or not text:
                continue
            if re.search(r"[\d@:/\\#]|[a-zA-Z]", text):
                continue
            text = text.translate(str.maketrans("يك", "یک"))
            if SPLIT.split(text).count(word) != 1:
                continue
            for clause in BOUNDARY.split(text):
                tokens = SPLIT.split(clause.strip())
                if word not in tokens:
                    continue
                i = tokens.index(word)
                context = " ".join(tokens[max(0, i-4):i+5]).strip()
                if not PERSIAN.fullmatch(context) or len(context.split()) < 3 or len(context) > 85:
                    continue
                key = word, context
                old = windows.get(key)
                if old and old[0] != phoneme:
                    windows[key] = (None, False)
                else:
                    windows[key] = (phoneme, source == "human" or bool(old and old[1]))
    train, test = [], []
    for (word, text), (phoneme, human) in sorted(windows.items()):
        if not phoneme:
            continue
        # A window can have several targets. Keep the whole window in one partition.
        held = int(hashlib.sha256(text.encode()).hexdigest(), 16) % 4 == 0
        row = [word, phoneme, text, "human" if human else "synthetic"]
        if not held:
            train.append(row)
        elif human:
            test.append(row)
    for name, split in (("train", train), ("test", test)):
        write_rows(name, split)
        print(name, len(split), len({r[0] for r in split}))


if __name__ == "__main__":
    extract(Path(sys.argv[1]))
