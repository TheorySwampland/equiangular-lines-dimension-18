# 六十阶谱的一次删除排除

本文独立补全上界证明中 39 个候选谱的删除多项式及排除证书，不使用输入论文未附的 2048 个模 128 特征多项式类。另五个候选谱在本层条件下保留。这里处理的是 60 阶 Seidel 矩阵的必要条件，不解决 59 条等角线的存在性问题。

[upper_sixty_polynomial.json](upper_sixty_polynomial.json) 已穷尽给出 44 个规范化父谱。[sixty_deck_enum.py](sixty_deck_enum.py) 对其生成全部满足下列条件的删除多项式，共 435 个；[sixty_deck_result.json](sixty_deck_result.json) 保存全部系数、39 份整数 Farkas 证书与其余 5 份非负有理配置。独立程序 [sixty_deck_audit.py](sixty_deck_audit.py) 用谱测度三点支撑顶点界替代导数递归，重建并逐项比较结果。

## 缩放与强制因子

设 \(S\) 为 60 阶 Seidel 矩阵，\(B\) 为一个 59 阶主子矩阵。定义

\[
t=\frac{\lambda-11}{2},\qquad
R(t)=2^{-60}\chi_S(2t+11),\qquad
Q(t)=2^{-59}\chi_B(2t+11).
\]

父谱为首一整系数多项式

\[
R(t)=(t+8)^{42}t^6\phi(t),\qquad \deg\phi=12.
\]

令 \(f=\operatorname{rad}(R)\)、\(D=R/f\)、\(r=\deg f\)、\(d=r-1\)。交错强制 \(D\mid Q\)，故写

\[
H(t)=\frac{2Q(t)}{D(t)}
=2t^d+c_1t^{d-1}+c_2t^{d-2}+\cdots+c_d.
\]

若 \(f=t^r+f_1t^{r-1}+f_2t^{r-2}+\cdots\)，对角 resolvent 的谱测度满足

\[
\sum_jw_j=1,\qquad
\sum_jw_jt_j=-\frac{11}{2},\qquad
\sum_jw_jt_j^2=\frac{59+121}{4}=45,
\]

其中 \(t_j\) 是 \(f\) 的根。因此

\[
(c_0,c_1,c_2)=(2,\ 2f_1-11,\ 2f_2-11f_1+90).
\]

对任意 Seidel 矩阵，写 \(B=J-I-2A\)，令 \(M=(t+6)I+A\)。行列式引理给出

\[
2Q=2\det M-\mathbf1^{\mathsf T}\operatorname{adj}(M)\mathbf1
\in\mathbb Z[t].
\]

\(D\) 首一整，故除法给出 \(H\in\mathbb Z[t]\)。注意这里必要条件是 \(H=2Q/D\) 整；不能把奇数阶删除谱误当成 \(Q/D\) 整。

## 平方与 Euler 同余

先在 \(\mathbb F_2[t]\) 中工作。伴随矩阵对称，所以

\[
\overline{2Q}
=\operatorname{tr}\operatorname{adj}(tI+A)
=\frac{d}{dt}\det(tI+A).
\]

特征二中的导数仅有偶次幂，而 59 阶保证最高项为 \(t^{58}\)。因此 \(\overline D\,\overline H\) 是首一 58 次平方。程序枚举 \(H\) 的有限奇偶模式，逐一检查该条件；没有错误地要求 \(\overline H\) 本身为平方。

还需两个比平方更强的同余。改用

\[
z=\frac{\lambda+1}{2}=t+6,\qquad
P(z)=2^{-58}\chi_B(2z-1)=2Q(z-6)
=2z^{59}+\sum_{i=1}^{59}p_i z^{59-i}.
\]

每个奇数阶 Seidel switching 类都有一个所有顶点度数均为偶数的图代表。事实上，令图的度数奇偶向量为 \(\delta\)，对集合 \(\{i:\delta_i=1\}\) switching。握手定理使该集合大小为偶数；当顶点总数为奇数时，新度数奇偶为零。

取这样的 Euler 图 \(A\)，记其边数为 \(m\)、三角形数为 \(T\)、\(j\) 条边匹配数为 \(M_j\)、度数为 \(d_v\)，并令

\[
F(z)=\det(zI+A)=\sum_{i=0}^{59}a_i z^{59-i},\qquad
w_j=\mathbf1^{\mathsf T}A^j\mathbf1.
\]

