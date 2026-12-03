# AutoSciCode 解题评测

这里的首答提示、模型请求、Docker 评分和汇总代码由 AutoSciCode 实现。题面、隐藏断言和数值目标采用 SciCode-Verified，HDF5 解码器取自其上游仓库。正式协议和数据版本见 [SciCode 参考项目](../references/scicode/README.md)。

## 运行

在仓库根目录执行。需要 Python 3.11+ 和 Docker。飞数配置由本地 `.env` 提供。

```bash
source .env
python references/fetch_data.py --scope v2.2
docker build -t autoscicode:cpu -f evaluation/Dockerfile evaluation
python evaluation/scicode.py --version v2.2 --problem 5 8 9 18 \
  --disable-thinking --out work/verified-v22-smoke
```

每次使用新的结果目录。脚本仅选择每个子问题都有可执行测试的主问题，记录提示、原始回复、候选代码和评分。飞数请求通过 `OPENAI_BASE_URL`、`OPENAI_MODEL` 和 `OPENAI_API_KEY` 读取配置。

## 2026-12-03 首答试测

4 个主问题，5 个子问题，每个子问题一次请求。模型为飞数 `deepseek-v4-flash`，开启题目科学背景，模型思考关闭，温度 0。前序子问题使用模型自己的实现。评分后没有向模型提供测试反馈，也不修订答案。

数据使用同一版的 SciCode-Verified v2 JSONL 和 HDF5。评分在 CPU Docker 中执行，单子题限时 180 秒。最初用同机旧项目的科学 Python 镜像发起评测，具体镜像标识在 [运行记录](../work/baseline_20261203/run.json)。本次使用仓库自己的首答提示及单环境执行，官方榜单另有固定提示和双环境评分口径。 [官方协议](https://github.com/flyingwagner/scicode-verified#evaluation-protocol)

| 主问题 | 子问题 | 通过测试数 | 模型返回标识 | 判分 |
|---|---|---:|---|---|
| 5 Lanczos | 5.1 | 3/3 | `deepseek-v4-flash` | 通过 |
| 8 Spatial filters III | 8.1 | 0/4 | `deepseek-v4-flash-0731` | 首项断言失败 |
| 9 Weighted Jacobi | 9.1 | 0/3 | `deepseek-v4-flash` | 首项断言失败 |
| 18 NURBS | 18.1 | 3/3 | `deepseek-v4-flash-0731` | 通过 |
| 18 NURBS | 18.2 | 3/3 | `deepseek-v4-flash` | 通过 |

子问题 **3/5**，主问题全过 **2/4**，全部取得评分。断言失败时评分在该测试停止，表中 0 表示首项未过。选题覆盖单子题和前序代码累计两条执行路径，结果用于小样本基线和流程检查。一次运行中出现两种返回标识，后续模型对比需要固定后端或分层统计。

用本仓库构建的 `autoscicode:cpu` 镜像离线重放同一批答卷，v2 和 v2.2 的 5 个判定均与首次一致。这个样本没有覆盖 v2.2 改动的子题。当前评分在 Docker 中将候选和测试放在同一 Python 进程，适用于首答模型基线。

[逐题输出与汇总](../work/baseline_20261203/summary.json) · [新镜像重放结果](../work/offline_regrade_cpu_20261203/summary.json)
