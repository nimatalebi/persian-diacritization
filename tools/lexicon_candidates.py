"""Conservative decoding of short-vowel hints from numbered dictionary entries."""
from collections import defaultdict
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/persian-diacritization"))
from scripts import HOMOGRAPHS, PLURALS, WORDS

PAIR = re.compile(r"([آ-ی])([َُِْ])")


def align(word, hints):
    # Reject ambiguous placement, e.g. one hinted consonant repeated in the head.
    parts = hints.split()
    if not parts or not all(PAIR.fullmatch(p) for p in parts):
        return
    letters = [p[0] for p in parts]
    if any(word.count(c) != letters.count(c) for c in letters):
        return
    positions = [i for i, c in enumerate(word) if c in letters]
    if [word[i] for i in positions] != letters:
        return
    if any(word[i] == "آ" or i == len(word)-1 or (i == 0 and p[1] == "ْ")
           for i, p in zip(positions, parts)):
        return
    result = list(word)
    for i, part in zip(positions, parts):
        result[i] = part
    return tuple(positions), "".join(result)


def candidates(path):
    groups = defaultdict(lambda: defaultdict(dict))
    excluded = set(PLURALS) | set(WORDS) | {w for w, readings in HOMOGRAPHS.items()
                                           if not any("entry" in r for r in readings)}
    for line in Path(path).read_text("utf8").splitlines():
        word, hints, tag, ident = line.split("\t")
        if any(marker in tag for marker in ("وند", "تفضیلی", "حرف هجاء", "مرخم", "ن تف")):
            continue
        if word in excluded or "اِخ" in tag or "فعل" in tag or "ضمیر" in tag:
            continue
        if word.endswith(("ها", "های", "هایی", "هایم", "هایش", "هایت", "تان", "شان", "مان")):
            continue
        decoded = align(word, hints)
        if decoded:
            positions, reading = decoded
            values = groups[word][positions]
            if reading not in values or int(ident) < int(values[reading][0]):
                values[reading] = ident, tag
    for word, slots in sorted(groups.items()):
        best = max(slots, key=lambda x: (len(slots[x]), len(x), x))
        if len(slots[best]) >= 2:
            yield word, slots[best]


# Exclude noisy surface collisions, colloquial contractions, several broken
# plurals and cases where the hints miss a dominant modern pronunciation.
BLOCK = set("""
آین اجری ادم اروم ازم است ام ان اون بارم باهم برام بران برسان برسن بریزن برین بزن بستی بش بشم بنام بندش
بهت بگم ترسی جشم جون حسابت خالم خدم خرت خرش خری دردم دفعات دلم دمش دهات دونم دوی ردم رسوم رضایی
زنم زنی سنین سهام سکنات شوی صدقات عمش فرام قرش قرون قضات قطرات لبان مجاری مدارات مردان مزن مهان میون
ندی نشم نعمات نقوش ورش چش کتم کرده کرش کست کنین گپی مرا برود کشد رسید برفت برو برم گشت آمد نوشت رست
شکفت زند دلم رفت هنوز دیشب داشت نبر نهد نهم گفت چراکه دهن عقبی پخت شست گردی مجازات خالی آید اید
عقل کتب طول نظر نقد دوش نشر محل خبر طعم بطن عمر مردی عقل مرا آمدن تمام مدارس اهر امثال اشخاص
""".split())

# These hand-curated cues are separate from the historical pronunciation hints.
CUES = {
    "چَرا": ["دام", "مرتع", "گوسفندان"], "چِرا": ["پرسید", "نپرس", "پرسش"],
    "سَفر": ["مسافرت", "بلیط", "بلیت", "چمدان", "جاده", "گردشگری", "هوایی"], "سِفر": ["تورات", "پیدایش"],
    "دَماغ": ["بینی", "جراحی"], "دِماغ": ["مغز", "مشام"],
    "شَرور": ["آدم", "مجرم"], "شُرور": ["خیرات", "آفات"],
    "جُزُر": ["جزیره", "خلیج"], "جَزَر": ["مد", "جزرومد"],
    "مُخاطِب": ["گوینده"], "مُخاطَب": ["شنونده", "بیننده"],
    "مَدرَک": ["تحصیلی", "دانشگاهی", "دیپلم"], "مُدرِک": ["ادراک‌کننده"],
    "مُشاوِر": ["حقوقی", "تحصیلی", "املاک"],
}


def build(heads, parquet):
    import json
    import duckdb
    from homograph_eval import read_rows, SCRIPTS
    from tools.build_corpus import DIGEST
    import hashlib

    if hashlib.sha256(parquet.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected corpus")
    # Use only non-target source rows and training contexts for attestation.
    vocabulary = set()
    rows = duckdb.connect().execute(
        'SELECT Grapheme FROM read_parquet(?) WHERE "Homograph Grapheme" IS NULL',
        [str(parquet)])
    while batch := rows.fetchmany(5000):
        for text, in batch:
            vocabulary.update(re.findall("[آ-ی‌]+", text))
    for _, _, text, _ in read_rows("train"):
        vocabulary.update(text.split())

    entries = {w: v for w, v in HOMOGRAPHS.items() if not any("entry" in r for r in v)}
    for word, readings in candidates(heads):
        if word in BLOCK or len(word) < 3:
            continue
        # Contrast between active and passive participles in the dictionary.
        contrast = word.startswith("م") and len(word) >= 4 and any(
            x[-2] == "ِ" and x[:-2] + "َ" + x[-1] in readings for x in readings)
        if word not in vocabulary and not contrast:
            continue
        entries[word] = [{"form": form, "cues": CUES.get(form, []), "entry": int(ident), "tag": tag}
                         for form, (ident, tag) in sorted(readings.items())]
    output = [{"word": w, "readings": entries[w]} for w in sorted(entries)]
    print(len(output), "headwords", sum(len(e["readings"]) for e in output), "readings")
    (SCRIPTS / "homographs.json").write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    build(Path(sys.argv[1]), Path(sys.argv[2]))
