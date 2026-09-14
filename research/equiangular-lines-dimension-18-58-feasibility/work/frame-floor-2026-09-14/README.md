# 框架谱下界与共同残量秩终局

先读[证明](proof.md)。结论为58阶框架F≥8I、0/±1配对的单位法向量至少支撑九条线，以及一个明确(2,1)三例外核心的条件秩上界。三个最小三例外根仍OPEN，没有一般58结论。

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay.py --out <empty-output-directory>
```

依赖NumPy、SymPy及同单元既有 `route-review-2026-09-12/` 的三个真实57控制文件。缺依赖时可使用 `uv run --no-project --with numpy --with sympy python replay.py --out <empty-output-directory>`。不调用优化器、C++、网络或Actions。

可选的全基础谱表交叉对照：

```sh
uv run --no-project python replay.py --out <another-empty-directory> --table <basic-polynomials.json.gz>
```

这不重跑全域585个任务；默认端点覆盖独立从15个根前缀生成。时间只作为本环境的实际记录，不代表全域工期。`verification.json`为输出摘要，不是证明输入。

`spectrum.py`保留重根并精确界定下一级整数系数；`geometry.py`同时提供自然二进制／SymPy和Fraction／Gray两套签名重建；`audit.py`提供独立Hermite系数盒及真实构型控制。`rank-example.json`的明确Gram是条件矩阵终局的输入，其发现路径不承担全局强迫。

`exploration-summary.json`记录三例外有界试算与匹配预算对照。它们全根OPEN，不能当作无未完成分支的不存在性证明。详细中间试算、失败和开放树保存在本轮会话研究材料，不作为本目录的默认数学输入。
