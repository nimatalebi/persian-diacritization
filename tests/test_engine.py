import json
import sys
import unittest
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/persian-diacritization"))
from scripts import diacritize, check, PHRASES, WORDS, HOMOGRAPHS, MODES
from scripts.formats import transform


class Engine(unittest.TestCase):
    def test_dictionary(self):
        for source, output in list(PHRASES.items()) + list(WORDS.items()):
            self.assertIsNone(check(source, output), source)
            self.assertEqual(diacritize(source), output)
        for word, options in HOMOGRAPHS.items():
            for option in options:
                self.assertIsNone(check(word, option["form"]), word)
                for cue in option["cues"]:
                    self.assertEqual(diacritize(word + " " + cue, "minimal").split()[0], option["form"])

    def test_context(self):
        unknown = set()
        self.assertEqual(diacritize("گل بو لای، کرم", unresolved=unknown), "گل بو لای، کرم")
        self.assertEqual(unknown, {"گل", "کرم"})
        # Preserve the supplied vowel even when the nearby cue suggests a flower.
        self.assertEqual(diacritize("گِل را بو کرد"), "گِل را بو کَرْد")
        d = [ROOT / "examples/shipping.json"]
        self.assertEqual(diacritize("بارتون", "minimal", dictionaries=d), "بارتون")
        self.assertEqual(diacritize("بارتون", "minimal", dictionaries=d, context="shipping"), "بارِتُون")
        for mode in MODES:
            text = "بارتون رو تحویل گرفتید؟\r\nمی‌روم"
            result = diacritize(text, mode)
            self.assertIsNone(check(text, result))
            self.assertEqual(diacritize(result, mode), result)

    def test_numbers(self):
        text = "۱۴۰۵ ۲۵٪ ۱۲٫۵ ۰۹۱۲ ۱۰:۲۰ ۱۴۰۵/۱/۱ A-12"
        self.assertEqual(diacritize(text), text)
        self.assertEqual(diacritize(text, normalize_numbers=True),
                         "هزار و چهارصد و پنج بیست و پنج درصد دوازده ممیز پنج ۰۹۱۲ ۱۰:۲۰ ۱۴۰۵/۱/۱ A-12")

    def test_files(self):
        for ext, text in [
            ("md", "[X](https://site/سلام) `سلام` {{سلام}}"),
            ("html", '<b title="سلام">X</b><script>سلام</script>'),
            ("ssml", '<speak>X<phoneme ph="a">سلام</phoneme></speak>'),
            ("xml", '<x id="سلام">X</x>'),
            ("json", '{"سلام": "X"}'),
            ("csv", '"X","=سلام"'),
            ("srt", "1\r\n00:00:01,000 --> 00:00:02,000\r\nX\r\n"),
            ("vtt", "WEBVTT\n\nسلام\n00:01.000 --> 00:02.000\nX"),
        ]:
            with self.subTest(ext=ext):
                source = text.replace("X", "سلام").encode()
                self.assertEqual(transform(source, "." + ext, diacritize).decode(),
                                 text.replace("X", "سَلام"))

    def test_docx(self):
        stream = BytesIO()
        with ZipFile(stream, "w") as f:
            f.writestr("word/document.xml", "<w:t>سلام</w:t>")
            f.writestr("word/styles.xml", "سلام")
        with ZipFile(BytesIO(transform(stream.getvalue(), ".docx", diacritize))) as out:
            self.assertEqual(out.read("word/document.xml").decode(), "<w:t>سَلام</w:t>")
            self.assertEqual(out.read("word/styles.xml").decode(), "سلام")
