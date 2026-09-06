# 数域配对的阶与模四条件

本文只做理论审查，确认 Euler 切换给出一个可直接作用于精确数域平方根证书的模四必要条件。没有运行新的类型筛选、图枚举或线性规划，没有给出新增父谱排除。

## 整数阶中的平方根

设 $S$ 为 59 阶 Seidel 矩阵，$\chi$ 为其特征多项式，$m\in\mathbb Z[x]$ 为首一最小多项式。因为 $S$ 对称，$m$ 是 $\chi$ 的平方自由部分。令 $R=\chi/m$、$h_i=\chi_i/R$，并定义整系数矩阵多项式

\[
B(x,S)=\frac{m(x)I-m(S)}{xI-S}
=\sum_{j=0}^{e-1}b_j(x)S^j,
\qquad e=\deg m.
\]

商式由多项式恒等式解释，不要求数值矩阵可逆。若 $m(x)=\sum_{k=0}^e a_kx^k$，则

\[
b_j(x)=\sum_{k=j+1}^e a_kx^{k-1-j}\in\mathbb Z[x].
\]

由 $\operatorname{adj}(xI-S)=R(x)B(x,S)$ 得 $B_{ii}=h_i\in\mathbb Z[x]$。选定首一不可约因子 $q\mid m$，并要求 $q$ 在原 $\chi$ 中的重数恰为一。对 $q(\theta)=0$，

\[
B(\theta,S)=m'(\theta)E_\theta
\]

为秩一矩阵，因此

\[
B_{ij}(\theta)^2=h_i(\theta)h_j(\theta).
\tag{1}
\]

真实非对角根必须属于 $\mathbb Z[\theta]$。因 $q$ 首一，$1,\theta,\ldots,\theta^{\deg q-1}$ 是该阶的整数基；把一个域元素约成次数小于 $\deg q$ 的有理多项式后，其全部系数为整数，当且仅当它属于 $\mathbb Z[\theta]$。仅检查它是代数整数不够：最大整数环 $\mathcal O_K$ 可能严格大于 $\mathbb Z[\theta]$。

## Euler 切换与矩阵幂

令负图邻接矩阵为 $H$，故 $S=J-I-2H$。59 为奇数，每个切换类都存在负图各度为偶数的代表。具体地，令 $p_i=\deg_H(i)\bmod2$，对顶点集合的指示向量 $u$ 进行切换，度数奇偶变为

\[
p'_i=p_i+u_i+\sum_j u_j\pmod2.
\]

奇度顶点数为偶数，故取 $u=p$ 即得到 Euler 代表。若两个有相同顶点标签的 Euler 代表切换等价，上式迫使 $u$ 为常向量；切换空集或全集均不改变图。因此该代表唯一。

以下固定此代表，令 $d=H\mathbf1$，其分量全偶。直接展开给

\[
S^2=I+57J-2(\mathbf1d^T+d\mathbf1^T)+4H+4H^2
\equiv I+J\pmod4,
\]

且 $SJ\equiv JS\equiv2J\pmod4$。由 $J^2=59J$ 归纳得到

\[
S^j\equiv
\begin{cases}
I+J,&j\ge2\text{ 为偶数},\\
S+2J,&j\ge3\text{ 为奇数}.
\end{cases}
\tag{2}
\]

切换是对角符号矩阵的共轭。它保持每个带标签的 $\chi_i$、$h_i$ 和删除类型不变，同时把 $B_{ij}$ 乘以两个端点符号的乘积。因此冻结的删除类型和数域数据可以直接沿用；式 (2) 的矩阵代表必须理解为 Euler 代表。

## 配对剩余类

记

\[
A(x)=\sum_{j\text{ 为奇数}}b_j(x),
\qquad
D(x)=\sum_{\substack{j\ge2\\j\text{ 为偶数}}}b_j(x)
+2\sum_{\substack{j\ge3\\j\text{ 为奇数}}}b_j(x).
\]

由式 (2)，对两个不同顶点有

\[
B_{ij}(x,S)\equiv D(x)+S_{ij}A(x)\pmod4.
\tag{3}
\]

所以若 $\alpha^2=h_i(\theta)h_j(\theta)\ne0$，两个可能的域根是 $\pm\alpha$，必要条件为

\[
\boxed{\alpha\in\mathbb Z[\theta],\qquad
\alpha\bmod4\mathbb Z[\theta]
\in\{D+A,D-A,-D+A,-D-A\}(\theta).}
\tag{4}
\]

计算时在完整商环 $(\mathbb Z/4\mathbb Z)[x]/(q)$ 中比较幂基系数；不要求 $q\bmod4$ 不可约或无重根，也不应除以 2 或任意非单位。四个剩余类允许重复。

固定 Euler 代表后，$D+A$ 对应 $S_{ij}=+1$，$D-A$ 对应 $S_{ij}=-1$。任意改变根符号会同时改变它所对应的条目信息，不能保留一个预先指定的边标签。式 (4) 对符号取并集，因而是切换不变的局部必要条件；它没有保证所有配对符号能同时形成一个谱投影或 Seidel 矩阵。

模二下，所有正次幂的非对角元均为 1，所以共同剩余多项式为

\[
c(x)=\sum_{j\ge1}b_j(x)
=\frac{m(x)-m(1)}{x-1}
-\frac{m(x)-m(0)}x.
\tag{5}
\]

式 (4) 的每个候选类模二都等于 $c(\theta)$。

式 (5) 中两个差商均先在 $\mathbb Z[x]$ 中完成整除，之后再求值，因而在 $\theta=0$ 或 $1$ 时也没有除零问题。由式 (2) 的对角元可得

