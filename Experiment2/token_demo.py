from pathlib import Path
from pdf_reader import read_pdf
from transformers import AutoTokenizer

# 按页取词元的字符位置，保留原文和页码。
def token_chunks(pages, tokenizer, size=120, overlap=24):
    if not 0 <= overlap < size:
        raise ValueError("重叠数应小于片段长度")
    chunks = []
    for page in pages:
        text = " ".join(page["text"].split())
        offsets = tokenizer(text, add_special_tokens=False,
                            return_offsets_mapping=True, verbose=False)["offset_mapping"]
        for start in range(0, len(offsets), size - overlap):
            end = min(start + size, len(offsets))
            part = text[offsets[start][0]:offsets[end - 1][1]]
            chunks.append({**page, "text": part})
            if end == len(offsets):
                break
    return chunks
