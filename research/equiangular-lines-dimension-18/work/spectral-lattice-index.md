# 规范偶格的精确指数与判别式

本结果适用于任意假设存在的 \(59\) 条线，不要求特殊基点或已经出现满秩根系。新的全局关系是

\[
\boxed{[N:A]=\frac{|q(12)|}{2}\text{ 为奇数}},
\qquad
\boxed{\det N\,\det K=\frac{q(-5)}{2^{16}}=-16F(-8)}.
\]

其中 \(N\) 是仿射整数格与既定根的正交补，\(A\) 是全部规范向量生成的格，\(K\) 是原 Gram 矩阵的整数关系格。尤其规范向量在二进制整数上生成整个 \(N\)，不只是张成同一个实空间。完整 \(1718\) 谱中有 \(79\) 项满足 \(A=N\)，其余项的可能指数仍由谱精确给出。

这是新的格结构条件，目前没有新增谱排除。判别式乘积中未知的 \(\det K\) 不能直接省去。

## 格与投影

沿用 [规范向量构造](local_graph_global.md)：

\[
H=S+5I=V^{\mathsf T}V,\qquad B=VV^{\mathsf T},\qquad
r=\sqrt2e_0,\qquad y_i=\frac{v_i+e_0}{\sqrt2},
\]

\[
L=\langle r,y_1,\ldots,y_{59}\rangle_{\mathbb Z},\qquad
N=L\cap r^\perp,\qquad x_i=\frac{v_i}{\sqrt2}.
\]

已知 \(L\) 为正定整数格，不含范数平方为 \(1\) 的向量；\(r^2=2\)、\((r,y_i)=1\)、\(y_i^2=3\)。因此 \(r\) 是特征向量：对所有 \(y\in L\)，

\[
y^2\equiv(r,y)\pmod2.
\]

从而 \(N\) 是十八维正定偶格。若 \(cr\in L\)，与任意 \(y_i\) 配对给出 \(c\in\mathbb Z\)，所以 \(L\cap\mathbb Rr=\mathbb Zr\)。

令 \(\pi\) 为到 \(r^\perp\) 的正交投影，并设

\[
\Pi=\pi L=\sum_i\mathbb Zx_i.
\]

当 \((r,y)\) 为偶数时，\(\pi y=y-((r,y)/2)r\in N\)；反之若 \(\pi y\in N\)，则 \(y-\pi y\in\mathbb Zr\)，所以 \((r,y)\) 为偶数。由 \((r,y_i)=1\)，得到

\[
\Pi/N\cong\mathbb Z/2\mathbb Z,
\qquad [\Pi:N]=2.
\tag{1}
\]

\(\Pi\) 的内积允许半整数；式 (1) 是加法格的指数，不将 \(\Pi\) 称为整数格。

## 规范向量生成的指数

规范向量是

\[
a_i=(B-17I)x_i\in N.
\]

令 \(T=B-17I\) 及 \(A=\sum_i\mathbb Za_i=T\Pi\)。[矩阵变换证明](spectral_matrix_transform.md) 已从首三项 \([2,-7,-4]\) 得到

\[
q(12)\equiv2\pmod4.
\]

因此 \(T\) 可逆。其十八个特征值为 \(\lambda-12\)，所以

\[
\det T=q(12).
\]

因为 \(T\Pi\subseteq N\subseteq\Pi\)，满秩线性变换的指数公式及 (1) 给出

\[
[\Pi:A]=|\det T|=2[N:A],
\qquad
\boxed{[N:A]=|q(12)|/2\text{ 为奇数}}.
\tag{2}
\]

于是

\[
A\otimes\mathbb Z_2=N\otimes\mathbb Z_2.
\]

更一般地，在任何不整除 \(|q(12)|/2\) 的素数处，两格相同。若 \(|q(12)|=2\)，则整个整数格恰有 \(A=N\)。这给规范向量格的饱和指数，而不是根向量格的指数。

## 判别群中的二阶因子

对 \(n\in N\)，有 \((x_i,n)=(y_i,n)\in\mathbb Z\)，所以 \(x_i\in N^*\)。此外

\[
2x_i=2y_i-r\in N,\qquad x_i\notin N,\qquad x_i^2=\frac52.
\]

所有 \(x_i\) 在判别群 \(N^*/N\) 中代表同一个二阶元素 \(\alpha\)。采用二次型值 \(x^2\pmod{2\mathbb Z}\) 的约定，

\[
q_N(\alpha)=\frac12\pmod{2\mathbb Z}.
\]

其双线性自配对为 \(1/2\pmod{\mathbb Z}\)，故 \(\langle\alpha\rangle\) 是非退化子群，可以正交分裂：

\[
\mathcal D(N)\cong\langle1/2\rangle\perp\mathcal D'.
\tag{3}
\]

特别地，\(\det N\) 为偶数。\(N\) 的十八阶 Gram 矩阵模二是交替矩阵，秩为偶数；既然行列式为偶数，其模二零度至少为二。因此

\[
4\mid\det N.
\tag{4}
\]

