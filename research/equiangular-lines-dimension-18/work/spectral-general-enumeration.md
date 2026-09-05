# 一般 \(59\) 阶谱的精确枚举

这里的“一般”允许非整数特征值。本文的多项式条件是 Seidel 矩阵存在的必要条件，满足条件的多项式不自动对应矩阵。枚举状态以结果文件的 complete 字段为准；带 partial 的文件保留未访问前沿，不能作为穷尽结论。

## 多项式归约

由 [独立谱归约](independent-spectral.md)，任一 \(59\) 条候选的 Seidel 特征多项式为

\[
\chi_S(x)=(x+5)^{41}q(x),\qquad \deg q=18,\qquad q(11)=0.
\]

设 \(y_i=\lambda_i-11\)，则 \(\sum y_i=7\)、\(\sum y_i^2=65\)，且 \(q(x+11)\) 的第 \(j\) 个系数被 \(2^{j-1}\) 整除。因此

\[
F(t)=\frac{q(2t+11)}{2^{17}t}
=2t^{17}-7t^{16}-4t^{15}+\cdots
\in\mathbb Z[t].
\]

其十七个根均为实数，根和为 \(7/2\)，平方和为 \(65/4\)。反向变换为

\[
q(x)=2^{16}(x-11)F\!\left(\frac{x-11}{2}\right).
\]

上述整除性、前导系数和迹条件没有要求剩余特征值都是整数。

### 模二条件

将 \(S\) 写成 \(J-I-2A\)，其中 \(A\) 是 \(59\) 阶简单图邻接矩阵，并令 \(B=(S-11I)/2\)。行列式引理给出

\[
2\chi_B(t)
=2\det(tI+6I+A)-\mathbf1^T\operatorname{adj}(tI+6I+A)\mathbf1.
\]

