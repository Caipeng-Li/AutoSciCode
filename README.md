# AutoSciCode

科学编程题集与论文资料库。收录公开基准的题面、参考解、测试或参考结果，并记录每套数据的来源和版本。

[实验进展](experiments/README.md) · [50 条需求的 DeepSeek 出题与需求复核](experiments/2026-12-14-query50/README.md)

## 基准数据

| 基准 | 数据内容 | 获取方式 |
|---|---|---|
| **SciCode / SciCode-Verified** | SciCode 原版有 15 道开发集主问题和 65 道测试集主问题。Verified 有 64 道主问题、287 个计分子题，收录与原版配对的题面、v2、v2.2 和缺陷记录。 | JSONL 和版本记录随仓库提供，HDF5 数值目标按需下载。 |
| **SciCodePile Reviewed** | 200 条经人工审核的 Python 题，含参考实现与测试。 | 随仓库提供。 |
| **MMSciCode** | 624 道多学科、多语言题的索引，另有 3 个 Python 样本的选定资产。 | 按清单下载。 |
| **AutoCodeBench V2** | 2026-02-17 版的 998 道多语言编程题，其中 53 道为 Python。 | 随仓库提供。 |
| **AutoSDT-5K** | 5,148 条科研数据处理任务，含指令、参考代码和来源许可字段。 | 按清单下载。 |
| **SciWalker** | 4 条相对论与引力算子示例，以及算子目录和题包的格式定义。 | 随仓库提供。 |
| **ODE-1000** | 1,000 条常微分方程题，含方程、初值和参考程序。 | 随仓库提供。 |
| **MatTools** | 49 道 Python 材料科学题，涉及 138 项待计算属性，含题面、预期属性和验证脚本。 | 核心题包随仓库提供，扩展资料见上游。 |
| **DS-1000** | 1,000 道数据处理题，含题面、参考实现和测试上下文。 | 压缩题集随仓库提供。 |
| **AtmosCoder-Bench** | 436 道大气科学基础题、67 道单条件变化题、1,730 道数值变体和 2,180 道改写变体。 | 从固定版本的上游仓库获取。 |
| **Imaging-101** | 57 个计算成像任务，含函数接口、参考模块、测试夹具和数值资产。 | 资产清单随仓库提供，任务与数据从固定版本的上游获取。 |

完整的文件路径、上游版本和许可见[基准目录](references/benchmarks/README.md)。

## 出题需求来源

[来源索引](data/queries/v0.1/README.md)记录 308 条出题需求对应的公开材料、版本定位与科学考点。

## 下载与校验

在仓库根目录运行，需要 Python 3.11 或更新版本。

```bash
python references/tools/fetch_data.py --scope all
python references/tools/fetch_data.py --scope all --check
```

下载器会复用本地通过校验的文件，缺少的文件按[固定版本清单](references/benchmarks/manifest.json)获取。只需要 SciCode 两个项目时用 `--scope core`，只需要 Verified v2.2 时用 `--scope v2.2`。
