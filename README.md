# AutoSciCode

按科研需求生成科学编程题包。当前已整理参考项目，并跑通 SciCode-Verified 的首答解题基线。

| 入口 | 内容 |
|---|---|
| [参考项目](references/README.md) | 精读顺序、相关论文和公开数据 |
| [SciCode / SciCode-Verified](references/scicode/README.md) | 两个上游项目的论文、数据、版本和代码来源 |
| [本仓库评测](evaluation/README.md) | AutoSciCode 自己写的首答评测脚本、运行命令和试测结果 |

## 克隆后下载数据

在仓库根目录运行。下载只需 Python 3.11+，数据会放到各参考项目的 `data/` 下。

```bash
# 跑 SciCode-Verified 首答基线所需的数据，约 1.11 GB
python references/fetch_data.py --scope v2.2

# 下载清单中的全部数据，约 3.33 GB，含原版 SciCode 和其他参考数据
python references/fetch_data.py --scope all
```

只整理 SciCode 原版和 Verified 两版时，用 `--scope core`。需要镜像时，在命令末尾加 `--hf-mirror`。单个文件失败时，脚本会报告路径并继续处理其余文件，重试会复用校验通过的本地文件。加 `--check` 只离线核对文件是否齐全、字节数和 SHA-256 是否与清单一致。 [下载脚本](references/fetch_data.py) · [数据清单](references/manifest.json)

模型接口配置和运行方式见[评测说明](evaluation/README.md)。
