from pathlib import Path
import pymupdf
import re

def read_abstract(filename):
    with pymupdf.open(Path(__file__).parent / "data" / "papers" / filename) as doc:
        blocks = [b[4].strip() for b in doc[0].get_text("blocks")]
    start = blocks.index("Abstract") + 1
    for i in range(start, len(blocks)):
        if blocks[i].startswith(("1. Introduction", "∗Equal contribution", "*Equal contribution")):
            return " ".join(re.sub(r"-\n(?=[a-z])", "", " ".join(blocks[start:i])).split())
    raise ValueError(f"Check abstract boundaries: {filename}")


def read_abstract_flexible(filename):

    path = Path(__file__).parent / "data" / "papers" / filename

    with pymupdf.open(path) as doc:
        text = doc[0].get_text()

    # 寻找摘要开头
    start = re.search(
        r"(?im)^[ \t]*abstract\b[.:：—–-]?\s*",
        text
    )

    if not start:
        return ""

    body = text[start.end():]

    # 寻找引言开头
    end = re.search(
        r"(?im)^\s*(?:(?:1|I)\.?\s+)?introduction\b",
        body
    )

    if not end:
        return ""

    result = " ".join(body[:end.start()].split())

    # 排除长度异常的内容
    if 150 <= len(result) <= 3000:
        return result

    return ""


def get_abstract(filename):

    try:
        abstract = read_abstract(filename)

        if abstract.strip():
            return abstract

    except ValueError:
        pass

    return read_abstract_flexible(filename)
