import csv
import shutil
from pathlib import Path
from collections import Counter


def organize_papers(
    csv_file="paper_categories.csv",
    source_dir="data/papers",
    target_dir="data/organized_papers"
):

    # 1. 设置原始目录和目标目录
    source_folder = Path(source_dir)
    target_folder = Path(target_dir)

    counts = Counter()
    failed = 0

    # 2. 读取分类结果
    with open(
    csv_file,
    encoding="utf-8-sig"
    ) as f:

        reader = csv.DictReader(f)

        for row in reader:

            filename = row["filename"]
            category = row["category"]

            try:
                # 3. 创建类别文件夹
                category_folder = target_folder / category

                category_folder.mkdir(
                    parents=True,
                    exist_ok=True
                )

                # 4. 获取原始文件路径和目标路径
                source = source_folder / filename
                target = category_folder / filename
                if not target.resolve().is_relative_to(target_folder.resolve()):
                    raise ValueError("归档路径越界")
                target.parent.mkdir(parents=True, exist_ok=True)
                if target.exists():
                    print("已存在，跳过：", target)
                    continue

                # 5. 复制论文
                shutil.copy2(source, target)

                counts[category] += 1

                print(f"{filename} → {category}")

            except OSError as e:
                failed += 1
                print("整理失败：", filename, e)

    # 6. 输出统计结果
    print("\n==========整理结果==========")

    for category, count in counts.items():
        print(f"{category}: {count}篇")

    print("成功整理：", sum(counts.values()))
    print("整理失败：", failed)
    print("保存位置：", target_folder.resolve())
