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

后续的 [第二辅助不等式](spectral_second_factor_bound.md) 已进一步严格证明 \(D\le11\)。为保留历史前沿的索引，程序继续保存原来的 \(377\) 个分块，较高次数通过下述评价模式空集排除，不重排分块表。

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

原来的逐项同余剪枝仅检查输入系数全部已知的关系。给定残余多项式前缀时，完整 \(F\) 的同长度前缀可由已知乘子卷积得到；另有零根因子明确强制的末尾零系数。其余未赋值系数始终视为未知，不能代为零。

## 模四补全剪枝

[spectral_modular_pattern.py](spectral_modular_pattern.py) 完整生成满足固定前三系数、模四平方范数和两个 Euler 同余的 \(16384\) 个 \(F\bmod4\) 模式。对每个分块，用首一乘子 \(M=t^z(t-1)^u(t+1)^v\) 作模四除法，只保留余式为零的商。虽然模四系数环有零因子，首一除法仍唯一；因此不会遗漏任何合法的 \(R\bmod4\)。

因为 \((t-1)^2\equiv(t+1)^2\pmod4\)，乘子缓存只需键 \((z,u+v,u\bmod2)\)。当前 \(377\) 个分块共有 \(190\) 个键，对应 \(7089\) 个分块商模式，每块至多 \(1024\) 个。缓存保持原分块顺序，空模式块仍保留原编号。

将每个完整商模式截取所有长度的前缀。搜索时，若当前整数系数前缀的模四向量不属于相应集合，就不存在满足原 strong scope 的完整补全，可以立即剪枝。该检查只在强化模式启用，放在原逐项同余及矩检查之前；原检查继续保留。

模式的参数化、乘子缓存、通用首一除法和前缀补全关系分别经过独立有限核验，集成也另经只读审查。接入前 [\(1140\) 秒快照](spectral_checkpoint/strong-1140.json) 的全部 \(1653\) 个已输出候选都包含在模式中。其 \(110\) 个前沿节点中，原同余已拒绝 \(4\) 个，完整补全另拒绝 \(2\) 个；这两个额外节点均通过矩条件。这里的比例仅描述该冻结前沿，不能直接解释为总运行时间的改进比例。

## 整数评价对模式的限制

[spectral-evaluation-pattern.md](spectral-evaluation-pattern.md) 将两个辅助不等式保留下来的整数评价约束用于完整模四模式。系数模四同时限制 \(R(0)\) 的非零整数大小，以及 \((R(1),R(-1))\) 的相关模八余数。由此得到的评价绝对值下界，只需 \(\log2,\log3\) 的有理夹逼就能代入两条严格必要预算。

两界将原来的 \(7089\) 个完整残余模式减至 \(1589\) 个。在永久归档的 [\(1380\) 秒检查点](spectral_checkpoint/strong-1380.json) 中，尚未完成的 \(29\) 个块有 \(4736\) 个模式；过滤后仅 \(12\) 个块的共 \(576\) 个模式非空。全部 \(1693\) 个已输出条目及其 \(11161\) 个叶前缀均保留。

该模块和两行接入分别通过独立实现审查。它只过滤原模式集合，再交给既有的 prefix_sets；空模式块仍占据原索引。因为两个辅助预算对每个所需的全实根残余多项式都成立，此次优化没有改变 strong scope。

## 原多项式矩剪枝

[spectral-moment-bound.md](spectral-moment-bound.md) 推导了目标残余多项式 \(R\) 的 Hankel 矩阵和根区间局部化矩阵的半正定必要条件。给定前缀后，通过整数 Newton 恒等式计算已知幂和即可检查，不需要计算新的实代数根。

该模块经过独立数学及实现审查后，接在既有同余检查之后、AA 根计算之前。传入的是目标次数 \(D\)，不是当前导数次数。因为这些矩条件对任何全实根 \(R\) 都成立，接入它们不会改变原 strong scope，也不需要过滤此前已发出的候选。

## 状态与核验

分块程序每六十秒以完整前沿边界保存 checkpoint。达到时限后，保存当前 scope 对应的 partial 文件；强化模式使用 spectral_general_strong.partial.json。只有前沿为空时才写 spectral_general_enum.json 并标记 complete 为真。中断恢复只使用保存的完整前沿；不会把访问过的部分分支误作已穷尽。

完整结果需要同时通过以下检查，其中“全部”均指结果 scope 中声明的范围：

* 所有输出多项式的系数、前缀、模二约束及全实根性成立。
* 输出无重复，且包含原始算法已经输出并满足当前 scope 的全部多项式。
* 枚举范围和分块次数界已经独立复核。
* 完整性字段为真，未访问前沿为空。

即使这些检查全部通过，结论也只是枚举了给定的必要谱条件。仍需进一步使用 Seidel 同余条件、删除多项式、特征空间约束或图实现性条件，才能判断是否存在 \(59\) 条线。

[spectral_general_validate.py](spectral_general_validate.py) 独立使用有理 Sturm 序列检查所有已输出多项式的实根性，并以直接二进制多项式乘法重新检查 \(377\) 个分块的覆盖。强化同余在该程序中通过显式构造 \(P(z)\) 和模四平方计算复核，没有复用枚举器的前缀判断。它可核验部分结果的每个条目，但不会把部分结果升级为完整结果。

