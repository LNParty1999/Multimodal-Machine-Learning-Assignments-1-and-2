"""实验一：基于 CLIP 的噪声标签检测
依赖 torch、torchvision、transformers==4.57.6、pillow。
运行 python batch_clip.py --data 课程数据目录
目录包含 experiment_1_infos.json 和解压后的 Experiment1_Image。
加 --v2 复现文字描述对比，加 --model 本地模型目录 可离线运行。
程序输出自动结果。提交的 reviewed_top50.csv 含报告中说明的人工修订。
"""

import argparse
import csv
import json
from pathlib import Path

import torch
from PIL import Image
from transformers import (
    CLIPModel,
    CLIPTokenizerFast,
    CLIPImageProcessor,
)

# 1. 路径与数据
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--data", type=Path, default=Path("."))
parser.add_argument("--model", default="openai/clip-vit-base-patch32")
parser.add_argument("--v2", action="store_true")
args = parser.parse_args()
model_path = args.model
image_dir = args.data / "Experiment1_Image"
if (image_dir / "Experiment1_Image").is_dir():
    image_dir = image_dir / "Experiment1_Image"

with open(args.data / "experiment_1_infos.json", encoding="utf-8") as f:
    records = json.load(f)

classes = list(dict.fromkeys(
    record["annotation_cls"] for record in records
))
texts = [
    "a photo of a " + (
        "ring-tailed lemur"
        if args.v2 and name.startswith("Madagascar cat,")
        else name.split(",")[0]
    )
    for name in classes
]
class_to_index = {
    name: index for index, name in enumerate(classes)
}

# 2. 模型只加载一次
model = CLIPModel.from_pretrained(model_path).eval()
tokenizer = CLIPTokenizerFast.from_pretrained(model_path)
processor = CLIPImageProcessor.from_pretrained(model_path)

results = []

with torch.inference_mode():
    # 3. 97类文字特征只计算一次，并归一化
    text_inputs = tokenizer(
        texts, padding=True, return_tensors="pt"
    )
    text_features = model.get_text_features(**text_inputs)
    text_features = text_features / text_features.norm(
        dim=-1, keepdim=True
    )

    # 处理全部图片
    selected_records = records

    # 4. 每张图片分别处理
    for number, record in enumerate(selected_records, start=1):
        with Image.open(image_dir / record["filename"]) as source:
            image = source.convert("RGB")

        image_inputs = processor(
            images=image, return_tensors="pt"
        )
        image_features = model.get_image_features(**image_inputs)
        image_features = image_features / image_features.norm(
            dim=-1, keepdim=True
        )

        scores = (image_features @ text_features.T)[0]

        best_index = scores.argmax().item()
        original_index = class_to_index[record["annotation_cls"]]

        best_score = scores[best_index].item()
        original_score = scores[original_index].item()

        results.append({
            "filename": record["filename"],
            "original_label": record["annotation_cls"],
            "predicted_label": classes[best_index],
            "original_score": original_score,
            "best_score": best_score,
            "gap": best_score - original_score,
        })

        print(
            f"{number}/{len(selected_records)}",
            record["filename"],
            "→",
            classes[best_index],
            flush=True,
        )

# 5. 按分差从大到小排序，并保存
results.sort(key=lambda row: row["gap"], reverse=True)

output_path = Path("automatic_top50_v2.csv" if args.v2 else "automatic_top50.csv")
with output_path.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=["filename", "suggested_label"])
    writer.writeheader()
    for row in results[:50]:
        writer.writerow({"filename": row["filename"], "suggested_label": row["predicted_label"]})

print("已保存：", output_path.resolve())