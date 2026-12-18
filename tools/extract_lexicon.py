"""Extract headword pronunciation evidence, never definitions or HTML."""
import hashlib
from pathlib import Path
import re
import sys
import zipfile

DIGEST = "f4085fa6cc40ad15fe2a0e019983715774311bf6d8e371001532bb40d6b48663"
ENTRY = re.compile(r'<h1[^>]*>([^<>]+)</h1>')
BASE = re.compile(r'[اآبپتثجچحخدذرزژسشصضطظعغفقکگلمنوهیءئؤأإ]{2,14}')
ANNOTATION = re.compile(r'\[\s*([^\]]{1,100})\]\s*\(([^)]{1,45})\)')
STRIP = str.maketrans("كي", "کی", "ـ")


def extract(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Wrong release")
    with zipfile.ZipFile(path) as archive:
        for info in archive.infolist():
            ident = info.filename.split("/")[-1]
            if not ident.isdigit():
                continue
            with archive.open(info) as handle:
                raw = handle.read(5000).decode("utf8", "ignore")
            head = ENTRY.search(raw)
            if not head:
                continue
            word = head[1].translate(STRIP).strip()
            if not BASE.fullmatch(word):
                continue
            body = " ".join(re.sub("<[^>]+>", " ", raw[head.end():]).split())
            match = ANNOTATION.match(body)
            if match:
                hints, tag = match.groups()
                yield word, hints.translate(STRIP).strip(), tag, ident


if __name__ == "__main__":
    with Path(sys.argv[2]).open("w", encoding="utf8") as out:
        for row in extract(Path(sys.argv[1])):
            print(*row, sep="\t", file=out)
