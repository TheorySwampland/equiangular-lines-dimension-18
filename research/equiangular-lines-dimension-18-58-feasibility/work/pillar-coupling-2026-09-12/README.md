# 六元柱耦合：旧会话成果同步

[proof.md](proof.md)、`verify.py`、`audit.py`和`replay.py`按此前pillar-coupling附件的原字节补入。此次同步由[核心交换阶段](../../output/58-core-exchange.md)记录，不重复算作新数学发现。远端pillar-synthesis文件保持不变。

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay.py --audit
```

默认有限核验仅需标准库；独立审计需NumPy、SymPy，并读取同单元route-review的`construction.py`与`exact.py`。不读完整谱列表。输出分别记录有限检查和独立审计，非Lean形式化。

这证明的是含负六元核心的58线必要条件V≤356与耦合间隙，不是一般58不存在。与共同柱容量合并后得2522个无序必要大小向量，其共同矩阵实现仍未解决。