还须保留一个比判别形式更强的几何条件。若 \(x\in x_1+N\)，则 \(x+r/2\in L\)，且其范数平方为 \(x^2+1/2\)。若 \(x^2=1/2\)，就违反 \(L\) 无范数平方 \(1\) 向量的结论。结合 \(x^2\equiv1/2\pmod2\)，得到

\[
\min\{x^2:x\in x_1+N\}=\frac52.
\tag{5}
\]

该最小值由所有 \(\pm x_i\) 达到，至少有 \(118\) 个向量。式 (3) 的抽象判别形式不包含式 (5)；不能仅用一个具有相同判别式的偶格替代实际的 \(N\)。

## 共同整数关系格与 Cauchy–Binet

定义

\[
\Lambda_v=\sum_i\mathbb Zv_i=\sqrt2\Pi,\qquad
K=\ker H\cap\mathbb Z^{59},
\]

其中 \(K\) 使用 \(\mathbb R^{59}\) 的标准内积。因为 \(T\) 可逆，\((v_i)\)、\((x_i)\) 和 \((a_i)\) 的整数关系相同，均为 \(K\)。

取 \(\Lambda_v\) 的整数格基，使 \(V=UC\)，其中 \(C\) 是 \(18\times59\) 整数矩阵，列生成 \(\mathbb Z^{18}\)。令基 Gram 矩阵为 \(G=U^{\mathsf T}U\)。则

\[
H=C^{\mathsf T}GC,
\qquad
\operatorname{pdet}H=\det G\,\det(CC^{\mathsf T}).
\]

这里 \(\operatorname{pdet}\) 表示全部非零特征值的乘积。由于 \(C\) 在整数上满射，其核为本原子格；整数补基的 Gram 行列式分解给出

\[
\det K=\det(CC^{\mathsf T}).
\]

具体地，可选整数右逆 \(D\) 使 \(CD=I\)，再以 \(K\) 的基补成 \(\mathbb Z^{59}\) 的基。\(D\) 向 \(K^\perp\) 的投影为 \(C^{\mathsf T}(CC^{\mathsf T})^{-1}\)，其 Gram 矩阵是 \((CC^{\mathsf T})^{-1}\)。全空间基的 Gram 行列式为一，遂得到上述核行列式公式。

另一方面，\(\operatorname{pdet}H=q(-5)\)，而维数十八的缩放与 (1) 给出

\[
\det\Lambda_v=2^{18}\det\Pi=2^{16}\det N.
\]

故

\[
\boxed{\det N\,\det K=\frac{q(-5)}{2^{16}}=-16F(-8)}.
\tag{6}
\]

同样，规范 Gram 矩阵 \(Q\) 满足

\[
\operatorname{pdet}Q=\det A\,\det K
=\frac{q(-5)q(12)^2}{2^{18}},
\qquad
\det A=[N:A]^2\det N.
\]

因此 \(\det A,\det N,\det\Lambda_v\) 的有理平方类相同。但 \(q(-5)\) 还含 \(\det K\) 的平方类，不能直接宣称它等于上述格的平方类。

## 关系格的最短向量

\(K\) 是四十一维本原偶格。确实，\(H\equiv J\pmod2\)，所以对 \(c\in K\) 有 \(\sum_i c_i\equiv0\pmod2\)，并且 \(c^2=\sum_i c_i^2\equiv\sum_i c_i\pmod2\)。

若非零整数向量 \(c\) 的平方范数为 \(s\le5\)，则

\[
c^{\mathsf T}Hc
\ge6s-\left(\sum_i|c_i|\right)^2
\ge6s-s^2>0,
\]

其中使用整数系数的 \(|c_i|\le c_i^2\)。这与 \(c\in K\) 矛盾，因此

\[
\min(K)\ge6.
\tag{7}
\]

若等号成立，系数必为六个 \(\pm1\)，且相应六个向量切换后两两内积均为 \(-1\)；反之这样的六元正单纯形关系给出范数平方六的核向量。这是关系格的条件，不是对 \(N\) 中根数的断言。

## 完整谱上的有限记录

[标准库脚本](spectral_lattice_index.py) 只读完整输入，并以整数及有理 Horner 两种方式检查 \(q(12)\)。[记录](spectral_lattice_index.json) 保存原始哈希、每项的确切指数及式 (6) 右端。扫描约 \(0.051\) 秒，远低于首次计算六十秒限制。

* 全部 \(1718\) 项的指数为奇数，最小为 \(1\)，最大为 \(5625\)。
* 恰有 \(79\) 项的指数为 \(1\)，其零起始源编号全部保存在记录中。
* \(v_2(q(-5))\) 从 \(20\) 至 \(67\)。由 (4) 和关系格偶性得到的弱整除条件在这些输入上自动成立。
* 新增谱排除数为零。单独格判别式、完整判别形式和几何实现仍未确定。

主要用途是把规范向量生成格的饱和问题约束为精确的有限奇指数问题；对于指数一的 \(79\) 个谱，可直接把全部规范向量生成格视为 \(N\)。指数、共同核乘积及判别形式推导已通过 [独立审查](spectral-lattice-index-audit.md)。

从仓库根重放：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_lattice_index.py --output research/equiangular-lines-dimension-18/work/spectral_lattice_index.json
```
