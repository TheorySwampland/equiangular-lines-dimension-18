# 上界与整数谱核验

## 状态

本记录给出对输入 arXiv:2206.04267v2 的独立核验，并给出针对 59 条线的新一轮必要条件计算。结合相邻记录，$N(18)\leq59$ 的全部证明环节现已在本地重建；59 条线的存在性仍未解决。

* 由公共角 $1/5$ 出发，独立重建了 60 阶候选中 $(x+5)^{42}(x-11)^6$ 的必然因子。
* 以精确实代数数的连续导数交错枚举，独立穷尽了全部 44 个 60 阶谱候选，并与本地输入的 39 个表格项及 5 个例外逐项匹配。
* 从指定的 60 阶正则图谱出发，独立重建了论文第 3 节的矛盾，包括 454 顶点图的精确最大团计算。
* 对 59 条线，独立证明 Seidel 特征值 $11$ 必须出现；若全部 Seidel 特征值均为整数，则恰有 28 个初始谱候选，删除多项式配置严格排除其中 8 个。
* 28 个候选的枚举只覆盖整数谱。其余 20 个候选的有理删除配置也只是必要条件，不能据此断言相应 Seidel 矩阵存在。
* [sixty-deck.md](sixty-deck.md) 独立重建全部删除 Deck 并排除 39 个表格谱；[upper-exception.md](upper-exception.md) 排除四个单独例外；[regularization.md](regularization.md) 关闭最后 Seidel 谱到正则图谱的转换。

来源为本地 [arXivJV.tex](../input/arxiv-2206.04267v2/source/arXivJV.tex)，未通过互联网搜索研究文献。59 阶整数谱及最终相容图计算只使用 Python 标准库；60 阶多项式穷尽使用本机 SageMath 10.9 的精确实代数域。

## 公共角与秩

设 $n>36$ 条等角线在 $\mathbb R^{18}$ 中的单位向量 Gram 矩阵为 $G=I+\alpha S$。其中 $S$ 是对角为零、非对角为 $\pm1$ 的实对称整数矩阵。

特征值 $-1/\alpha$ 的重数至少 $n-18>n/2$。其最小多项式若有另一共轭根，则该共轭根有同样重数，超过矩阵总阶数，矛盾。因此 $-1/\alpha$ 是有理代数整数，即整数。由

\[
\operatorname{Char}_S(x)\equiv\operatorname{Char}_{J-I}(x)
 =(x+1)^{n-1}(x+1-n)\pmod2
\]

及高重数可知该整数为奇数。因此 $\alpha=1/a$，其中 $a\geq3$ 为奇数。

由 $(\operatorname{tr}G)^2\leq r\operatorname{tr}(G^2)$，其中 $r=\operatorname{rank}G$，得到相对界

\[
n(1-r\alpha^2)\leq r(1-\alpha^2).
\]

当 $a\geq7$ 时，该界给 $n\leq18\cdot48/31<28$，故只剩 $a=3,5$。角 $1/3$ 的自足排除见 [independent-spectral.md](independent-spectral.md) 的角度归约；后文明确使用已经归约到的角 $1/5$。对该角，若 $r\leq17$，则 $n\leq17\cdot24/8=51$。所以 $n=59,60$ 时秩恰为 18，特征值 $-5$ 的重数恰为 $n-18$。

## 二进可除性

以下证明给出所用的 type 2 条件，不依赖输入论文引用的外部引理。

写 $S=J-I-2A$，其中 $A$ 为简单图的邻接矩阵。令 $p(x)=\det(xI-S)$。秩一行列式恒等式给出

\[
p(2t-1)=2^n\det(tI+A)-2^{n-1}\mathbf1^\mathsf T\operatorname{adj}(tI+A)\mathbf1.
\]

因此对任意阶数，$2^{1-n}p(2t-1)\in\mathbb Z[t]$。这正是 $p(x-1)$ 弱 type 2 的陈述。

当 $n$ 为偶数时，模 2 下伴随矩阵非对角项两两抵消，故

