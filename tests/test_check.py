import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] /
                       "skills" / "persian-diacritization" / "scripts"))
from check import check


class Preservation(unittest.TestCase):
    def test_examples(self):
        for source, output in [
            ("بارتون", "بارِتُون"),
            ("سفارشتون", "سِفارِشِتُون"),
            ("محصولتون", "مَحْصُولِتُون"),
            ("قیمت محصولات", "قِیمَتِ مَحْصُولات"),
            ("گل زیبا", "گُلِ زیبا"),
            ("بارتون رو تحویل گرفتید؟", "بارِتُون رُو تَحْویل گِرِفْتید؟"),
            ("", ""), ("گُل", "گُلِ"), ("شدّت", "شِدَّت"),
            ("\ufeffمی‌روم\r\nA2", "\ufeffمی‌رَوَم\r\nA2"),
        ]:
            with self.subTest(source=source):
                self.assertIsNone(check(source, output))

    def test_rejections(self):
        for source, output in [
            ("می‌روم", "می روم"), ("یک", "يك"), ("۲", "2"),
            ("گُل", "گِل"), ("گُل", "گل"), ("گل", "گُُل"),
            ("گل", "گُْل"), ("گل", "گَّّل"), ("گل", "گًل"),
            ("گل", "گ\u0654ل"), ("گل", "گل!"), ("گل", "گ"),
            ("x", "xِ"), (" ", " ِ"), ("", "ِ"), ("؟", "؟َ"),
            ("الف\r\n", "الف\n"), ("الف ", "الف"), ("الف", "الف\n"),
            ("‌", "‌َ"), ("آ", "ا\u0653"), ("📦", "📦ُ"),
        ]:
            with self.subTest(source=source, output=output):
                self.assertIsNotNone(check(source, output))


if __name__ == "__main__":
    unittest.main()
