# 联合柱约束与能力边界

[完整证明](proof.md) · [阶段报告](../../output/58-pillar-synthesis.md)。58 active，59优化 pending。

## 精确回放

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay.py --audit
```

默认只需Python标准库；`--audit`需要SymPy，也可用 `uv run --group audit python replay.py --audit` 安装依赖。不要使用Python的 `-O` 选项；断言承担证书验收。

默认从零枚举无序计数、模三边界、九点禁型，重建30个七点矩阵并验证有理伪数据。`base-six-counts.json`与完整回放摘要是生成物，不是证明输入。七点伪数据不是实际线系，也未通过本轮所有其他条件。

`audit.py`按大小重数而非十元前缀独立生成计数，用另一算术库求逆、算有限域秩和九点Gram；`seven_audit.py`遍历272160个七点有序标记，另算物理投影，比较336636个系数。

冻结的三个旧源码由Git blob身份核对。它们来自本单元 `five-clique-2026-09-12/model.py` 及 `route-review-2026-09-12/{construction,exact}.py`。默认回放不读完整谱、旧删除证书或巨大账本。

## 执行边界

完整数学证明见proof.md。旧59定理只用于零例外补线推论，本轮未重跑其谱排除，也不恢复59优化。其余联合柱容量、六元平方和与九点禁型不使用旧59定理。

探索记录在 `execution-record.json`。数值七点候选已经被独立有理回放替代；八点与部分固定例外模型未完成者没有排除含义。原始探索源码与日志随完整材料包保存于同单元的 `work/pillar-kernel-2026-09-12/` 和 `execution-log/`，不是默认核验依赖。没有一般58构造或整个最大负团五/六分支的排除。
