# 六元柱共同核与十二圈—三角分支

58 active；59优化pending。先读[完整证明](proof.md)。

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run verify.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run audit.py
```

需要Python、NumPy、SymPy和g++。默认verify.py从头生成5775配对、33核心、全部位置图，核验静态着色并编译decision.cpp重新完整执行五个37团判定；达到任何时间或节点上限都令验证失败。audit.py在默认回放产生的verification.json上，独立恢复配对、签名与全部边，并检查小图；它不重复第二套大型团搜索。

额外字典诊断按顺序运行 `uv run probe.py`、`uv run triangle_pair.py`，恢复864列和6856种配对的结果。这些字典结果不是主定理回放的输入。cycle_triangle_completion.py中的main是历史有界探索入口，需要会话材料包内的原搜索实现；正式回放只使用verify.py，导入其中纯生成函数。

完整逐图结果、发现程序、中途失败与执行记录在本轮会话材料包；仓库保存数学源码和精简验收记录，默认程序不读旧图列表。不得把条件性结构排除写成一般58不存在，也不声称本上界可达。全部计算本地进行，无Actions或Lean形式化。
