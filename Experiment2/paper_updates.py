from pathlib import Path
import json
import tempfile
import numpy as np
from pdf_reader import read_pdf
from token_demo import token_chunks

from library_paths import INDEX


def index_one(pdf_path, title, model, folder=INDEX):
    """每篇新增论文单独保存，保留原始索引。"""
    path = Path(pdf_path).resolve()
    chunks = token_chunks(read_pdf(path), model.tokenizer)
    if not chunks:
        raise ValueError("PDF 没有可索引的文字")
    for chunk in chunks:
        chunk.update(path=str(path), title=title)
    vectors = model.encode([c["text"] for c in chunks], batch_size=16,
                           normalize_embeddings=True, convert_to_numpy=True)
    dest = folder / "added" / path.parent.name / (path.name + ".npz")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as tmp:
        np.savez(tmp, vectors=vectors, metadata=json.dumps(chunks))
    Path(tmp.name).replace(dest)
    return len(chunks)


def load_papers(folder=INDEX):
    """确保每一行向量对应同一位置的片段信息。"""
    matrices, records = [], []
    base = folder / "paper_vectors.npy"
    if base.exists():
        matrices.append(np.load(base))
        records = json.loads((folder / "paper_metadata.json").read_text(encoding="utf-8"))
        if len(records) != len(matrices[0]):
            raise ValueError("原始索引行数不匹配")
    for file in sorted((folder / "added").glob("*/*.npz")):
        with np.load(file, allow_pickle=False) as data:
            rows = json.loads(data["metadata"].item())
            if not Path(rows[0]["path"]).is_file():
                continue
            vectors = data["vectors"]
            if len(rows) != len(vectors):
                raise ValueError(f"索引行数不匹配：{file}")
            matrices.append(vectors)
            records.extend(rows)
    if not matrices:
        raise ValueError("请先建立论文索引")
    return np.vstack(matrices), records

