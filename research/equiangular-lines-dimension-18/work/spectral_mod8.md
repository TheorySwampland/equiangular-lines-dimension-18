# 模八恢复与障碍

本批证明了一个 Euler 图的模八恢复恒等式，但没有得到新的谱排除。[程序](spectral_mod8.py) 对冻结的 1214 个强模四候选逐一检验：全部可形式满足本式及所检验的基本邻接特征多项式条件。[结果](spectral_mod8.json) 绑定原始谱源与强模四结果的 SHA-256；没有修改这两个输入，也没有把形式邻接多项式误作图实现。

## Euler 恢复

令 \(A\) 是任意奇数阶 \(n\) 的 Euler 图邻接矩阵，\(A\mathbf1=2d\)，边数为 \(m=\mathbf1^Td\)。这里使用邻接变量 \(x\)，令

\[
M=xI+A,\qquad f=\det M,\qquad
r=\mathbf1^T\operatorname{adj}(M)\mathbf1,\qquad P=2f-r.
\]

从 \(x\mathbf1=M\mathbf1-2d\) 得到精确恒等式

\[
x^2P=(2x^2-nx+2m)f-4d^T\operatorname{adj}(M)d.
\tag{1}
\]

可在 \(\mathbb F_2(x)\) 上计算最后一个二次型。对任意列向量 \(v\)，取 \(w=M^{-1}v\)。由于 \(A\) 对称且零对角，\(w^TAw=0\)；由于 \(A\mathbf1=0\) 模二，又有 \(\mathbf1^TM^{-1}=x^{-1}\mathbf1^T\)。因此

\[
v^TM^{-1}v=w^TMw
=x(\mathbf1^Tw)^2
=x^{-1}(\mathbf1^Tv)^2.
\]

乘以 \(f\) 并取 \(v=d\)，得到多项式同余

\[
d^T\operatorname{adj}(M)d\equiv m\,f/x\pmod2.
\tag{2}
\]

将 (1) 乘以 \(x\)，用 (2) 得

\[
x^3P\equiv Kf\pmod8,\qquad
K=2x^3-nx^2+2mx-4m.
\]

定义 \(L=-2m-nx-2x^2-4nx^3\)。直接乘法给 \(KL\equiv x^3\pmod8\)：其中只需 \(n^2\equiv1\pmod8\) 及 \(m(n-m)\) 为偶数。乘以 \(L\)，再逐系数取消单项式 \(x^3\)，得到任意奇数阶的严格结论

\[
\boxed{f\equiv(-2m-nx-2x^2-4nx^3)P\pmod8.}
\tag{3}
\]

在 \(n=59\) 时，式 (3) 化为

\[
f\equiv(4x^3-2x^2+5x-2m)P\pmod8.
\tag{4}
\]

## 候选检验

写 \(P=2x^{59}-59x^{58}+\sum_{j\ge3}p_jx^{59-j}\)，并记邻接多项式的降幂系数为 \(a_j=[x^{59-j}]f\)。由 \(a_2=-m\)，式 (4) 要求

\[
m\equiv59p_3+2p_4+4\cdot59p_5\pmod8.
\]

对每个候选，取这个边数模八代表，再按 (4) 重建 \(f\bmod8\)。程序检查超出 59 次的系数全部消失、首项为一、迹为零、\(a_2=-m\)，以及所有奇数下标的降幂系数为偶数。最后一项是零对角对称邻接矩阵特征多项式的必要条件。1214 个候选全部通过，因此这些条件没有带来新增排除。

这些基本条件的自动性也可直接证明，不依赖候选样本。对一般奇数 \(n\)，只用 \(p_0=2,p_1=-n,p_2=0\)、\(P\bmod2\) 为平方及上面的 \(m\) 公式即可。\(LP\) 超过 \(n\) 次的三个系数依次为 \(-8n,4(n^2-1),0\)，均为零模八；其首项系数为 \(n^2-4m-4np_3\equiv1\)，降幂系数 \(a_1=2nm-2p_3-4np_4\equiv0\)，而 \(a_2\) 按定义为 \(-m\)。若 \(i\) 为奇数，则恢复系数 \(a_i\equiv p_{i+1}\equiv0\pmod2\)。因而单独使用这些条件甚至没有超出原模二平方限制。

候选的变量转换为

\[
P(x)=(x-6)(x+2)^{41}F(x-6).
\]

这里的 \(m\bmod8\) 只是一项必要的形式数据，未宣称存在具有该边数的 Euler 图。

## Pfaffian 提升的缺口

强模四证明中的平方根只能无代价地取零一代表到模四。若 \(H=H_0+2V\)，则

\[
H^2\equiv H_0^2+4(H_0V+V^2)\pmod8.
\]

已知 \(H_0=t^{21}h\) 不意味着 \(V\) 的低阶项消失。这些项可以被行列式的模八修正抵消，故不能直接重复模四的取消论证。

还有一个严格的形式构造，说明仅保留原 Pfaffian 条件、次数首项和精确谱因子不能产生新模八比特。对任意通过强模四条件、具有固定首项 \(F=2t^{17}-7t^{16}-4t^{15}+\cdots\) 的候选，取 \(h\) 为 \(\sqrt{F\bmod2}\) 的零一代表，记 \(h_8=1\)、\(h_7=[t^7]h\)，定义

\[
Q_*=t(t+8)^{41}F,\quad H_0=t^{21}h,\quad
W=\frac{Q_*-(1+2t)H_0^2}{4}\in\mathbb Z[t].
\]

这里 \(\deg W\le58\)，且 \([t^{58}]W=162-h_7\)。任取次数至多 58 的整数多项式 \(U\)，令

\[
p=tH_0^2+2U,\qquad r=-H_0^2+4(U-W).
\]

于是 \(2p-r=Q_*\) 精确成立，并且 \(p\equiv tH_0^2\pmod2\)、\(r\equiv-H_0^2\pmod4\)、\(r\equiv p'\pmod2\) 同时成立。取 \([t^{58}]U=177-h_7\)，还可保证

\[
p=t^{59}+354t^{58}+\cdots,\qquad r=59t^{58}+\cdots.
\]

\(r\) 甚至是一个 58 阶偶对角对称多项式矩阵的行列式：取直和中的一个块

\[
\begin{pmatrix}2&H_0\\H_0&2(U-W)\end{pmatrix}
\]

和 28 个 \(\begin{pmatrix}0&1\\1&0\end{pmatrix}\) 块即可。这并未实现 Seidel 矩阵；缺失的恰好是 \(p=\det B\)、\(r=\mathbf1^T\operatorname{adj}(B)\mathbf1\) 来自同一个图诱导线性矩阵 \(B=(t+6)I+A\) 的约束。继续寻找新比特必须保留该结构。

## 有限检查

程序可枚举所有 3、5、7 阶 Euler 图代表，分别为 2、64、32768 个；观察到的模八谱模式分别为 2、7、44 个。它还在每个阶数的前至多 64 个图上精确重算邻接特征多项式，核对一般奇数阶恒等式 (3)。有限检查仅补充证明，不构成 59 阶模式的完备分类。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_mod8.py
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_mod8.py --small-graph-check
```
