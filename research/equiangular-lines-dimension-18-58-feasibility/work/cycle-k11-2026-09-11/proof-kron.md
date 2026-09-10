# 电阻网络消元与四个 B 点的短秩障碍

本证明使用 [上一阶段的四型和正交轴引理](../cycle-extension-2026-09-11/proof-axis.md)。目标谱始终为 `(-5)^40,7^3,9,11^6,13^8`，不使用 59 条不存在性结论。网络术语只是一种组织方式；以下 Schur 补和路径能量公式均直接证明。

## 1. B 点给出的整数根 Gram

核心残量 Gram 为 \(R=4I-2A=2L\)，其中 A 是若干偶圈的邻接矩阵。空间 11 投影只在核心 B 点非零，记它们为 \(y_i\)。前阶段的整数矩阵 \(V=32P_{11}\)、\(M=(U+V)/2\)，以及 B 行的 \(U=72P_7\) 为零，给出 \(V_{B,*}\) 全偶。因此物理空间 11 的 Gram \(16P_{11}=V/2\) 在 B 行为整数。特别地，

\[
Y=(y_i\cdot y_j)_{i,j\in B}\in\mathbb Z^{b\times b},\qquad Y\succeq0,\quad Y_{ii}=2.
\]

每个核心圈的全部残量和为零。投影到空间 11，得到该圈 B 向量之和为零。

记 \(\widehat Y\) 为嵌入十四点核心的矩阵，B 外补零。由于其余投影只在三维空间 7 与八维空间 13，

\[
X=R-\widehat Y\succeq0,\qquad \operatorname{rank}X\le11.\tag{1}
\]

这是本轮优先使用的条件。它先消去整个空间 11 的可能 Gram，而非先枚举空间 7 的带符号轴标签。

## 2. 路径消元：只留下 B 点之间的间距

考虑一个含 B 点的圈，按圈序排列 B 点。相邻 B 点间的弧长为正整数 \(g_1,\ldots,g_b\)，其和为圈长。消去 D 点后的 \(R=2L\) Schur 补是一个边权为 \(2/g_i\) 的加权圈 Laplacian，记为 \(K_B\)。

直接证明：在一段 g 边的路径上固定端值 x、y，能量为 \(2\sum_{j=0}^{g-1}(z_{j+1}-z_j)^2\)。Cauchy 不等式给出最小值 \(2(x-y)^2/g\)，恰在逐点线性插值时达到。这就是路径消元后的边权。对于两个 B 点，两条路径产生并联边，其电导相加。

所以任何候选必须满足

\[
Y\preceq K_B,\qquad 2=Y_{ii}\le(K_B)_{ii}=2\left(\frac1{g_{i-1}}+\frac1{g_i}\right).\tag{2}
\]

不同圈之间 Y 可以有非零配对；(2) 仍由相应主块成立，不能未经证明将不同圈的 B 根视为正交。

**间距引理。** 每个含 B 点的圈都满足 \(1/g_{i-1}+1/g_i\ge1\)。若一个间距至少为三，其左右间距必须为一。若左右间距都至少为二，则两者恰为二。

**两点推论。** 圈上恰有两个 B 点时，除四圈的两个对径点外，它们必须相邻。因为两根相反，Y 为 \(2\left(\begin{smallmatrix}1&-1\\-1&1\end{smallmatrix}\right)\)；两段间距 g、n−g 须满足 \(1/g+1/(n-g)\ge1\)。若两段均至少为二，唯一可能是两段均为二。

该引理对当前谱的其他参数也适用，没有预设 k=11。

## 3. 四个 B 点的通用长圈秩引理

**命题。** 设 n≥9，一个 n 圈上指定四个 B 点，Y 是它们的整数 PSD Gram，Y 对角恒为二且 \(Y\mathbf1=0\)。将 Y 补零到整个圈。若 \(2L_{C_n}-\widehat Y\succeq0\)，则

