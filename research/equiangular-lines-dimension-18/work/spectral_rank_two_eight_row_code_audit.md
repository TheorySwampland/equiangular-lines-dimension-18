# 整数谱八三邻点分支的代码审查

状态：**通过。** 日期：2026-09-06。审查对象为 [精确程序](spectral_rank_two_eight_row.py) 与 [结果 JSON](spectral_rank_two_eight_row.json)，数学论证见 [主记录](spectral_rank_two_eight_row.md) 和 [数学审查](spectral_rank_two_eight_row_audit.md)。

本审查只读作者文件，没有导入、执行作者程序或调用其函数。独立实现通过 `uv run --no-project --offline python -` 运行，使用 Python 标准库、整数和 `Fraction`；有理数核验及哈希重算共用 0.005918 CPU 秒。没有联网、数值特征值计算或图搜索，也没有继续研究其余共同邻点数。

## 原始输入

从 `upper_integer_spectrum.json` 重新选取整数谱编号 8，并与 `spectral_rank_one.json` 的一般谱来源 36、唯一联合类及允许的零基删点索引交叉核对。按原多项式系数的降幂次序直接求值，得到

| 原删点索引 | \(P_{ii}=2q_i(2)\) | \(14(E_9)_{ii}=2q_i(-1)/3\) |
| ---: | ---: | ---: |
| 1 | 2 | \(2/3\) |
| 3 | 12 | 0 |
| 8 | 18 | 0 |
| 9 | 12 | 2 |
| 16 | 32 | \(8/3\) |

给定索引顺序 \((1,3,5,8,9,12,15,16)\) 的计数 \((26,14,0,2,10,0,0,7)\)，独立重算六个加权系数，结果为

\[
(59,59,-295,-127,140,56),
\]

与原始 `derivative_target` 全部相等。此项验证给定计数满足六条系数等式；计数的唯一性继承自此前顶谱投影与三共同邻点几何论证，不能单凭这六条相等重新声称唯一性。

扣除主文指定的 \(X\) 投影平方范数后，四个剩余坐标类型与 JSON 完全一致：54 点中恰有四个索引 16 点及十个索引 9 点的剩余 14 谱 Gram 对角为 2，其他点为零；对角总和为 28。

## 有限核验

独立实现用前三个计数确定第四个计数，枚举 \(0\le c_i\le6\)、\(\sum c_i=10\)。得到 206 个不同四元组，与容斥式 \(\binom{13}{3}-4\binom{6}{3}=206\) 一致。按 \(k=c_1+c_2=0,\ldots,10\) 的计数为

\[
(3,8,15,24,35,36,35,24,15,8,3).
\]

两种特殊点分组与全部四元组的组合给 412 条记录。独立重算每条记录的五组支撑大小、同组边数上界、平方迹上界、第一条迹界允许的整数边数及最终排除阶段，逐字段与 JSON 全量比对通过。第一阶段排除 306 条；剩余 106 条恰为特殊点同组且 \(k=4,5,6\)，允许边数仅为 14，随后全部被三个组指标核向量对应的秩界排除。

两条下界独立核对为

\[
2\cdot14^2+\frac{28^2}{11}=\frac{5096}{11},
\qquad
2\cdot14^2+\frac{28^2}{9}=\frac{4312}{9}.
\]

所有比较均为精确有理数或清分母后的整数比较。结果中的 `remaining_profile_count=0`、`t_three_branch_excluded=true`、`integer_spectrum_excluded=false` 及剩余共同邻点数 \([0,1,2]\) 与核验范围一致。

## 几何依赖

脚本依赖外部证明给出的坐标类型、唯一删点计数、五组化简、\(e=52,53\) 排除、\(W\) 的谱与组内度数、\(X\) 的真实谱空间性质及投影范数。十四点主块保留两个 14 特征值、边数饱和产生三个独立核向量，也属于主文的半正定几何论证。脚本中的对应断言和结果标志不能替代这些证明。

因此本审查确认的是：在这些数学前提下，精确数据、有限聚合覆盖及数值不等式均正确实现。206 与 412 是聚合标签计数，并非图轨道数；本程序不独立证明所有几何输入，也不排除整数父谱。

## 文件指纹

以下五个输入的 SHA256 均从当前原始字节重算，并与结果 JSON 的 `input_sha256` 完全一致。

| 输入文件 | SHA256 |
| --- | --- |
| `upper_integer_spectrum.json` | `7f8998917fdaa755c7c401e60ac80e87b5b640609b7fcf7cd0313027746404d5` |
| `spectral_rank_one.json` | `52fd633d224993a05f651bb711cf25483e8abbcbc9564b9d8cb354ad6376e53a` |
| `spectral_rank_two_integer_eight.json` | `df37ff699bc6dc772fe4e3c58285a541060fb0d3f831b1c49becf458aa63911f` |
| `spectral_rank_two_integer_eight.md` | `c7664cbe88a02bfae77b2ef072c5ad8dfe77ab8f2dd83ddddbe2fe0ca4f82166` |
| `spectral_rank_one_two_core_audit.md` | `32654931fefc58e6d049db4d4a0c974c91a9d2a7fee926780df578bce6d1ec0b` |

审查对象的 SHA256 为：

| 审查对象 | SHA256 |
| --- | --- |
| `spectral_rank_two_eight_row.py` | `b7abaa703e764db4bd664a31a57625c0b9e44b70fc6191aa47a767d8df7f24a5` |
| `spectral_rank_two_eight_row.json` | `782e058dfc688594e2d6ee4bcb040870c7c51ff0dabdf58aacf1b155ed37141d` |
