# arXiv:2206.04267v2 摘录：\(N(18)\leq 59\)

本文档只根据本研究单元的
input/arxiv-2206.04267v2/source/arXivJV.tex
整理；行号指该源文件当前版本。这里的“计算性前提”表示论文在源文中报告了结果，但本摘录没有读取论文外的代码或资料。

## 结论范围

* 论文主定理是 \(N(18)\leq 59\)（源文件 L93--L97）。反证假设是存在 60 条等角线，随后排除所有可能的 60 阶 Seidel 特征多项式（L99--L107）。
* 导言给出的区间仍是 \(57\leq N(18)\leq59\)（L90--L97、L121--L127）。这篇源文没有排除 59 条，也没有给出 59 条构造；所以它本身不能决定 \(N(18)\) 是否等于 59。
* 60 条情形最后剩下的候选多项式通过 switching class 转成正则图的非存在性问题；图的谱是
  \[
  \operatorname{Spec}(A)=\{[22]^1,[2]^{42},[-6]^{15},[-8]^2\},
  \]
  即特征多项式 \((x-22)(x-2)^{42}(x+6)^{15}(x+8)^2\)（L104--L110、L568--L575）。

## 等角线与 Seidel 矩阵

若单位向量 \(\mathbf v_1,\ldots,\mathbf v_n\) 表示等角线，且不同向量内积为 \(\pm\alpha\)，Gram 矩阵 \(G\) 对应的 Seidel 矩阵为
\[
S=(G-I)/\alpha
\]
（L99--L103）。因此 \(S\) 是对角为 0、非对角为 \(\pm1\) 的实对称矩阵。

### 固定重根和 \(\phi\) 的系数

源文件 Lemma ev_mult（L149--L157）声称：若有 60 条线于 \(\mathbb R^{18}\)，则
\[
\operatorname{Char}_S(x)=(x+5)^{42}(x-11)^6\phi(x),
\]
其中 \(\phi\in\mathbb Z[x]\) 是首一 12 次全实多项式，所有根大于 \(-5\)。

写
\[
\phi(x)=x^{12}+b_1x^{11}+b_2x^{10}+\cdots.
\]
由于 Seidel 矩阵的条目结构，
\[
\operatorname{tr}S=0,\qquad \operatorname{tr}S^2=60\cdot59=3540.
\]
固定因子的根和、平方和分别是
\[
42(-5)+6(11)=-144,\qquad42\cdot25+6\cdot121=1776.
\]
所以 \(\phi\) 的根和为 \(144\)，平方和为 \(3540-1776=1764\)。Newton 恒等式给出
\[
b_1=-144,\qquad b_1^2-2b_2=1764,\qquad b_2=9486.
\]
直接复核为
\[
144^2-2(9486)=20736-18972=1764.
\]
平移后 \(\phi(x-1)\) 的前三个系数是
\[
1,\qquad b_1-12=-156,\qquad
b_2-11b_1+\binom{12}{2}=11136
\]
（L159--L167）。源文件定义 type 2 为 \(2^i\mid a_i\)，并引用先前引理断言 \(\phi(x-1)\) 必须是 type 2（L169--L173）。

### 44 个候选

Theorem candpols（L176--L193）把候选分为 39+4+1：

* 39 个多项式及 infeasibility certificates 列在附录表（L1374--L1552）。
* 另外四个是
  \[
  \begin{aligned}
  p_1&=(x+5)^{42}(x-9)^3(x-11)^6(x-13)^9,\\
  p_2&=(x+5)^{42}(x-11)^{14}(x-13)^3(x-17),\\
  p_3&=(x+5)^{42}(x-9)^2(x-11)^9(x-13)^6(x-15),\\
  p_4&=(x+5)^{42}(x-11)^{10}(x-13)^6(x^2-22x+109).
  \end{aligned}
  \]
* 最后一个是
  \[
  p_5=(x+5)^{42}(x-11)^{15}(x-15)^3.
  \]

