from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from homograph_eval import mapping, read_rows, train
from scripts import HOMOGRAPHS, CONTEXT, PLURALS, check, diacritize
from scripts.inflections import STEMS


class Corpus(unittest.TestCase):
    def test_partitions(self):
        forms = mapping()
        seen = set()
        targets = set()
        for name in ("train", "test"):
            texts = set()
            pairs = set()
            for word, label, text, origin in read_rows(name):
                self.assertIn(label, forms[word])
                self.assertEqual(text.split().count(word), 1)
                self.assertNotIn((word, text), pairs)
                self.assertNotIn(text, seen)
                if name == "test":
                    self.assertEqual(origin, "human")
                self.assertTrue(3 <= len(text.split()) <= 9)
                pairs.add((word, text))
                texts.add(text)
                targets.add(word)
            seen.update(texts)
        self.assertEqual(targets, set(forms))
        self.assertGreater(len(seen), 100000)

    def test_model(self):
        self.assertEqual(train(), CONTEXT)
        for word, readings in mapping().items():
            self.assertLessEqual(set(readings.values()), {r["form"] for r in HOMOGRAPHS[word]})
        for word, options in HOMOGRAPHS.items():
            forms = {r["form"] for r in options}
            self.assertGreaterEqual(len(forms), 2)
            self.assertEqual(len(forms), len(options))
            self.assertEqual(diacritize(word, "minimal"), word)
            for form in forms:
                self.assertIsNone(check(word, form))

    def test_plurals(self):
        for word, (stem, suffix) in PLURALS.items():
            self.assertNotIn(word, HOMOGRAPHS)
            self.assertLessEqual(STEMS[stem], {r["form"] for r in HOMOGRAPHS[stem]})
            for reading in STEMS[stem]:
                self.assertIsNone(check(word, reading + suffix))
        for source, expected in [
            ("گل‌های باغچه", "گُل‌های باغچه"),
            ("کرمها و پوست", "کِرِمها و پوست"),
            ("گله‌های گوسفند", "گَلِّه‌های گوسفند"),
            ("گل‌ها", "گل‌ها"),
            ("کِرْم‌ها پوست", "کِرْم‌ها پوست"),
            ("کرم‌های خاکی و پوست", "کرم‌های خاکی و پوست"),
        ]:
            self.assertEqual(diacritize(source, "minimal").split()[0], expected.split()[0])

    def test_contrasts(self):
        for word, cue, expected in [
            ("کشتی", "دریا", "کَشْتی"), ("کشتی", "فرنگی", "کُشْتی"),
            ("مسکن", "وام", "مَسْکَن"), ("مسکن", "قرص", "مُسَکِّن"),
            ("کابل", "برق", "کابْل"), ("کابل", "افغانستان", "کابُل"),
            ("مهر", "ازدواج", "مَهْر"), ("مهر", "امضا", "مُهْر"),
            ("مهر", "محبت", "مِهْر"), ("شکر", "قَند", "شِکَر"),
        ]:
            self.assertEqual(diacritize(word + " " + cue, "minimal").split()[0], expected)
