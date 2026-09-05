# 排除双边匹配及其三点子模式

状态：已排除两个条件重数模式。本文沿用[三个度 24 顶点的根几何](local_graph_three_vertex_root.md)与[五类框架约束](local_graph_three_vertex_frame.md)，证明在 730 边、恰有三个度 24 顶点的分支中，全部异常点不能恰为 \(2A_i+2D_i\)，也不能恰为 \(A_i+2D_i\)。第一项排除四点的两个不相交双边模式；第二项排除其中一个三点子模式。这里的结论均针对完整异常点集合，并非禁止较大集合包含指定的子集。

本文已完整阅读本单元 [ENTRY.md](../ENTRY.md)。证明只使用投影、整数亏损、残量和与十三维迹不等式，没有使用联网研究文献、图搜索或谱枚举。这些结论仍然只是一般 59 条等角线问题的条件分支进展。

## 共同记号与配对

按三个核心顶点置换，取类型指标为 3。原向量的平方范数为 5，彼此内积为 \(\pm1\)。在已构造的五个正交单位坐标轴上，正常类 \(\mathcal X_0,\ldots,\mathcal X_4\) 的投影依次为

$$
-e_0,-e_1,-e_2,-e_3,e_4,
$$

而 \(A_3,D_3\) 的投影分别为

$$
p_A=-e_1-e_2-e_4,\qquad p_D=-e_0+e_3+e_4.
$$

正常残量的平方范数为 4，异常残量的平方范数为 2；全部残量位于至多十三维空间，统一嵌入 \(\mathbb R^{13}\)。根几何已经证明同型异常残量反向，而 \(A_3\) 与 \(D_3\) 的异常残量正交。因此两个 \(D_3\) 残量可记为 \(y,-y\)，一个或两个 \(A_3\) 残量分别记为 \(x\) 或 \(x,-x\)，且

$$
x^2=y^2=2,\qquad (x,y)=0.
$$

对任一正常残量 \(z\)，从原向量内积减去投影内积，得到下表。最后一列同时使用了两个 \(D_3\) 点：若单个 \(y\) 的内积只能取 \(0,-2\) 或 \(0,2\)，与 \(-y\) 同时兼容就迫使该内积为零。

| 正常类 | 与单个 \(A_3\) 残量 \(x\) 的内积 | 与成对 \(D_3\) 残量中 \(y\) 的内积 |
| --- | --- | --- |
| \(\mathcal X_0\) | \(\pm1\) | \(0\) |
| \(\mathcal X_1\) | \(0,-2\) | \(\pm1\) |
| \(\mathcal X_2\) | \(0,-2\) | \(\pm1\) |
| \(\mathcal X_3\) | \(\pm1\) | \(0\) |
| \(\mathcal X_4\) | \(0,2\) | \(0\) |

若 \(A_3\) 也出现两个，则同样的反向配对论证进一步迫使 \((x,z)=0\) 于第 1、2、4 类。

记 \(n_i=|\mathcal X_i|\)，令类内内积 \(-2\) 的边数为 \(m_i\)，并定义

$$
\begin{gathered}
\delta_i=n_i-m_i,\qquad D=\sum_{i=0}^4\delta_i,\qquad
s_i=\sum_{z\in\mathcal X_i}z,\\
T_i=\sum_{z\in\mathcal X_i}zz^{\mathsf T},\qquad
U=\sum_{i=0}^4T_i,\qquad X=xx^{\mathsf T},\quad Y=yy^{\mathsf T}.
\end{gathered}
$$

五类框架给出的精确恒等式为

$$
\begin{gathered}
\|s_i\|^2=4\delta_i,\qquad
\operatorname{tr}T_i=4n_i,\qquad
\operatorname{tr}(T_i^2)=24n_i-8\delta_i,\\
\operatorname{tr}(T_iT_j)=n_in_j\quad(i\ne j),\qquad
\delta_i\ge0,\qquad n_i\text{ 为奇数}\Longrightarrow\delta_i\ge1.
\end{gathered}
$$

最后的奇偶结论可直接复核：若 \(\delta_i=0\)，半正定类内 Gram 矩阵 \(4I-2A_i\) 将全一向量送到零，故内部图 2 正则。每个圈的残量和为零；与另一个非空正常类的任意残量配对，可排除奇圈。因此零亏损类只能含偶数个点。

