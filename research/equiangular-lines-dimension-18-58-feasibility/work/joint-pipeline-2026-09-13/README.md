# 一般谱—共同矩阵原型

58 active；59优化 pending。先读 [proof.md](proof.md) 和 [../../output/58-joint-pipeline.md](../../output/58-joint-pipeline.md)。没有58构造或一般不存在性证明。

本地复核（Python、NumPy、SymPy、g++；不使用Actions）：

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python verify.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python pipeline.py --out run --nodes 300000 --seconds 2 --pivots 440
```

本轮环境Python3.13.5、NumPy2.3.5、SymPy1.14.0。缺依赖时可用 `uv run --no-project --with numpy==2.3.5 --with sympy==1.14.0 python verify.py`。g++必须另外可用。

`verify.py` 从数学输入重建控制，核对五个被复用源文件的Git blob SHA。`pipeline.py` 从根生成一般谱前沿，重建C12所有锚轨道与平方类图，再运行第0轨道平方类1的完整440基叶；其他平方类及一般基前缀保留OPEN。任何节点/时间/整数规模限制都不是排除证书。

`spectrum.py` 保留重根和未完成前缀，复用旧不可约生成器的精确区间代码。`common_matrix.py` 保留全部符号、PSD、秩与真实残余方向。`decision_joint.cpp` 复用旧团搜索骨架，新增精确能量剪枝，实际触发数为零。`probe_cycle.py` 保存完整锚点轨道生成入口。

恢复已发布谱前沿前，应复制检查点到另一个路径以保留原始记录：

```sh
uv run --no-project python spectrum.py --state <checkpoint-copy.json> --nodes 10000 --seconds 60
```

`checkpoint.json` 保存实际46个基础矩叶子与91个未完成前缀，不能把前者当作完整谱表。`result.json` 是精简执行摘要，包含全部一般基前缀和440叶中的开放编号；不作为默认回放的数学输入。完整逐图结果、两个初始失败探针和执行日志随会话材料包交付，较大图缓存与编译二进制可再生成。默认回放不依赖这些会话附件。

`verify.py` 的验收覆盖六个完整小谱域、已知57线构型、99点终局、实际C12分支、三份新生成满秩邻域和小图/能量谓词对照；不冒充整个研究单元的独立复核。秒数仅记录本次环境，有限终止不意味着全域资源可行。
