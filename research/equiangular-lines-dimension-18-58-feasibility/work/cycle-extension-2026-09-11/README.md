# 十四点核心的精确回放

目标父谱：(-5)^40,7^3,9,11^6,13^8（旧编号 ID20）。

* [proof-axis.md](proof-axis.md)：重新恢复四型入口，证明秩三整数投影中的 D 方向必须正交；排除全部偶数 k。
* [proof-large-k.md](proof-large-k.md)：完整排除 k=13,15，以及 C14,k=11。
* [replay.py](replay.py)：独立重建所有有限范围，不读取前轮附件、完整谱列表或优化器输出。

运行：

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run python replay.py
```

已有依赖的环境可用 `uv run --no-project python replay.py`。不得使用 `-O`。默认回放仅依赖 NumPy、SymPy；不联网、不调用优化器（首次安装依赖除外）。生成 foundation-verification.json、cycle-verification.json、k11-verification.json、rank-gate-controls.json、verification.json。

`verify_cycle_extension.py` 若发现同目录存在发现阶段的 C++ 能量表，会额外交叉比较；没有这些表时仍独立穷尽所有证明范围。本目录远端载荷不依赖这些可选文件。发现阶段 C++ 程序与中间实验保留在本轮完整材料包中。

`verify_k11_C14.py` 的完整范围包括全部47种四点位置与55,110,132个平衡标签—位置对；不是抽样。`verify_rank_gate.py` 用24个精确秩边界、48个正反例控制低秩更新与列空间判据。

结果是固定父谱的参数排除。ID20仍未整谱排除；六个参数、至多23个粗参数—核心拓扑组合仍存留，不表示它们可实现。一般58存在性未决定，59优化仍为pending。
