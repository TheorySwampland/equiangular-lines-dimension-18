# 730 边且恰有一个度 24 顶点的限制

本记录研究 [局部图归约](forum-8-local-graph.md) 中的度数分布

$$
(n_{24},n_{25},n_{26})=(1,46,11).
$$

**新结论：唯一度 24 顶点必须与至少九个度 26 顶点相邻。** 若以 \(k\) 表示不与它相邻的度 26 顶点数，则 \(k\leq2\)。证明先由根投影得到 \(k\leq3\)，再用五类残量的整数谱矩矛盾排除 \(k=3\)。该矛盾不调用一般谱枚举。

令 \(m_D\) 为十一个度 26 顶点所诱导图的边数，\(\delta=11-m_D\)。三类中心化框架的小表进一步给出：

| \(k\) | 唯一度 24 点在度 26 类中的邻点数 | 允许 \(\delta\) | 允许 \(m_D\) |
| --- | --- | --- | --- |
| 0 | 11 | \(1,2,3\) | \(8,9,10\) |
| 1 | 10 | \(1,2,3,4\) | \(7,8,9,10\) |
| 2 | 9 | \(2,3,4,5\) | \(6,7,8,9\) |

三个 \(k\) 分支均仍开放；表中的计数通过必要条件，不表示存在相应图或等角线配置。本文没有排除整个度数分布，也没有证明一般候选一定具有 730 边基点。

## 两根与一个范数六向量

沿用 [730 边规范根模型](forum-8-local-graph.md) 的 \(r,y_i,v_i\)，并令基点为 0、唯一度 24 顶点为 \(A\)，十一个度 26 顶点组成 \(D\)，四十六个度 25 顶点组成 \(Z\)。原向量满足

$$
v_i=\sqrt2\,y_i-r/\sqrt2,\qquad v_i^2=5,\qquad
(v_i,v_j)\in\{-1,1\}\quad(i\ne j).
$$

规范根记为 \(\alpha=a_0\)，所以

$$
\alpha^2=2,\quad \alpha\perp r,\quad
(\alpha,y_0)=-1,\quad (\alpha,y_A)=1,\quad
(\alpha,y_d)=-1,\quad (\alpha,y_z)=0.
$$

基点换向已使 \((y_0,y_j)=1\) 对所有其他点成立。定义

$$
\beta=y_A-y_0-\alpha,\qquad
\omega=2y_0-r+\alpha+\beta.
$$

直接展开 Gram 内积可得

$$
\beta^2=2,\qquad
\beta\perp r,\alpha,\qquad
(\beta,y_0)=-1,\qquad
\omega^2=6,\qquad \omega\perp r,\alpha,\beta.
$$

把 \(D\) 中不邻 \(A\) 的点记为 \(Q=\{q_1,\ldots,q_k\}\)，其余 \(D\) 点记为 \(P\)。把 \(Z\) 中邻 \(A\) 的点记为 \(R\)，其余记为 \(T\)。度数恒等式给出

$$
|P|=11-k,\qquad |R|=13+k,\qquad |T|=33-k.
$$

对 \(q_i\in Q\)，有 \((\beta,y_{q_i})=1\)。因此

$$
\gamma_i=y_0+\beta-y_{q_i}
$$

是与 \(r,\alpha,\beta\) 正交的平方范数 2 格根，且 \((\omega,\gamma_i)=2\)。

## 正交根迫使 \(k\leq3\)

取正交单位基 \(\alpha/\sqrt2,\beta/\sqrt2,\omega/\sqrt6\)。每个 \(v_{q_i}\) 在此三维核心上的投影为

$$
(-1,1,1/\sqrt3),
$$

其残量 \(\xi_i\) 的平方范数为 \(8/3\)。若两个不同 \(q_i,q_j\) 相邻，则残量内积为 \(-1-7/3=-10/3\)，违反 Cauchy–Schwarz。因此这些点两两不相邻，且

$$
(\xi_i,\xi_j)=1-\frac73=-\frac43\quad(i\ne j).
$$

又有

$$
\gamma_i=\sqrt{\frac23}\,\frac{\omega}{\sqrt6}-\frac{\xi_i}{\sqrt2},
$$

所以不同 \(\gamma_i\) 两两正交。对 \(\omega\) 使用 Bessel 不等式即得

$$
2k=\sum_{i=1}^k\frac{(\omega,\gamma_i)^2}{\gamma_i^2}
\leq\omega^2=6.
$$

故 \(k\leq3\)，并且 \(k=3\) 时必有

$$
\omega=\gamma_1+\gamma_2+\gamma_3.
$$

## \(k=3\) 强制五个正交投影类