有 \(a_2=-m\)、\(a_3=2T\)、\(w_1=2m\)、\(w_2=\sum_vd_v^2\)。由 resolvent 的形式幂级数展开，伴随项的第 \(i\) 个系数为 \(\sum_{j=0}^{i}a_{i-j}(-1)^jw_j\)。故

\[
p_3=4T-w_2+59m\equiv3m\pmod4,
\]

所以 \(m\equiv3p_3\pmod4\)。又因 \(P\equiv F'\pmod2\)，行列式的置换环反向配对给出

\[
p_5\equiv a_4\equiv M_2\pmod2,\qquad
p_7\equiv a_6\equiv M_3\pmod2.
\]

二匹配计数为

\[
M_2=\binom m2-\sum_v\binom{d_v}{2}
\equiv\frac{m(m-3)}2\pmod2,
\]

因为 \(d_v\) 为偶数且 \(\sum_vd_v/2=m\)。这给出第一个附加比特。

三匹配计数可在线图中对独立三元组容斥，精确恒等式是

\[
M_3=\binom m3-(m-2)\sum_v\binom{d_v}{2}
+\sum_{uv\in E}\binom{d_u+d_v-2}{2}
-\sum_v\binom{d_v}{3}-T.
\]

写 \(d_v=2r_v\)。模二时，三个度数和分别为 \(m,m,0\)：第二个和模二等于 \(\sum_{uv\in E}(r_u+r_v-1)=\sum_vd_vr_v-m\equiv m\)。因此

\[
M_3\equiv\binom m3+T\pmod2.
\]

另一方面，\(w_3=d^{\mathsf T}Ad\) 被 8 整除；伴随项展开给出

\[
p_4=2a_4+w_3-2m^2-118T,
\qquad
\frac{p_4}{2}\equiv M_2+m+T\pmod2.
\]

消去 \(T\)，并代入 \(m\equiv3p_3\pmod4\)，得到程序实际使用的两个条件：

\[
\boxed{\quad
p_5\equiv\left\lfloor\frac{p_3}{2}\right\rfloor\pmod2,
\qquad
p_7\equiv\frac{p_4}{2}+\mathbf1_{p_3\equiv2\ (4)}\pmod2.
\quad}
\]

\(p_4\) 为偶数已由平方条件保证，所以第二式的除二是整数运算。这些条件只涉及 switching 不变的特征多项式，因而适用于所有 59 阶 Seidel 矩阵。

它们还独立给出模 128 类数的上界。\(p_1=-59\)、\(p_2=0\) 固定；原变量特征多项式模 128 只依赖 \(p_3\bmod32\)、\(p_4\bmod16\)、\(p_5\bmod8\)、\(p_6\bmod4\)、\(p_7\bmod2\)。上述条件使其选择数至多为

\[
32\cdot8\cdot4\cdot2\cdot1=2048.
\]

本计算只使用这两个解析同余，不依赖实际生成全部 2048 类，也不将随机样本当成穷尽证据。

## 有限枚举与独立复核

因为 \(H/2\) 交错 \(f\)，它们的任意相同阶导数仍交错。这里可以直接证明所用性质：写 \(h/f=\sum_iw_i/(t-t_i)\)、\(w_i\ge0\)，对 \(f'\) 的任一根 \(u\)，有

\[
\frac{h'(u)}{f''(u)}
=\frac{\sum_iw_i/(u-t_i)^2}{\sum_i1/(u-t_i)^2}\ge0.
\]

所以 \(h'/f'\) 的全部留数非负，即 \(h'\) 交错 \(f'\)。\(f\) 平方自由时，其导数的根也全部简单，可迭代使用。

令当前前缀为 \(c_0,\ldots,c_k\)。去掉无关正比例因子后，\(H\) 的 \((d-k)\) 阶导数为

\[
G_k(t)=\sum_{j=0}^{k}c_j
\frac{\binom{k}{j}}{\binom{d}{j}}t^{k-j}.
\]

它须交错固定多项式 \(f^{(d-k)}\)。后者有 \(k+1\) 个不同实根 \(\xi_0<\cdots<\xi_k\)。在每个根处要求

\[
(-1)^{k-i}G_k(\xi_i)\ge0.
\]

乘以 \(\binom dk\) 后，待选整数 \(c_k\) 的系数为 1，故这些不等式给出精确有限整数区间。程序仅用 Sage 的实代数数域 \(\mathrm{AA}\) 求界及比较；最后 \(k=d\) 时直接检查原始交错条件。所有真实删除多项式均通过每层必要条件，故剪枝不会遗漏。最大 \(d=7\)，本次共访问 12733 个前缀结点，约 6 秒完成。

平方条件和交错先留下 1705 个多项式。两个 Euler 比特依次去掉 858 个和 412 个，最终为 435 个。

独立复核使用另一种有限界。设 \(t_j\) 为 \(f\) 的根，\(f_j=f/(t-t_j)\)。每个交错多项式都有表示

\[
H=2\sum_j w_jf_j,\qquad
w_j\ge0,\quad
\sum_jw_j=1,\quad
\sum_jw_jt_j=-\frac{11}{2},\quad
\sum_jw_jt_j^2=45.
\]

该有界多面体的每个顶点至多有三项非零。枚举三点支撑并求解对应的三条矩方程，即可给出所有自由系数的最小值与最大值；随后对有限整数盒直接测试原始交错及全部同余。复核程序不调用导数递归，逐项重得全部 44 个删除集合。

## Jacobi 配置证书

主子式导数恒等式为 \(\sum_{v=1}^{60}Q_v=R'\)。消去 \(D\) 并乘二后，必要条件是

\[
\sum_{H\in\mathcal D} n_H H=\frac{2R'}D,
\qquad n_H\in\mathbb Z_{\ge0}.
\]

程序使用精确有理 phase-I simplex 寻找非负有理配置，或生成整数向量 \(c\) 满足

\[
c\cdot H\ge0\quad(H\in\mathcal D),\qquad
c\cdot\operatorname{coeff}(2R'/D)<0.
\]

全部 39 个 `table_1` 至 `table_39` 均取得这样的排除证书。它们的验证只是有限整数内积比较，独立复核程序逐项完成。五个 `exception_1` 至 `exception_5` 的删除集合大小分别为 \(2,3,7,11,1\)，并附非负有理配置；这不表示存在相应的矩阵。四个例外需要继续使用重数提取、二次删除或简单根相容性，第五个需另外的正则图论证。

例如 `table_39` 的删除集合只有 \(2t^3+7t^2+3t-4\) 与 \(2t^3+7t^2+3t\)。导数目标为 \((120,420,180,-288)\)，要求 60 个常数项之和为 \(-288\)，但每项至少为 \(-4\)，故总和至少为 \(-240\)。这就是证书 \((2,0,0,1)\) 的负裕量 \(-48\)。

## 两个二次删除证书

[sixty_deck_second.py](sixty_deck_second.py) 对另外两个指定的 59 阶父谱继续删除：它们分别是 `exception_2` 中 \(H=[2,-3,-12,12]\) 和 `exception_3` 中 \(H=[2,1,-10,-2,6]\)，系数按次数递减排列，相应父谱为上一层的 \(DH/2\)。

58 阶子谱的规范化多项式是首一整系数。证明仍用行列式引理：偶阶图的 \(\det(zI+A)\) 模二只有偶次幂，导数为零；伴随项因此被二整除。两例的强制重复因子均为首一整系数，故约化子多项式也必须首一整。其谱测度矩改为

\[
\sum_jw_jt_j=-\frac{11}{2},\qquad
\sum_jw_jt_j^2=\frac{58+121}{4}=\frac{179}{4}.
\]

同样的精确交错递归分别得到 105 和 208 个子多项式。[sixty_deck_second_result.json](sixty_deck_second_result.json) 保存全部系数。约化导数目标现在是父谱导数除以强制因子，不再乘二；两份整数证书为：

| 来源 | 删除集合大小 | 证书 | 目标内积 |
| --- | ---: | --- | ---: |
| `exception_2` | 105 | \((-9,0,0,1,1,1)\) | \(-9\) |
| `exception_3` | 208 | \((36,0,0,6,-4,6,-4,7)\) | \(-8\) |

每份证书与对应删除集合内所有系数向量的内积均非负。[sixty_deck_second_audit.py](sixty_deck_second_audit.py) 使用上述三支撑谱测度系数盒独立重建这两个集合，并精确复核证书；对应整数盒大小为 6272 和 147840，结果见 [sixty_deck_second_audit.json](sixty_deck_second_audit.json)。它们证明指定的两个 59 阶多项式不能实现；要据此排除其 60 阶来源，还需证明相应删除多项式在来源的每个配置中必须出现。

## 复现

从仓库根运行：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/sixty_deck_enum.py --seconds 60
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/sixty_deck_audit.py
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/sixty_deck_second.py --seconds 60
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/sixty_deck_second_audit.py
```

若达到时间限制，枚举程序明确写出 `complete: false` 并保留部分状态；超时不作为排除依据。
