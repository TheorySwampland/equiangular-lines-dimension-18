# 范数二的重数范围：三类商与共同残量

[完整证明](proof.md) · [验证摘要](published-summary.json) · [独立审计](independent-audit.json) · [全局前沿](frontier-status.json)。

核心结论：P=t^mR、m≥1、|R(0)|=2时只能m∈{2,3,4,6}。新证明覆盖奇m只能为三，以及偶m≥10全排；m=8的排除沿用上一阶段。不是一般58不存在性证明，也不宣称四个端点可实现。

## 默认核验

```sh
uv run python replay.py
```

默认只使用Python标准库，重新生成全部有限表和实际二元/投影控制；不会把未请求的完整候选账本重建记作已执行。含SymPy的独立审计：

```sh
uv run --extra audit python replay.py --audit
```

默认回放生成完整的verification.json和replay-result.json；发布摘要published-summary.json是本次全部已执行检查的冻结记录，不能代替完整输入。

## 完整四层计数复验

本轮实际执行了上一轮完整回放，包括946个删除域；再检查307149个完整多项式的身份、条件命中和旧新排除交集。另一个不读取父多项式账本的因子生成函数独立核对65800项基本命中。

大体积原始账本和高因子库仍作为冻结附件 `equiangular-lines-58-global-consolidation-materials.zip` 保留，其路径与哈希见[ledger-input.json](ledger-input.json)。解压后将实际 `work/global-consolidation-2026-09-11/` 路径传入：

```sh
uv run --extra audit python replay.py --audit --ledger-directory <path-to-global-consolidation-work>
```

缺少该输入时，只能声称默认有限核验通过，不能声称此次运行重新完成全部层计数。附件包括生成算法、完整输入和历史证书，计数的穷尽性与继承定理边界见其原报告。本仓库不以摘要文件替代原始输入。

本目录代码不读未核验的浮点优化结果。所有计算在本地完成；未使用GitHub Actions。一般几何证明仍由proof.md与所列先前证明承担，未Lean形式化。执行计时与被停止的未优化计数尝试见[execution-record.json](execution-record.json)。