右侧为整数多项式。模二后，伴随矩阵的对称性使第二项等于 \(\chi_A'(t)\)。在特征二中，对称零对角矩阵的行列式展开仅保留不动点和换位，因此奇阶 \(\chi_A(t)\) 为 \(t h(t)^2\)，其导数为平方。

另一方面，

\[
2\chi_B(t)=(t+8)^{41}tF(t).
\]

模二得到 \(t^{42}F(t)\) 为平方，故 \(F(t)\) 本身模二也必须为平方。等价地，\(F\) 的所有奇数次幂系数均为偶数。

## 导数交错递归

给定目标次数 \(n\)、最高系数 \(a_0,\ldots,a_d\)，定义归一化的导数多项式

\[
P_d(t)=\sum_{i=0}^{d}a_i
\frac{\binom di}{\binom ni}t^{d-i}.
\]

如果目标多项式全实根，则每个 \(P_d\) 全实根，且

\[
P_{d+1}'=(d+1)P_d.
\]

设 \(P_d\) 的根按重数排列为 \(c_1\le\cdots\le c_d\)，令 \(U(t)=(d+1)\int P_d(t)\,dt\)，取积分常数为零。下一系数 \(a_{d+1}\) 给出

\[
P_{d+1}(t)=U(t)+\frac{a_{d+1}}{\binom n{d+1}}.
\]

对每个临界点要求

\[
(-1)^{d+1-i}P_{d+1}(c_i)\ge0
\]

给出下一整数系数的闭区间。对于正前导系数，这些交替符号条件与全实根性等价；重复临界点同时给出相反方向的约束，正确地强制相应的重根。

程序用 Sage 的 AA 域计算精确实代数根、极值及向上／向下取整。浮点数仅用于计时和进度显示，不参与根判定、边界、系数筛选或排除。

原始实现 [spectral_general_enum.py](spectral_general_enum.py) 直接取 \(n=17\)、前缀 \([2,-7,-4]\)，并在每个偶数下标的系数上要求偶数。它的结果文件 spectral_general_enum.partial.json 是独立的早期部分枚举，可用于交叉检查后续算法的结果。

## 去除 \(0,\pm1\) 的分块

[因子界](spectral_factor_bound.md) 经 [独立复核](spectral-factor-audit.md) 后允许无损地写成

\[
F(t)=t^z(t-1)^u(t+1)^vR(t),\qquad D=\deg R,
\]

其中 \(R(0)R(1)R(-1)\ne0\)，且

\[
D+z+u+v=17,\qquad
1\le D\le
\min\left\{17-z,\left\lfloor\frac{324z+317}{118}\right\rfloor\right\}
\le13.
\]

次数零因子不可能，因为 \(F\) 的根和是半整数。给定 \((z,u,v,D)\) 后，\(R\) 的根和及平方和固定为

\[
s_1=\frac72-u+v,\qquad
s_2=\frac{65}{4}-u-v=D+z-\frac34.
\]

若 \(D\ge2\)，其前三个系数为

\[
2,\qquad b=-2s_1=2(u-v)-7,\qquad
c=s_1^2-s_2=\frac{b^2-4(D+z)+3}{4}.
\]

先用 \(D s_2\ge s_1^2\) 排除不可能的组合。次数一的情形直接要求 \(s_1^2=s_2\)。这些步骤连同模二前缀检查留下 \(377\) 个组合。

令 \(m=u+v\)。由于模二时 \(t-1=t+1\)，完整模二约束可等价写为

\[
R(t)\equiv t^{z\bmod2}(t+1)^{m\bmod2}h(t)^2\pmod2.
\]

系数 \(b\) 为奇数，所以 \(R\bmod2\) 的次数恰为 \(D-1\)，而 \(h\) 为首一多项式。程序枚举有限个 \(h\) 的二进制系数，并只扩展与至少一个合法模二前缀兼容的整数系数。

分块实现 [spectral_general_factor_enum.py](spectral_general_factor_enum.py) 在每个组合上运行相同的精确导数交错递归。在叶节点检查 \(R(0),R(1),R(-1)\ne0\)，从而每个完整 \(F\) 只属于一个组合。它枚举的目标集合与原始 \(17\) 阶实现相同。

## 强化范围与前沿迁移

完成独立审查后，可额外启用 [模四条件](spectral_mod4.md)

\[
F(t)\equiv h(t)^2+2t\,g(t)^2\pmod4
\]

以及 [两个 Euler 同余](sixty-deck.md)。后者最初写在

\[
P(z)=(z+2)^{41}(z-6)F(z-6)
=2z^{59}+\sum_{i=1}^{59}p_i z^{59-i}
\]

的系数上。因为 \(F\bmod2\) 为平方，

\[
F(z-6)\equiv F(z)\pmod4,\qquad
(z+2)^{41}(z-6)\equiv z^{42}\pmod4.
\]

故 \(p_i\equiv a_i\pmod4\)，其中 \(a_i\) 为 \(F\) 的下降次幂系数。两个同余可直接检查为

\[
a_5\equiv\left\lfloor\frac{a_3}{2}\right\rfloor\pmod2,
\qquad
a_7\equiv\frac{a_4}{2}+\mathbf1_{a_3\equiv2\ (4)}\pmod2.
\]

启用 strengthen 选项时，程序把已输出列表按这些必要条件过滤，并继续使用原来的未访问前沿；不重算任何已访问子树。新文件 spectral_general_strong.partial.json 的 scope 明确包含模四和 Euler 条件，旧模二 partial 文件保留。因此强化结果仍覆盖所有可能来自 Seidel 矩阵的谱，但不声称保留全部仅满足模二条件的形式多项式。

提前剪枝仅检查输入系数全部已知的同余。给定残余多项式前缀时，完整 \(F\) 的同长度前缀可由已知乘子卷积得到；另有零根因子明确强制的末尾零系数。其余未赋值系数始终视为未知，不能代为零。

## 状态与核验

分块程序每六十秒以完整前沿边界保存 checkpoint。达到时限后，保存 spectral_general_factor.partial.json。只有前沿为空时才写 spectral_general_enum.json 并标记 complete 为真。中断恢复只使用保存的完整前沿；不会把访问过的部分分支误作已穷尽。

完整结果需要同时通过以下检查，其中“全部”均指结果 scope 中声明的范围：

* 所有输出多项式的系数、前缀、模二约束及全实根性成立。
* 输出无重复，且包含原始算法已经输出并满足当前 scope 的全部多项式。
* 枚举范围和分块次数界已经独立复核。
* 完整性字段为真，未访问前沿为空。

即使这些检查全部通过，结论也只是枚举了给定的必要谱条件。仍需进一步使用 Seidel 同余条件、删除多项式、特征空间约束或图实现性条件，才能判断是否存在 \(59\) 条线。

[spectral_general_validate.py](spectral_general_validate.py) 独立使用有理 Sturm 序列检查所有已输出多项式的实根性，并以直接二进制多项式乘法重新检查 \(377\) 个分块的覆盖。强化同余在该程序中通过显式构造 \(P(z)\) 和模四平方计算复核，没有复用枚举器的前缀判断。它可核验部分结果的每个条目，但不会把部分结果升级为完整结果。

### 本轮检查点

本轮分块搜索运行约 \(900\) 秒后按预算停止，状态为 complete: false；此前原始 \(17\) 阶路线另运行约 \(300\) 秒。没有生成完成结果文件。

保留的三个部分结果具有不同范围，不能直接混用计数：

| 文件 | 已输出数 | 范围 |
| --- | ---: | --- |
| spectral_general_enum.partial.json | 752 | 原始导数递归，模二平方 |
| spectral_general_factor.partial.json | 15096 | 分块递归，模二平方，约 600 秒检查点 |
| spectral_general_strong.partial.json | 1639 | 模四及 Euler 强化，约 900 秒检查点 |

最新强化检查点累计访问 \(417042\) 个节点，其中 \(54075\) 个节点由强化同余提前剪枝。它完成了 \(326/377\) 个分块，还保留 \(108\) 个未访问前缀，分属 \(51\) 个分块：

| 残余次数 \(D\) | 未完成分块数 |
| --- | ---: |
| 8 | 5 |
| 9 | 21 |
| 10 | 15 |
| 11 | 6 |
| 12 | 3 |
| 13 | 1 |

下一分块的零起始编号为 \(326\)，参数为 \((z,u,v,D)=(7,1,1,8)\)，残余前缀为 \([2,-7,-2]\)。该块已跟踪 \(17292\) 个节点；尚未访问前缀的数量不是剩余工作量的估计。

独立核验报告 [spectral_general_validation.json](spectral_general_validation.json) 对应最新强化文件的 SHA-256，确认全部 \(1639\) 个多项式通过有理 Sturm 检查、因子界、模四及显式 \(P\) 变换后的 Euler 同余，且没有重复。当前范围的 \(17\) 个整数谱均已包含；原始 \(752\) 个条目中满足强化条件的 \(100\) 个也全部包含。其余 \(1622\) 个条目具有非整数特征值。

已经完整处理的子类可以单独记录：\(z=1\) 的次数界为 \(D\le5\)，所有对应分块已结束且没有强化候选；\(z=2\) 的次数界为 \(D\le8\)，所有对应分块也已结束，恰有四个强化候选。不能由此推断 \(z\ge3\) 的未完成分块没有新候选。

## 运行

从仓库根开始一个六十秒分块运行：

    UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_general_factor_enum.py --seconds 60

从保存的前沿继续：

    UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_general_factor_enum.py --seconds 240 --resume research/equiangular-lines-dimension-18/work/spectral_general_factor.partial.json --compare research/equiangular-lines-dimension-18/work/spectral_general_enum.partial.json

继续最新的强化前沿时，应把 resume 路径改为 spectral_general_strong.partial.json；程序会从其 scope 自动恢复强化模式，无需重新过滤或重跑旧前沿。

核验当前强化文件：

    UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_general_validate.py research/equiangular-lines-dimension-18/work/spectral_general_strong.partial.json --compare research/equiangular-lines-dimension-18/work/spectral_general_enum.partial.json --output research/equiangular-lines-dimension-18/work/spectral_general_validation.json
