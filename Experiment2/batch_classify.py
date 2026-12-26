import json
import csv
from pathlib import Path
from collections import Counter
from compare_classifier import classify_with_abstract
import argparse
from paper_classifier import build_topic_vectors
from paper_organizer import organize_papers
from title_reader import extract_title

# 创建命令行参数解析器
parser = argparse.ArgumentParser()

# 接收用户输入的分类主题
parser.add_argument(
    "--topics",
    type=str,
    default=None,
    help="自定义分类主题，使用英文逗号分隔"
)

parser.add_argument(
    "--organize",
    action="store_true",
    help="分类完成后自动整理论文"
)

parser.add_argument(
    "paper_dir",
    nargs="?",
    default="data/papers",
    help="需要整理的论文文件夹"
)


# 解析命令行参数
args = parser.parse_args()

# 生成类别向量
names, vectors = build_topic_vectors(args.topics)

print("当前分类主题：", names)


# 1. 读取论文标题


# 2. 获取所有PDF文件
folder = Path(args.paper_dir).resolve()

if not folder.is_dir():
    parser.error("指定的论文文件夹不存在")

files = sorted(p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() == ".pdf")

results = []


# 3. 逐篇进行分类
for i, file in enumerate(files, start=1):

    try:
        title, method = extract_title(file)

        category, scores = classify_with_abstract(
          file, title, names, vectors
        )

        similarity = float(max(scores))

        results.append({
            "filename": str(file.relative_to(folder)),
            "title": title,
            "category": category,
            "similarity": round(similarity, 4)
        })

        print(
            f"{i}/{len(files)} "
            f"{file.name} → {category} "
            f"{similarity:.4f}"
        )

    except Exception as e:
        print("处理失败：", file.name, e)


# 4. 保存分类结果
if args.topics is None:
    output_file = "paper_categories.csv"
else:
    output_file = "paper_categories_custom.csv"
    
with open(
    output_file,
    "w",
    newline="",
    encoding="utf-8-sig"
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=[
            "filename",
            "title",
            "category",
            "similarity"
        ]
    )

    writer.writeheader()
    writer.writerows(results)


# 5. 统计各个类别的论文数量
counts = Counter(
    item["category"] for item in results
)

print("\n==========分类统计==========")

for category, count in counts.items():
    print(f"{category}: {count}篇")

print("成功分类：", len(results))
print("分类失败：", len(files) - len(results))
print("结果已保存至", output_file)

# 6. 根据用户要求自动整理论文
if args.organize:

    print("\n开始自动整理论文……")

    if args.topics is None:
        target_dir = "data/organized_papers"
    else:
        target_dir = "data/organized_custom"

    organize_papers(
      csv_file=output_file,
      source_dir=folder,
      target_dir=target_dir
    )