\[
h_i(x)\equiv b_0(x)+2\sum_{j\ge2}b_j(x)\pmod4.
\tag{6}
\]

同一父谱的不同 $h_i$ 模四相同本身可由普通 Seidel 删除多项式的共同模四值推出：$R$ 首一，故在模四多项式环中可以消去 $R$。更具体地，若父谱及删谱的通用模四条件与下文式 (7) 已成立，则式 (6) 的固定共同值也自动成立；证明见文末。因此不应把式 (6) 再计作该前提下的新增条件。

## 复用冻结根证书

[现有数域证书](spectral_number_field_squareclass.md) 保存的通常是比值根 $\beta_i^2=h_i(\theta)/h_r(\theta)$，其中代表 $h_r(\theta)\ne0$。不能直接对 $\beta_i$ 检查式 (4)。令 $\beta_r=1$，同一数域类内任意配对可以构造

\[
\alpha_{ij}=h_r(\theta)\beta_i\beta_j,
\qquad \alpha_{ij}^2=h_i(\theta)h_j(\theta).
\]

这只需精确乘法和模 $q$ 约简，不需重新分解数域多项式。某个单独比值证书 $\beta^2=h_i/h_j$ 则给 $\alpha=h_j\beta$。约简后的幂基系数必须先通过整数阶检查，之后才能逐系数减模四；不可把分母直接在模四环中求逆。

同型配对 $i=i$ 表示两个不同顶点具有同一种删除类型。若其非对角必要条件失败，只能推出该类型的重数至多为 1，不能把整个类型删掉。若某个 $h_i(\theta)=0$，乘积根唯一为 0，应直接检查 0 是否属于式 (4) 的剩余类集合，不能取比值或无条件作为通配类型。特别地，若 0 不属于该集合，则在 59 阶配置中任何零类型都不可能出现，因为它还必须与其他顶点配对。

## 最小多项式的全局检查

把式 (2) 直接应用于 $m(S)=0$。定义整数

\[
A_0=\sum_{j\text{ 为偶数}}a_j,
\quad B_0=\sum_{j\text{ 为奇数}}a_j,
\quad C_0=\sum_{\substack{j\ge2\\j\text{ 为偶数}}}a_j
+2\sum_{\substack{j\ge3\\j\text{ 为奇数}}}a_j.
\]

则 $m(S)\equiv A_0I+B_0S+C_0J\pmod4$。本研究的父谱排除了非对角元全正或全负的矩阵，所以 Euler 代表必含两种符号。分别比较对角元和两种非对角元，得到

\[
A_0+C_0\equiv B_0+C_0\equiv-B_0+C_0\equiv0\pmod4.
\]

这等价于 $A_0\equiv B_0\equiv C_0\in\{0,2\}\pmod4$，也等价于

\[
\boxed{m(-1)\equiv m(1)\equiv m(2)\equiv0\pmod4.}
\tag{7}
\]

最后一个等价使用 $m(2)\equiv a_0+2a_1$ 和 $C_0-A_0\equiv-a_0-2a_1$，其中 $B_0$ 已为偶数。由于当前所有父谱的 $m$ 都含 $(x+5)(x-11)$，前两个评价自动为 0；实际只需检查 $m(2)\bmod4$。

在当前家族，第三个评价也已由旧父谱同余蕴含。59 阶 Seidel 的通用模二特征多项式为 $x(x+1)^{58}$，其中 0 为单根。若 $R(0)$ 为偶数，则 $R$ 的某个首一不可约因子模二含 $x$；该因子在 $\chi$ 中的真实重数至少为二，所以 $\chi\bmod2$ 将含 $x^2$，矛盾。故 $R(2)$ 为奇数。旧父谱模四条件

\[
\chi(x)\equiv(x+1)^{58}(x-58)\pmod4
\]

给出 $\chi(2)\equiv0$，可以消去单位 $R(2)$，得到 $m(2)\equiv0\pmod4$。因此式 (7) 在当前共同含 $-5,11$ 的家族中完全冗余。单凭 $m\mid\chi$ 一般不能传递整数点评价值的零同余；这里已经证明所需的 $R(2)$ 恰为单位，并没有对 $R(\pm1)$ 作此假设。

研究负责人另对冻结的 [577 谱因子规模记录](spectral_resultant_squareclass_profile.json) 中全部 `minimal_polynomial_descending` 进行只读整数 Horner 检查：三个评价全部为 0，与上述理论一致，新增父谱排除为 **0**。该数据检查覆盖 577 谱范围，没有重新因式分解原 1718 谱源。模四配对条件 (4) 的实际收益仍未在本轮计算。

最后证明对角式 (6) 在上述明确前提下冗余。取全正模型 $S_*=J-I$，记

\[
F=\chi_{S_*}=(x+1)^{58}(x-58),
\qquad G=\chi_{S_*\setminus i}=(x+1)^{57}(x-57),
\qquad H_0=b_0+2\sum_{j\ge2}b_j.
\]

$S_*$ 本身也是 Euler 代表，所以其 $B$ 对角模四为 $H_0$。式 (7) 使 $m(S_*)\equiv0\pmod4$。将 $(xI-S_*)B=mI-m(S_*)$ 乘以伴随矩阵并取对角元，得到 $FH_0\equiv mG\pmod4$。如果旧父谱条件 $\chi=Rm\equiv F\pmod4$ 已成立，消去首一 $m$ 得 $RH_0\equiv G$；如果旧删谱条件 $\chi_i=Rh_i\equiv G\pmod4$ 也已成立，再消去首一 $R$ 即得式 (6)。这里消去的是多项式环中的同一个首一因子，和把可能非单位的整数评价相除不同。

本审查只增加本文；旧数域证书、删除记录和生产筛选均保持原样。
