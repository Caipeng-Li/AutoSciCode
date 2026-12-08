# 跨学科科学编程题源调研

2026-12-07。核对了 AutoSciCode 的本地数据和上游仓库，优先查找能拿到题面、参考程序、测试或独立参考结果的科学编程题。各基准的数量按各自的发布单位统计，函数、主问题、求解实例、属性目标和变体各有不同含义。

本仓库收录和索引的题源、文件与版本见[基准目录](../benchmarks/README.md)。

## 已整理的基准

| 项目 | 已有材料 | 可用于 |
|---|---|---|
| **SciCode / SciCode-Verified** | 原版 dev 15 个、test 65 个主问题，以及配对原版、Verified v2 和 v2.2。Verified 有 64 个主问题、287 个计分子题，题面、HDF5 数值目标和已发布缺陷记录可查。 | 多学科函数题和多步题的结构参照，以及判分质量对照。 [本地版本说明](../benchmarks/scicode/README.md) · [原版项目](https://scicode-bench.github.io/) |
| **SciCodePile Reviewed** | 已下载发布的 200 条 Python 记录，含参考实现、测试和运行依赖信息。这是 Reviewed 子集。 | 从科研代码库抽题、测试和依赖检查。 [本地目录](../benchmarks/scicodepile/data/) · [数据卡](https://huggingface.co/datasets/SciCodePile/SciCode-Runnable-Benchmark-Reviewed) |
| **MMSciCode** | 624 条任务索引，清单另收录三个 Python 样本的选定资产。 | 从文献和原始代码选择题源，依据索引中的语言和学科按需获取数据。 [官方发布说明](https://github.com/MMSciCode/MMSciCode#-dataset) |
| **AutoCodeBench V2** | 固定版本 998 条，其中 Python 53 条。 | 通用编程题包对照。 [本地目录](../benchmarks/autocodebench/data/) |
| **AutoSDT-5K** | 本地 JSON 共 5,148 条，标签有化学、生物信息、神经科学、地理和心理。每条有指令和代码答案；这份发布文件没有逐题测试字段。 | 挖掘真实数据处理需求和代码题材。 [论文](https://aclanthology.org/2025.emnlp-main.1546/) |
| **SciWalker** | 四条相对论与引力算子记录，以及算子目录和题包的格式定义。 | 参考科学算子的输入、输出和验真信息。 [本地目录](../benchmarks/sciwalker/data/) · [作者仓库](https://github.com/lichenx1/SciWalker) |

## 各领域可选的公开题源

| 领域 | 首选材料和可查题型 | 下载与判分边界 |
|---|---|---|
| **数值数学** | **ODE-1000** 的 1,000 题含题面、初值、方程和 SciPy 参考程序。可选刚性与非刚性、求解器选择、数值轨迹误差等题型。 | 一个 JSON 可浏览。原研究用 SymPy 解析值核对参考程序，按需改题时要为新要求配测试。 [官方 JSON](https://github.com/SqueezeAILab/sciml-agent/blob/main/ODE-1000/ODE-1000.json) · [论文 §3.2](https://arxiv.org/html/2509.09936v1#S3.SS2) |
| **计算物理与力学** | **FEM-Bench v2 的公开历史题**有 33 道 Python 有限元题。**PDEAgent-Bench** 有 645 个求解实例和参考值生成、评分程序，可查方程初边值、输出网格与数值精度。 | 小型函数与算例先看 FEM-Bench 的公开部分。PDEAgent-Bench 需要有限元库，适合完整求解器题。 [FEM-Bench 发布范围](https://github.com/erfanhamdi/FEM-Bench-v2) · [PDEAgent-Bench 数据](https://github.com/YusanX/pde-agent-bench/tree/main/data) · [PDEAgent-Bench 论文](https://arxiv.org/html/2605.09636#S2) |
| **材料科学与计算化学** | **MatTools 的代码题部分**有 49 道 Python 题、138 项待计算属性，提供题面、预期属性字典和验证脚本。计算化学还可以从本地 **SciCode** 的化学题取函数级种子。 | MatTools 验证提交程序的属性输出，参考程序可回溯到原科学库中的单测。完整量子化学软件任务可另查 AInsteinBench 的 PySCF 子集，粒度是仓库任务。 [MatTools 发布目录](https://github.com/Grenzlinie/MatTools#datasheet) · [MatTools 构建方法](https://arxiv.org/html/2505.10852v2#S6.SS3) · [AInsteinBench 方法](https://arxiv.org/html/2512.21373v1#S3) |
| **大气与环境** | **AtmosCoder-Bench** 有 436 道基础计算题。尤其可看其 67 道改变一条条件的题，作者提供原题、变体以及实现常见错法的代码。 | 可从仓库取小型 JSON。原版执行代码并评分最终数值，适合提炼物理条件后改成多输入函数题。 [数据与变体](https://github.com/acodercat/AtmosCoder-Bench#dataset) · [判分与错法](https://github.com/acodercat/AtmosCoder-Bench#trap-problems) |
| **地球科学与地理信息** | 轻量的 **Geospatial Code LLMs** 题集有 20 道独立 GIS 题和 77 个变体，随附可执行测试。**GeoPyEval-Bench** 有 1,074 道函数级单测题，覆盖 18 个地理空间 Python 库。可优先筛坐标转换、栅格与空间统计。 | 首批可挑轻量题集中只依赖本地几何数据的题。GeoPyEval 的数据及资源压缩包合计约 15.3 GB。 [轻量题集与代码](https://github.com/kraina-ai/geospatial-code-llms-dataset) · [轻量题集论文](https://arxiv.org/html/2410.04617v1#S3) · [GeoPyEval 论文](https://onlinelibrary.wiley.com/doi/10.1111/tgis.70324) · [GeoPyEval 下载目录](https://huggingface.co/datasets/shaoshwhy/GeoPyEval-Bench/tree/main) |
| **计算成像与光学** | **Imaging-101** 有 57 项论文衍生任务，包含可用 pytest 检查的函数级赛道。可筛天文图像、光学成像或显微图像后处理。 | 题面、参考模块和评分工具公开，输入和测试样例可按题下载。优先查看仅依赖常用科学 Python 库的任务。 [项目与下载说明](https://github.com/AI4ImagingLab/imaging-101-release#data-and-fixtures) · [论文](https://arxiv.org/abs/2607.10789) |
| **统计与科研数据处理** | **DS-1000** 有 1,000 道题，覆盖七个 Python 库，带参考代码、生成测试输入和执行断言。适合 NumPy、SciPy、Pandas 中的统计量定义、缺失值和分组规则。 | 能直接用来对照测试设计。若需要具体科研语境，从本地 AutoSDT 或公开 ScienceAgentBench 的数据分析工作流找来源。 [DS-1000 代码与数据](https://github.com/xlang-ai/DS-1000) · [ScienceAgentBench Verified](https://github.com/OSU-NLP-Group/ScienceAgentBench#benchmark-access) |
| **生命科学数据分析** | **BioCoder** 公开 207 条 Python/Java 测试子集，适合从显微图像后处理或常规表格分析中挑题。也可用 **ScienceAgentBench Verified** 的公开科研数据分析任务。 | BioCoder 子集有上下文和参考代码，官方完整执行环境需要额外搭建。ScienceAgentBench 的输入数据和评测资源单独下载。 [BioCoder 论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11211839/) · [BioCoder 子集](https://huggingface.co/datasets/lilbillbiscuit/biocoder_public) · [ScienceAgentBench 资料](https://github.com/OSU-NLP-Group/ScienceAgentBench#benchmark-access) |

## 首批怎么选

首批可从 **ODE-1000、MatTools、AtmosCoder-Bench、DS-1000** 各选一种任务，再从 **Imaging-101** 取一两个轻量函数模块。这样能覆盖数值数学、材料、环境、统计和成像，同时拿到不同类型的验真依据。扩展力学时可选 FEM-Bench 的公开题，扩展地理信息时先选轻量 GIS 题集。

每个种子记录来源、学科、任务粒度、可以明确写出的科学要求和验真依据。AtmosCoder-Bench 的原题和变体可用来验证题意变化是否真的影响计算。其余数据可以优先挑有参考实现或独立参考值、且便于改成可复用函数的题。索引与代码、测试等资产以各自官方版本为准。
