# 多模态机器学习大作业一、二

本仓库收录《多模态机器学习》两次课程作业。实验一用 CLIP 筛查图像标签错误，实验二将语义检索用于本地论文和图片管理，提供命令行与网页两种操作方式。

| 作业 | 报告入口 | 报告内容 |
|---|---|---|
| 实验一 | [实验一报告（PDF）](Experiment1/李想_26120201_实验一报告.pdf) | 噪声标签检测与人工复核 |
| 实验二 | **[实验二演示报告（在线阅读）](Experiment2/README.md)** | 功能截图、技术选型、对比实验与局限 |

## 作业一 · 基于 CLIP 的噪声标签检测

[实验报告](Experiment1/李想_26120201_实验一报告.pdf) · [分类代码](Experiment1/batch_clip.py) · [复核结果](Experiment1/reviewed_top50.csv)

对 441 张图片与 97 个类别进行图文匹配，按最高相似度与原标签相似度的差值筛选可疑样本。CSV 包含人工复核结果。复现时将 experiment_1_infos.json 与解压后的 Experiment1_Image 放在同一数据目录，完成下方依赖安装与模型下载后运行 `python Experiment1/batch_clip.py --data "课程数据目录" --model Experiment2/models/clip-base`。加 `--v2` 可复现类别描述对比。

## 作业二 · 本地 AI 智能文献与图像管理助手

**[查看实验二演示报告与运行截图](Experiment2/README.md)** · [项目源码](Experiment2/) · [命令行入口](main.py) · [可视化入口](run_ui.py)

支持论文语义检索、单篇分类、批量归档和中英文以文搜图。PyMuPDF 提取论文内容，多语言 MiniLM 编码文本，CLIP 匹配图文，Marian 翻译中文图片查询。向量与文件信息存储在本地 NumPy 和 JSON 文件中。

### 环境与数据

建议使用 Python 3.12 和独立虚拟环境。以下命令均从仓库根目录运行，首次安装和下载模型需要联网。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python Experiment2/setup_models.py
python main.py --help
```

macOS 或 Linux 用 `source .venv/bin/activate` 激活环境。[Experiment2/setup_models.py](Experiment2/setup_models.py) 下载多语言 MiniLM、CLIP 和中译英模型到 `Experiment2/models`，推理使用 CPU。

> **数据准备**　仓库不包含原始数据集、模型权重或本机向量索引。模型下载脚本只下载模型。复现实验二时，请按课程说明准备 50 篇 PDF 和 COCO128 的 128 张图片，分别放入 `papers` 和 `images`，或将下方命令中的路径换成本机目录。也可以先用少量自己的文件测试。首次检索前需要建立对应索引。

### 使用示例

可运行 `python run_ui.py` 启动本地界面。使用命令行时，先导入再搜索。**单篇添加会移动文件**，请用新论文的副本测试。批量整理会复制文件。

```powershell
python main.py index_papers "./papers"
python main.py search_paper "Transformer的自注意力机制" --top_k 3
python main.py search_paper "强化学习中的奖励机制" --files_only
python main.py index_images "./images"
python main.py search_image "铁轨上的火车" --top_k 3
python main.py search_image "a train on the tracks" --no_show
python main.py organize_papers "./papers" --topics "CV,NLP,RL"
python main.py add_paper "./incoming/new.pdf" --topics "CV,NLP,RL,Multimodal"
```
