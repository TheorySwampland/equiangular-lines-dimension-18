# 局部边数条件的删除谱筛选

## 范围与结果

本批次只使用 [spectral_general_deletion_result.json](spectral_general_deletion_result.json) 已经完整生成的 235 个 59→58 删除列表，共 50725 个删除多项式；不重新枚举删除谱，也不修改任何旧结果。该文件 SHA-256 为：

~~~text
296bdcbe9678699d2599064d289c87aee9eb9909a013649af825ff5c3f72fff8
~~~

原输入来自提交 `a33a4a8` 中未完成的 1639 个一般谱快照。因此，本轮仍不覆盖全部可能谱，原有 1404 项未处理清单原样保留。

[spectral_local_deletion.py](spectral_local_deletion.py) 在约 7.564 秒内完整处理全部 235 个列表。对每个删除类型，由父、子三阶迹计算对应的局部边数，要求：

* 边数为整数，且满足 $692\le m\le730$。
* 同一父谱的全部边数与固定的 $\sum_i m_i$ 同奇偶。
* 59 个删除类型的配置至少包含一个 $m\ge725$ 的类型。

最后一条以增加一行和一个非负松弛变量的方式并入精确有理配置问题。结果完整保存于 [spectral_local_deletion.json](spectral_local_deletion.json)。

| 检查 | 结果 |
| --- | ---: |
| 完整处理父谱 | 235 |
| 检查删除类型 | 50725 |
| 因非整性、区间或奇偶而移除的类型 | 0 |
| 增强配置排除的父谱 | 74 |
| 与旧 74 项排除的交集 | 74 |
| 新增排除 | 0 |
| 有理配置存留 | 161 |

实际删除边数范围为 698–730。仅编号 30、607 的完整列表没有 $m\ge725$ 的类型，二者均已被旧配置证书排除。另行合并已证明的 11 重数至少为 5 的条件，只涉及编号 1、2、5、6；这四项同样已经属于旧排除集合，故没有新增排除。

## 三阶迹与边数

使用原枚举的规范化：

\[
P(t)=\frac12(t+8)^{41}tF(t),\qquad t=(x-11)/2,
\qquad R=P/\mu,\qquad \mu=\operatorname{rad}(P).
\]

58 阶删除多项式为 $Rh$，其中 $h$ 首一整系数，并与 $\mu$ 弱交错。以降幂系数约定

\[
F(t)=2t^{17}+f_1t^{16}+f_2t^{15}+f_3t^{14}+\cdots.
\]

父谱给出

\[
\operatorname{tr}S^3=24030-12f_3,\qquad
M:=\sum_{i=1}^{59}m_i
=\frac{6\binom{59}{3}-\operatorname{tr}S^3}{4}
=42756+3f_3.
\]

若 $p_3(q)$ 表示首一多项式 $q$ 的根的立方和，则

\[
m_h=\frac{6\binom{58}{2}-\operatorname{tr}S^3+
\operatorname{tr}S_{-i}^3}{12}
=\frac{4759-8p_3(\mu)+8p_3(h)}{12}.
\]

脚本用 Newton 恒等式 $p_3(q)=-q_1^3+3q_1q_2-3q_3$ 精确计算，不使用数值特征值。

## 为何区间条件已经隐含

单个允许的 $h$ 满足弱交错，因此 $h/\mu$ 的各极点残数非负且总和为 1。按这些残数选取各特征空间的坐标投影，并完成正交基，可以构造一个具有指定父谱的实对称矩阵

\[
\widetilde S=
\begin{pmatrix}0&v^T\\v&B\end{pmatrix},
\]

其对应主子矩阵 $B$ 的特征多项式正是该删除谱。前两阶固定矩保证 $\|v\|^2=58$。这一步对每个删除类型分别成立，不要求所有类型来自同一个矩阵，也不要求 $\widetilde S$ 的其余元素为 $\pm1$。

父谱满足 $\widetilde S+5I\succeq0$ 且秩为 18。对其左上角标量 5 取 Schur 补，得到

\[
C=\frac52\left(B+5I-\frac15vv^T\right)\succeq0,
\qquad \operatorname{rank}C=17.
\]

因为

\[
\operatorname{tr}\widetilde S^3-\operatorname{tr}B^3
=3v^TBv,\qquad
m_h=\frac{1653}{2}-\frac14v^TBv,
\]

直接展开可得

\[
\operatorname{tr}C=696,\qquad
\operatorname{tr}C^2=21576+10m_h,\qquad
v^TCv=7308-10m_h.
\]

正半定性及迹平方不等式给出

\[
\frac{58812}{85}
=\frac{696^2/17-21576}{10}
\le m_h\le\frac{3654}{5}.
\]

结合下面的整性证明，即得到 $692\le m_h\le730$。因此这一边数区间已经由交错、前两阶矩和整性隐含。

## 为何整性与奇偶已经隐含

