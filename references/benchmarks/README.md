# 基准文件与来源

[论文索引](../papers/README.md)对应各题集的论文。还可按学科查看[题源调研](../notes/DOMAIN_BENCHMARK_SURVEY_20261207.md)。

| 基准 | 随仓库提供 | 上游与许可 |
|---|---|---|
| [SciCode / Verified](scicode/README.md) | 原版、配对原版、Verified v2 和 v2.2 的题面及版本记录。HDF5 数值目标用下载清单补齐。 | [SciCode Apache-2.0 数据卡](https://huggingface.co/datasets/SciCode1/SciCode) · [Verified Apache-2.0 数据卡](https://huggingface.co/datasets/shhu2001/SciCode-Verified) |
| **SciCodePile Reviewed** | [200 条审核记录](scicodepile/data/runnable-reviewed/alignment_humaneval_runnable_benchmark_reviewed_primary.jsonl)。 | [上游数据卡](https://huggingface.co/datasets/SciCodePile/SciCode-Runnable-Benchmark-Reviewed) · [Apache-2.0 许可证](scicodepile/LICENSE) |
| **MMSciCode** | 清单记录完整的 624 题索引及 3 个 Python 样本的选定文件。 | [官方下载与使用说明](https://github.com/MMSciCode/MMSciCode#-dataset) |
| **AutoCodeBench V2** | [2026-02-17 版 JSONL](autocodebench/data/autocodebench-v2-260217.jsonl)。 | [固定数据版本](https://huggingface.co/datasets/tencent/AutoCodeBenchmark/tree/6f8dedb0000a20405c894062ed65d5e26ceb3afc) · [腾讯 CC BY-SA 4.0 许可证](autocodebench/LICENSE) |
| **AutoSDT-5K** | 清单记录带逐条来源许可字段的 JSON。 | [官方数据卡](https://huggingface.co/datasets/osunlp/AutoSDT-5K) |
| **SciWalker** | [4 条算子示例与格式定义](sciwalker/data/) | [官方固定版本](https://github.com/lichenx1/SciWalker/tree/72483782aa69abbc086bc5e065e9077d37fdfe8c) · [CC BY 4.0 许可证](sciwalker/data/LICENSE) |
| **ODE-1000** | [1,000 条常微分方程题](ode-1000/upstream/ODE-1000/ODE-1000.json)。 | [官方固定版本](https://github.com/SqueezeAILab/sciml-agent/tree/f5742c047bd68f810bf227276a6c7c6aaf69fee3/ODE-1000) · [MIT 许可证](ode-1000/upstream/LICENSE) |
| **MatTools** | [49 道材料科学题的原始题面、预期属性和验证脚本](mattools/upstream/src/question_segments/)。完整科学库、测试夹具与问答题从上游获取。 | [官方固定版本](https://github.com/Grenzlinie/MatTools/tree/1803a6abfe23a9da56c894076c59117873b758ff) · [Apache-2.0 许可证](mattools/upstream/LICENSE) |
| **DS-1000** | [1,000 道数据处理题的压缩 JSONL](ds-1000/upstream/data/ds1000.jsonl.gz)。上游提供执行入口。 | [官方固定版本](https://github.com/xlang-ai/DS-1000/tree/cddd24520f374c6cdf3497adf058467394f3cf0b) · [CC BY-SA 4.0 许可证](ds-1000/upstream/LICENSE) |
| **AtmosCoder-Bench** | 基础题、单条件变化题与其他变体见上游固定版本。 | [官方题集版本](https://github.com/acodercat/AtmosCoder-Bench/tree/e1f29ba5dc22ee5de22c88c26e365ff1a115f31e/benchmark) · [代码与数据的许可说明](https://github.com/acodercat/AtmosCoder-Bench/blob/e1f29ba5dc22ee5de22c88c26e365ff1a115f31e/README.md#license) |
| **Imaging-101** | [官方资产清单](imaging-101/upstream/assets_manifest.json)和[两个发布版本的校验差异](imaging-101/data/checksum-mismatch/SOURCE.json)。 | [官方任务版本](https://github.com/AI4ImagingLab/imaging-101-release/tree/a45c57f70bf1ce53d4d347bab35c3d1cc176d8c6/tasks) · [固定数据版本](https://huggingface.co/datasets/starpacker52/imaging-101/tree/a9de559b54849a25988a8a0d8a5e869063a5a7a3) |

Imaging-101 代码仓库与数据仓库的两份清单共列出 960 个资产，其中 957 个文件的已下载内容符合代码仓库清单。另有 3 个文件符合固定数据版本的 SHA-256，与代码仓库清单有差异。

## 下载清单

[固定版本清单](manifest.json)记录 SciCode、SciCodePile、MMSciCode、AutoCodeBench、AutoSDT 和 SciWalker 共 66 个文件的来源、字节数和 SHA-256，也提供 BenchEvolver 的上游适配器入口。其余项目按上表的固定版本获取。

```bash
python references/tools/fetch_data.py --scope all
python references/tools/fetch_data.py --scope all --check
```

已有文件会先经过完整性校验。将 `all` 换成 `core` 可只选择 SciCode 原版和 Verified 数据，也可用 `v2` 或 `v2.2` 只取 Verified 的一版。
