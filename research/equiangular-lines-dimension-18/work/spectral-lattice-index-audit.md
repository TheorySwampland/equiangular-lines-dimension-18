# 格指数与判别式的独立审查

状态：本次有界理论审查完成。下述指数链、共同核格公式及核格最小范数下界成立；它们尚未给出新的纯谱排除。记录日期：2026-09-06。

初次理论审查完整读取了 [`spectral_matrix_transform.md`](spectral_matrix_transform.md) 与 [`local_graph_global.md`](local_graph_global.md)，没有搜索外部文献，没有修改冻结枚举或其他代理的文件，没有重新扫描 1718 个多项式。最终独立数值核验另记于文末。主体推导见 [`spectral-lattice-index.md`](spectral-lattice-index.md)。

## 设定

令

\[
H=S+5I=V^{\mathsf T}V\succeq0,\qquad
\operatorname{rank}H=18,\qquad
\chi_S(s)=(s+5)^{41}q(s).
\]

记 \(V\) 的列为 \(v_i\)，故 \(v_i^2=5\)、\((v_i,v_j)=\pm1\)。在十八维空间上令

\[
T=VV^{\mathsf T}-17I.
\]

已有证明给出 \(q(12)\equiv2\pmod4\)，所以 \(T\) 可逆且 \(\det T=q(12)\)。另设

\[
r=\sqrt2e_0,\qquad y_i=(v_i+e_0)/\sqrt2,\qquad
L=\langle r,y_1,\ldots,y_{59}\rangle_{\mathbb Z},
\]

\[
N=L\cap r^\perp,\qquad
x_i=v_i/\sqrt2,\qquad
\Pi=\langle x_1,\ldots,x_{59}\rangle_{\mathbb Z},\qquad
A=\langle a_1,\ldots,a_{59}\rangle_{\mathbb Z}=T\Pi.
\]

\(L\) 是整数格，而 \(a_i\in N\) 已经由规范向量公式证明。本文以 \(\det\Lambda\) 表示格的 Gram 行列式，即基本体积的平方。

## 指数链

\(r^2=2\)、\(y_i^2=3\)、\((r,y_i)=1\)，所以对所有 \(u\in L\)，

\[
u^2\equiv(r,u)\pmod2.
\]

因此 \(N\) 是秩十八的偶整数格。

令 \(\pi\) 为到 \(r^\perp\) 的正交投影。若 \(cr\in L\)，则 \((cr,y_i)=c\in\mathbb Z\)，所以 \(\ker(\pi|_L)=\mathbb Zr\)。投影像是 \(\Pi\)，并且

\[
\Pi/N\longrightarrow\mathbb Z/2\mathbb Z,
\qquad \pi(u)+N\longmapsto(r,u)\pmod2
\]

是同构：替换提升 \(u\) 只改变偶数；若 \((r,u)\) 为偶数，则 \(u-(r,u)r/2\in N\)；而 \((r,y_i)=1\) 保证满射。于是 \([\Pi:N]=2\)。

由 \(A=T\Pi\subseteq N\) 与 \(T\) 可逆，

\[
\boxed{[N:A]=\frac{|\det T|}{2}=\frac{|q(12)|}{2}\text{ 是奇数}.}
\]

这里的指数方向不能交换：\(N\) 是 \(\Pi\) 的指数二子格，\(A\) 又是 \(N\) 的子格。令 \(\Lambda_v=\langle v_i\rangle_{\mathbb Z}\)，缩放和指数公式给出

\[
\boxed{\det N=\frac{\det\Lambda_v}{2^{16}},\qquad
\det A=\det N\left(\frac{q(12)}2\right)^2.}
\]

因此 \(A\otimes\mathbb Z_2=N\otimes\mathbb Z_2\)。

## 二阶判别类

对 \(n\in N\)，有 \((x_i,n)=(y_i,n)\in\mathbb Z\)，所以 \(x_i\in N^*\)。又有

\[
2x_i=2y_i-r\in N,\qquad x_i^2=\frac52.
\]

其判别类 \(\alpha=x_i+N\) 的阶恰为二，且在偶格判别二次型中

