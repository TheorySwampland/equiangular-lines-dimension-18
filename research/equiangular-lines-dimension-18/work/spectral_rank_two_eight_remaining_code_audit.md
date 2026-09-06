# 整数谱八剩余共同邻点分支的代码审查

状态：**通过。** 日期：2026-09-06。审查对象为 [精确程序](spectral_rank_two_eight_remaining.py) 与 [结果 JSON](spectral_rank_two_eight_remaining.json)，几何论证见 [主记录](spectral_rank_two_eight_remaining.md)。

本审查没有导入、执行作者程序或调用其函数。独立标准库实现通过 `uv run --no-project --offline python -` 运行，仅使用整数、`Fraction` 和原始 JSON；独立 Python 进程截至核验结束的总 CPU 时间为 0.029462 秒，包含解释器启动与全部导入，不包含 `uv` 父进程及随后外部哈希命令。没有联网、图搜索或剩余普通点邻接枚举；只新增本审查文件，旧冻结文件未修改。

## 原始谱对角

从 `upper_integer_spectrum.json` 的整数谱编号 8 重取原始删点多项式，以降幂系数直接求值。由

\[
G_{20,ii}=\frac{2q_i(2)}{15},\qquad
G_{14,ii}=\frac{2q_i(-1)}3,
\]

及对角矩条件 \(\sum_\lambda G_{\lambda,ii}=16/5\)、\(\sum_\lambda\lambda G_{\lambda,ii}=56\)，独立求解其余两个谱对角，得到

| 原删点索引 | \(G_{14,ii}\) | \(G_{16,ii}\) | \(G_{18,ii}\) | \(G_{20,ii}\) |
| ---: | ---: | ---: | ---: | ---: |
| 5 | \(2/3\) | 0 | 2 | \(8/15\) |
| 8 | 0 | 2 | 0 | \(6/5\) |

结果与 JSON 的全部八个有理数一致。整数谱、一般谱来源 36、唯一联合类以及前一记录的 \(t=3\) 排除状态也与冻结输入一致。

## 四十条谱块记录

四种重点坐标为 \((5,-4,0),(5,1,-1),(5,1,1),(8,6,0)\)，首项为原删点索引。独立实现用双重索引枚举允许重复的无序配对，共 \(\binom52=10\) 种，并对每种核验 \(t=0,1,2,3\)。

本次重算使用按来源类型写出的显式公式，不复用作者的活跃谱值求解分支。例如两点均来自索引 5 时，若 \(p=P_{uv}\)，则

\[
G_{14,uv}=\frac75-t+\frac p{30},\quad
G_{16,uv}=0,\quad
G_{18,uv}=t-\frac{11}5-\frac p{10},\quad
G_{20,uv}=\frac p{15}.
\]

全部 40 条记录的 \(P_{uv}\)、四个非对角谱分量、两条矩等式的一致性、四个二阶行列式及最终半正定标志均逐字段重算，并与 JSON 完全一致。二阶行列式使用 \(G_{\lambda,uu}G_{\lambda,vv}-G_{\lambda,uv}^2\)，矩条件使用

\[
\sum_\lambda G_{\lambda,uv}=-\frac45,\qquad
\sum_\lambda\lambda G_{\lambda,uv}=4t-20.
\]

按来源和 \(p\) 合并后，精确允许表为

| 两个来源 | \(p\) | 使用旧 \(t=3\) 排除前 | 使用旧排除后 |
| --- | ---: | --- | --- |
| 5、5 | 8 | \(1,2\) | \(1,2\) |
| 5、5 | \(-2\) | \(1,2\) | \(1,2\) |
| 5、5 | \(-7\) | 1 | 1 |
| 5、8 | \(-12\) | 1 | 1 |
| 5、8 | 3 | 空 | 空 |
| 8、8 | 18 | 3 | 空 |

每个 \(t=0\) 条目均未通过谱块检验。所有运算与比较均为精确有理数。

## 旧参数交集

独立读取冻结输入中的 31 个幅度分配及 138 条聚合符号和。由 \((h,q,Q)\) 重建两个重点的坐标，检查符号计数非负与奇偶性，再用来源分类直接确定允许的 \(t\)。138 条交集记录的旧索引、幅度参数、原符号和、重点坐标和允许分支全部逐字段比对通过。

| 共同邻点数 | 幅度分配数 | 聚合符号和数 | \((h,v)\) 来源计数类数 |
| ---: | ---: | ---: | ---: |
| 1 | 22 | 108 | 12 |
| 2 | 17 | 80 | 7 |

其中 \(t=1\) 的符号和按 \(h=1,2\) 分别为 13、95 条；\(t=2\) 的 80 条全部属于 \(h=2\)。这些分支表可交叠，不应相加作为不同参数总数。总保留数为 22 个幅度分配、108 条符号和；移除项恰为 \((h,q)=(0,0)\) 的 8 条及 \((1,1)\) 的 22 条。

结果标志 `t_zero_branch_excluded=true`、`remaining_common_neighbor_count=[1,2]`、`integer_spectrum_excluded=false` 与这些核验一致。

## 外部前提与结论边界

本程序继承原秩一类与正权重向量、两个重点不相邻且 \(0\le t\le3\)、\(\delta=15\) 顶谱坐标分类，以及旧 31 个幅度分配和 138 条聚合符号和的完整性。对角矩、交叉矩与全局 Seidel 几何的联系，以及此前完整的 \(t=3\) 排除，均由外部数学证明提供。程序读取旧结果标志或遍历旧表，不构成对这些前提的独立证明。

本审查确认谱块算术和有限参数交集正确实现。剩余记录只满足四个谱 Gram 矩阵在两个重点上的必要半正定条件及继承的聚合约束；它们不证明普通点邻接可补全，不是图或完整谱的实现，也不排除整数父谱。

## 文件指纹

以下七个输入的 SHA256 均从当前原始字节独立重算，并与结果 JSON 的 `input_sha256` 完全一致。

| 输入文件 | SHA256 |
| --- | --- |
| `upper_integer_spectrum.json` | `7f8998917fdaa755c7c401e60ac80e87b5b640609b7fcf7cd0313027746404d5` |
| `spectral_rank_one.json` | `52fd633d224993a05f651bb711cf25483e8abbcbc9564b9d8cb354ad6376e53a` |
| `spectral_rank_two_integer_eight.json` | `df37ff699bc6dc772fe4e3c58285a541060fb0d3f831b1c49becf458aa63911f` |
| `spectral_rank_two_integer_eight.md` | `c7664cbe88a02bfae77b2ef072c5ad8dfe77ab8f2dd83ddddbe2fe0ca4f82166` |
| `spectral_rank_one_two_core_audit.md` | `32654931fefc58e6d049db4d4a0c974c91a9d2a7fee926780df578bce6d1ec0b` |
| `spectral_rank_two_eight_row.json` | `782e058dfc688594e2d6ee4bcb040870c7c51ff0dabdf58aacf1b155ed37141d` |
| `spectral_rank_two_eight_row.md` | `9d911b1941e6bb20e2e6c30a55bab3d28d37a6a123ff84ff6a26eef91c08de29` |

审查对象的 SHA256 为：

| 审查对象 | SHA256 |
| --- | --- |
| `spectral_rank_two_eight_remaining.py` | `dd971941db893102549c177d7497acf86b6b56eb94d16e76c87cbcc4f8fa3e60` |
| `spectral_rank_two_eight_remaining.json` | `2619bbba6a32b51c55cdc9c0ab16f14311deb0111659a216d85221c60e805a0e` |
