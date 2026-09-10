# 独立联合矩路线：精确回放

所有证书均是指定松弛的伪矩可行见证，不是真实线系。`joint4` 精确通过 133 个 PSD 矩阵、279502 条整数计数不等式，故本次实际实现的松弛不能排除 N=59。

## 回放

依赖 NumPy、SciPy、SymPy。已有依赖的环境运行：

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay.py
```

新环境可使用 `uv run python replay.py`，由本目录 `pyproject.toml` 安装固定版本。精确回放不调用优化器、不访问网络；首次依赖安装除外。输出 `verification.json`。

## 文件

* `witnesses.json`：三份冻结有理数见证；`local`、`joint2`、`joint4` 对应报告中的三个阶段。
* `local_moment_probe.py`：数值探测及独立符号轨道生成。`--global-level none/triangle/tensor2/tensor4` 选择强化；浮点结果仅供探索。
* `verify_local_moment_witness.py`：精确矩阵及整数条件检查；从数值结果重建有理数仅强制基础等式，不自动保证额外固定三角计数等式。
* `global_triangle_probe.py`、`global_tensor_probe.py`、`global_harmonic4_probe.py`：三个明确的跨锚点约束块。
* `independent_control.py`：全部小阶置换、环境空间四阶张量和两种实际七点配置的独立对照。
* `replay.py`：对冻结数据的全链回放。
* `fixed_triangle_probe_incomplete.json`：唯一固定三角计数探测的中止记录；没有可行性结论。

探测程序的 `order` 仅在本轮验证的 6、7 点范围使用；大于 7 会涉及奇异锚点和更大的模式空间，需要另行实现与审查。当前不是完整 Lasserre 第三层。