\[
\mathbf1^\mathsf T\operatorname{adj}(tI+A)\mathbf1
 \equiv\operatorname{tr}(\operatorname{adj}(tI+A))
 =\frac{d}{dt}\det(tI+A)\equiv0\pmod2.
\]

最后一步可由行列式的置换展开直接看出：因 $A$ 对称且对角为零，含长度至少 3 的圈的置换与反向圈配对，在特征 2 下抵消；余下项只对应匹配，因而 $\det(tI+A)$ 只含 $t^{n-2j}$。偶数 $n$ 时其导数模 2 为零。因此 $2^{-n}p(2t-1)\in\mathbb Z[t]$，即偶数阶的强 type 2 条件。

整系数多项式除以已知整系数首一因子，若除尽则商仍有整系数。以下反复使用此事实来除去高重数奇整数特征值。

## 59 阶谱的必然因子

写

\[
p(x)=(x+5)^{41}\psi(x),\qquad\deg\psi=18.
\]

设 $\lambda_1,\ldots,\lambda_{18}>-5$ 是 $\psi$ 的根。由 Seidel 矩阵的前两阶迹，

\[
\sum_i\lambda_i=205,\qquad
\sum_i\lambda_i^2=59\cdot58-41\cdot25=2397.
\]

令

\[
\mu_i=\frac{\lambda_i-11}{2},\qquad
\Psi(t)=2^{-18}\psi(2t+11).
\]

上节可除性及除去 $(t+8)^{41}$ 给 $2\Psi(t)\in\mathbb Z[t]$，且

\[
\sum_i\mu_i=\frac72,\qquad
\sum_i\mu_i^2=\frac{65}{4}.
\]

若所有 $\mu_i\ne0$，则 $2\Psi(0)$ 为非零整数，所以 $|\prod_i\mu_i|\geq1/2$。另一方面算术—几何均值不等式给

\[
\left(\prod_i\mu_i\right)^2
 \leq\left(\frac{65}{72}\right)^{18}<\frac14,
\]

矛盾。最后的严格不等式由脚本以有理数精确核验。故

\[
(x+5)^{41}(x-11)\mid p(x).
\]

这适用于全部 59 阶候选，而非仅整数谱子类。

对于 60 阶，完全相同的缩放给首一整系数多项式 $\Psi$，并得到 $\sum\mu_i=6$、$\sum\mu_i^2=12$。若非零根有 $r$ 个，则其乘积为非零整数，算术—几何均值不等式给 $r\leq12$。因此 11 的重数至少 6，独立重建论文 Lemma `ev_mult` 的高重数结论。

## 60 阶候选的独立穷尽

除去至少六个零根以后，60 阶谱归约为首一整系数多项式

\[
\Phi(t)=t^{12}-6t^{11}+12t^{10}+a_3t^9+\cdots+a_{12},
\]

其根全实、根和为 6、平方和为 12。反向转换为

\[
p_S(x)=(x+5)^{42}(x-11)^6\,2^{12}\Phi((x-11)/2).
\]

根平方和已经保证每个根绝对值不超过 $\sqrt{12}$，所以转换后的剩余特征值全大于 $-5$，无需另加根区间筛选。

定义首一归一化导数

\[
P_k(t)=\sum_{j=0}^k
 \frac{\binom{k}{j}}{\binom{12}{j}}a_jt^{k-j},
\qquad a_0=1,\ a_1=-6,\ a_2=12.
\]

于是 $P_{k+1}'=(k+1)P_k$。已知前缀 $a_0,\ldots,a_k$ 时，把 $P_{k+1}$ 的未知常数暂设为零，记为 $Q_{k+1}$。令 $r_1\leq\cdots\leq r_k$ 为 $P_k$ 的全部实根，重复根按重数列出。$P_{k+1}$ 全实当且仅当

\[
(-1)^{k+1-i}\left(
 Q_{k+1}(r_i)+\frac{a_{k+1}}{\binom{12}{k+1}}
\right)\geq0
\quad (1\leq i\leq k).
\]