\[
q_N(\alpha)=\frac12\pmod{2\mathbb Z},\qquad
b_N(\alpha,\alpha)=\frac12\pmod{\mathbb Z}.
\]

于是该二阶子群非退化，整个有限判别形式确实正交分裂为

\[
\boxed{(N^*/N,q_N)\cong\langle\tfrac12\rangle\perp B.}
\]

特别地，\(\det N\) 为偶数。秩十八偶整数格的 Gram 矩阵模二为偶阶交替矩阵，其秩为偶数；既然行列式为偶数，其模二余秩至少为二。因此

\[
\boxed{4\mid\det N.}
\]

“秩十八正定偶格且判别形式有 \(\langle1/2\rangle\) 因子”本身不再限制行列式的奇数部分：对任意正整数 \(c\)，

\[
E_8\perp E_8\perp\langle2\rangle\perp\langle2c\rangle
\]

具有这些性质，行列式为 \(4c\)。此处仅用到 \(E_8\) 为秩八正定偶幺模格这一标准显式格性质，也可直接使用

\[
E_8=\{z\in\mathbb Z^8:\textstyle\sum z_i\in2\mathbb Z\}
\;\cup\;
\left((\tfrac12,\ldots,\tfrac12)+\{z\in\mathbb Z^8:\textstyle\sum z_i\in2\mathbb Z\}\right).
\]

这个例子只说明所列抽象判别条件的局限，不能视为原问题的构造。其 \(\langle1/2\rangle\) 判别类有范数平方 \(1/2\) 的代表；若依原方式与 \(r\) 黏合，就会产生 \(L\) 中的范数平方一向量，违反原来的格条件。原问题中该类的最短代表、59 个长度为 \(5/2\) 的向量及它们的内积仍可能提供额外限制。

## 共同核格

定义标准欧氏整数格中的原始子格

\[
K=\ker H\cap\mathbb Z^{59}.
\]

它秩为四十一。由于 \(T\) 可逆，\(H\) 与规范 Gram 矩阵 \(Q\) 的实核相同，故整数核也都是 \(K\)。

取 \(\Lambda_v\) 的一个整数基，记生成向量 \(v_i\) 在此基下的坐标矩阵为 \(X\in\mathbb Z^{18\times59}\)，基的 Gram 矩阵为 \(G\)。此时 \(X:\mathbb Z^{59}\to\mathbb Z^{18}\) 满射，且 \(H=X^{\mathsf T}GX\)。Cauchy–Binet 给出

\[
\operatorname{pdet}H=\det G\sum_{|I|=18}(\det X_I)^2.
\]

满射性保证 \(X\) 的十八阶子式的最大公因数为一。其原始外积的 Hodge 对偶是 \(K\) 的一个整数基外积（差一个符号），所以再次应用 Cauchy–Binet 得

\[
\det K=\sum_{|I|=18}(\det X_I)^2.
\]

因此

\[
\boxed{q(-5)=\det\Lambda_v\det K.}
\]

同一论证用于 \(Q\)，得到

\[
\operatorname{pdet}Q=\det A\det K
=\frac{q(-5)q(12)^2}{2^{18}}.
\]

结合指数链，\(q(12)\) 完全消去，留下

\[
\boxed{\det N\det K=\frac{q(-5)}{2^{16}}=-16F(-8).}
\]

最后一步使用冻结枚举的定义

\[
q(s)=2^{16}(s-11)F((s-11)/2).
\]

不能把 \(\operatorname{pdet}H\) 或 \(\operatorname{pdet}Q\) 直接当作生成格的行列式；共同的未知整数因子 \(\det K\) 正是两者的差别。在有理数平方类群中，\(\det A\)、\(\det N\)、\(\det\Lambda_v\) 相同，而

\[
[q(-5)]=[\det N][\det K].
\]

因此此公式本身不要求 \(q(-5)\) 是平方。

## 核格的奇偶与最小范数

因为 \(H\equiv J\pmod2\)，若 \(c\in K\)，则 \(\sum_i c_i\) 为偶数，进而

\[
\sum_i c_i^2\equiv\sum_i c_i\equiv0\pmod2.
\]

所以 \(K\) 是偶整数格。其秩四十一为奇数，故 \(2\mid\det K\)。

