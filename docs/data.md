# 数据与来源

数据文件保存在本地 `data/`。[数据清单](../data/manifest.json)记录逐文件的上游来源、版本、字节数和 SHA-256。核查时可用 `sha256sum <文件路径>` 与清单对照。SciCode 数值目标 HDF5 和题目 JSONL 一起确定评测版本。

`python scripts/fetch_data.py --scope core` 可补齐原版和修订版。只跑新版试测可用 `--scope v2.2`，辅助数据一并下载可用 `--scope all`。加 `--check` 仅核验本地文件，加 `--hf-mirror` 可选择 Hugging Face 镜像。脚本校验哈希后才将下载文件放入数据目录。

## SciCode 和 SciCode-Verified

| 本地目录 | 内容 | 适用范围 |
|---|---|---|
| `data/scicode/` | `problems_dev.jsonl`、`problems_test.jsonl` 和 `test_data.h5` | 原版 SciCode 的 dev 和 test。原版仓库单独发布 HDF5，本机从公开镜像获取同一份文件。 |
| `data/scicode-verified/matched-original/` | Verified 作者冻结的原版 `problems_test.jsonl`，共 64 个主问题 | 与修订版做同题对照时使用，配 `data/scicode/test_data.h5`。原版 Hugging Face test JSONL 有 65 个主问题。 |
| `data/scicode-verified/v2/` | `problems_test.jsonl`、`test_data_cleaned.h5`、官方 `manifest.json` 和 `audit/` | 与已有 v2 试测使用同一版数据。`audit/` 包含上游缺陷记录和子题标签，供校准。 |
| `data/scicode-verified/v2.2/` | v2.2 的 `problems_test.jsonl`、`test_data_cleaned.h5` 和官方 `manifest.json` | v2.1 改动 62.5 的一致性检查，v2.2 另更新 55.4 的数值目标和对应检查。 |

原版文件和评分协议见 [SciCode 官方仓库](https://github.com/scicode-bench/SciCode) 和 [题面数据](https://huggingface.co/datasets/SciCode1/SciCode)。配对原版、修订版发布和协议见 [SciCode-Verified 官方仓库](https://github.com/flyingwagner/scicode-verified) 和 [官方数据集](https://huggingface.co/datasets/shhu2001/SciCode-Verified)。

做配对校准时，以同一子题编号连接原版和修订版。Verified 官方主任务含 64 个主问题、287 个计分子题。13.6、62.1 和 76.3 的官方固定函数属于前序上下文。题目数据中的 `ground_truth_code`、`test_cases` 和 HDF5 目标值仅用于执行和证据核对，公开提示从题面与接口字段构造。

## 辅助研究资料

| 本地目录 | 已保存的公开资料 | 用途 |
|---|---|---|
| `data/scicodepile/runnable-reviewed/` | SciCodePile 可执行人工审查集的 200 条发布记录，包含任务、参考代码、setup 和测试 | 可用于考察函数型测试和执行环境。来源见 [官方数据](https://huggingface.co/datasets/SciCodePile/SciCode-Runnable-Benchmark-Reviewed)。 |
| `data/autosdt/` | 公开的带许可证标注文件，共 5,148 条 | 提供研究任务与代码实例。论文中的 AutoSDT-5K 总量为 5,404 条。来源见 [数据集](https://huggingface.co/datasets/osunlp/AutoSDT-5K) 和 [作者代码](https://github.com/OSU-NLP-Group/AutoSDT)。 |
| `data/sciwalker/` | SciWalker 的算子目录示例、算子目录 Schema、SciCode 格式 Schema 和许可证 | 提供格式和算子示例。作者仓库给出了生成和导出流程。来源见 [SciWalker](https://github.com/lichenx1/SciWalker)。 |

BenchEvolver 的 SciCode 配置和种子适配器公开，可参照其任务变异流程。作者链接的公开数据为 LiveCodeBench-Plus，本仓库的数据清单只记录科学部分的代码来源。参见 [BenchEvolver 代码](https://github.com/thu-wyz/BenchEvolver) 和 [发布数据](https://huggingface.co/BenchEvolver/livecodebench-plus)。
