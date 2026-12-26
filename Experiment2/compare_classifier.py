import json
import numpy as np

from abstract_reader import get_abstract
from token_demo import token_chunks
from paper_classifier import (
    model, topic_names, topic_vectors, classify_paper
)


def classify_with_abstract(
    filename,
    title,
    names=topic_names,
    vectors=topic_vectors
):

    # 1. 提取论文摘要
    abstract = get_abstract(filename)

    if not abstract:
       return classify_paper(title, names, vectors)

    # 2. 计算标题向量
    title_vector = model.encode(
        title,
        normalize_embeddings=True
    )

    # 3. 将摘要切分成多个片段
    chunks = token_chunks(
        [{"text": abstract}],
        model.tokenizer
    )

    texts = [chunk["text"] for chunk in chunks]

    # 4. 计算摘要各片段的向量
    chunk_vectors = model.encode(
      texts,
      normalize_embeddings=True
    )

    # 5. 取平均值并归一化
    abstract_vector = np.mean(chunk_vectors, axis=0)
    abstract_vector /= np.linalg.norm(abstract_vector)

    # 6. 融合标题和摘要向量
    paper_vector = (
        0.3 * title_vector
        + 0.7 * abstract_vector
    )

    paper_vector /= np.linalg.norm(paper_vector)

    # 7. 计算与各个类别的相似度
    scores = vectors @ paper_vector

    best_index = np.argmax(scores)

    return names[best_index], scores
