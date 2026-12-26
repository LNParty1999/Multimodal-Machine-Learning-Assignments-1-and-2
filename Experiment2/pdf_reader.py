from pathlib import Path
import pymupdf


# 读取PDF，提取每一页的文字
def read_pdf(pdf_path):
    pages = []

    with pymupdf.open(pdf_path) as doc:
        for page_num, page in enumerate(doc, start=1):

            text = page.get_text()

            # 跳过没有文字的页面
            if not text.strip():
                continue

            pages.append({
                "filename": pdf_path.name,
                "page": page_num,
                "text": text
            })

    return pages


# 将每一页的文字切分成多个片段
def split_text(pages, chunk_size=500, overlap=100):

    chunks = []

    for page in pages:

        # 清理多余的空格和换行
        text = " ".join(page["text"].split())

        start = 0

        while start < len(text):

            end = start + chunk_size
            chunk = text[start:end]

            chunks.append({
                "filename": page["filename"],
                "page": page["page"],
                "text": chunk
            })

            if end >= len(text):
                break

            start += chunk_size - overlap

    return chunks
