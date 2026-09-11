# 跨维校准与余维一完成

入口为 [proof.md](proof.md)。一般58尚未解决；48线核心的上界只针对明确的固定核心。

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay.py
```

默认仅需Python标准库。已安装NumPy和SymPy的环境可执行独立审计：

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay.py --audit
```

新环境可运行 `uv run python replay.py --audit`，由同目录pyproject安装所需版本。只在首次安装时需要网络，数学回放不联网。

* `transfer.py`：真实36/40/48/57线控制、两点界、84投影与72个余维一位置、显式九着色、十六维固定基完整完成。
* `capacity.py`：三个普遍模板的全部核心空间平坦，及通过全部列明标量约束的整数类型计数。这些计数不是线系。
* `audit.py`：独立逆矩阵、自然二进制枚举、直接72坐标式、按子集枚举平坦和符号推导复验。
* `replay.py`：统一执行并生成 `verification.json`；不指定 `--audit` 时不会声称已运行独立审计。

依赖前一目录 `route-review-2026-09-12/` 中的 `construction.py`、`exact.py`、`completion.py`。它们的SHA256保留于验证摘要；材料包包含这些依赖，不需大账本或旧谱列表。候选生成时的浮点优化不承担证明，只用于提出整数计数；默认回放仅验收冻结计数。

十七维1316点图的限时搜索没有完成，不是证明；默认不执行该耗时探测。新增全局谱排除数为零，旧候选账本不变。旧归一化笔误的显式勘误见proof第一节。

仓库中的 `verification.json` 是发布摘要，完整原始输出在材料包的 `verification-full.json`；运行回放会在前一文件写出完整结果。