写

\[
\mu=t^e+c_1t^{e-1}+c_2t^{e-2}+c_3t^{e-3}+\cdots,
\qquad
h=t^{e-1}+b_1t^{e-2}+b_2t^{e-3}+b_3t^{e-4}+\cdots.
\]

固定前两阶矩等价于

\[
b_1=c_1-\frac{11}{2},\qquad
b_2=c_2-\frac{11}{2}c_1+\frac{179}{4}.
\]

代入三阶迹公式，得到

\[
m_h=K-2b_3,\qquad
K=\frac{61}{4}+2c_3-11c_2+\frac{179}{2}c_1.
\]

既有强制因子 $R$ 首一整系数；$2P\in\mathbb Z[t]$ 蕴含 $2\mu\in\mathbb Z[t]$，所以 $K\in\frac14\mathbb Z$。强 type 2 条件给出 $F$ 模 2 为平方，从而

\[
2P=(t+8)^{41}tF\equiv t^{42}F\pmod2
\]

也是平方。它的导数系数均为偶数，故 $P'\in\mathbb Z[t]$。再由 $R$ 首一整系数且整除 $P'$，得到

\[
D:=P'/R\in\mathbb Z[t].
\]

设 $D_3$ 为 $D$ 的降幂第 4 个系数。导数恒等式给出

\[
M=59K-2D_3.
\]

$M$ 为整数，而 $K$ 的分母整除 4，故 $\gcd(59,4)=1$ 强制 $K$ 为整数。再模 2 化简即得

\[
m_h\equiv K\equiv M\pmod2.
\]

因此，每个整数删除类型都自动具有正确的整数边数与共同奇偶。

## 为何高边数条件对有理配置也冗余

把非 $-5$ 特征值写成 $11+y_j$。已知

\[
\sum_{j=1}^{18}y_j=7,\qquad
\sum_{j=1}^{18}y_j^2=65,\qquad
M=\frac{171535-\sum_jy_j^3}{4}.
\]

由于 $\sum_jy_j^3\le65^{3/2}<525$，有 $M>85505/2$。结合 $M$ 为整数得到 $M\ge42753$。

任何非负有理删除配置 $\sum_h n_hh=D$ 都满足

\[
\sum_hn_h=59,\qquad \sum_hn_hm_h=M.
\]

设 $H=\sum_{m_h\ge725}n_h$。已经证明 $m_h\le730$，所以

\[
M\le724(59-H)+730H,
\qquad
H\ge\frac{M-59\cdot724}{6}\ge\frac{37}{6}>1.
\]

故增强配置要求的 $H\ge1$ 也已经隐含；它甚至对有理计数都没有增加约束。这里必须使用导数配置的总和，不能仅由某一个删除类型推出高边数基点的存在。

脚本将每个保留列 $h$ 替换为 $(h,\mathbf1_{m_h\ge725})$，再添加松弛列 $(0,\ldots,0,-1)$，目标替换为 $(D,1)$。所有 74 个增强 Farkas 证书和 161 个增强有理见证都在保存前逐坐标直接核验。增强证书对全部列非负、对目标严格负；有理见证非负且精确满足全部方程。

## 整数格检查与后续缺口

平行的 [spectral_local_deletion_lattice.md](spectral_local_deletion_lattice.md) 对全部 161 个旧有理可行父谱检查 $D$ 是否属于完整整数删除列生成的整数格。全部目标为整数，全部通过；每个格的非零 Smith 不变量均为 1。因此这些格在其有理线性张成中饱和，本批次没有额外的模同余障碍。

上述结果说明了这两条必要条件在现有数据上失败的机制，不是对 59 条线存在性作出判断。核心缺口仍是不同删除类型能否在同一个 Seidel 矩阵中同时实现，以及非负整数计数和更高阶联合坐标条件。原有 1404 个未处理谱与主枚举的未完成状态也均保留。

## 复现与审计

[spectral_local_deletion_audit.py](spectral_local_deletion_audit.py) 独立重构全部 50725 个完整 58 阶多项式 $Rh$，用 Newton 恒等式求前三阶矩，再从 $t$ 变回 $x$ 计算边数，没有复用筛选脚本的约化公式。随后独立重建保留列表、增强列及松弛列，逐项验证 74 个 Farkas 证书和 161 个有理见证，并核对全部来源指纹及范围清单。全部检查在约 1.163 秒内通过，结果见 [spectral_local_deletion_audit.json](spectral_local_deletion_audit.json)。这次审计不重新枚举删除谱、不重新求解线性规划；旧删除列表的穷尽性仍由原有生成与审计支持。

~~~sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_local_deletion.py --seconds 58
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_local_deletion_audit.py --seconds 10
~~~

所有旧删除列表保持不变。新结果包含原始来源指纹、每项边数、保留的旧列表下标、全部增强配置证据，以及本轮与上一轮各自的未处理清单。