若 \(N=\sum_i n_i\)，这些公式合并为

$$
\operatorname{tr}U=4N,\qquad
\operatorname{tr}(U^2)=24N+N^2-\sum_i n_i^2-8D.
\tag{1}
$$

## 四点双边匹配

设全部异常点恰为 \(2A_3+2D_3\)。类大小公式给出

$$
n=(11,9,9,13,9),\qquad N=51,\qquad \sum_i n_i^2=533.
$$

五个类大小均奇，故 \(D\ge5\)。两对反向残量及配对表给出

$$
\operatorname{tr}(UX)=n_0+n_3=24,\qquad
\operatorname{tr}(UY)=n_1+n_2=18.
$$

全部残量的框架算子为 \(T=U+2X+2Y\)。由于

$$
\operatorname{tr}X=\operatorname{tr}Y=2,\qquad
\operatorname{tr}(X^2)=\operatorname{tr}(Y^2)=4,\qquad
\operatorname{tr}(XY)=0,
$$

式 \(1\) 给出

$$
\begin{aligned}
\operatorname{tr}T&=4\cdot51+8=212,\\
\operatorname{tr}(U^2)&=3292-8D\le3252,\\
\operatorname{tr}(T^2)
&=\operatorname{tr}(U^2)+4\operatorname{tr}(UX)
+4\operatorname{tr}(UY)+4\operatorname{tr}(X^2)+4\operatorname{tr}(Y^2)\\
&\le3252+96+72+16+16=3452.
\end{aligned}
$$

十三维 Cauchy–Schwarz 不等式却要求

$$
44944=212^2=(\operatorname{tr}T)^2
\le13\operatorname{tr}(T^2)\le13\cdot3452=44876,
$$

矛盾。因此四点双边匹配模式不可能。

## 一个度 25 与两个同型度 26 异常点

设全部异常点恰为 \(A_3+2D_3\)。这时

$$
n=(11,10,10,13,8),\qquad N=52,\qquad \sum_i n_i^2=554.
$$

记 \(k_1,k_2\) 为第 1、2 类中与 \(x\) 内积为 \(-2\) 的点数，\(k_4\) 为第 4 类中与 \(x\) 内积为 \(2\) 的点数，并令

$$
K=k_1+k_2+k_4.
$$

由于相应类的非零内积符号一致，Cauchy–Schwarz 给出

$$
4k_i^2=(x,s_i)^2\le x^2s_i^2=8\delta_i,
\qquad i\in\{1,2,4\}.
$$

所以 \(k_i^2\le2\delta_i\)，再由 \(k_i,\delta_i\) 的非负整数性可得 \(k_i\le\delta_i\)：\(k_i=0,1\) 时直接成立，\(k_i\ge2\) 时有 \(k_i^2/2\ge k_i\)。第 0、3 类为奇数类，故

$$
D-K=\delta_0+\delta_3+
\sum_{i\in\{1,2,4\}}(\delta_i-k_i)\ge2.
\tag{2}
$$

配对表和式 \(1\) 给出

$$
\operatorname{tr}(UX)=24+4K,\qquad
\operatorname{tr}(UY)=20,\qquad
\operatorname{tr}(U^2)=3398-8D.
$$

全部残量的框架算子此时为 \(T=U+X+2Y\)，因此

$$
\begin{aligned}
\operatorname{tr}T&=214,\\
\operatorname{tr}(T^2)
&=3398-8D+2(24+4K)+4\cdot20+4+16\\
&=3546-8(D-K).
\end{aligned}
\tag{3}
$$

若整数 \(D-K\ge3\)，则

$$
45796=214^2\le13\operatorname{tr}(T^2)
\le13\cdot3522=45786,
$$

矛盾。结合式 \(2\)，只剩

$$
\boxed{D-K=2,\qquad\operatorname{tr}(T^2)=3530.}
\tag{4}
$$

### 两个异常方向的迹下界

取正交单位向量 \(e=x/\sqrt2,f=y/\sqrt2\)。它们在 \(T\) 上的二次型值为

$$
(e,Te)=14+2K,\qquad(f,Tf)=14.
$$

其正交补为十一维，\(T\) 在该空间上的压缩记为 \(C\)，所以