候选枚举依赖 polynomial enumeration algorithm；源文件没有在本文中展开程序。论文只报告 Magma/Mathematica 计算总运行时间少于 40 分钟并提供 companion code 链接（L130--L135），故在本来源限制下该枚举应标为待独立重跑。

## 交错配置和 39 个证书

对奇数阶 Seidel 矩阵，源文件引用
\[
|\mathscr P_{n,e}|\le 2^{\binom{e-2}{2}+1}
\]
（L201--L208）。\(n=59,e=7\) 时右端为
\[
2^{\binom52+1}=2^{11}=2048.
\]
论文报告随机生成 59 阶矩阵得到 2048 个不同模 \(2^7\) 类，因而取 \(|\mathscr P_{59,7}|=2048\)（L210--L212）；这也是一个计算性输入。

对候选 \(p\)，interlacing characteristic polynomial \(\mathfrak f\) 要全实、首一、整数，交错 \(p\)，首三项为
\[
1,\quad0,\quad-\binom{n-1}{2},
\]
且满足相应的 weakly/type-2 和模 \(2^7\) 条件（L214--L234）。令 Deck(p) 为这些 \(\mathfrak f\) 的集合。若 \(p=\operatorname{Char}_S\)，则存在非负整数 \(n_{\mathfrak f}\)：
\[
\sum_{\mathfrak f\in\operatorname{Deck}(p)}
n_{\mathfrak f}\mathfrak f(x)=p'(x). \tag{IC}
\]
这是 interlacing configuration（L246--L266）。