以下暂设 \(k=3\)。令 \(\varepsilon_i(y)\) 表示 \(y\) 对应的顶点与 \(q_i\) 是否相邻。由

$$
(\gamma_i,y)=1+(\beta,y)-(y_{q_i},y),\qquad
(\omega,y)=1+(\alpha,y)+(\beta,y)
$$

以及 \(\omega=\sum_i\gamma_i\)，得到：

* 对 \(P\)，\((\gamma_i,y)=\varepsilon_i(y)\)，其和为 0，所以 \(P\) 与三个 \(q_i\) 均不相邻。
* 对 \(R\)，\((\gamma_i,y)=\varepsilon_i(y)-1\)，其和为 0，所以 \(R\) 与三个 \(q_i\) 全部相邻。
* 对 \(T\)，\((\gamma_i,y)=\varepsilon_i(y)\)，其和为 1，所以每个 \(T\) 点恰邻一个 \(q_i\)。

令 \(T_i\) 为邻 \(q_i\) 的第三类点。每个 \(q_i\) 的 26 个邻点中，16 个来自 \(R\)，所以 \(|T_i|=10\)。

在正交单位基

$$
e_0=\alpha/\sqrt2,\quad e_1=\beta/\sqrt2,\quad
e_{i+1}=\gamma_i/\sqrt2\quad(1\leq i\leq3)
$$

下，五个原核心向量是

$$
v_0=(-1,-1,1,1,1),\qquad v_A=(1,1,1,1,1),
$$

$$
v_{q_i}=(-1,1,1,1,1)-2e_{i+1}.
$$

它们的 Gram 矩阵为 \(4I_5+J_5\)，故张成整个五维核心。其余 54 个点的投影依次为

$$
P:-e_0,\qquad R:-e_1,\qquad T_i:e_{i+1},
$$

形成大小为

$$
\boxed{(8,16,10,10,10)}
$$

的五类。所有残量平方范数为 4，位于至多 13 维空间；同类残量内积为 0 或 \(-2\)，异类残量内积为 \(\pm1\)。

## 五类残量和全部为零

令五类大小为 \(n_i\)，其内部 \(-2\) 内积图边数为 \(m_i\)，并定义整数亏损

$$
d_i=n_i-m_i\geq0.
$$

非负性来自本类残量和的平方范数 \(4d_i\)。设全部残量的框架算子为 \(U\)。逐项计算得到

$$
\operatorname{tr}U=4\cdot54=216,
$$

$$
\operatorname{tr}U^2
=24\cdot54+54^2-\sum_i n_i^2-8\sum_i d_i
=3592-8\sum_i d_i,
$$

其中 \(\sum_i n_i^2=620\)。残量维数至多 13，因此

$$
3592-8\sum_i d_i\geq\frac{216^2}{13},
\qquad
\sum_i d_i\leq\frac5{13}.
$$

左侧是非负整数，故每个 \(d_i=0\)，每类残量和均为零。同时

$$
\operatorname{rank}U\geq\frac{216^2}{3592}>12,
$$

所以残量秩恰为 13。其十三个正特征值 \(\lambda_j\) 满足

$$
\sum_j\lambda_j=216,\qquad \sum_j\lambda_j^2=3592.
$$

## 归一化残量谱的整性与矛盾

这一步不能仅由原 Gram 矩阵整数就断言除以 2 后仍为代数整数。以下使用整数邻接矩阵，明确证明所需的整性。

令 \(B\) 为全部 59 个原向量的残量 Gram 矩阵：五个核心行列为零，其余对角元为 4，同类非对角元为 0 或 \(-2\)，异类为 \(\pm1\)。因此 \(B\) 是整数矩阵，秩为 13。令 \(C\) 为核心投影的 Gram 矩阵，则

$$
H=S+5I=B+C.
$$

每类残量和为零，给出 \(B\mathbf1=0\)。每个核心投影在其类内恒定，所以还给出 \(CB=0\)。取整个 59 顶点负号图的整数邻接矩阵

$$
A_{\mathrm{neg}}=\frac{J-I-S}{2}=\frac{J+4I-H}{2}.
$$

于是

$$
A_{\mathrm{neg}}B=\frac{4B-B^2}{2}.
$$

因此 \(\mathcal U=\operatorname{im}_{\mathbb Q}B\) 是一个 13 维有理不变子空间，而且

$$
A_{\mathrm{neg}}\big|_{\mathcal U}
=\frac{4I-B|_{\mathcal U}}2.
$$

其特征多项式是首一有理多项式；其所有根又是整数矩阵 \(A_{\mathrm{neg}}\) 的特征值，因而为代数整数。故该限制算子的特征多项式实际属于 \(\mathbb Z[x]\)。\(B|_{\mathcal U}\) 的谱正是 \(\lambda_1,\ldots,\lambda_{13}\)，所以

