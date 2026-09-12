# 独立回放入口

58 active；59优化pending。先读[完整证明](proof.md)。

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project replay.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --with sympy --no-project replay.py --audit
```

默认数学回放仅需Python标准库；可选独立审计需要SymPy。replay.py先按SHA-256校验并拼接data/的四段gzip，恢复witness.json，再恢复count-mixture.json。它们与lattice-transform.json是数学输入；验收摘要不是输入。分段只为可靠传输，不改变证书内容。

默认程序从头重建类型、点对域、矩阵与全部有限／无限检查；独立审计只有显式指定--audit才执行。完整发现程序与中途失败日志随本轮会话研究材料包归档；仓库回放不依赖数值求解器或探索缓存。

禁止将概率见证或条件性核心上界表述为一般58的存在性决定。一般证明未Lean形式化，无子智能体或Actions。