令 \(c\ne0\) 为任意整数向量，记 \(u=\sum_i c_i^2\) 与 \(\ell=\sum_i|c_i|\)。由对角元五和非对角元绝对值一，

\[
c^{\mathsf T}Hc
\geq5u-2\sum_{i<j}|c_ic_j|
=6u-\ell^2.
\]

整数性给出 \(|c_i|\leq c_i^2\)，所以 \(\ell\leq u\)。当 \(1\leq u\leq5\) 时，

\[
c^{\mathsf T}Hc\geq6u-u^2>0.
\]

这样的向量不在 \(K\) 中。因此

\[
\boxed{\min\{c^2:0\ne c\in K\}\geq6.}
\]

这里没有把 \(\ell\leq u\) 当作一般实向量不等式；该步明确依赖 \(c\) 的整数坐标。

## 证据边界

新增的格结构是奇指数 \([N:A]=|q(12)|/2\)、指定的二阶判别类、精确乘积 \(\det N\det K=-16F(-8)\)，以及原始偶核格 \(K\) 的最小范数至少六。

若只保留标量整除条件 \(4\mid\det N\)、\(2\mid\det K\) 和乘积公式，它们不能排除冻结候选：右端已是正的十六倍整数，形式上总可分解成 \(4\) 与 \(-4F(-8)\)。这不证明相应两个格存在，更不证明它们能够按原问题要求共同实现。利用最小范数、原始嵌入或判别类最短代表进一步限制 \(\det K\) 或 \(N\)，仍是尚未完成的工作。

## 最终追加核验

已完整只读审查主证明，并确认其新增的式 (5) 和式 (7) 等号情形。

* 对指定陪集中的 \(x\)，有 \(x+r/2\in L\) 且范数平方为 \(x^2+1/2\)。判别二次型给出 \(x^2\equiv1/2\pmod2\)，无范数平方一向量排除 \(x^2=1/2\)，而已知 \(x_i^2=5/2\) 达到下一允许值。因此陪集最小范数平方确为 \(5/2\)。元素 \(\alpha\) 阶为二，故 \(\pm x_i\) 均属于这个陪集；不同索引间内积绝对值为 \(1/2\)，小于范数平方 \(5/2\)，所以这 \(118\) 个向量确实两两不同。
* 若 \(0\ne c\in K\) 且 \(c^2=6\)，前述不等式链两端均为零。因此 \(\sum|c_i|=6\)，迫使所有非零系数为 \(\pm1\)，恰有六个；每一个非对角内积的下界也必须取等号。按系数符号切换后，六个向量的 Gram 矩阵为 \(6I_6-J_6\)，即五维正单形的六个顶点向量。反之，这样的 Gram 矩阵使六个切换向量之和的范数平方为零，故其和为零，给出范数平方六的整数关系。

随后使用独立的 Python 标准库代码读取源枚举和 [`spectral_lattice_index.json`](spectral_lattice_index.json)，没有导入或执行作者的核验脚本。方法是先按二项式定理把 \(q(s)=2^{16}(s-11)F((s-11)/2)\) 完全展开到 \(s\) 的整数单项式基，再直接求幂和得到 \(q(12)\) 和 \(q(-5)\)，避免复用作者的 Horner 算法。

* 输入 SHA-256 与冻结哈希 `6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e` 相符。
* 全部 \(1718\) 条记录的五个字段逐一一致：源编号、\(q(12)\)、\([N:A]\)、\(\det N\det K\)、\(v_2(q(-5))\)。指数直方图也完全一致。
* 指数范围确为 \(1\) 至 \(5625\)；指数一的 \(79\) 个源编号与记录中的完整集合一致；\(v_2(q(-5))\) 范围确为 \(20\) 至 \(67\)。
* 计算约 \(0.079\) 秒。按源顺序保存上述五字段数组、使用紧凑 JSON 序列化所得 SHA-256 为 `5041ad304b40422c91045f71caf68b317a47fe1394cd4502ddce5cc6c65e9cec`。

新增论证和有限记录均通过独立核验。此次核验只追加本独审文档，未修改作者文件或冻结输入；本次审查至此冻结。
