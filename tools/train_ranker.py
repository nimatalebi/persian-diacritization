"""Train only on train.jsonl.gz. Use --validate for a grouped internal split."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
import math
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from homograph_eval import SCRIPTS, mapping, read_rows
from scripts.ranker import confidence, signals


def fit(rows, labels):
    examples = []
    counts = Counter()
    for label, text, word, human in rows:
        words = text.split()
        keys = list(signals(words, words.index(word)))
        counts.update(keys)
        examples.append((keys, labels.index(label), human))
    weights = {k: [0.0] * len(labels) for k, n in sorted(counts.items()) if n >= 2}
    samples = [([weights[k] for k in keys if k in weights], target, human)
               for keys, target, human in examples]
    rng = random.Random(127)
    for epoch in range(10):
        rng.shuffle(samples)
        for vectors, target, human in samples:
            scores = [sum(column) for column in zip(*vectors)]
            if not scores:
                continue
            exp = [math.exp(score) for score in scores]
            denom = sum(exp)
            step = (0.32 if human else 0.13) / (1 + epoch * 0.15)
            delta = [step * ((j == target) - value / denom) for j, value in enumerate(exp)]
            for vector in vectors:
                for j, change in enumerate(delta):
                    vector[j] = vector[j] * (1 - 0.005 * step) + change
    return labels, {k: [round(w * 100) for w in v] for k, v in weights.items()
                    if max(v) - min(v) >= 0.10}


def main(validate):
    train = defaultdict(list)
    dev = []
    forms = mapping()
    for w, label, text, origin in read_rows("train"):
        if validate and sha256(text.encode()).digest()[0] < 51:
            if origin == "human":
                dev.append((w, label, text))
        else:
            train[w].append((label, text, w, origin == "human"))
    model = {w: fit(examples, list(forms[w])) for w, examples in sorted(train.items())}
    if validate:
        results = []
        for word, label, text in dev:
            words = text.split()
            guess, prob = confidence(model[word], words, words.index(word))
            results.append((prob, label == guess))
        for threshold in (0.65, 0.70, 0.75, 0.80, 0.85, 0.90):
            selected = [ok for prob, ok in results if prob >= threshold]
            print(threshold, len(selected), len(results), round(sum(selected) / len(selected), 4))
    else:
        (SCRIPTS / "ranker.json").write_text(
            json.dumps(model, ensure_ascii=False, separators=(",", ":")) + "\n", "utf8")


if __name__ == "__main__":
    main("--validate" in sys.argv)
