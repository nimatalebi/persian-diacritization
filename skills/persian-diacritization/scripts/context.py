"""Small, auditable context-vote model for ambiguous Persian spellings."""
import re

MARKS = re.compile("[\u064b-\u0652]")


def features(words, i):
    nearby = set()
    for j in range(max(0, i - 4), min(len(words), i + 5)):
        if j == i:
            continue
        token = MARKS.sub("", words[j])
        if abs(i - j) == 1:
            yield ("<" if j < i else ">") + token
        nearby.add(token)
    yield from sorted(nearby)


def predict(model, words, i):
    votes = {}
    for key in features(words, i):
        if key in model["hints"]:
            label, strength = model["hints"][key]
            weight = 2 if key.startswith(("<", ">")) else 1
            votes[label] = max(votes.get(label, 0), strength * weight)
    if not votes:
        return None
    best = max(votes, key=votes.get)
    if any(votes[best] < 2 * score for k, score in votes.items() if k != best):
        return None
    return model["forms"][best]
