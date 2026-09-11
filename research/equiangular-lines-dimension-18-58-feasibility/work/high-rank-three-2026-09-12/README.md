# 范数三高重数：证明与回放

新定理：P=t^m R，m为偶数且m≥10时，|R(0)|≠3。合并旧m8和奇重数定理后，范数三只余m∈{1,2,4,6}。另同步旧范数二m3终局，范数二只余m∈{2,4,6}。这些不是完整候选清单，58一般存在性尚未判定。

[证明](proof.md) · [冻结验收摘要](verification-summary.json) · [全局前沿](frontier-status.json)。

默认有限回放不联网、不调用优化器、不读取旧谱列表，只使用Python标准库：

```sh
uv run --no-project python replay.py
```

独立环境坐标根系、符号消元和点对审计需要SymPy：

```sh
uv run python replay.py --audit
```

完整四层计数复验必须显式提供global-consolidation冻结账本目录：

```sh
uv run python replay.py --audit --ledger-directory <frozen-ledger-directory>
```

该目录包含input-ledger-sha256.json列明的四个gzip文件。原始账本保存于会话交付的global-consolidation/binary-residual材料包，本轮完整材料包也带有这些冻结输入。计数程序先复现最新远端high-rank-two的100164项余域，逐项合并旧m3终局和新规则，再独立恢复全部命中。它不重跑原不可约因子生成或全部历史删除证明；默认有限回放也不声称进行了全域计数。

verify.py使用Cartan反射生成表；audit.py从环境坐标重新选择简单根，不使用该反射轨道。m3_check.py冻结旧附件的真实24点核心、全部90个平衡交叉Gram及1536个有向外部标签。一般ADE分类和几何证明是明示依赖，并未Lean形式化。
