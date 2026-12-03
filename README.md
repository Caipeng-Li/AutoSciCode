# AutoSciCode

从科研需求生成可验证的编程题包。题包目标包括题面与函数接口、参考实现、可执行测试和评分依据。仓库独立维护，SciCode 与 SciCode-Verified 是首批参考和校准数据。

## 当前入口

| 内容 | 文件 |
|---|---|
| 精读顺序、推荐章节、与本项目的关系 | [阅读清单](docs/reading.md) |
| 本地论文与原文链接 | [论文 PDF 索引](papers/README.md) |
| 原版、修订版、附加数据及复现来源 | [数据说明](docs/data.md)、[校验清单](data/manifest.json) |
| 首答解题基线和逐题结果 | [基线记录](docs/baseline.md) |

本轮完成数据落库与首答评分。按科研需求生成题包及评测生成质量是后续工作。SciCode-Verified 的分数用于了解现有题的解题表现和核对评分流程。

## 运行小样本解题基线

需要 Python 3.11+、Docker、一个 OpenAI 兼容模型端点。数据路径和版本见 [数据说明](docs/data.md)。在当前工作树已有数据，本地原始数据、PDF 和运行产物不随 Git 复制。

```bash
python scripts/fetch_data.py --scope v2.2
docker build -t autoscicode:cpu -f benchmark/Dockerfile benchmark
python benchmark/scicode.py --version v2.2 --problem 5 8 9 18 \
  --out work/verified-v22-smoke
```

模型配置由环境变量 `OPENAI_BASE_URL`、`OPENAI_MODEL`、`OPENAI_API_KEY` 提供。端点支持 DeepSeek 的 `thinking.type` 时，可以增加 `--disable-thinking`。每次使用一个新的输出目录，保留提示词、响应流、候选代码、逐题判分和数据版本。网络、评分资源或执行环境未决单列。主问题需所有子问题通过。当前脚本选择每个子问题均有可执行测试的主问题。

[上游 SciCode](https://github.com/scicode-bench/SciCode) · [上游 SciCode-Verified](https://github.com/flyingwagner/scicode-verified)
