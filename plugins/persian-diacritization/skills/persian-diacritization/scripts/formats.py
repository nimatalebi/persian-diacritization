"""Transform content spans without serializing surrounding markup again."""
from io import BytesIO
import json
import re
from zipfile import ZipFile, BadZipFile

STRING = re.compile(r'"(?:\\.|[^"\\])*"')
TEXT = re.compile(r"(<w:t(?:\s[^>]*)?>)([^<]*)(</w:t>)")


def document(data, convert):
    output = BytesIO()
    try:
        with ZipFile(BytesIO(data)) as src, ZipFile(output, "w") as dst:
            if sum(item.file_size for item in src.infolist()) > 64 * 1024**2:
                raise ValueError("Document too large")
            if "word/document.xml" not in src.namelist():
                raise ValueError("Missing document body")
            for item in src.infolist():
                body = src.read(item)
                if item.filename == "word/document.xml":
                    body = TEXT.sub(lambda m: m[1] + convert(m[2]) + m[3],
                                    body.decode("utf8")).encode("utf8")
                dst.writestr(item, body)
    except BadZipFile as exc:
        raise ValueError("Invalid DOCX archive") from exc
    return output.getvalue()


def transform(data, fmt, convert):
    if fmt == ".docx":
        return document(data, convert)
    text = data.decode("utf8")
    if fmt == ".json":
        json.loads(text.lstrip("\ufeff"))

        def string(m):
            if re.match(r"\s*:", text[m.end():]) or "\\" in m[0]:
                return m[0]
            return convert(m[0])
        result = STRING.sub(string, text)
    elif fmt in (".srt", ".vtt"):
        blocks = re.split(r"((?:\r?\n){2,})", text)
        for i in range(0, len(blocks), 2):
            lines = blocks[i].splitlines(keepends=True)
            if lines and not lines[0].startswith(("NOTE", "STYLE", "REGION")):
                for j, line in enumerate(lines[:2]):
                    if "-->" in line:
                        blocks[i] = "".join(lines[:j + 1]) + convert("".join(lines[j + 1:]))
                        break
        result = "".join(blocks)
    elif fmt == ".csv":
        result = re.sub(r'"(?:[^"]|"")*"|[^,"\r\n]+',
                        lambda m: m[0] if m[0].lstrip('" ').startswith(("=", "+", "-", "@"))
                        else convert(m[0]), text)
    elif fmt in ("", ".txt", ".md", ".html", ".xml", ".ssml"):
        result = convert(text)
    else:
        raise ValueError("Unsupported file extension")
    return result.encode("utf8")
