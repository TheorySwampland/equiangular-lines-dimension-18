# 普遍小核心与精确完成：回放

主报告：[58-route-review.md](../../output/58-route-review.md)。58 active；59优化pending。没有一般58不存在性证明。

默认计算无需网络、优化器或旧谱档案，只用Python标准库：

```sh
uv run --no-project python replay.py
```

它从整数坐标重建已知57线、完整枚举131072个符号列并生成548点图、固定六个额外核心点后生成99点图，完整求最大团33，证明特定24核心最多扩到57条。核心索引和Gram在verification.json中。该核心不是已证的全局强迫核心。

同时验证三种普遍五线模板和负四团的模三格公式；一般全覆盖证明见proof.md。八类型残量格并非一般紧框架，实际57控制检查了这个差异。

可选独立算术及C++实现审计，需要NumPy、SymPy、g++：

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --with numpy --with sympy python audit.py
```

SymPy重算逆矩阵，NumPy以自然二进制顺序穷尽符号并逐边比较；C++重新完成同一最大团计算。两个团实现使用同一数学着色上界，不是两种独立理论。默认代码另与108个小图的全部子集穷举比较。

文件：exact.py为有理矩阵运算；construction.py为种子；completion.py为完整签名图和团算法；global_core.py为有限核心控制；replay.py和audit.py为验收。verification.json为一次实际完整运行，不是全局58完成证书。探索记录见execution-record.json，完整发现脚本及原始日志在会话材料包exploration/下。探索性中止不作为不可行证据。
