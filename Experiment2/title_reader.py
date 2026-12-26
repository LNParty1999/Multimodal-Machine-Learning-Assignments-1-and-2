import pymupdf
from pathlib import Path


def extract_title(pdf_path):

    pdf_path = Path(pdf_path)

    with pymupdf.open(pdf_path) as doc:

        # 方法1：读取PDF元数据
        metadata = doc.metadata or {}

        title = (metadata.get("title") or "").strip()

        if title and title.lower() != "untitled":
            return title, "元数据"

        # 方法2：读取首页文字及字号
        page = doc[0]

        blocks = page.get_text(
            "dict", flags=0
        )["blocks"]

        candidates = []

        for block in blocks:

            for line in block.get("lines", []):

                # 跳过竖排文字
                if line["dir"] != (1, 0):
                    continue

                spans = line["spans"]

                if not spans:
                    continue

                text = "".join(
                    span["text"] for span in spans
                ).strip()

                size = max(
                    span["size"] for span in spans
                )

                if len(text) >= 5:
                    candidates.append((size, text))

        # 找到最大字号对应的文字
        if candidates:

            max_size = max(
                size for size, text in candidates
            )

            title_lines = [
                text for size, text in candidates
                if abs(size - max_size) < 0.5
            ]

            return " ".join(title_lines), "首页字号"

    # 方法3：使用文件名
    return pdf_path.stem, "文件名"