这是实根多项式在各临界点交替取非正、非负值的必要充分条件。若临界根重合，重复列出的相反不等式强制该临界值为零，因而没有丢失重根情形。每层条件只给未知整数 $a_{k+1}$ 一个区间；取精确上取整、下取整并遍历其中全部整数即可穷尽。

[upper_sixty_enum.py](upper_sixty_enum.py) 使用 Sage 的精确实代数域 `AA` 计算临界值和区间端点，明确排序临界根。各深度 $k=2,\ldots,12$ 的前缀数量依次为

\[
1,\ 15,\ 131,\ 517,\ 822,\ 486,\ 119,\ 53,\ 45,\ 45,\ 44.
\]

完整计算约 8 秒，输出 [upper_sixty_polynomial.json](upper_sixty_polynomial.json)。脚本解析本地源文件的 39 个表格多项式，并加入五个单独列出的候选；经反向缩放后，两个 44 元集合逐项完全相等。该核验关闭了 Theorem `candpols` 的候选穷尽性依赖。

独立复核代理用另一份广度枚举复现了直到第七层的全部数量，并用纯标准库的有理 Euclid/Sturm 算法沿 $\gcd(P,P')$ 递归计重数，确认最终 44 个输出均有 12 个实根、互不相同、前三系数正确。这项输出核验不依赖 Sage 的 `AA` 根判定。

独立输出核验脚本为 [upper_sixty_audit.py](upper_sixty_audit.py)，约 0.1 秒完成，不读取生成器给出的因式分解字符串。

## 整数谱候选

假设 59 阶 $S$ 的全部特征值都是整数。模 2 特征多项式为 $x(x+1)^{58}$，故 18 个剩余特征值中恰有一个为偶数，另外 17 个为奇数。令 $k_i=\lambda_i-11$，则

\[
\sum_i k_i=7,\qquad\sum_i k_i^2=65,
\]

其中恰一个 $k_i$ 为奇数；所有 $k_i\in[-8,8]\cap\mathbb Z$。枚举唯一奇数值及其余偶数值的多重集，得到恰好 28 个谱。此枚举界来自平方和，故无需预设特征值都在某个经验区间。

完整候选、删除多项式以及证书见 [upper_integer_spectrum.json](upper_integer_spectrum.json)。其生成器是 [upper_spectrum.py](upper_spectrum.py)。

### 删除多项式的精确枚举

对每个整数谱 $p$，令 $m(x)=\prod_{\lambda\in\Lambda}(x-\lambda)$ 为其平方自由部分，令 $d=|\Lambda|-1$。任一删除一行一列所得的 58 阶特征多项式 $f$ 必有形式

\[
f(x)=\frac{p(x)}{m(x)}h(x),\qquad\deg h=d.
\]

交错定理保证该整除性。前两阶迹保证

\[
\sum\operatorname{root}(h)=\sum_{\lambda\in\Lambda}\lambda,
\qquad
\sum\operatorname{root}(h)^2=\sum_{\lambda\in\Lambda}\lambda^2-116.
\]

唯一的偶整数特征值重数为 1，所以 $p/m$ 的根全为奇整数。偶数阶 type 2 条件因此保证

\[
q(t)=2^{-d}h(2t+11)\in\mathbb Z[t].
\]

设 $t_i=(\lambda_i-11)/2$，其中 $\lambda_i$ 遍历互异特征值。则 $q$ 的根的和、平方和分别为

\[
\sum_i t_i+\frac{11}{2},\qquad
\sum_i t_i^2-\frac{237}{4}.
\]

故 $q$ 的前三个系数固定。若按递增顺序列出 $t_0<\cdots<t_d$，弱交错等价于

\[
\frac{q(t_i)}{\prod_{j\ne i}(t_i-t_j)}\geq0
\quad(0\leq i\leq d).
\]

充分性也可直接验证：这些数是有理函数 $q(t)/\prod_j(t-t_j)$ 的非负留数，其和为 1；其零点与极点交错，允许零留数引起重合。

上述条件是至多四个未知整数系数上的有界有理线性不等式。脚本用精确 Fourier–Motzkin 消元计算连续投影，再按每个前缀的有理上下界取整并递归，穷尽整数点。整个过程没有浮点根判定或经验截断。得到的每个多项式再次检查全部原始交错不等式。

### 删除配置证书

Jacobi 的微分恒等式给 $\sum_{i=1}^{59}f_i=p'$。除去公共因子并缩放后，必要条件为

\[
\sum_{q\in\mathcal D} n_q q(t)
 =g(t):=\sum_i m_i\prod_{j\ne i}(t-t_j),
\qquad n_q\in\mathbb Z_{\geq0},
\]

其中 $m_i$ 为对应特征值重数。先放宽为 $n_q\geq0$ 的有理配置。脚本用有理数 Phase-I simplex 寻找配置，或给出整数向量 $c$，满足全部 $\operatorname{Coeff}(q)\cdot c\geq0$，但 $\operatorname{Coeff}(g)\cdot c<0$。这些不等式直接证明不可能性，不依赖对单纯形程序本身的信任。

以下谱均省略公共因子 $(-5)^{41}$。证书的系数次序从 $q$ 的首项到常数项。

| 编号 | 剩余谱 | 删除候选数 | 整数证书 $c$ | $g\cdot c$ |
| --- | --- | ---: | --- | ---: |
| 4 | $10,11^{16},19$ | 5 | $(4,0,0,1)$ | $-20$ |
| 9 | $9^5,10,11^4,13^7,15$ | 17 | $(-1,0,0,0,1,-1)$ | $-2$ |
| 10 | $9^6,10,11,13^{10}$ | 1 | $(-1,0,0,-1,1)$ | $-42$ |
| 15 | $7,9^3,10,11^4,13^9$ | 4 | $(-3,0,0,1,-1,1)$ | $-21$ |
| 16 | $7^2,10,11^7,13^8$ | 4 | $(0,0,0,-1,2)$ | $-20$ |
| 19 | $9^4,11^9,13^2,14,15^2$ | 11 | $(70,0,0,-9,-6,-4)$ | $-16$ |
| 20 | $9^5,11^6,13^5,14,15$ | 11 | $(70,0,0,-9,-6,-4)$ | $-16$ |
| 21 | $9^6,11^3,13^8,14$ | 6 | $(-1,0,0,1,1)$ | $-13$ |

其余 20 个谱的有理配置见证也保存在 JSON 中。尚未要求这些配置为非负整数，尚未检验二次删除或不同删除项间的 Seidel 相容性。

独立复核代理另按绝对值和正负号分配枚举出同样的 28 个谱，并重跑所有证书；还将 Fourier–Motzkin 实现与 160 个一至四维小型有界整格实例的直接穷举逐一比较，结果一致。缩放后的导数目标、可除性证明及证书方向均经独立审阅。

### 一个可手算的排除

对编号 4，删除多项式的约化部分为

\[
h(x)=x^3-35x^2+367x+c.
\]

在 $-5,10,11,19$ 处交错给 $-1170\leq c\leq-1133$。type 2 给 $h(-1)=c-403\equiv0\pmod8$，故 $c\geq-1165$。但是导数恒等式要求 59 个删除项的常数和为 $-68895$，而

\[
-68895<59(-1165)=-68735.
\]

所以该谱不存在。这也给出原变量下的简短证书 $(1165,0,0,1)$，负余量为 $-160$。

## 60 阶最后正则图谱

本节以存在 22 正则图 $A$，谱为 $22^1,2^{42},(-6)^{15},(-8)^2$ 为反证假设。从此假设到矛盾的链条已独立重建；由 Seidel 谱 $(-5)^{42},11^{15},15^3$ 推出该正则图的转换已在 [regularization.md](regularization.md) 自足证明。另见 [regularization-cycle.md](regularization-cycle.md) 的较短初等排除，它不需要本节的 Jacobi 逆矩阵计算。

### 三个 20 点块

令 $M=3A^2+12A-36I-28J$。谱分解给 $M\succeq0$、$\operatorname{rank}M=2$，且对角元均为 2。因 $-2\leq M_{ij}\leq2$ 且 $M_{ij}\equiv2\pmod3$，所有元素均在 $\{-1,2\}$ 内。Gram 向量内积等于 2 当且仅当对应向量相同，故定义等价关系。由 $M\mathbf1=0$，每个等价类有 20 点，恰有三类。

令 $K=I_3\otimes J_{20}$。于是

\[
M=3K-J,\qquad A^2+4A-12I=9J+K.
\]

由 $AM=-8M$ 与每行度数 22，块内度为 2，块间度为 10；故每个 20 点块是若干简单圈的无交并。此外 $AK=10J-8K$。这些恒等式直接验证逆矩阵公式

\[
(xI-A)^{-1}
=\frac{(x-22)(x+8)(A+(x+4)I)+(9x+82)J+(x-22)K}
 {(x-22)(x-2)(x+6)(x+8)}.
\]

### Jacobi 留数强制五个四圈

固定一个块 $T$，令 $X=A[T]$，圈数为 $c$，圈长为 $n_1,\ldots,n_c$。令

\[
P(x)=(x+4)I+X+\frac{10(x+6)}{(x-22)(x+8)}J.
\]

$\det P$ 在 $x=-6$ 的零点阶恰为 $c$：每个圈的特征值 2 恰出现一次，其余特征值均不等于 2；全一方向上的零点也是一阶。Jacobi 恒等式给

\[
\operatorname{Char}_{A[\overline T]}(x)
 =\frac{(x-22)(x-2)^{22}(x+8)^2}{(x+6)^5}\det P(x).
\]

因此 $c\geq5$；简单圈长度至少 3 又给 $c\leq6$。

加入一个外点 $u$，写其 $T$ 中邻域向量仍为 $u$，并令

\[
Q=u+\frac{9x+82}{(x-22)(x+8)}\mathbf1,\qquad
R=x+4+\frac{10(x+6)}{(x-22)(x+8)},\qquad
H=R-Q^\mathsf T P^{-1}Q.
\]

Jacobi 给出 $x=-6$ 处阶数为 $c-6+\operatorname{ord}_{-6}H\geq0$，故 $H$ 不能有极点。令 $E=\bigoplus_i J_{n_i}/n_i$、$F=J_{20}/20$。$P^{-1}$ 在 $-6$ 的留数为 $E-25F/18$，而 $Q(-6)=u-\mathbf1/2$ 的总和为零。因此 $H$ 的留数为

\[
-\sum_i\frac{(d_i-n_i/2)^2}{n_i},
\]

其中 $d_i$ 是 $u$ 在第 $i$ 个圈内的邻居数。留数必须为零，所以 $d_i=n_i/2$；各圈长度全为偶数。20 点、至少 5 个偶圈，强制该块为 $5C_4$。

### 邻域相容图

加入另一块中的独立集 $U_0$，其大小 $s=1$ 或 2，令 $B=A[T,U_0]$。每列 $B-J/2$ 在每个四圈上的和为零。在这个子空间，$P^{-1}$ 于 $x=-6$ 的有限值为 $-I/2-X/8$。相应 Schur 补极限为

\[
H_0=-2I_s+\frac{4B^\mathsf TB+B^\mathsf TXB-30J_s}{8}.
\]

Jacobi 要求 $\det H$ 在 $-6$ 至少消失 $s$ 阶。取 $s=1$ 得 $u^\mathsf TXu=6$。每圈选两个点，故在三个四圈上选一条边，在两个四圈上选一对对顶点。这给出

\[
\binom52\cdot4^3\cdot2^2=2560
\]

个邻域。它们也都满足 $u^\mathsf TX^2u=28$。

取 $s=2$，令 $\alpha=u^\mathsf Tv$、$\beta=u^\mathsf TXv$。$H_0$ 对角元为零，其行列式为 $-((4\alpha+\beta-30)/8)^2$，故 $4\alpha+\beta=30$。由四圈选择规则，$\beta\in\{6,8,10,12,14\}$；再用 $\alpha\in\mathbb Z$ 得

\[
(\alpha,\beta)\in\{(4,14),(5,10),(6,6)\}.
\]

固定一个邻域 $u$，共有 454 个邻域与其相容；再用同一规则连接任意一对，得到相容图。标准库脚本 [upper_last_spectrum.py](upper_last_spectrum.py) 精确重建该图并穷尽求最大团，结果为：

* 454 个顶点，18540 条边。
* 度数分布为 $\{36:16,60:384,164:24,292:24,420:6\}$。
* 最大团阶数为 7；着色上界分支搜索共访问 112316 个结点，保存显式 7 团见证。

另一块 $5C_4$ 中存在包含指定顶点的 10 点独立集。其余 9 点的邻域两两相容且互异，否则重合邻域的 $\alpha=10$ 违反相容条件。因此必须产生 9 团，与计算结果矛盾。

### 原文的可修正文句

第 3 节至少五圈的证明中，$\Psi$ 的文字定义应去掉全部圈常值特征值 2，并只使用其他特征值不等于 2；原文所写严格界 $|\lambda|<2$ 对偶圈的特征值 $-2$ 不成立。上述零点阶证明不需要该严格界。

双顶点证明最后，先从四圈选择得到 $\beta\in\{6,8,10,12,14\}$，再使用 $4\alpha+\beta=30$ 和整性排除 8、12。直接由四圈选择声称 $\beta\in\{6,10,14\}$ 少了一步。两处问题均可按上述方式修复，不构成该条件结论的反例。

## 整体上界的核验链

输入论文的证明架构是：角与秩归约；44 个 60 阶谱的穷尽枚举；39 个 Farkas 证书排除；四个单独排除；最后正则图谱排除。现有的独立证据链为：

* 角与秩归约：[independent-spectral.md](independent-spectral.md)，其中角 $1/3$ 的排除由小型柱分解自足证明。
* 44 个候选的穷尽：本记录的连续导数枚举及源文件逐项对照。
* 39 个表格谱：[sixty-deck.md](sixty-deck.md) 由 Euler 图的匹配计数推导两个解析同余，重新生成全部删除 Deck 及整数 Farkas 证书，无需外部 2048 类模 128 表。
* 四个例外：[upper-exception.md](upper-exception.md)，包括两个 59 阶中间谱的 105 项、208 项二阶 Deck、重数提取引理以及简单特征值奇偶相容性。
* 最后谱：[regularization.md](regularization.md) 的自足 switching 正则化，再接本记录的 Jacobi 排除或 [regularization-cycle.md](regularization-cycle.md) 的初等排除。

因此所有 60 阶候选均不可能，得到 $N(18)\leq59$。初期缺失的枚举代码、模 128 类表和外引正则化引理均已由本地独立证据替代，不再作为当前核验缺口。

## 复现与后续

在仓库根目录运行：

```sh
UV_CACHE_DIR=/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/upper_spectrum.py
UV_CACHE_DIR=/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/upper_last_spectrum.py
UV_CACHE_DIR=/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/upper_sixty_audit.py
UV_CACHE_DIR=/tmp/equiangular-uv-cache DOT_SAGE=/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/upper_sixty_enum.py --seconds 45
```

三个标准库计算在本机均少于一秒量级，不需要额外依赖。它们分别重新生成整数谱及证书、重新生成最终相容图并计算最大团，以及独立核验 44 个输出多项式全实。最后一个计算使用已安装的 SageMath，约 8 秒完成 44 个谱候选的穷尽及源文件对照。

继续推进的具体方向是：对余下 20 个整数谱加入非负整数配置及二次删除约束，以及对一般代数谱重建首项为 2、根平方和 $65/4$ 的候选枚举。完成这些必要条件筛选仍不会自动给出 59 条线的存在性结论。
