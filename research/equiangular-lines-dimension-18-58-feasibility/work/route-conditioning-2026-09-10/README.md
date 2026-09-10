# 固定三角计数的继续研究

主报告：[59-conditioning.md](../../output/59-conditioning.md)。本次证书证明指定松弛在 N=59、T=18214 时仍可行，不是真实线系，也不是不存在性证明。

## 精确回放

基线为同单元 `../route-reset-2026-09-10/`，提交 `75bac2af05c3e632632ab0245ffd1b0fa8c5d2e6`。回放先核对基线的八份发布哈希，再验证新材料。

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay_conditioning.py
```

该命令不运行优化器、不访问网络。环境依赖与原单元一致：Python 3.13.5、NumPy 2.3.5、SciPy 1.17.0、SymPy 1.14.0。新建环境可使用同目录 `pyproject.toml` 和 `uv run python replay_conditioning.py` 安装依赖。

`final-witness.json` 是唯一最终证书；另外两份证书保留用于证明新增约束确实更强。`condition_exact.py` 精确强制固定 T、一致性和三角—四点局部化等式；正定性由 Fraction LDL 重验。`mixed_tensor4.py`、`symmetric_tensor6.py`、`frame_localizing.py` 分别生成三个新增类型的几何条件。

## 数值探索与未完成事项

`condition_probe.py` 的对数行列式障碍法仅生成候选。浮点面缩减、Newton 终止和 `stationary_gap_estimate_not_certificate` 都不是不可行性证书。

先运行 `build_cache.py`。再运行相应核脚本生成本地缓存：

```sh
uv run --no-project python mixed_tensor4.py final-witness.json
uv run --no-project python symmetric_tensor6.py final-witness.json
uv run --no-project python condition_probe.py --T 18214 --mixed --sym6 --localize --out new-probe.json
uv run --no-project python condition_exact.py new-probe.json --out new-witness.json
```

四个 frame 局部化矩阵是生成候选后的附加精确检查；本轮没有把它们并入数值优化。

`integer_flag_probe.py` 只探索完整小构型总数为整数的线性约束，尚未加入半正定割。本轮 30 秒 MILP 未找到可验见证，也没有不可行性证书。`integer_flag_lattice.py` 是未完成的整数格原型，应在外部限时下运行；本轮 Smith 和 Hermite 尝试各在 45 秒时中止。详见 `bounded-attempts.json`。这些原型不参与任何已建立结论。

原始数值日志和中间矩阵另保留在本轮材料归档中；本目录的精确回放不依赖缓存或求解器日志。