### 本轮检查点

本轮分块搜索先运行约 \(900\) 秒，再分别于矩剪枝、完整模四补全及整数评价模式审查通过后各有限续跑约 \(240\) 秒，最终累计约 \(1620\) 秒，状态仍为 complete: false；此前原始 \(17\) 阶路线另运行约 \(300\) 秒。本批已经停机冻结，没有生成完成结果文件。

保留的三个部分结果具有不同范围，不能直接混用计数：

| 文件 | 已输出数 | 范围 |
| --- | ---: | --- |
| spectral_general_enum.partial.json | 752 | 原始导数递归，模二平方 |
| spectral_general_factor.partial.json | 15096 | 分块递归，模二平方，约 600 秒检查点 |
| spectral_general_strong.partial.json | 1698 | 模四及 Euler 强化，约 1620 秒检查点，已接入无损矩、模四补全及整数评价剪枝 |

中间的 [\(900\) 秒](spectral_checkpoint/strong-0900.json)、[\(1140\) 秒](spectral_checkpoint/strong-1140.json) 及 [\(1380\) 秒](spectral_checkpoint/strong-1380.json) 强化检查点均已完整永久归档，原有审查可直接使用它们重放。

最新强化检查点累计访问 \(1007473\) 个节点。逐项强化同余累计拒绝 \(100788\) 个节点；矩检查累计拒绝 \(76957\) 个 Hankel 不可行节点及 \(2372\) 个额外的局部化不可行节点。模四模式检查累计拒绝 \(211305\) 个节点，其中最后一段已加入整数评价过滤；因为模式检查先于逐项同余执行，这个计数也包含旧检查本来会拒绝的节点，不能全部算成额外收益。

最后一段 \(240\) 秒新访问 \(232395\) 个节点，新增 \(5\) 个候选并完成 \(3\) 个分块；该段模式检查拒绝 \(111754\) 个节点，矩检查另拒绝 \(31452\) 个 Hankel 不可行节点及 \(1115\) 个局部化不可行节点。程序已走完 \(351/377\) 个分块，保存的 \(101\) 个前沿节点分属 \(26\) 个分块，其中仅 \(9\) 个块的模式非空：

| 残余次数 \(D\) | 前沿所属分块数 | 其中模式非空数 |
| --- | ---: | ---: |
| 9 | 1 | 1 |
| 10 | 15 | 5 |
| 11 | 6 | 3 |
| 12 | 3 | 0 |
| 13 | 1 | 0 |

其余 \(17\) 个仍占前沿位置的块已由空模式严格排除，会在恢复后的正常处理时跳过。真正待处理的九块编号为 \(351,361,363,364,365,366,367,369,372\)，共 \(472\) 个完整模四模式。\(101\) 个前沿节点中，有 \(80\) 个与过滤后的模式相容；前沿大小并不是运行时间估计。

下一分块的零起始编号为 \(351\)，参数为 \((z,u,v,D)=(8,0,0,9)\)，残余前缀为 \([2,-7,-4]\)。该块已跟踪 \(60736\) 个节点，尚未完成。最后一段只处理了 \(D=9\) 的四个块，其中走完前三个；\(D=10,11\) 的非空块尚未访问。当前实际瓶颈是剩余次数九分块的精确导数交错递归；没有足够数据给出后续高次数分块的可靠总耗时。

独立核验报告 [spectral_general_validation.json](spectral_general_validation.json) 对应最新强化文件的 SHA-256，确认全部 \(1698\) 个多项式通过有理 Sturm 检查、因子界、模四及显式 \(P\) 变换后的 Euler 同余，且没有重复。此前 \(1380\) 秒快照的 \(1693\) 个条目全部保留；它们已包含更早快照的全部强化条目。当前范围的 \(17\) 个整数谱也全部包含；其余 \(1681\) 个条目具有非整数特征值。

已经完整处理的子类可以单独记录：\(z=1\) 的次数界为 \(D\le5\)，所有对应分块已结束且没有强化候选；\(z=2\) 的次数界为 \(D\le8\)，所有对应分块也已结束，恰有四个强化候选。不能由此推断 \(z\ge3\) 的未完成分块没有新候选。

## 运行

从仓库根开始一个六十秒分块运行：

    UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_general_factor_enum.py --seconds 60

从保存的前沿继续：

    UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_general_factor_enum.py --seconds 240 --resume research/equiangular-lines-dimension-18/work/spectral_general_factor.partial.json --compare research/equiangular-lines-dimension-18/work/spectral_general_enum.partial.json

继续最新的强化前沿时，应把 resume 路径改为 spectral_general_strong.partial.json；程序会从其 scope 自动恢复强化模式，无需重新过滤或重跑旧前沿。

本批已经停止。下一批可直接从当前冻结文件恢复一个有限时段：

    UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_general_factor_enum.py --seconds 240 --resume research/equiangular-lines-dimension-18/work/spectral_general_strong.partial.json --compare research/equiangular-lines-dimension-18/work/spectral_checkpoint/strong-1380.json

核验当前强化文件：

    UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_general_validate.py research/equiangular-lines-dimension-18/work/spectral_general_strong.partial.json --compare research/equiangular-lines-dimension-18/work/spectral_general_enum.partial.json --output research/equiangular-lines-dimension-18/work/spectral_general_validation.json