若存在向量 \(\mathbf c\)，使所有
\(\operatorname{Min}_p(x)\mathfrak f(x)/p(x)\) 的系数行乘 \(\mathbf c\) 非负，而
\(\operatorname{Min}_p(x)p'(x)/p(x)\) 的对应行严格负，则 Farkas 引理禁止 (IC)，从而 \(p\) 不是 Seidel 特征多项式（Corollary infeasibility，L271--L301）。附录逐项给出 39 个候选和证书；例如第一项证书为
\[
(0,0,0,34294,10143,1812),
\]
最后一项
\[
(x+5)^{42}(x-7)(x-11)^9(x-13)^8
\]
的证书为
\[
(143620,0,0,253).
\]
完整表格必须以源文件 L1394--L1547 为准。

## 四个显式候选的排除

### \(p_1=(x+5)^{42}(x-9)^3(x-11)^6(x-13)^9\)

源文件 L338--L347 给出
\[
\begin{aligned}
\mathfrak f_1&=(x+5)^{41}(x-6)(x-9)^2(x-11)^7(x-13)^8,\\
\mathfrak f_2&=(x+5)^{41}(x-9)^3(x-11)^5(x-13)^8(x^2-19x+82).
\end{aligned}
\]
唯一配置是 \((28,32)\)。extracting lemma 产生阶 32 主子矩阵 \(T\)，其中 11 的重数至少 6；Cauchy 交错产生 \(-5\) 的重数至少 14。因此
\[
\operatorname{tr}(T^2)\ge14\cdot25+6\cdot121=1076.
\]
但 32 阶 Seidel 主子矩阵必须有
\[
\operatorname{tr}(T^2)=32\cdot31=992,
\]
矛盾。

### \(p_2=(x+5)^{42}(x-11)^{14}(x-13)^3(x-17)\)

其 Deck 有三个多项式（L362--L367）。第二个的 infeasibility certificate 是
\[
(51115513410,0,0,6301221,484710,37285),
\]
故其配置系数为 0；唯一配置为 \((33,0,27)\)。extracting lemma 得到阶 27 主子矩阵 \(T\)，其中 13 的重数至少 3，且 Cauchy 交错给出 \(-5\) 的重数至少 9。于是
\[
\operatorname{tr}(T^2)\ge9\cdot25+3\cdot169=732>27\cdot26=702,
\]
矛盾（L350--L375）。

### \(p_3=(x+5)^{42}(x-9)^2(x-11)^9(x-13)^6(x-15)\)

Deck 有七个多项式（L420--L429）。\(\mathfrak f_1\) 是 warranted，certificate 为
\[
(45911387,0,0,10146,0),
\]
并有 208 个 interlacing characteristic polynomials；同一个 \(\mathfrak f_1\) 又有 infeasibility certificate
\[
(1132367732240930,0,0,71075114863,6707563763,
649903361,64522780,6545789).
\]
warranted lemma 要求某个删一点的主子矩阵特征多项式等于 \(\mathfrak f_1\)，而后一个证书禁止该多项式存在，矛盾（L408--L435）。

### \(p_4=(x+5)^{42}(x-11)^{10}(x-13)^6(x^2-22x+109)\)

Deck 有 11 个多项式（L504--L516）。\(\mathfrak f_1\) 的 warranty certificate 为
\[
(16485427,0,0,0,-1859).
\]
只有 \(\mathfrak f_1,\mathfrak f_3,\mathfrak f_8\) 与 \(\mathfrak f_1\) Seidel-compatible。配置方程的唯一解是
\[
\mathbf n=(207/4,6,9/4),
\]
不是整数，违反 (IC)（L490--L522）。

## 最后候选 \(p_5\)：Jacobi 链

### 正则图反设

假设 \(p_5\) 是 Seidel 特征多项式。源文件引用 switching-class 结果，得到 60 点 22-正则图 \(\Gamma\)，谱为
\[
\{[22]^1,[2]^{42},[-6]^{15},[-8]^2\}.
\]
Jacobi 互补子图恒等式（L552--L559）是
\[
\det(xI-A[\overline{\mathcal T}])
=\det(xI-A)\det((xI-A)^{-1}[\mathcal T]). \tag{J}
\]

### 三个 20 点类

定义
\[
M=3A^2+12A-36I-28J.
\]
由谱可得 \(M\succeq0\)、对角为 2、秩为 2。于是 \(|M_{ij}|\le2\)；又由 \(A^2+4A\) 的整性，非对角元 \(M_{ij}\in\{-1,2\}\)。关系 \(i\sim j\iff M_{ij}=2\) 是等价关系（3 阶主子式的秩约束）；由 \(MJ=0\)，每个等价类大小为 20。于是有三部划分 \(\Omega\)，并且
\[
M=\begin{bmatrix}2&-1&-1\\-1&2&-1\\-1&-1&2\end{bmatrix}\otimes J_{20},
\]
\[
A^2+4A-12I_{60}=9J_{60}+I_3\otimes J_{20}. \tag{ASRG}
\]
进一步利用
\[
(A+8I)(A+6I)(A-2I)=280J
\]
和 22-正则性，得到 quotient matrix
\[
Q=\begin{bmatrix}2&10&10\\10&2&10\\10&10&2\end{bmatrix}.
\]
所以每个 \(\mathcal T\in\Omega\) 内部是若干不交圈，任意外部点恰邻接其中 10 点（Corollary part210，L636--L704）。

### 逆矩阵和 Subgraph condition I

最小多项式
\[
m(x)=(x-22)(x-2)(x+6)(x+8)
=x^4-10x^3-244x^2-536x+2112.
\]
Cayley--Hamilton 均值公式化简出
\[
(xI-A)^{-1}=
\frac{(x-22)(x+8)(A+(x+4)I)+(9x+82)J+
(x-22)(I_3\otimes J_{20})}
{(x-22)(x-2)(x+6)(x+8)}. \tag{INV}
\]
代入 (J)，并使用剩余图的特征多项式在 \(\mathbb Z[x]\) 中，得到：若
\(\mathcal S\subseteq\mathcal U\)、\(\mathcal T\ne\mathcal U\)，则相应行列式属于
\[
\frac{(x+6)^{5+|\mathcal S|}}
{(x-22)(x-2)^{22-|\mathcal S|}(x+8)^2}\mathbb Z[x].
\tag{SC-I}
\]
这是后续局部限制的整性来源（L776--L799）。

### 每个类是 \(5C_4\)

先令 \(c\) 为 \(\Gamma[\mathcal T]\) 的圈分量数。SC-I 和矩阵行列式引理给出
\[
\det\left((x+4)I+A[\mathcal T]
+\frac{10(x+6)J}{(x-22)(x+8)}\right)
=
\frac{(x+6)^c(x-12)(x-2)}{(x-22)(x+8)}
\prod_{\lambda\in\Psi}(x+4+\lambda).
\]
非 Perron 根满足 \(|\lambda|<2\)，所以整性要求 \(c\ge5\)（L807--L826）。

再取 \(u\notin\mathcal T\)，Schur complement 后令
\[
\omega(x)=(x+6)\det(R-Q^\transpose P^{-1}Q).
\]
由 Jacobi 整性和分母分析，\(\omega(-6)=0\)。对每个圈 \(\mathcal C_i\)，Cayley--Hamilton 计算给出
\[
\tau_i(-6)=\frac{J_{|\mathcal C_i|}}{|\mathcal C_i|}.
\]
故
\[
0=\omega(-6)=5-\sum_i
\frac{(\mathbf1^\transpose\mathbf u[\mathcal C_i])^2}{|\mathcal C_i|}.
\]
Cauchy--Schwarz 给出求和至少
\[
\frac{(\mathbf1^\transpose\mathbf u)^2}{\sum_i|\mathcal C_i|}
=\frac{10^2}{20}=5.
\]
等号迫使每圈邻居数为 \(\delta|\mathcal C_i|\)，且总数 10 给出 \(\delta=1/2\)。这些数是整数，所以每个圈长为偶数。结合 \(c\ge5\)、总点数 20、圈长至少 4，只能是五个 4-圈：
\[
\Gamma[\mathcal T]\cong5C_4.
\]
这是 Lemma 5squares（L828--L932）。

### Subgraph condition II 和单点邻域

若 \(\mathcal S\subseteq\mathcal U\) 是 \(s\) 个两两不邻点，令 \(X=A[\mathcal T]\)、\(B=A[\mathcal T,\mathcal S]\)。对 \(5C_4\) 显式求逆可得
\[
\det P=
\frac{(x-12)(x-2)(x+2)^5(x+4)^{10}(x+6)^5}
{(x-22)(x+8)},
\]
\[
P^{-1}=\frac{I_{20}}{x+4}
-\frac{10J_{20}}{(x-12)(x-2)(x+6)}
+\frac{X^2-(x+4)X}{(x+2)(x+4)(x+6)}.
\]
从而行列式属于
\[
\frac{(x+6)^s}
{(x-12)(x-2)^{23-s}(x+2)^5(x+4)^{10}(x+8)}\mathbb Z[x].
\tag{SC-II}
\]
对外部点 \(u\)，令 \(\mathbf u=A[\mathcal T,\{u\}]\)。在 \(x=-6\) 的模 \((x+6)^2\) 条件给出
\[
\alpha=\mathbf u^\transpose X^2\mathbf u,\qquad
\beta=\mathbf u^\transpose X\mathbf u,
\]
\[
16\alpha-4\beta=424,\qquad132\alpha+48\beta=3984.
\]
解为
\[
\alpha=28,\qquad\beta=6,\qquad
\mathbf1^\transpose\mathbf u=10,\qquad
\mathbf u^\transpose\mathbf u=10.
\]
快速复核：两式分别化为 \(4\alpha-\beta=106\) 和 \(11\alpha+4\beta=332\)。

把 \(\mathcal T\) 分为五个 \(C_4\)，有
\[
\sum_i(\mathbf1^\transpose\mathbf u[\mathcal C_i])^2
=\frac{\alpha}{2}+\beta=20.
\]
结合总和 10，得每圈恰有 2 个邻居。每个 \(C_4\) 上这两个点要么相邻（贡献 2），要么对置（贡献 0）；\(\beta=6\) 迫使三圈为相邻二点、两圈为对置二点：
\[
\Gamma[N(u)\cap\mathcal T]\cong3K_2+4K_1.
\]
模式数为
\[
\binom52\,2^2\,4^3=2560.
\]
（L988--L1015、L1132--L1155。）

### 两个独立外部点

同一 \(\mathcal U\) 中不相邻的 \(u,v\) 令
\[
\alpha=\mathbf u^\transpose\mathbf v,\qquad
\beta=\mathbf u^\transpose X\mathbf v.
\]
SC-II 的 \(2\times2\) 行列式写为 \(f(x)g(x)\)，其中
\[
\begin{aligned}
f(x)&=x^5+6x^4-(\alpha+94)x^3+(2\alpha+\beta-950)x^2\\
&\quad +(104\alpha-4\beta-2704)x+192\alpha-96\beta-1248,\\
g(x)&=x^3+10x^2+(\alpha+22)x+2\alpha-\beta+18.
\end{aligned}
\]
要求 \(f(x)g(x)\in(x+6)^2\mathbb Z[x]\)，模 \((x+6)^2\) 得
\[
\begin{aligned}
384\alpha^2+132\beta^2+624\alpha\beta-12000\alpha-6240\beta+68400&=0,\\
32\alpha^2-16\beta^2-56\alpha\beta+560\alpha+680\beta-6000&=0.
\end{aligned}
\]
源文件化简为
\[
\beta+4\alpha=30.
\]
又因 \(X\mathbf u\) 在五个圈上的取值结构，\(\beta\in\{6,10,14\}\)，故
\[
(\alpha,\beta)\in\{(6,6),(5,10),(4,14)\}.
\]
（L1158--L1210。）

### 最终有限图矛盾

固定 \(u\)，定义 \(\mathfrak B_u\) 为所有 0--1 向量 \(\mathbf v\) 满足
\[
\mathbf v^\transpose\mathbf v=10,\quad
\mathbf v^\transpose X\mathbf v=6,\quad
\mathbf v^\transpose X^2\mathbf v=28,
\]
并且与 \(u\) 的交叉对属于三组
\[
\{(4,14),(5,10),(6,6)\}.
\]
定义 \(G_u\)：顶点为 \(\mathfrak B_u\)，两顶点交叉对属于上述三组时连边。

源文件报告 \(|\mathfrak B_u|=454\)，并用 Magma 及独立 Mathematica 计算得到最大团大小为 7（L1213--L1242）。但 \(\mathcal U\cong5C_4\) 含 10 个两两不邻点（每个圈取一对对置点），其中可包含固定 \(u\)；其余 9 个点对应 \(G_u\) 中的 9-团。这与最大团 7 矛盾，故 \(\Gamma\) 不存在，最后候选 \(p_5\) 被排除。

## 证据边界和后续复核清单

可以直接按源文整数算术复核的项目：

* \(b_1=-144,b_2=9486\) 和平移系数 \(1,-156,11136\)；
* \(32\cdot31=992<1076\)、\(27\cdot26=702<732\) 两个 trace-square 矛盾；
* 单点方程解 \((\alpha,\beta)=(28,6)\)；
* 2560 个局部邻域模式；
* \(\beta+4\alpha=30\) 和三种兼容对；
* 最小多项式、逆矩阵 (INV)、以及 SC-I/SC-II 的有理式。

需要独立重跑或补充代码的项目：

* 44 个候选的 polynomial enumeration（全实性和 type-2 筛选）；
* 随机生成实验 \(|\mathscr P_{59,7}|=2048\)；
* 39 个 Deck 的完整枚举和 Farkas 证书检查；
* \(|\mathfrak B_u|=454\) 的有限枚举；
* \(G_u\) 最大团为 7 的 Magma/Mathematica 计算。

尤其“最大团 7 对由 \(5C_4\) 产生的 9-团”是该上界证明中最依赖外部计算的末端环节；在只读取 arXivJV.tex 的任务限制下，不应把它描述成已经独立重跑。

最终，本文源文支持的最强结论是
\[
57\le N(18)\le59,
\]
而不是 \(N(18)=59\) 或 59 条线不存在。
