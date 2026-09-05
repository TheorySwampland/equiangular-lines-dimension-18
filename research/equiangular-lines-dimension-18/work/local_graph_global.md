# 规范偶格向量的全局奇偶条件

状态：部分进展。以下必要条件覆盖全部 59 条假设，不要求出现 730 边基点，也不要求五类端点结构。它们尚未构成不存在性证明。记录日期：2026-09-06。

本阶段完整重读了 `ENTRY.md`、[`forum-8-local-graph.md`](forum-8-local-graph.md) 和 [`当前结果`](../output/result.md)。没有搜索外部研究文献，没有修改旧文件。

## 设定

沿用已经证明的角和秩化约。令

\[
H=S+5I=V^{\mathsf T}V\succeq0,\qquad
\operatorname{rank}H=18,
\]

其中 \(V\) 的列 \(v_i\) 范数平方为 5、两两内积为 \(\pm1\)。令 \(F=VV^{\mathsf T}\)，仿射格为

\[
r=\sqrt2e_0,\qquad y_i=(v_i+e_0)/\sqrt2,\qquad
L=\langle r,y_1,\ldots,y_{59}\rangle_{\mathbb Z}.
\]

已知 \(L\) 为整数格，不含范数平方为 1 的向量。规范向量为

\[
a_i=\frac{(F-17I)v_i}{\sqrt2}\in L\cap r^\perp,
\qquad a_i^2=2(731-m_i),
\]

其中 \(m_i\) 是以第 \(i\) 条线为基点得到的局部图边数。所有 \(m_i\) 同奇偶且不超过 730。

定义两个整数矩阵

\[
M_{ij}=(a_i,y_j),\qquad Q_{ij}=(a_i,a_j).
\]

由坐标定义，

\[
M=\frac12(S+5I)(S-12I),\qquad
Q=\frac12(S+5I)(S-12I)^2.
\]

\(M\) 的实秩至多为 18，\(Q\) 半正定且秩至少为 17。后一个下界沿用现有证明；以下秩论证仅使用前一个上界。

## Euler 代表的二进制秩至多十六

考虑任一选择符号后的 59 顶点负号图，令其邻接矩阵为 \(A_0\)、度向量为 \(\delta=A_0\mathbf1\)。在 \(\mathbb F_2\) 上定义

\[
E=A_0+\delta\mathbf1^{\mathsf T}+\mathbf1\delta^{\mathsf T}.
\]

这是该 switching 类的唯一全偶度图代表。确实，\(E\mathbf1=0\)，而按度奇偶切换正好得到 \(E\)；任意另一 switching 若仍使度全偶，其切换集合只能为空集或全集，二者不改变图。

**命题 1。** 对全部候选，

\[
M\equiv J+E\pmod2,\qquad Q\equiv E\pmod2,
\qquad \operatorname{rank}_{\mathbb F_2}E\leq16.
\]

**证明。** 对 \(i\ne j\)，令 \(d_{ij}\) 为经过该两条线的负三角形数。检查该对是否为 \(A_0\) 的边，分别计数共同和不同符号，得到

\[
d_{ij}\equiv\delta_i+\delta_j+(A_0)_{ij}=E_{ij}\pmod2.
\]

已知 \(M_{ii}=-1\)、\(M_{ij}=S_{ij}(25-d_{ij})\)，所以 \(M\equiv J+E\)。另一方面，\(Q=(S-12I)M\)。因 \(S-12I\equiv I+J\)、\(JE=0\)、\(J^2=J\)（阶数 59 为奇数），

\[
Q\equiv(I+J)(J+E)=E.
\]

在 \(\mathbb F_2^{59}\) 上，\(\mathbf1\notin\mathbf1^\perp\)。因此有直和分解

\[
\mathbb F_2^{59}=\langle\mathbf1\rangle\oplus\mathbf1^\perp.
\]

\(J+E\) 在第一项上为恒等，在第二项上等于 \(E\)，故

\[
\operatorname{rank}_{\mathbb F_2}M
=1+\operatorname{rank}_{\mathbb F_2}E\leq18.
\]

最后，\(E\) 对称且对角为零，故是交替矩阵，秩为偶数。因此其秩至多为 16。

这是对全 switching 类的必要条件，不能仅凭某个局部图的普通邻接二进制秩代替：必须先使用上述唯一 Euler 代表。

## 所有符号和属于同一格陪集

**命题 2。** 对任意 \(\varepsilon\in\{-1,1\}^{59}\)，令

\[
z_\varepsilon=\sum_{i=1}^{59}\varepsilon_i a_i.
\]

则

\[
z_\varepsilon-r\in2L,\qquad z_\varepsilon\perp r,
\qquad z_\varepsilon^2\equiv2\pmod4,
\qquad z_\varepsilon^2\geq6.
\]

等号 \(z_\varepsilon^2=6\) 会给出格根

\[
w_\varepsilon=\frac{z_\varepsilon-r}{2}\in L,
\qquad w_\varepsilon^2=2,
\qquad (r,w_\varepsilon)=-1.
\]

**证明。** 规范向量的仿射格坐标为

