from library_paths import INDEX, MODELS, CLIP
"""只翻译包含汉字的检索语句，使用本地模型。"""
from functools import lru_cache
from pathlib import Path
import re


@lru_cache(maxsize=1)
def load_translator():
    from transformers import MarianMTModel, MarianTokenizer
    folder = MODELS / "zh-en"
    import os
    import shutil
    import tempfile
    try:
        location = os.path.relpath(folder)
    except ValueError:  # Windows 跨盘
        location = str(folder)
    if os.name == "nt" and not location.isascii():
        # SentencePiece 在部分 Windows 环境下无法打开含中文的路径。
        # 只复制分词文件，模型权重仍从原目录读取。
        with tempfile.TemporaryDirectory(dir=".") as tmp:
            for name in ("source.spm", "target.spm", "vocab.json", "tokenizer_config.json", "config.json"):
                shutil.copyfile(folder / name, Path(tmp) / name)
            tokenizer = MarianTokenizer.from_pretrained(os.path.relpath(tmp), local_files_only=True)
    else:
        tokenizer = MarianTokenizer.from_pretrained(location, local_files_only=True)
    if not callable(tokenizer):
        raise RuntimeError("无法读取中译英分词文件，请检查 zh-en 模型目录。")
    model = MarianMTModel.from_pretrained(folder, local_files_only=True).eval()
    return tokenizer, model


def translate_query(query):
    query = query.strip()
    if not query:
        raise ValueError("图片描述不能为空")
    if not re.search(r"[一-鿿]", query):
        return query

    tokenizer, model = load_translator()
    inputs = tokenizer(query, return_tensors="pt", truncation=True, max_length=256)
    output = model.generate(**inputs, max_new_tokens=64, num_beams=4)
    return tokenizer.decode(output[0], skip_special_tokens=True).strip()
