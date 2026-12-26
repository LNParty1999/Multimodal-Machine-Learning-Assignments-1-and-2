"""默认路径适用于提交版，环境变量可复用已有模型和独立索引。"""
from pathlib import Path
import os

BASE = Path(__file__).resolve().parent
WORK = Path(os.getenv("LIBRARY_WORK", BASE)).resolve()
INDEX = WORK / "index"
MODELS = Path(os.getenv("LIBRARY_MODELS", BASE / "models")).resolve()
CLIP = Path(os.getenv("LIBRARY_CLIP", MODELS / "clip-base")).resolve()

