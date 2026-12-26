# 实验二演示报告 · 本地 AI 智能文献与图像管理助手

[返回作业首页](../README.md)

统一入口为仓库根目录下的 [main.py](../main.py)。程序支持论文检索、分类归档、新增论文及中英文以文搜图。本次演示使用课程提供的 50 篇论文和 COCO128 的 128 张图片。

![资料概览，包含 50 篇论文、128 张图片和 16,834 个片段](screenshots/overview.png)

## 环境与数据

建议使用 Python 3.12 和独立虚拟环境。以下命令均从仓库根目录运行，首次安装和下载模型需要联网。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python Experiment2/setup_models.py
python main.py --help
```

macOS 或 Linux 用 `source .venv/bin/activate` 激活环境。[setup_models.py](setup_models.py) 下载多语言 MiniLM、CLIP 和中译英模型到 `Experiment2/models`，推理使用 CPU。

> **数据准备**　仓库不包含原始数据集、模型权重或本机向量索引。模型下载脚本只下载模型。复现实验二时，请按课程说明准备 50 篇 PDF 和 COCO128 的 128 张图片，分别放入 `papers` 和 `images`，或将下方命令中的路径换成本机目录。也可以先用少量自己的文件测试。首次检索前需要建立对应索引。

## 可视化界面

下载模型后，在仓库根目录运行 `python run_ui.py`，访问本机地址 `http://127.0.0.1:8517/`。保持终端开启，按 Ctrl+C 停止服务。界面仅监听本机地址，命令行入口继续使用 `main.py`。

1. 首次使用，点击「前往检索库管理」，在「检索库管理」分别选择论文和图片，输入本机文件夹绝对路径。默认追加导入，保留已有文件，跳过已收录的绝对路径。替换导入只替换该类型通过文件夹导入的检索范围，不移动或分类原文件，单篇添加的论文仍可搜索。
2. 「资料概览」显示已索引的论文文件数、图片数和文本片段数。
3. 「论文检索」可查阅原文片段、页码、相似度和文件路径，或下载 PDF。「以文搜图」支持中英文描述和结果数量选择。
4. 「论文管理 → 添加单篇论文」将上传副本归档并建立增量索引，保留本机原文件。「批量分类整理」按主题复制归档并提供 CSV 下载。首次检索需等待模型加载。

## 命令与输出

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

- 两种索引分别建立。先建索引，再检索。索引在 `Experiment2/index` 中保存绝对路径，迁移数据或更换电脑后需重建。默认追加新路径，同一路径的内容修改不会被自动检测。两个建库命令均可加 `--replace`，只保留本次文件夹的检索范围，仍保留单篇新增的论文。
- `--top_k` 默认返回 5 项。论文检索默认输出标题、路径、页码、分数和原文，`--files_only` 只列路径。图片检索默认弹出拼图，无桌面环境使用 `--no_show`。
- `organize_papers` 递归扫描目录，**保留原文件并复制归档**到 `Experiment2/data/organized_papers`，自定义主题时输出到 `organized_custom`。分类表保存在 Experiment2 下。已有同名归档会跳过。建议用独立输入目录，避免将归档目录再次作为输入。
- **`add_paper` 会移动指定 PDF** 到 `Experiment2/data/added_papers` 的类别子目录并增量建索引。请使用尚未建库的新文件或测试副本。检索会合并内容完全相同的文件副本，概览按索引路径统计。
- 省略 `--topics` 时使用 CV、NLP、RL、Multimodal、Generative、Embodied 六类。指定主题时用英文逗号分隔，使用合法文件夹名。程序只从给定类别中选择最高分项。

## 技术选型

