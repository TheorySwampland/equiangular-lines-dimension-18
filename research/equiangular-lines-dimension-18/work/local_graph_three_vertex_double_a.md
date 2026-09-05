# 排除两个同型度 25 异常点

状态：已排除一个条件重数模式。本文沿用 [三根几何](local_graph_three_vertex_root.md) 和 [五类框架约束](local_graph_three_vertex_frame.md)，证明 730 边、恰有三个度 24 顶点的分支中，全部异常点不能恰为两个同型 \(A_i\) 点。本结论不排除包含更多异常点的模式，也不是一般 59 条等角线的不存在性证明。

本文已完整阅读本单元 [ENTRY.md](../ENTRY.md)。证明只用投影、奇偶性和十三维迹不等式，没有使用联网研究文献、图搜索、谱枚举或未经证明的分类。

## 类大小与奇偶亏损

按三个核心顶点置换，可令两个异常点均为 \(A_3\)。取前述记录中的五个正交坐标轴 \(e_0,\ldots,e_4\)。这两个原向量具有相同投影

$$
p=-e_1-e_2-e_4.
$$

正常类的投影依次是 \(-e_0,-e_1,-e_2,-e_3,e_4\)。由已证明的类大小公式，

$$
n=(13,9,9,11,11),\qquad
\sum_i n_i=53,\qquad \sum_i n_i^2=573.
$$

令 \(X_i\) 为正常残量类，\(m_i\) 为类内内积 \(-2\) 的边数，并令 \(\delta_i=n_i-m_i\)。每个正常残量的平方范数为 4，同类内积为 \(0,-2\)，异类内积为 \(\pm1\)。因此

$$
\left\|\sum_{z\in X_i}z\right\|^2=4\delta_i\ge0.
$$

若 \(\delta_i=0\)，半正定 Gram 矩阵 \(4I-2A_i\) 将全一向量送到零，迫使内部图为 2 正则。每个圈的残量和为零；与任一其他正常类的残量配对，排除奇圈。因此 \(\delta_i=0\) 迫使 \(n_i\) 为偶数。这里五个类大小全为奇数，所以

$$
\boxed{\delta_i\ge1,\qquad \sum_i\delta_i\ge5.}
$$

无需确定这些整数亏损的完整列表。

## 两个异常点迫出的正交性

两个异常残量的平方范数都是 2。由于相同投影的平方范数为 3，原向量之间的内积 \(\pm1\) 迫使残量内积为 \(-2\)；它们因而可以记为 \(x,-x\)，其中 \(x^2=2\)。

对任何正常残量 \(z\)，令 \(d\) 为其单位投影与 \(p\) 的内积，并记 \(t=(x,z)\)。两个异常点均须与原向量兼容，所以同时要求

$$
d+t\in\{-1,1\},\qquad d-t\in\{-1,1\}.
$$

在正常类 \(X_0,X_3\) 中，\(d=0\)，故 \(t=\pm1\)。在 \(X_1,X_2\) 中，\(d=1\)；在 \(X_4\) 中，\(d=-1\)。后三类都只能有 \(t=0\)。这里的正交性由同时兼容两个反向残量直接强迫，不要求正常类向量和为零。

定义正常框架算子和单个异常框架算子

$$
T_i=\sum_{z\in X_i}zz^{\mathsf T},\qquad
U=\sum_{i=0}^4T_i,\qquad T_x=xx^{\mathsf T}.
$$

于是

$$
\bigl(\operatorname{tr}(T_0T_x),\ldots,
\operatorname{tr}(T_4T_x)\bigr)=(13,0,0,11,0),
\qquad \operatorname{tr}(UT_x)=24.
$$

## 总框架的十三维矛盾

正常框架的精确迹公式为

$$
\operatorname{tr}T_i=4n_i,\qquad
\operatorname{tr}(T_i^2)=24n_i-8\delta_i,\qquad
\operatorname{tr}(T_iT_j)=n_in_j\quad(i\ne j).
$$

所以

$$
\begin{aligned}
\operatorname{tr}U&=4\cdot53=212,\\
\operatorname{tr}(U^2)
&=24\cdot53-8\sum_i\delta_i+(53^2-573)\\
&=3508-8\sum_i\delta_i\le3468.
\end{aligned}
$$

两个异常点的框架贡献相同，故全部 55 个残量的框架算子是

$$
T=U+2T_x.
$$

由于 \(\operatorname{tr}T_x=2\)、\(\operatorname{tr}(T_x^2)=4\)，有

$$
\operatorname{tr}T=216,
$$

以及

$$
\begin{aligned}
\operatorname{tr}(T^2)
&=\operatorname{tr}(U^2)+4\operatorname{tr}(UT_x)
 +4\operatorname{tr}(T_x^2)\\
&\le3468+4\cdot24+4\cdot4=3580.
\end{aligned}
$$

所有残量都位于至多十三维空间。对 \(T\) 的非负特征值应用 Cauchy–Schwarz，必须有

$$
(\operatorname{tr}T)^2\le13\operatorname{tr}(T^2).
$$

但刚才的界给出

$$
\boxed{46656=216^2\le13\cdot3580=46540,}
$$

矛盾。因此全部异常点恰为两个同型 \(A_i\) 的模式被排除。

上述反向残量配对、奇偶亏损和最终迹常数均经另一子代理独立复核。证明不依赖计算证书或有限列表。

结合此前对两个同型 \(D_i\) 的排除，若异常点总数为 2，则它们必属不同类型。冻结的 [框架记录](local_graph_three_vertex_frame.md) 中 13 种剩余重数模式，因本文结果减少为 12 种；这些模式仍只是必要条件，尚未得到完整配置或一般排除。
