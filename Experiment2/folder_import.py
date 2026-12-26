"""按文件绝对路径追加，或明确替换同一类型的文件夹检索范围。"""
import json
import tempfile
import shutil
from pathlib import Path
import numpy as np
from library_paths import INDEX


def read_base(key):
    meta = INDEX / f"{key}_metadata.json"
    matrix = INDEX / f"{key}_vectors.npy"
    if not meta.exists() and not matrix.exists():
        return [], None
    rows = json.loads(meta.read_text(encoding="utf-8"))
    vectors = np.load(matrix, allow_pickle=False)
    if len(rows) != len(vectors):
        raise ValueError("已有索引的记录数与向量数不符，请检查文件。")
    return rows, vectors


def plan(key, paths, replace):
    files = list(dict.fromkeys(Path(p).resolve() for p in paths))
    known = set()
    if not replace:
        rows, _ = read_base(key)
        known.update(Path(row["path"]) for row in rows)
    if key == "paper":
        for file in (INDEX / "added").glob("*/*.npz"):
            with np.load(file, allow_pickle=False) as archive:
                known.add(Path(json.loads(archive["metadata"].item())[0]["path"]))
    todo = [p for p in files if p not in known]
    return todo, len(files) - len(todo)


def save_base(key, rows, vectors, replace):
    if not rows or len(vectors) != len(rows):
        raise ValueError("没有有效数据，原索引保持不变。")
    if not replace:
        old, old_vectors = read_base(key)
        if old:
            rows = old + rows
            vectors = np.vstack((old_vectors, vectors))
    INDEX.mkdir(parents=True, exist_ok=True)
    names = [f"{key}_vectors.npy", f"{key}_metadata.json"]
    with tempfile.TemporaryDirectory(dir=INDEX) as temp:
        work = Path(temp)
        np.save(work / names[0], vectors)
        (work / names[1]).write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
        for name in names:
            if (INDEX / name).exists():
                shutil.copyfile(INDEX / name, work / ("old_" + name))
        done = []
        try:
            for name in names:
                (work / name).replace(INDEX / name)
                done.append(name)
        except OSError:
            for name in done:
                backup = work / ("old_" + name)
                if backup.exists():
                    backup.replace(INDEX / name)
                else:
                    (INDEX / name).unlink(missing_ok=True)
            raise

