import argparse
import shutil
import re
from pathlib import Path

from title_reader import extract_title
from paper_classifier import build_topic_vectors
from compare_classifier import classify_with_abstract
from paper_updates import index_one
from paper_classifier import model

def add_paper(pdf_path, topics=None):

    # 1. 获取论文的绝对路径
    pdf_path = Path(pdf_path).resolve()

    # 2. 检查文件是否存在
    if not pdf_path.is_file():
        print("文件不存在")
        return

    if pdf_path.suffix.lower() != ".pdf":
        print("请选择PDF文件")
        return

    # 3. 自动提取论文标题
    title, method = extract_title(pdf_path)

    print("论文标题：", title)
    print("标题来源：", method)

    # 4. 生成分类主题向量
    names, vectors = build_topic_vectors(topics)

    print("分类主题：", names)

    # 5. 对论文进行分类
    category, scores = classify_with_abstract(
        pdf_path,
        title,
        names,
        vectors
    )

    print("预测类别：", category)
    print("最高相似度：", round(float(max(scores)), 4))

    # 6. 检查类别名称能否用作文件夹名
    if (
        category in (".", "..")
        or re.search(r'[\\/:*?"<>|]', category)
        or category.endswith((".", " "))
    ):
        print("类别名称不适合作为文件夹名称")
        return

    # 7. 创建目标文件夹
    target_folder = Path("data/added_papers") / category

    if not target_folder.resolve().is_relative_to(Path("data/added_papers").resolve()):
        raise ValueError("归档路径越界")
    target_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    target = target_folder / pdf_path.name

    # 8. 防止覆盖同名论文
    if target.exists():
        print("目标文件已存在，取消移动")
        return

    # 9. 移动论文
    shutil.move(str(pdf_path), str(target))
    # 10. 更新论文索引
    print("正在建立新增论文索引……")

    try:
      count = index_one(target, title, model)

      print("新增文字片段数量：", count)
      print("论文索引更新成功！")

    except Exception as e:
      print("论文已归档，但索引更新失败：", e)
      return
    
    print("论文添加成功！")
    print("保存位置：", target.resolve())
    return target.resolve(), title, category, float(max(scores)), count
