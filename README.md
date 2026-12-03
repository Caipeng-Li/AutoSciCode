# AutoSciCode

按科研需求生成科学编程题包。当前已整理参考项目，并跑通 SciCode-Verified 的首答解题基线。

| 入口 | 内容 |
|---|---|
| [参考项目](references/README.md) | 精读顺序、相关论文和公开数据 |
| [SciCode / SciCode-Verified](references/scicode/README.md) | 两个上游项目的论文、数据、版本和代码来源 |
| [本仓库评测](evaluation/README.md) | AutoSciCode 自己写的首答评测脚本、运行命令和试测结果 |

飞数接口已配置在本机忽略的 `.env`，从仓库根目录执行 `source .env` 即可加载。答卷和逐题评分保存在本机 `work/`。