| 环节 | 工具或模型 | 选择依据 |
|---|---|---|
| 论文解析 | PyMuPDF | 逐页提取文字并保留页码，方便回查原文 |
| 论文检索与分类 | `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | 将中文问题与英文论文编码到同一个 384 维空间 |
| 图文匹配 | `openai/clip-vit-base-patch32`（ViT-B/32） | 将图片和描述编码到同一个 512 维空间 |
| 中文图片查询 | `Helsinki-NLP/opus-mt-zh-en`（Marian） | 在本机将中文描述译成英文，复用已有图片向量 |
| 索引存储与检索 | NumPy、JSON | 在本机保存向量和来源信息，直接计算相似度 |

### 为什么采用本地文件存储

本次检索涉及 16,834 个论文片段和 128 张图片。这个规模下，可以将向量矩阵载入内存，直接与查询向量逐一比较，因此没有引入课程推荐的 ChromaDB。文件夹索引用 `.npy` 保存归一化向量，用 JSON 保存每行向量对应的路径，以及论文片段的页码和原文。单篇新增论文的向量和相关信息单独保存为 `.npz`，无需重算整个论文库。

检索时，归一化向量的点积等于余弦相似度。该方法便于核对每条结果的来源，但每次查询都要遍历相应库的向量。资料量增大后，可根据内存占用和查询耗时评估是否改用 ChromaDB 等向量数据库。

## 实验过程与结果

### 论文检索与原文定位

为了定位到具体页面，程序在每页内按最多 120 个词元切分，相邻片段重叠 24 个词元，减少切分边界造成的上下文丢失。每篇论文保留得分最高的片段。检索自注意力机制时，原始 Transformer 论文《Attention Is All You Need》排在第三位。

输入“Transformer的自注意力机制”后，排名第一的片段来自目标检测论文第 3 页。它提到了 Transformer，但没有完整解释自注意力的计算过程。检索时可结合页码核对原文。

![论文检索结果](screenshots/papers.png)

### 分类与整理

优先读取 PDF 标题元数据，缺失时使用首页大字号文字，最后回退到文件名。50 篇中有 46 篇与课程清单标题在统一大小写和空白后相同。摘要提取增加正则匹配后，从 17 篇提升到 35 篇。对有摘要的论文，按标题 30%、摘要 70% 融合并归一化，其余 15 篇只用标题。在 ResNet、Transformer 和 CLIP 三篇上，符合预设主类的数量从 1 篇增加到 2 篇，丰富类别描述后仍为 2 篇。例如，加入摘要后，CLIP 论文从自然语言处理改判为多模态，而 Transformer 论文仍未归入预期的自然语言处理类。这个对比仅覆盖三篇论文。

![分类文件夹](screenshots/14_分类文件夹结构.png)

### 中文图片检索对比

CLIP ViT-B/32 将图像和英文描述映射到同一 512 维空间。检测到汉字时，先用本地 Helsinki-NLP/opus-mt-zh-en 翻译，再复用图片索引。在 128 张 COCO128 图片中，有 4 张标注为火车。下表仅按是否存在火车标注评价这组查询，未评价轨道关系。

| 查询方式 | 前五名命中数 | Precision@5 | Recall@5 |
|---|---:|---:|---:|
| 英文 a train on the tracks | 3 | 60% | 75% |
| 直接输入中文“铁轨上的火车”（改进前） | 0 | 0% | 0% |
| 中文自动翻译后检索 | 3 | 60% | 75% |

本次仅用 COCO128 自带标注核对这一组查询。翻译后，前五张中有三张带火车标注，查准率为 3/5，找到了全部四张相关图片中的三张，召回率为 3/4。标注仅用于评估，检索时不读取标注。

改进前与改进后的前五张图片依次如下。

![直接中文查询](screenshots/31_中文检索拼图.png)
![翻译后检索](screenshots/32_翻译后检索拼图.png)

### 网页检索示例

输入“铁轨上的火车”后，界面同时显示英文译文和图片排名。第一张与第三张能直接看到列车。

![中文以文搜图](screenshots/images.png)

## 统一入口运行示例

![命令行帮助](screenshots/34_统一入口.png)

## 总结与局限

首次建库后，查询只需编码新输入，复用已有文件向量。按页保留原文和页码，便于回到 PDF 核实搜索结果。

批量分类成功处理 50 篇，表示每篇都获得了预测类别。由于缺少逐篇核验的标准分类，无法据此计算整体准确率。图像检索的中英文对比只覆盖一个查询，后续可扩展到多种物体和场景。

当前程序没有集成 OCR，纯扫描版 PDF 无法直接提取可检索的正文。索引记录绝对路径，移动原始文件后需更新索引。使用 `--replace` 前应确认所选文件夹覆盖希望保留的文件夹检索范围。
