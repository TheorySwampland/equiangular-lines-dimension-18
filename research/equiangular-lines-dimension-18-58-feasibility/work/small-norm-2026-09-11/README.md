# 小范数余因子的全局规则与回放

[阶段报告](../../output/58-small-norm.md) · [完整证明](proof.md) · [验证](verification.json) · [全局前沿](frontier-status.json)

标准库默认回放：

```sh
cd research/equiangular-lines-dimension-18-58-feasibility/work/small-norm-2026-09-11
uv run --no-project python replay.py
```

不联网、不调用优化器。消费同单元已冻结的 `../high-factor-frontier-2026-09-11/` 中五六次因子库和完整组合代码，输入哈希写入验证输出；高次库的完整生成证明按上一阶段继承。低次库由本目录 `low_exact.py` 每次从头生成，没有读取旧44475项列表。

可选独立导数树审查（NumPy、SymPy）：

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --extra audit python replay.py --with-derivative-audit
```

`arithmetic.py` 提供有理矩阵运算；`verify.py` 核验两条一般定理的有限算术；`controls.py` 用实际矩阵作独立正反控制；`norm2_control.py` 构造尚未满足共同矩阵条件的投影子模型；`low_exact.py` 和 `generate_low.py` 是两个不同的完整低次因子生成方法；`low_frontier.py` 给生成函数计数；`replay.py` 合并本轮验证和精确前沿更新。

`norm2-submodel.json` 不是58条线构造。其K是真实整数正定子空间的Gram，但搭配的Seidel符号矩阵不满足GK=16K；不宣称G半正定或满足目标谱。

`legacy-list-audit.json` 记录对历史低次列表的额外逐项审计。复做此审计可运行 `uv run --no-project python low_frontier.py --archive <domain58_le4.json>`；该旧9MB文件不是默认回放依赖。

`probe_auxiliary.py` 和 `norm_probe.py` 是有限探索，不承担证明。对数辅助函数的两个网格结果没有精确全轴证书；原网格大小和中止范围见 `bounded-attempts.json`。默认新回放不运行它们。全部数学推理尚未形式化为Lean；程序核验有限算术及已说明的覆盖，不替代一般证明。

仓库中的 `verification.json` 是精简发布摘要；完整逐组范数表、低次直方图、369行前沿和投影坐标可由 `replay.py` 重新生成，原始输出哈希在摘要中保存。`new-exclusions.json` 单列本轮追加的三个高层条目。完整冻结回放输出及较大的探索记录另保留在本次会话材料包中，不作为远端默认回放的输入。