$$
t_j=\frac{\lambda_j-16}{2}
=-6-\frac{4-\lambda_j}{2}
$$

构成一个首一整数十三次多项式的全部实根。准确的两个矩为

$$
\sum_jt_j=\frac{216-16\cdot13}{2}=4,
$$

$$
\sum_jt_j^2=\frac{3592-32\cdot216+256\cdot13}{4}=2.
$$

除去所有零根，设还剩 \(h\) 个根。剩余首一整数多项式的常数项非零，故根乘积的绝对值至少为 1。对根的平方使用 AM–GM，有

$$
2=\sum_jt_j^2\geq h.
$$

但 Cauchy–Schwarz 又给出

$$
16=\left(\sum_jt_j\right)^2
\leq h\sum_jt_j^2=2h\leq4,
$$

矛盾。因此 \(k=3\) 不可能，严格得到 \(k\leq2\)。这一排除既不依赖完整 1718 谱源，也不需要假设存在第六十条线。

作为数值交叉检查，五维核心的框架矩阵为

$$
\operatorname{diag}(12,20,14,14,14)+zz^{\mathsf T},
\qquad z=(-1,1,1,1,1)^{\mathsf T},
$$

其特征多项式为

$$
(\lambda-14)^2(\lambda^3-51\lambda^2+844\lambda-4528).
$$

主证明使用上面的邻接矩阵整性论证，不从这一核心因子直接推断残量除 2 后的整性。

## 三类中心化框架的小表

为保留其余分支的有效限制，重新采用二维核心

$$
e=\alpha/\sqrt2,\qquad f=(v_0+e)/2.
$$

原向量分解为

$$
v_0=-e+2f,\quad v_A=e+f+u,\quad
v_d=-e+x_d,\quad v_z=\tfrac12f+z_z,
$$

其中残量位于至多 16 维空间，

$$
u^2=3,\quad x_d^2=4,\quad z_z^2=19/4,\qquad
u+\sum_Dx_d+\sum_Zz_z=0.
$$

恰有 \(k\) 个 \(x_d\) 满足 \((u,x_d)=2\)，其余为零；恰有 \(13+k\) 个 \(z_z\) 满足 \((u,z_z)=-3/2\)，其余为 \(1/2\)。令 \(\delta=11-m_D\)，则

$$
\left\|\sum_Dx_d\right\|^2=4\delta,\qquad
\left(u,\sum_Dx_d\right)=2k,
\qquad k^2\leq3\delta.
$$

还必有 \(\delta\geq1\)：若 \(\delta=0\)，十一项 \(D\) 残量之和为零，与任一 \(Z\) 残量配对会得到十一项 \(\pm1\) 的和为零，矛盾。

设 \(V_u=uu^{\mathsf T}\)、\(V_D=\sum_Dx_dx_d^{\mathsf T}\)、\(V_Z=\sum_Zz_zz_z^{\mathsf T}\)。边数恒等式为

$$
m_{DZ}=253+k+2\delta,\qquad m_Z=442-k-\delta.
$$

三个框架算子各减去其迹的 \(1/16\) 倍单位算子后，Hilbert–Schmidt Gram 矩阵必须满足

$$
\begin{pmatrix}
135/16&4k-33/4&2k-111/32\\
4k-33/4&143-8\delta&-759/8\\
2k-111/32&-759/8&6551/64-2k-2\delta
\end{pmatrix}\succeq0.
$$

[精确小表程序](local_graph_one_low_verify.py) 对先验范围 \(0\leq k,\delta\leq11\) 的全部 144 对整数逐项核验所有主子式，并加入 \(k^2\leq3\delta\)、\(\delta\geq1\)。它只留下十三对参数；排除 \(k=3\) 后，正好得到本文开头的十一对。完整输出见 [小表结果](local_graph_one_low_verify.json)。

## 审计与边界

规范根、新根的两两正交性、\(k=3\) 的五类大小、两个框架矩以及残量归一化特征值的首一整系数性，均经另一子智能体独立手推复核。另有 [独立精确审计](local_graph_one_low_audit.py) 及其 [输出](local_graph_one_low_audit.json)，核验小表和全部数值恒等式。主程序使用 0.022034 CPU 秒；完整资源与文件指纹见 [冻结清单](local_graph_one_low_freeze.json)，总预算为 10 CPU 秒。

本批没有图搜索、线性规划或新谱枚举，没有改变 [已冻结的零个度 24 分支](local_graph_zero_low.md)。新结果只排除 \(a=1\) 分支中的 \(k=3\)，其余 \(k=0,1,2\) 均保留为未决分支。
