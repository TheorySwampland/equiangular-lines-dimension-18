# 几何与短特征前缀的混合检验

主报告：[59-hybrid.md](../../output/59-hybrid.md)。本目录的冻结整数向量均是有限模型伪矩，不是 59 条线。

## 精确回放

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay_hybrid.py
```

依赖 NumPy、SciPy、SymPy，复用本研究单元上一轮的精确验证器；不读原 59 条研究单元的谱候选或删除表。`count-witnesses.json` 存储两个完整计数向量及其轨道编码。回放生成 `verification.json`。

`bernstein_certificate.py` 用标准库有理数单独检查短前缀空隙，不需要求根或优化。

```sh
uv run --no-project python bernstein_certificate.py
```

`odd_unit_obstruction.py` 给出有限盒搜索；`frame_support.py` 重建框架矩与支撑矩阵；`prefix_interlacing.py` 可重建 T=18214 的短前缀列表。完整列表是生成物，冻结范围与哈希见 `prefix-summary.json`；不是完整谱枚举。

```sh
uv run --no-project python prefix_interlacing.py --T 18214 --stop 6
uv run --no-project python odd_unit_obstruction.py
```

## 候选生成

数值提议不承担证明。`hybrid_probe.py` 使用同单元上一轮的模型缓存；缺少缓存时先在 `../route-conditioning-2026-09-10/` 运行 `build_cache.py`，并按该目录说明生成 mixed4、sym6 缓存。随后：

```sh
uv run --no-project python hybrid_probe.py
uv run --no-project python reconstruct_hybrid.py
uv run --no-project python prepare_counts.py --variant hybrid --stage model
uv run --no-project python hybrid_count_lattice.py
uv run --no-project python prepare_counts.py --variant hybrid --stage weighted
uv run --no-project python hybrid_metric_round.py
```

原 139 矩阵整数层的提议用 `--variant base`，对应 `count_lattice_probe.py` 和 `metric_round.py`。缓存均可丢弃，不是证书。重新优化未必逐字节产生冻结见证；必须重新进行全等式及 PSD 精确核验，不能仅比较数值目标。

基线审查见 `baseline-audit.json`。完整探索日志和中途失败见证在本次研究材料包中保留；本目录默认回放只依赖冻结计数和源代码。
