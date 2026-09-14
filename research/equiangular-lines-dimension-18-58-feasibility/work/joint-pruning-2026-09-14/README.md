# 十二圈分支的完整关闭

58一般存在性仍OPEN；59证明优化pending。[完整证明](proof.md)。本轮证明：十八维角1/5等角线配置若含负六元核心及某柱的C₁₂分量，则总数至多57；不再需要异柱三角。

默认从数学输入重建、全终局重算，不使用旧图或旧运行摘要作为证书：

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay.py
```

需要Python、NumPy、SymPy及g++。本轮版本为Python3.13.5、NumPy2.3.5、SymPy1.14.0。缺少Python依赖时可用 `uv run --no-project --with numpy==2.3.5 --with sympy==1.14.0 python replay.py`。不要使用Python的 `-O` 选项禁用验证断言。

`certificate.json`只提供锚代表、完整依赖顺序及候选色表的种子／哈希。`replay.py`重新生成99个平方类图，完成第0轨道全部440个满秩叶，再逐步验证十个反馈色表。任何限额或失败都会拒绝完整排除。`summary.json`是本轮实际执行摘要，不是回放输入。

独立算术审查与完整终局的附加审查源码直接保存在本目录，可分步执行：

```sh
uv run --no-project python geometry.py
uv run --no-project python audit_geometry.py
uv run --no-project python complete_family.py 0 1
uv run --no-project python audit_terminal.py
```

`geometry.py`复用既有精确矩阵接口的数学表达；`audit_geometry.py`采用Fraction求逆、Gray签名和直接整数残量积，重建全部99图。`audit_terminal.py`使用冻结的原C++程序重做全部440叶；两个C++实现属于同一算法家族。

`color_feedback.py`、`fixedpoint.py`、`finish_feedback.py`记录色表发现过程；正式重放直接按冻结证书重建，不需要重复随机搜索。`probe.py`与`triangle.cpp`是未作为最终证明使用的三角禁型试验，`isomorphism.py`是未成功的图同构试验，`positive_probe.py`是限额未决的57线阳性试探。它们不能替代正式入口。这些附加源码直接入库；完整发现记录在随会话交付的材料包中，图缓存与二进制可重新生成。

读取基线 `81ddee9aeada3ad9e2a564d77a5d6e94a8d97458`；复用源文件的Git blob SHA由正式程序验证。原59单元、ENTRY、AGENTS与旧数学源码不修改。计算不用Actions；没有Lean形式化或子智能体。一般谱前沿和其他几何分支见本单元STATUS及 `frontier.json`。
