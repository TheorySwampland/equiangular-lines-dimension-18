# 五元负团的普遍强迫证书

[完整证明](proof.md) · [定理报告](../../output/58-five-clique.md)

默认回放从零恢复16个六点切换类、九个小矩阵和13个有理二次型。没有数值求解器、旧谱数据或外部研究单元代码依赖。

```sh
uv run --no-project python replay.py
uv run --with sympy==1.14.0 --no-project python replay.py --audit
```

第二个命令的审计直接枚举有序六点标记，并用物理Gram求逆来重建全部208项；这是独立实现，不是另一套数学理论。默认输出 `verification.json`、`pillar-verification.json`，可选输出 `independent-audit.json`，总摘要为 `replay-summary.json`。

`certificate.json` 是冻结有理证书。其 `coefficients` 只供逐字比较；验证器自行重算，不能凭 `verified` 字段通过验收。两份 `pseudodata-*.json` 是九矩阵松弛的精确可行边界，不是实际线系。

`execution-record.json` 记录已执行的发现、简化、失败和验收范围。可选 `search.py` 仅提出数值候选，不负责证明，不保证重现冻结的同一证书；它的任何输出必须另外进行有理化和独立验收。

全局58仍未决定。新结论允许选择一个负五元核心，并给负五元子集总数至少39；它不强迫紧36子核心，不排除负六元核心。59优化继续pending。
