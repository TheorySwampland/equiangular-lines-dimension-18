# 完整基础谱覆盖与共同矩阵接口

58 active；59证明优化 pending。先读 [proof.md](proof.md)；464205项是完整基础矩谱域，不是实际58构型或已通过全部历史筛选的余谱。

## 重放

在本目录运行，需要 Python、NumPy、SymPy、g++及Boost头文件。`uv` 使用当前环境；必要时以 `uv run --no-project --with numpy==2.3.5 --with sympy==1.14.0 python ...` 安装两个 Python 依赖。

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay.py --out <empty-replay-directory>
uv run --no-project python low_audit.py <replay-directory>/results.json <empty-low-audit-directory>
uv run --no-project python acceptance_audit.py <replay-directory> <empty-acceptance-directory>
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python spectrum_interface.py <replay-directory>/assembly/polynomials.json.gz <empty-query-directory> ../route-review-2026-09-12
```

第一条从辅助函数、全部例外重数和一般余域根重新生成585个任务；每个任务必须完整结束。默认每任务600秒／十亿工作步，任何限额或交接未完成都令整体验收失败，不作数学排除。资源参数可用 `--seconds`、`--nodes`、`--workers` 修改；秒数和有限终止均不承诺一般矩阵问题的资源可行性。

原型复用的三个已入库57线控制文件有 Git blob 校验。代码不需要前几轮未入库谱附件或其缓存。若旧附件恰在相邻目录，`assemble.py` 只额外比较旧输出的包含关系；这一诊断不是新覆盖的输入，也不影响完整表。

## 文件

`auxiliary.py/json` 重算22个临界区间及7/4界；`global_cover.py` 生成14因子的完整重数分解；`support.py`、`evaluation.py`、`templates.py`、`domain_templates.py` 给精确必要剪枝；`residual.cpp` 处理全实根、重根和未决交接；`polynomial.py` 提供独立有理交接；`assemble.py` 生成完整表。`replay.py` 重新生成计划并拒绝缺项。

`audit_polynomials.cpp` 使用 Hermite 矩阵和首一长除独立核验全部输出余因子。`low_catalog.py/low_audit.py` 从有界系数盒独立恢复低次库及44475项基础层。`spectrum_interface.py` 在完整谱表上实施精确计数交错，并运行真实共同矩阵控制。

`certificate.json` 只含预期数量及哈希，用于末端比对，不指导搜索。完整表可由默认回放生成在 `<replay-directory>/assembly/polynomials.json.gz`；本次会话材料包另外提供冻结全表。默认覆盖证明会从头生成并比较原始JSON哈希。哈希本身不证明完整性。

本次重新回放的验收摘要在 `../spectral-sieve-2026-09-14/verification-summary.json`。585任务计划、逐任务统计、头部计数及完整表由默认回放重新产生；会话材料包保留本次记录。生成图、编译二进制与大型探索缓存不入库。尚未 Lean 形式化，没有使用子智能体或 Actions。