\[
a_i=\sum_j(S_{ij}-12\delta_{ij})y_j
-\frac12\sum_j(S_{ij}-12\delta_{ij})r.
\]

此处 \(\delta_{ij}\) 是 Kronecker 符号；下面 \(\delta_j\) 仍表示负号图的顶点度。令 \(e\) 是 \(A_0\) 的边数。求列系数和及总系数和，得到

\[
\sum_i a_i
=2\sum_j(23-\delta_j)y_j-(1357-2e)r.
\]

所以

\[
\sum_i a_i-r
=2\left[\sum_j(23-\delta_j)y_j-(679-e)r\right]\in2L.
\]

改变一个符号只减去 \(2a_i\)，故所有符号和都与 \(r\) 同余模 \(2L\)。由于它们与 \(r\) 正交，

\[
w_\varepsilon=\frac{z_\varepsilon-r}{2}\in L,
\qquad w_\varepsilon^2=\frac{z_\varepsilon^2+2}{4}\in\mathbb Z.
\]

因而 \(z_\varepsilon^2\equiv2\pmod4\)。半正定性先给出 \(z_\varepsilon^2\geq2\)，而值 2 会产生范数平方为 1 的 \(w_\varepsilon\)，已经排除。故 \(z_\varepsilon^2\geq6\)。其余结论直接由等号计算得到。

用规范 Gram 矩阵表示，此命题给出全部 \(2^{59}\) 个符号向量上的必要不等式

\[
\boxed{\varepsilon^{\mathsf T}Q\varepsilon\geq6,
\qquad \varepsilon^{\mathsf T}Q\varepsilon\equiv2\pmod4.}
\]

这比单独检查规范向量的范数涉及更多信息，但目前没有证明某个符号和一定达到 6 或小于 6。它不能被报告为已经强迫出现根。

## 三阶矩与规范根计数

令 18 个非 \(-5\) 特征值为 \(11+y_j\)，并写 \(p_3=\sum_jy_j^3\)。已知

\[
\sum_i m_i=\frac{171535-p_3}{4}.
\]

每个负三角形被数三次，所以 \(\sum_i m_i\) 是 3 的倍数；所有 \(m_i\) 又同奇偶。结合这两点，得到

\[
\begin{array}{c|c}
\text{全部 }m_i\text{ 的奇偶}&p_3\pmod{24}\\ \hline
\text{偶}&7\\
\text{奇}&19
\end{array}
\]

在偶数分支中，令 \(\rho=\#\{i:m_i=730\}\) 为规范根数（按向量索引计数）。其他 \(m_i\leq728\)，所以

\[
\frac{171535-p_3}{4}\leq730\rho+728(59-\rho),
\]

从而

\[
\rho\geq\max\left(0,\left\lceil\frac{-273-p_3}{8}\right\rceil\right).
\]

特别地，\(p_3=-305\) 强迫至少四个规范根，\(p_3=-281\) 强迫至少一个。若偶数分支完全没有规范根，则 \(p_3\geq-273\)，再结合模 24 条件可写成 \(p_3\geq-257\)。这些是条件的根数结论，尚未覆盖全部谱。

## 仅凭标量条件不能闭合的例子

以下都是形式谱和计数模型，不是实际 Gram 矩阵构造，也没有验证它们通过所有其他实现性筛选。

* 形式谱 \(\{(-5)^{41},5,10,11^9,13^7\}\) 满足所有已给的一、二阶矩、\(11\) 重数至少为 5，且 \(p_3=-161\)。它与 45 个 \(m_i=728\)、14 个 \(m_i=726\) 的无规范根计数兼容。
* 形式谱 \(\{(-5)^{41},5,11^{11},13^5,14\}\) 同样满足这些标量条件，\(p_3=-149\)，与 14 个 \(m_i=729\)、45 个 \(m_i=727\) 的计数兼容。

因此一至三阶矩、共同奇偶以及规范范数总量本身不能证明规范根一定存在。下一步必须联用 \(Q\) 的具体内积、符号和条件、局部图切换耦合或更多谱实现性条件。

## 核验与下一步

[`local_graph_global_check.py`](local_graph_global_check.py) 在任意 59 阶随机 Seidel 矩阵上精确检查两个整数矩阵的模 2 恒等式、Euler 代表、格坐标陪集公式和若干符号和的模 4 关系；这些测试矩阵不满足所需半正定性，不是候选。脚本还检查两个标量反例模型和规范根计数常数。只使用标准库，耗时远少于本阶段的 60 秒计算限制。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/local_graph_global_check.py
```

命题 2 的格坐标和无范数 1 论证另经独立子代理逐项复核。命题 1 的模 2 恒等式由两路推导交叉检查。当前没有运行符号和的全枚举，也没有运行新的图实现搜索。

最直接的后续用途是：对具体候选 Seidel 或局部图实现加入 \(\operatorname{rank}_{\mathbb F_2}E\leq16\) 筛选，并将 \(\min_{\varepsilon\in\{-1,1\}^{59}}\varepsilon^{\mathsf T}Q\varepsilon\geq6\) 作为全局格证书检查。对尚未构造出的纯谱，这两个条件还没有被转化为足够强的仅系数约束。
