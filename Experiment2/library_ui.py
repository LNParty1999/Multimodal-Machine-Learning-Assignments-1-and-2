"""界面辅助函数。索引统计、图片预览和批处理均在本机完成。"""
import json
import subprocess
import sys
from pathlib import Path
from functools import lru_cache
from threading import Lock
import numpy as np
from library_paths import INDEX, WORK, BASE

write_lock = Lock()


def signature():
    files = [*INDEX.glob("*.json"), *INDEX.glob("*.npy"), *INDEX.glob("added/*/*.npz")]
    return tuple((str(p), p.stat().st_mtime_ns) for p in files)


@lru_cache(maxsize=2)
def inventory(version):
    records, images, issues = {}, [], []
    count = 0
    def collect(rows):
        for row in rows:
            records.setdefault(row["path"], row.get("title") or titles.get(row["filename"], row["filename"]))
        return len(rows)

    def read(name):
        path = INDEX / name
        return json.loads(path.read_text(encoding="utf-8"))

    titles = {}
    try:
        if (WORK / "paper_titles.json").exists():
            titles = read("../paper_titles.json")
        if (INDEX / "paper_vectors.npy").exists():
            count += collect(read("paper_metadata.json"))
        for p in INDEX.glob("added/*/*.npz"):
            with np.load(p, allow_pickle=False) as data:
                rows = json.loads(data["metadata"].item())
            if Path(rows[0]["path"]).is_file():
                count += collect(rows)
    except Exception as error:
        issues.append(f"论文索引读取失败：{error}")
    try:
        if (INDEX / "image_vectors.npy").exists():
            images = [row["path"] for row in read("image_metadata.json")]
    except Exception as error:
        issues.append(f"图片索引读取失败：{error}")
    return records, images, count, issues


def batch(directory, topics):
    args = [sys.executable, "-X", "utf8", str(BASE / "batch_classify.py"),
            str(directory), "--organize"]
    if topics:
        args.extend(["--topics", topics])
    process = subprocess.run(args, cwd=WORK, capture_output=True, encoding="utf-8", errors="replace")
    if process.returncode:
        raise RuntimeError(process.stderr[-1400:] or process.stdout[-1000:])
    csv_name = "paper_categories_custom.csv" if topics else "paper_categories.csv"
    return process.stdout, (WORK / csv_name).read_bytes()


def input_dir(value):
    if not value.strip():
        raise ValueError("请填写本机文件夹的完整路径。")
    path = Path(value.strip().strip('"')).expanduser().resolve()
    if not path.is_dir():
        raise ValueError("没有找到这个文件夹，请检查路径。")
    return path

