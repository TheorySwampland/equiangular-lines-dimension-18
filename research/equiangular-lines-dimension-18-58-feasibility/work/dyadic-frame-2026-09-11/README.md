# 58 条整数投影谱的继续研究

本目录保存两个整数父谱的完整排除：

* `(-5)^40,9^8,11^3,13^5,15^2`（原整数谱 ID4）。
* `(-5)^40,7^2,9^4,11^3,13^9`（原整数谱 ID18）。

主证明见 `proof.md`，有限范围核验见 `verify.py`。58 保持 active，59 优化保持 pending。有限算术程序不代替书面的格论、根系和秩论证，也不构成一般 58 条不存在性的证明。

```sh
uv run --no-project python verify.py
```

默认核验仅依赖 Python 标准库；不允许用 `-O` 关闭断言。

## 继承基线与合并回放

`baseline.py` 从整数根的根和一、平方和二十一重新生成 28 个整数谱基础候选，并恢复旧 ID5、6、12、27 排除所需的删除类型。`prior-proof-6.md` 和 `prior-proof-27.md` 保存原数学论证，验证链接已适配本目录；较大完整筛选档案不再是这份短回放的依赖。

```sh
uv run python replay_all.py
```

合并回放需要 SymPy（仅旧 ID27 的几何表使用），并调用相邻 `frame-parity-2026-09-11/` 中的 ID20 自足验证器。它生成 `combined-verification.json`。所有正式排除仍依赖相应书面证明的一般格论和秩论证，计数见证不是线系构造。

## 独立有限审计

`independent_audit.py` 不导入主验证器，以 SymPy 行列式、正定性及完整变号置换轨道，重新核对全部 343 个 Gram 三元组，再检查三个奇素数障碍的全部 40 个非零核向量。输出 `independent-audit.json`。

```sh
uv run python independent_audit.py
```
