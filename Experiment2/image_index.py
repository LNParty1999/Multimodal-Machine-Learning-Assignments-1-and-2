from folder_import import plan, save_base
from library_paths import INDEX, MODELS, CLIP
import json
import numpy as np
import torch

from pathlib import Path
from PIL import Image
from transformers import CLIPModel, CLIPImageProcessor


# 加载实验一使用的模型
model_path = CLIP

model = CLIPModel.from_pretrained(
    model_path,
    local_files_only=True
).eval()

processor = CLIPImageProcessor.from_pretrained(
    model_path,
    local_files_only=True
)


def index_images(image_dir, replace=False):

    image_dir = Path(image_dir)

    # 1. 查找图片
    image_files = sorted(
        file for file in image_dir.rglob("*")
        if file.is_file()
        and file.suffix.lower() in {
            ".jpg", ".jpeg", ".png", ".webp"
        }
    )

    image_files, skipped = plan("image", image_files, replace)
    print("跳过已有路径：", skipped)
    if not image_files:
        print("没有需要导入的新文件。")
        return 0, skipped, 0

    print("找到图片数量：", len(image_files))

    vectors = []
    metadata = []

    # 2. 逐张处理图片
    for i, file in enumerate(image_files, start=1):

        try:
            with Image.open(file) as img:
                image = img.convert("RGB")

            # 3. 图片预处理
            inputs = processor(
                images=image,
                return_tensors="pt"
            )

            # 4. 提取图像特征
            with torch.no_grad():

                features = model.get_image_features(
                    **inputs
                )

                # 5. 归一化
                features = features / features.norm(
                    dim=-1,
                    keepdim=True
                )

            # 6. 保存向量和图片信息
            vectors.append(features.cpu().numpy()[0])

            metadata.append({
                "filename": file.name,
                "path": str(file.resolve())
            })

            print(f"{i}/{len(image_files)} {file.name}")

        except Exception as e:
            print("图片处理失败：", file.name, e)

    if not vectors:
        print("没有成功处理的图片")
        return 0, skipped, len(image_files)

    # 7. 合并所有图片向量
    vectors = np.vstack(vectors)

    count = len({item["path"] for item in metadata})
    failed = len(image_files) - count
    if replace and failed:
        raise ValueError(f"有 {failed} 个文件无法读取。已取消替换，原检索库保持不变。")
    save_base("image", metadata, vectors, replace)
    print(f"已导入 {count} 个文件，跳过 {skipped} 个，失败 {failed} 个。")
    return count, skipped, failed
