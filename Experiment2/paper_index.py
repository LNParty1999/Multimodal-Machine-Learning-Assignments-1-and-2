from folder_import import plan, save_base
from library_paths import INDEX, MODELS, CLIP
from title_reader import extract_title
import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

from pdf_reader import read_pdf
from token_demo import token_chunks


# 1. 建立论文索引
def index_papers(paper_dir, replace=False):

    # 加载本地文本模型
    model = SentenceTransformer(
        str(MODELS / "minilm"),
        device="cpu",
        local_files_only=True
    )

    # 创建索引保存目录
    index_dir = INDEX
    index_dir.mkdir(exist_ok=True)

    # 2. 查找所有PDF文件
    pdf_files = sorted(p for p in Path(paper_dir).rglob("*") if p.is_file() and p.suffix.lower()==".pdf")

    pdf_files, skipped = plan("paper", pdf_files, replace)
    print("跳过已有路径：", skipped)
    if not pdf_files:
        print("没有需要导入的新文件。")
        return 0, skipped, 0

    print("找到论文数量：", len(pdf_files))

    all_chunks = []

    # 3. 逐篇读取论文并分块
    for i, pdf_path in enumerate(pdf_files, start=1):

        print(f"正在读取第 {i}/{len(pdf_files)} 篇论文")

        try:
            pages = read_pdf(pdf_path)
            title, _ = extract_title(pdf_path)
        except Exception as error:
            print("跳过", pdf_path, error)
            continue

        chunks = token_chunks(
            pages,
            model.tokenizer,
            size=120,
            overlap=24
        )

        for chunk in chunks:
            chunk["title"] = title
            chunk["path"] = str(pdf_path.resolve())

        all_chunks.extend(chunks)

    if not all_chunks:
        print("没有找到可用于建立索引的文字")
        return 0, skipped, len(pdf_files)

    print("文字片段总数：", len(all_chunks))

    # 4. 提取所有片段的正文
    sentences = [
        chunk["text"] for chunk in all_chunks
    ]

    # 5. 批量计算文字特征向量
    print("开始计算文本向量……")

    vectors = model.encode(
        sentences,
        batch_size=16,
        normalize_embeddings=True,
        show_progress_bar=True,
        convert_to_numpy=True
    )

    print("向量矩阵形状：", vectors.shape)

    count = len({item["path"] for item in all_chunks})
    failed = len(pdf_files) - count
    if replace and failed:
        raise ValueError(f"有 {failed} 个文件无法读取。已取消替换，原检索库保持不变。")
    save_base("paper", all_chunks, vectors, replace)
    print(f"已导入 {count} 个文件，跳过 {skipped} 个，失败 {failed} 个。")
    return count, skipped, failed
