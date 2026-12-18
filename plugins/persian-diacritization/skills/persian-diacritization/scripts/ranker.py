"""Sparse scores over a single spelling's possible readings."""
import math
from .context import MARKS


def signals(words, i):
    bag = set()
    for j in range(max(0, i - 4), min(len(words), i + 5)):
        if j == i:
            continue
        token = MARKS.sub("", words[j])
        bag.add(token)
        if abs(i - j) == 1:
            side = "<" if j < i else ">"
            yield side + token
            if len(token) >= 3:
                yield side + ":" + token[-2:]
            if len(token) >= 5:
                yield side + "^" + token[:3]
        if len(token) >= 5:
            bag.add("^" + token[:4])
    yield from sorted(bag)


def confidence(model, words, i):
    labels, weights = model
    scores = [0] * len(labels)
    for feature in signals(words, i):
        if feature in weights:
            for j, value in enumerate(weights[feature]):
                scores[j] += value
    best = max(range(len(scores)), key=scores.__getitem__)
    probability = 1 / sum(math.exp((s - scores[best]) / 100) for s in scores)
    return labels[best], probability