$$
\operatorname{tr}C=186-2K.
$$

在适应该正交分解的矩阵中，\(\operatorname{tr}(T^2)\) 是全部条目的平方和。先舍去非对角块，再对十一维块应用 Cauchy–Schwarz，得到

$$
\begin{aligned}
\operatorname{tr}(T^2)
&\ge (14+2K)^2+14^2+\frac{(186-2K)^2}{11}\\
&=\frac{38908-128K+48K^2}{11}=:F(K).
\end{aligned}
\tag{5}
$$

该二次函数的最小点为 \(K=4/3\)，在 \(K\ge2\) 上严格增加。又有

$$
F(0)=\frac{38908}{11}>3530,\qquad
F(1)=\frac{38828}{11}=3530-\frac2{11},\qquad
F(2)=\frac{38844}{11}>3530.
$$

所以非负整数 \(K\) 只能为 1。式 \(2\)、\(4\) 的等号条件于是迫使

$$
D=3,\qquad \delta_0=\delta_3=1,\qquad
\delta_i=k_i\quad(i\in\{1,2,4\}),
$$

其中 \(k_1,k_2,k_4\) 恰有一个为 1，其余为零。

### 排除第 4 类的唯一非零配对

需要使用全部残量的和为零。这个恒等式可由规范根定义直接核对：切换后基点 \(v_0\) 与其他 \(v_j\) 的内积均为 1，故

$$
F_{\mathrm{full}}v_0=5v_0+\sum_{j\ne0}v_j
=4v_0+\sum_jv_j.
$$

由 \(\sqrt2a=(F_{\mathrm{full}}-17I)v_0\)，得到

$$
\sum_jv_j=13v_0+\sqrt2a.
$$

右端位于已取出的五维空间，故全部残量和为零。在当前模式中，异常残量和为 \(x+y-y=x\)，因而

$$
\sum_{i=0}^4s_i=-x,\qquad
\sum_{i=0}^4(x,s_i)=-2.
\tag{6}
$$

第 0、3 类分别有 11、13 个 \(\pm1\) 配对，所以 \((x,s_0),(x,s_3)\) 都是奇整数。同时 \(\delta_0=\delta_3=1\) 给出

$$
|(x,s_i)|\le\sqrt{x^2s_i^2}=\sqrt8<3
\quad(i=0,3),
$$

故这两个奇整数都只能为 \(\pm1\)。若 \(k_4=1\)，则 \(k_1=k_2=0\)，其余三类的配对和依次为 \(0,0,2\)。于是式 \(6\) 左端等于

$$
(x,s_0)+(x,s_3)+2\ge0,
$$

不可能为 \(-2\)。因此 \(k_4=0\)。

### 唯一交叉项的矛盾

现在 \(k_1,k_2\) 恰有一个为 1。配对表表明，第 0、3、4 类的每个残量都与 \(y\) 正交；第 1、2 类中，只有一个残量 \(z_*\) 与 \(x\) 非正交，而且

$$
(x,z_*)=-2,\qquad(y,z_*)=\pm1.
$$

异常残量对 \((e,Tf)\) 的贡献全为零。因此

$$
(e,Tf)=\frac12\sum_{z\text{ 正常}}(x,z)(y,z)
=\frac12(x,z_*)(y,z_*)=\pm1.
$$

在式 \(5\) 的矩阵平方和中保留这个非对角条目及其对称条目，即得

$$
\operatorname{tr}(T^2)
\ge F(1)+2(e,Tf)^2
=\frac{38850}{11}
=3530+\frac{20}{11}>3530,
$$

与式 \(4\) 矛盾。由此排除全部异常点恰为 \(A_3+2D_3\) 的模式。

## 核验与适用范围

两项证明的投影符号与全部迹常数均已逐项复核；三点证明另由子代理从五类投影和规范根定义独立重建，包含整数性、均值与最后非对角项的核验。附加的精确有理算术只核对文中常数，不枚举任何配置。

四点异常集合在根条件下只可能是四圈或两个不相交双边。本文排除后者，因此四点时仅剩四圈模式。三点结论另排除了完整集合 \(A_i+2D_i\)。本文没有排除三点的其他模式，也没有在一般配置中证明 730 边基点或恰有三个度 24 顶点必然存在。
