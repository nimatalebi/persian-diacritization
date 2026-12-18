"""Conservative offline pronunciation hints."""
import json
import re
from pathlib import Path
from .check import check
from .numbers_fa import expand
from .context import predict, MARKS
from .inflections import STEMS, variants
from .ranker import confidence

MODES = "auto minimal standard full formal colloquial tts narration advertising poetry educational children audiobook dialogue".split()
TOKEN = re.compile(r"[\w\u064b-\u065f\u200c]+")
PROTECTED = re.compile(
    r"(?ms)^[ \t]*(?P<fence>\x60{3,}|~{3,}).*?(?:^(?P=fence)[ \t]*\r?$|\Z)"
    r"|(?P<tick>\x60+)[^\n]*?(?P=tick)"
    r"|<!--.*?-->|<!\[CDATA\[.*?\]\]>|<(?P<tag>script|style|pre|code|phoneme)\b[^>]*>.*?</(?P=tag)\s*>"
    r"""|<(?:[^<>"']|"[^"]*"|'[^']*')*>"""
    r"|\{\{.*?\}\}|\$\{[^}]*\}|(?:https?://|www\.)\S+|[\w.+-]+@[\w.-]+"
    r"|\d+(?:[/:-]\d+)+|\]\((?:[^()\n]|\([^()\n]*\))*\)|(?:[A-Za-z]:[\\/]|/|\./)\S+"
    r"|(?<!\w)[#@]\w+|&\w+;", re.I)


def load(name):
    return json.loads(Path(__file__).with_name(name + ".json").read_text("utf8"))


WORDS, PHRASES = load("words"), load("phrases")
HOMOGRAPHS = {item["word"]: item["readings"] for item in load("homographs")}
CONTEXT = load("context") if Path(__file__).with_name("context.json").exists() else {}
PLURALS = dict(variants())
RANKER = load("ranker")


def readings(word):
    """Return possible spellings without guessing a sense or changing source data."""
    stem, suffix = PLURALS.get(word, (word, ""))
    return tuple(r["form"] + suffix for r in HOMOGRAPHS.get(stem, ())
                 if not suffix or r["form"] in STEMS[stem])


def preferences(paths, context):
    result = {}
    for path in paths:
        entries = json.loads(Path(path).read_text("utf8"))
        if not isinstance(entries, list):
            raise ValueError("Expected a list")
        local = {}
        for entry in entries:
            if not isinstance(entry, dict):
                raise ValueError("Expected an object")
            word, form = entry.get("word"), entry.get("pronunciation")
            scope = entry.get("context")
            if not (isinstance(word, str) and TOKEN.fullmatch(word)
                    and isinstance(form, str) and isinstance(scope, str)
                    and scope and not check(word, form)):
                raise ValueError("Invalid pronunciation entry")
            if entry.get("verified") is True and scope == context:
                if word in local and local[word] != form:
                    raise ValueError("Conflicting pronunciations")
                local[word] = form
        result.update(local)
    return result


def segment(text, mode, custom, unresolved):
    tokens = list(TOKEN.finditer(text))
    words = [match.group() for match in tokens]
    replacements = {}
    for i, word in enumerate(words):
        if word in custom:
            replacements[i] = custom[word]
        elif i in replacements:
            continue
        elif mode != "minimal":
            for size in (4, 3, 2):
                if i + size > len(words):
                    continue
                literal = text[tokens[i].start():tokens[i + size - 1].end()]
                if literal in PHRASES:
                    replacements.update(enumerate(PHRASES[literal].split(), i))
                    break
        if i in replacements:
            continue
        stem, suffix = PLURALS.get(word, (word, ""))
        if stem in HOMOGRAPHS:
            nearby = {MARKS.sub("", w) for w in words[max(0, i - 4):i] + words[i + 1:i + 5]}
            candidates = [r["form"] for r in HOMOGRAPHS[stem] if nearby.intersection(r["cues"])]
            chosen = candidates[0] if len(candidates) == 1 else None
            if not candidates and stem in CONTEXT:
                chosen = predict(CONTEXT[stem], words, i)
                if stem in RANKER and not suffix:
                    label, score = confidence(RANKER[stem], words, i)
                    ranked = CONTEXT[stem]["forms"][label]
                    if score >= 0.87:
                        chosen = ranked
                    elif score >= 0.60 and chosen != ranked:
                        chosen = None
            if chosen and (not suffix or chosen in STEMS[stem]):
                replacements[i] = chosen + suffix
            elif not candidates and mode != "minimal" and word in WORDS:
                replacements[i] = WORDS[word]
            elif unresolved is not None:
                unresolved.add(word)
        elif mode != "minimal" and word in WORDS:
            replacements[i] = WORDS[word]
    indices = iter(range(len(tokens)))
    return TOKEN.sub(lambda m: replacements.get(next(indices), m.group()), text)


def diacritize(text, mode="auto", *, context=None, dictionaries=(),
               normalize_numbers=False, unresolved=None):
    if mode not in MODES:
        raise ValueError("Unknown mode")
    custom = preferences(dictionaries, context)

    def convert(chunk):
        if normalize_numbers:
            chunk = expand(chunk)
        return "".join(segment(part, mode, custom, unresolved) if i % 2 == 0 else part
                       for i, part in enumerate(re.split(r"([.!?؟؛،,\r\n]+)", chunk)))

    parts, start = [], 0
    for span in PROTECTED.finditer(text):
        parts.extend((convert(text[start:span.start()]), span.group()))
        start = span.end()
    result = "".join(parts) + convert(text[start:])
    if not normalize_numbers:
        error = check(text, result)
        if error:
            raise ValueError(error)
    return result
