import re

SMALL = "صفر یک دو سه چهار پنج شش هفت هشت نه ده یازده دوازده سیزده چهارده پانزده شانزده هفده هجده نوزده".split()
TENS = "- - بیست سی چهل پنجاه شصت هفتاد هشتاد نود".split()
HUNDREDS = "- صد دویست سیصد چهارصد پانصد ششصد هفتصد هشتصد نهصد".split()
NUM = re.compile(r"(?<![\w./:\-+٫٬,])(\d{1,9})(?:[٫.](\d+))?([٪%]?)(?![\w/:\-٫٬]|[.,]\d)")


def cardinal(n):
    if n < 20:
        return SMALL[n]
    for base, label in ((1000000, "میلیون"), (1000, "هزار"), (100, ""), (10, "")):
        if n >= base:
            q, r = divmod(n, base)
            if label:
                first = "هزار" if base == 1000 and q == 1 else cardinal(q) + " " + label
            else:
                first = (TENS if base == 10 else HUNDREDS)[q]
            return first + (" و " + cardinal(r) if r else "")


def expand(text):
    def replace(m):
        whole, frac, percent = m.groups()
        if len(whole) > 1 and int(whole[0]) == 0:
            return m.group()
        result = cardinal(int(whole))
        if frac:
            result += " ممیز " + " ".join(SMALL[int(d)] for d in frac)
        return result + (" درصد" if percent else "")
    return NUM.sub(replace, text)
