# k=11：边界根与网络消元

主结果：[完整排除证明](proof-k11.md)。方法：[Kron 短证明](proof-kron.md)。本目录只关闭固定整数父谱 `(-5)^40,7^3,9,11^6,13^8` 的整个 k=11 参数。

## 重建与独立复核

在本目录运行：

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run python replay.py
```

依赖 NumPy、SymPy；版本固定在 `pyproject.toml`。已有依赖时可使用 `uv run --no-project python replay.py`。回放在当前目录重建全部中间数据，并依次执行四个拓扑和一个最终复核阶段；不访问网络、不使用 GitHub Actions，不读取原1718谱列表。首次依赖安装除外。上一阶段的 `verify_cycle_extension.py` 和 `verify_foundation.py` 是只读代码依赖。

`probe_boundary.py`、`probe_axes.py`、`probe_geometry.py`、`probe_external.py` 是发现/生成路径，全部使用精确条件。`verify_k11.py` 以不同的根 Gram 盒、轴多重集枚举、全部符号掩码和反向主基重新检查，逐项比较完整集合和范数分布。中间大 JSON 默认不提交；`replay.py` 可从代码重建，当前会话材料包也保存其完整输出。

`core-certificate.json` 保存25个核心代表供直接阅读；它不单独承担覆盖性。`summary.json` 保存此次已完成分阶段复核的摘要。`baseline-audit.json` 绑定冻结基线代码，`bounded-attempts.json` 记录此前中止的单次调用，不能把中止当成不可行。

单独核验短网络证书只需标准库：

```sh
uv run --no-project python kron_short_certificate.py
```

`placement_filter.py` 将同一间距引理施加到剩余参数。k=9 的241→60只是 B 位置轨道数，不是全配置数。

## 结果边界

k=11 全部排除；当前父谱仍有 k=1,3,5,7,9。原24个整数父谱存留数不变。一般58条存在性没有判定；59优化继续 pending。
