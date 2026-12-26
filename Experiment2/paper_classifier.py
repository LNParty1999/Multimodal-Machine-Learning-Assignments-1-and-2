from library_paths import INDEX, MODELS, CLIP
import re
import json
from sentence_transformers import SentenceTransformer


# 定义分类主题
topics = {
    "CV": (
        "Computer vision, image recognition, image classification, "
        "object detection, semantic segmentation, visual feature "
        "extraction and visual representation learning."
    ),

    "NLP": (
        "Natural language processing, machine translation, "
        "language modeling, text understanding, sequence modeling, "
        "text classification, question answering and computational linguistics."
    ),

    "RL": (
        "Reinforcement learning, reward signals, intelligent agents, "
        "environment interaction, policy optimization, Q-learning "
        "and sequential decision making."
    ),

    "Multimodal": (
        "Multimodal learning, vision and language, image text pairs, "
        "cross-modal representation learning, image captioning, "
        "visual question answering and image text alignment."
    ),

    "Generative": (
        "Generative models, diffusion models, image synthesis, "
        "text to image generation, generative adversarial networks "
        "and synthetic content generation."
    ),

    "Embodied": (
        "Embodied artificial intelligence, robotics, robot manipulation, "
        "physical interaction, navigation, robotic control "
        "and vision language action models."
    )
}

# 加载文本模型
model = SentenceTransformer(
    str(MODELS / "minilm"),
    device="cpu",
    local_files_only=True
)


# 根据用户指定的主题生成类别向量
def build_topic_vectors(custom_topics=None):

    if custom_topics is None:
        names = list(topics.keys())

    else:
        names = [
            name.strip()
            for name in custom_topics.split(",")
            if name.strip()
        ]

        if not names:
            raise ValueError("分类主题不能为空")

    for name in names:
        if name in (".", "..") or re.search(r'[\/:*?"<>|]', name) or name.endswith("."):
            raise ValueError(f"主题不适合作为目录名：{name}")
    texts = [
        topics.get(name, name)
        for name in names
    ]

    vectors = model.encode(
        texts,
        normalize_embeddings=True
    )

    return names, vectors


# 默认使用原来的六个类别
topic_names, topic_vectors = build_topic_vectors()


# 对论文进行分类
def classify_paper(
    title,
    names=topic_names,
    vectors=topic_vectors
):

    paper_vector = model.encode(
        title,
        normalize_embeddings=True
    )

    scores = vectors @ paper_vector

    best_index = scores.argmax()

    return names[best_index], scores
