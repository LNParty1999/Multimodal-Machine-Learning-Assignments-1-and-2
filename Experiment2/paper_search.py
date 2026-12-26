import filecmp
from library_paths import INDEX, MODELS, CLIP
import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer


# 论文语义搜索
def search_paper(query, top_k=5, model=None):

    # 1. 加载模型
    model = model if model is not None else SentenceTransformer(
        str(MODELS / "minilm"),
        device="cpu",
        local_files_only=True
    )

    # 2. 读取已经保存的向量和元数据
    from paper_updates import load_papers, INDEX
    vectors, metadata = load_papers()
    table = INDEX.parent / "paper_titles.json"
    titles = json.loads(table.read_text(encoding="utf-8")) if table.exists() else {}

    # 3. 将用户问题转换成向量
    query_vector = model.encode(
        query,
        normalize_embeddings=True
    )

    # 4. 计算余弦相似度
    scores = vectors @ query_vector

    # 5. 按相似度从高到低排列下标
    sorted_indices = np.argsort(scores)[::-1]

    # 6. 保存搜索结果
    results = []
    seen_files = set()
    by_size = {}

    for idx in sorted_indices:

        item = metadata[idx]

        # 每篇论文只保留匹配度最高的片段
        if item["path"] in seen_files:
            continue

        seen_files.add(item["path"])

        path = Path(item["path"])
        if not path.is_file():
            continue
        # 路径不同的同一文件只展示一次，不合并仅标题相同的文献。
        group = by_size.setdefault(path.stat().st_size, [])
        if any(filecmp.cmp(path, old, shallow=False) for old in group):
            continue
        group.append(path)

        results.append({
            "title": item.get("title") or titles.get(
                item["filename"], item["filename"]
            ),
            "filename": item["filename"],
            "path": item["path"],
            "page": item["page"],
            "text": item["text"],
            "score": float(scores[idx])
        })

        if len(results) >= top_k:
            break

    return results