\[
\operatorname{rank}(2L_{C_n}-\widehat Y)\ge n-2.\tag{3}
\]

反设秩至多 n−3。D 主块是圈 Laplacian 的真主块，正定、秩 n−4；Schur 补分解要求

\[
K_B-Y\succeq0,\qquad\operatorname{rank}(K_B-Y)\le1.\tag{4}
\]

因四段弧长和 n>8，至少一段长度至少三。(2) 迫使它左右两段都为一，所以循环重编号后四段为

\[
(1,u,1,v),\qquad u+v=n-2.
\]

整数对称矩阵 Y 对角恒二、行和为零，因此必为

\[
Y=\begin{pmatrix}2&a&b&c\\a&2&c&b\\b&c&2&a\\c&b&a&2\end{pmatrix},\qquad a+b+c=-2.
\]

在归一化 Hadamard 基

\[
\tfrac12(1,1,1,1),\quad\tfrac12(1,1,-1,-1),\quad
\tfrac12(1,-1,1,-1),\quad\tfrac12(1,-1,-1,1)
\]

中，Y 为 \(\operatorname{diag}(0,2m_1,2m_2,2m_3)\)，其中 \(m_i\) 是非负整数，\(m_1+m_2+m_3=4\)。同一基中的 \(K_B\) 除去常数方向后为

\[
\begin{pmatrix}d&e&0\\e&4+d&0\\0&0&4\end{pmatrix},\qquad
 d=\frac2u+\frac2v,\quad e=\frac2v-\frac2u.
\]

若 \(4-2m_3>0\)，条件 (4) 迫使左上二阶块为零，故 e=0、d=2m_1。于是 u=v≥4，而 \(d=4/u\in(0,1]\)，不可能是正偶整数。因此 \(m_3=2\)，且 \(m_1+m_2=2\)。二阶块的行列式必须为零：

\[
0=(d-2m_1)(d+2m_1)-e^2=\frac{16}{uv}-4m_1^2.
\]

但 u+v=n−2≥7，uv≥6，所以 \(0<4/(uv)<1\)，不可能等于整数平方 \(m_1^2\)。命题得证。

对本题 k=11、单圈 C14，(3) 给出 X 秩至少12，与 (1) 的至多11矛盾。这一版本完全取代该子分支原来的轴标签枚举；其数学证明不依赖 47 个位置表或数值求根。

[标准库核验](kron_short_certificate.py)另检查全部286个有序弧长分拆与15个根 Gram，共4290个小矩阵，以及400组有理 Hadamard 恒等式。有限核验补充上述通用证明，不替代 n≥9 的论证。

## 4. 多圈计算的正确 Schur 补方向

给定四点根 Gram Y 后，置 \(Z_B=R_{BB}-Y\)、\(C=R_{DB}\)。若 (1) 成立，必须有 \(C=CZ_B^+Z_B\)，并且

\[
K=R_{DD}-CZ_B^+C^T\succeq0,\qquad
\operatorname{rank}X=\operatorname{rank}Z_B+\operatorname{rank}K.
\]

核心 D 点的空间 7 投影为 \(\sqrt{2/3}\,W_D\)，W_D 每行属于三个带符号单位轴。剩余空间 13 的 PSD 和秩条件等价于

\[
W_D\subseteq\operatorname{im}K,\qquad
L=3I_3-2W_D^TK^+W_D\succeq0,
\]

\[
\operatorname{rank}Z_{13}=\operatorname{rank}X-3+\operatorname{rank}L\le8.\tag{5}
\]

证明：先消去 B 块，再在 K 的像上作平方根合同；零空间损失等于 \(I-\tfrac23W_D^TK^+W_D\) 的零度。W_D 秩小于三时仍用三列，未使用的列只给 L 增加特征值三；不虚构满秩。

这样，所有离散标签只需通过三阶矩阵检验；边界的整数根结构和像空间约束已经提前使用。
