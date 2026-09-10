# 等权谱矩与局部 hypermetric 障碍

[主报告](../../output/59-cross-connections.md) · [验证摘要](verification.json)

默认回放不访问网络，不调用优化器，不输入原 1718 项谱列表。需要同研究单元的 `hybrid-2026-09-11`、`route-conditioning-2026-09-10` 和 `route-reset-2026-09-10`，以及 NumPy、SciPy、SymPy。

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay_connections.py
uv run --no-project python atomic_trace_certificate.py
```

新环境可用同目录 `pyproject.toml` 配合 `uv run python replay_connections.py`。第二个命令只需 Python 标准库。

`atomic_trace_certificate.py` 核验无需特征多项式整性的短矛盾；`coprime_cycles.py` 核验 gcd 小型分类和完整三至五点临界图对照；`eight-point-table.json` 存储完整八点轨道的精确 PSD 与七点边缘数据；`eight-point-extension.json` 是有理边缘证书，不是线系构造或整数八点计数证书。

从头重建探索：

```sh
g++ -O3 -std=c++20 switching_orbits.cpp -o /tmp/equiangular-switching-orbits
/tmp/equiangular-switching-orbits 7 orbits7
/tmp/equiangular-switching-orbits 8 orbits8
OPENBLAS_NUM_THREADS=1 uv run --no-project python hypermetric_probe.py
OPENBLAS_NUM_THREADS=1 uv run --no-project python verify_extension.py
```

轨道程序还生成可丢弃的 `.i32` 全模式索引。`hypermetric_probe.py` 的有限系数盒仅用于发现；所有整数系数的八点范数一覆盖由主报告的 gcd 证明承担。`verify_extension.py` 默认只重建有理证书，`--integer-seconds <seconds>` 才启动额外整数规划；超时不证明不可行。

完整八点 SDP、九点枚举，以及覆盖所有三角计数的原子质量分支均未执行。`bounded-attempts.json` 保留本轮未完成的整数探测。
