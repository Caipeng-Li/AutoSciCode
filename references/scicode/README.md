# SciCode 与 SciCode-Verified

SciCode 是科学家整理的 Python 科研解题基准，使用有依赖关系的主问题与子问题、参考实现和可执行测试。SciCode-Verified 审核其测试集并修正题面、参考数值和判分缺陷。两者是 AutoSciCode 的题包结构参照和评测校准数据。当前 [AutoSciCode 首答解题基线](../../evaluation/README.md) 在 SciCode-Verified 已有题目上运行。

## 数据版本

| 本地目录 | 内容与用途 |
|---|---|
| [原版](data/original/) | 原版 `problems_dev.jsonl`、`problems_test.jsonl` 和 `test_data.h5`。dev 含 15 个主问题、50 个子问题，test 含 65 个主问题、288 个子问题。数值目标由公开镜像传输，MD5 与上游原版目标一致。 |
| [配对原版](data/verified/matched-original/) | SciCode-Verified 作者冻结的 64 个原版测试主问题。与修订版逐题对照时，按子题编号配对并使用原版 `test_data.h5`。 |
| [Verified v2](data/verified/v2/) | 论文复评对应版本，包含题面 JSONL、修订后的 HDF5、官方 manifest 和缺陷记录。本仓库的首次模型试测使用这版。 |
| [Verified v2.2](data/verified/v2.2/) | 包含匹配的题面 JSONL、HDF5 和官方 manifest。v2.1 改动 62.5 的一致性检查，v2.2 又更新 55.4 的数值目标和对应检查。 |

Verified 的正式评测集含 64 个主问题和 287 个计分子问题。13.6、62.1 和 76.3 的官方固定函数只作为后续步骤的上下文。复现时将数据版本、题面 JSONL、HDF5 和依赖环境一并记录。使用公开题调试评测后，应另用新题检验泛化。[SciCode 官方仓库](https://github.com/scicode-bench/SciCode) · [SciCode 数据](https://huggingface.co/datasets/SciCode1/SciCode) · [SciCode-Verified 官方仓库](https://github.com/flyingwagner/scicode-verified) · [Verified 版本化数据](https://huggingface.co/datasets/shhu2001/SciCode-Verified)

[本仓库资料清单](../manifest.json)记录逐文件来源、版本、字节数和 SHA-256。原版题面从 SciCode 的固定历史提交下载。该提交的 `problems_all.jsonl` 对应 Hugging Face 的 `problems_test.jsonl`，两处文件的 SHA-256 一致。本地沿用 `problems_test.jsonl`。在仓库根目录运行 `python references/fetch_data.py --scope core` 补齐两套数据。可用 `--scope v2` 或 `--scope v2.2` 只获取一版，`--check` 仅校验本地文件，`--hf-mirror` 选用 Hugging Face 镜像。[SciCode 历史数据目录](https://github.com/scicode-bench/SciCode/tree/69a8cfc829fe8788a426ce8b5de6292366dce7ef/eval/data)

## 评分来源

上游提供题面、断言、HDF5 目标和部分前序固定函数。[随附的解析代码](upstream/)来自 SciCode-Verified 提交 `0b40bd4a3a8a7820cd7eac68f1dbee590bac69b4`，用于解码 HDF5 数组、元组和稀疏矩阵，随附 Apache-2.0 许可证。使用数据时请同时引用 SciCode 和 SciCode-Verified。[上游解析器](https://github.com/flyingwagner/scicode-verified/blob/0b40bd4a3a8a7820cd7eac68f1dbee590bac69b4/eval_clean/vendor/scicode/parse/parse.py)

AutoSciCode 自写首答提示、模型调用、结果记录和 CPU Docker 执行封装。提示使用公开的背景、题面、接口和前序作答，数据中的 `ground_truth_code`、`test_cases` 及 HDF5 目标只用于评分或核对。当前小样本基线使用单环境评分，Verified 官方协议使用固定提示和两种依赖环境择一通过。运行命令及实际成绩见 [本仓库评测记录](../../evaluation/README.md)。[Verified 官方评分协议](https://github.com/flyingwagner/scicode-verified#evaluation-protocol)

## 论文

| 论文 | 本地 PDF | 原文 |
|---|---|---|
| SciCode | [NeurIPS 正式版](papers/SciCode_NeurIPS2024.pdf) · [预印本](papers/SciCode_2407.13168.pdf) | [NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/file/36850592258c8c41cecdaa3dea5ff7de-Paper-Datasets_and_Benchmarks_Track.pdf) · [arXiv](https://arxiv.org/abs/2407.13168) |
| SciCode-Verified | [PDF](papers/SciCode-Verified_2608.04975.pdf) | [arXiv v1](https://arxiv.org/abs/2608.04975v1) |

论文与原始数据保存在本地，未随 Git 分发。
