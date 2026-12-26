import os
from pathlib import Path
import argparse
import subprocess
import sys


def main():

    parser = argparse.ArgumentParser(
        description="本地多模态AI智能助手"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    # 1. 建立论文索引
    p1 = subparsers.add_parser("index_papers")
    p1.add_argument("dir_path")
    p1.add_argument("--replace", action="store_true", help="替换原文件夹检索范围，默认追加")

    # 2. 建立图片索引
    p2 = subparsers.add_parser("index_images")
    p2.add_argument("dir_path")
    p2.add_argument("--replace", action="store_true", help="替换原文件夹检索范围，默认追加")

    # 3. 添加论文
    p3 = subparsers.add_parser("add_paper")
    p3.add_argument("path")
    p3.add_argument("--topics", default=None)

    # 4. 批量整理论文
    p4 = subparsers.add_parser("organize_papers")
    p4.add_argument("dir_path")
    p4.add_argument("--topics", default=None)

    # 5. 搜索论文
    p5 = subparsers.add_parser("search_paper")
    p5.add_argument("query")
    p5.add_argument("--top_k", type=int, default=5)
    p5.add_argument("--files_only", action="store_true")

    # 6. 以文搜图
    p6 = subparsers.add_parser("search_image")
    p6.add_argument("query")
    p6.add_argument("--no_show", action="store_true")
    p6.add_argument("--top_k", type=int, default=5)

    args = parser.parse_args()
    if getattr(args, "top_k", 1) < 1:
        parser.error("top_k 应为正整数")
    if hasattr(args, "query") and not args.query.strip():
        parser.error("查询不能为空")
    # 先按调用者所在目录解析路径，再切换到模块目录。
    for key in ("path", "dir_path"):
        if hasattr(args, key):
            path = Path(getattr(args, key)).expanduser().resolve()
            if not path.exists():
                parser.error(f"路径不存在：{path}")
            setattr(args, key, str(path))
    base = Path(__file__).resolve().parent / "Experiment2"
    sys.path.insert(0, str(base))
    os.chdir(base)

    # 根据用户选择执行对应功能

    if args.command == "index_papers":

        from paper_index import index_papers

        index_papers(args.dir_path, replace=args.replace)

    elif args.command == "index_images":

        from image_index import index_images

        index_images(args.dir_path, replace=args.replace)

    elif args.command == "add_paper":

        from add_paper import add_paper

        add_paper(args.path, args.topics)

    elif args.command == "organize_papers":

        command = [
            sys.executable,
            "-X", "utf8", "batch_classify.py",
            args.dir_path,
            "--organize"
        ]

        if args.topics:
            command.extend(["--topics", args.topics])

        subprocess.run(command, check=True)

    elif args.command == "search_paper":

        from paper_search import search_paper

        results = search_paper(args.query, args.top_k)

        for i, item in enumerate(results, start=1):

            if args.files_only:
                print(f"{i}. {item['path']}")
                continue

            print(f"\n【第{i}名】")
            print("论文标题：", item["title"])
            print("所在页码：", item["page"])
            print("相似度：", round(item["score"], 4))
            print("相关片段：", item["text"][:300])
            print("文件路径：", item["path"])

    elif args.command == "search_image":

        from image_search import search_image, show_results

        results = search_image(args.query, args.top_k)

        for i, item in enumerate(results, start=1):

            print(f"\n【第{i}名】")
            print("图片名称：", item["filename"])
            print("相似度：", round(item["score"], 4))
            print("文件路径：", item["path"])

        if results and not args.no_show:
            show_results(results)


if __name__ == "__main__":
    main()
