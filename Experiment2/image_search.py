from library_paths import INDEX, MODELS, CLIP
import json
import numpy as np
import torch

from PIL import Image, ImageDraw
from transformers import CLIPTokenizerFast

from image_index import model, model_path
from query_translate import translate_query

# 加载文字分词器
tokenizer = CLIPTokenizerFast.from_pretrained(
    model_path,
    local_files_only=True
)


def search_image(query, top_k=5, *, translated=False):
    print("原始查询：", query)

    if not translated:
        query = translate_query(query)

    print("实际检索文本：", query)
    
    # 1. 读取图片向量
    vectors = np.load(INDEX / "image_vectors.npy")

    # 2. 读取图片元数据
    with open(
        INDEX / "image_metadata.json",
        encoding="utf-8"
    ) as f:
        metadata = json.load(f)

    # 3. 对用户输入的文字进行预处理
    inputs = tokenizer(
        [query],
        return_tensors="pt",
        padding=True,
        truncation=True
    )

    # 4. 提取文字特征
    with torch.no_grad():

        features = model.get_text_features(**inputs)

        features = features / features.norm(
            dim=-1,
            keepdim=True
        )

    query_vector = features.cpu().numpy()[0]

    # 5. 计算余弦相似度
    scores = vectors @ query_vector

    # 6. 获取相似度最高的前K张图片
    indices = np.argsort(scores)[::-1][:top_k]

    results = []

    for idx in indices:

        results.append({
            "filename": metadata[idx]["filename"],
            "path": metadata[idx]["path"],
            "score": float(scores[idx])
        })

    return results


# 展示搜索结果
def show_results(results):

    width = 260
    height = 260

    canvas = Image.new(
        "RGB",
        (width * len(results), height),
        "white"
    )

    draw = ImageDraw.Draw(canvas)

    for i, item in enumerate(results):

        with Image.open(item["path"]) as img:
            image = img.convert("RGB")

        image.thumbnail((240, 210))

        x = i * width + (width - image.width) // 2

        canvas.paste(image, (x, 10))

        draw.text(
            (i * width + 10, 225),
            f"Rank {i+1} | Score: {item['score']:.4f}",
            fill="black"
        )

    canvas.show()
