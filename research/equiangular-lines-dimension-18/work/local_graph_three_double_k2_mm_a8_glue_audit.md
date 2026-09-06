# 双中型 A8 图的两项根粘合排除审查

审查结论：**PASS。** 对双中型标签中有限 \(A_8\) 的 \(Q\) 图，同一个旧 \(D_4\) 半旋量陪集内，\(A_4\) 端点型低型点不能与 \(A_3\) 端点型或 \(A_3\) 中间权型低型点同时出现。端点与中间权产生原八维空间中的实际 \(D_8\)；两个端点产生沿另一方向扩张的实际 \(A_8\)，随后二十四个低型点给出矛盾。

本文是这两项共存禁制的独立证明记录，不包含整个有限 \(A_8\) 图的排除。已完整阅读 [ENTRY.md](../ENTRY.md)，沿用冻结的[双中型预审](local_graph_three_double_k2_remaining_preflight_mm_audit.md)及[有限 D8 独立排除审查](local_graph_three_double_k2_mm_d8_audit.md)。所有论证为纯手工推导；新 \(A_8\) 上的低型投影和终局不等式另经独立复核通过。没有执行数学程序、枚举程序或优化，没有联网研究，没有修改旧文件。

## 共同前提与实际边和根

旧实际根格为

$$
R=D_4^{(A)}\oplus A_3^{(B)}\oplus A_1^{(q)}
\subset L\cap r^\perp,
\qquad \operatorname{rank}R=8.
$$

令 \(U\) 为它在原十八维空间中的正交补，故 \(\dim U\le10\)。沿用 \(r,q\in L\)、\(r^2=q^2=2\) 及实际仿射向量

$$
y=\frac r2+w\in L,
\qquad w^2=\frac52,
\qquad (w_i,w_j)=\pm\frac12\quad(i\ne j).
$$

八个实际 \(Q\) 点写作 \(y_{Q,i}=(r+q)/2+u_i\)。假设它们的负配对图是有限 \(A_8\)，便可在九坐标和为零的八维空间中等距取

$$
u_i=e_i-e_{i+1}\qquad(1\le i\le8).
$$

记该完整八维空间为 \(T\subset U\)。这里 \(u_i\) 是由实际点给出的几何向量；没有假定它们本身属于 \(L\)。实际边和根则有明确成员关系

$$
u_i+u_{i+1}=y_{Q,i}+y_{Q,i+1}-r-q
=e_i-e_{i+2}\in L,
\qquad 1\le i\le7.
$$

令

$$
O=\{1,3,5,7,9\},\qquad E=\{2,4,6,8\},
$$

则这些实际根恰生成

$$
P=A_4^{(O)}\oplus A_3^{(E)}\subset L\cap U,
\qquad \operatorname{rank}P=7,
\qquad \det P=5\cdot4=20.
$$

下文将根格与其张成空间按语境区分；涉及正交投影时一律指其实张成空间。

在两个坐标块中定义端点权

$$
\lambda_o=e_o-\frac15\sum_{j\in O}e_j,
\qquad
\mu_e=e_e-\frac14\sum_{j\in E}e_j.
$$

它们的平方范数分别为 \(4/5,3/4\)。\(T\) 中正交于 \(P\) 的单位方向为

$$
h=\frac{2}{3\sqrt5}\sum_{o\in O}e_o
-\frac{\sqrt5}{6}\sum_{e\in E}e_e,
\qquad h^2=1.
$$

设

$$
c=\frac3{2\sqrt5},\qquad c^2=\frac9{20},
\qquad F=T^\perp\cap U,
\qquad \dim F\le2.
$$

把每条路径边统一朝向为奇坐标减偶坐标，便得到

$$
U_{oe}=e_o-e_e=\lambda_o-\mu_e+ch.
\tag{1}
$$

每个 \(U_{oe}\) 是某个 \(u_i\) 或其负向量。因而任一低型残量与它的配对仍为 \(\pm1/2\)。这项朝向操作不改变任何实际点数。

## 低型点与三个投影族

二十四个低型点满足

$$
y_i=\frac r2+\alpha_i+v_i\in L,
\qquad \alpha_i\in\operatorname{span}D_4^{(A)},
\quad \alpha_i^2=1,
\quad v_i\in U,
\quad v_i^2=\frac32.
$$

旧投影为

$$
\alpha_i=\frac12(\varepsilon_1,-1,\varepsilon_3,\varepsilon_4),
\qquad \varepsilon_j\in\{\pm1\}.
$$

因此 \((\alpha_i,\alpha_j)\in\frac12\mathbb Z\)，进而

$$
\boxed{(v_i,v_j)\in\frac12\mathbb Z.}
\tag{2}
$$

若两点的旧投影来自同一个 \(D_4\) 半旋量陪集，则 \(\alpha_i\pm\alpha_j\in D_4^{(A)}\)。对于不同旧投影，其配对为零，所以 \((v_i,v_j)=\pm1/2\)。相同旧投影时，残量配对只能为 \(-1/2\) 或 \(-3/2\)；后一种表示残量互反。

本证明使用以下三个新根投影族。

| 记号 | \(P\) 上的投影 | \(h\) 坐标 | \(F\) 中残量的平方范数 |
| --- | --- | --- | ---: |
| \(A\) | \(\sigma\lambda_o\)，\(\sigma=\pm1\) | \(-\sigma/\sqrt5\) | \(1/2\) |
| \(S\) | \(\eta\mu_e\)，\(\eta=\pm1\) | \(\eta\sqrt5/6\) | \(11/18\) |
| \(D\) | \(A_3^{(E)}\) 中间权 | \(0\) | \(1/2\) |

这些坐标不需要调用完整新投影表。以 \(A\) 为例，所选奇顶点 \(o\) 在九顶点路径中既有包含它的边，也有不包含它的边。若 \(v_A=\sigma\lambda_o+t_Ah+z_A\)，式 \(1\) 给出两种配对

$$
\sigma\left(I-\frac15\right)+ct_A,
\qquad I\in\{0,1\}.
$$

它们都必须为 \(\pm1/2\)，且相差 \(\sigma\)，故 \(I=0\) 时取 \(-\sigma/2\)。解得 \(t_A=-\sigma/\sqrt5\)，再由 \(v_A^2=3/2\) 得 \(z_A^2=1/2\)。

对于 \(S\)，两种配对为 \(-\eta(I-1/4)+ct_S\)，同理得到 \(t_S=\eta\sqrt5/6\)，随后得到 \(z_S^2=11/18\)。\(D\) 的四坐标为两个 \(1/2\) 和两个 \(-1/2\)，所以其与 \(U_{oe}\) 的投影配对已经同时取 \(\pm1/2\)；这迫使额外常数 \(ct_D=0\)，从而 \(z_D^2=1/2\)。

## 同陪集点对给出实际根

若同一个旧 \(D_4\) 半旋量陪集中同时出现两个不同的上述投影族，则两个残量不可能互反，因为它们在 \(P\) 中的非零投影分属不同因子。因此必有

$$
(v_i,v_j)=\frac\varepsilon2,
\qquad \varepsilon\in\{\pm1\}.
$$

对应的实际格根为

$$
\boxed{
\rho=v_i-\varepsilon v_j
=y_i-\varepsilon y_j-\frac{1-\varepsilon}{2}r
-(\alpha_i-\varepsilon\alpha_j)\in L,
\qquad \rho^2=2.
}
\tag{3}
$$

这里 \(r\) 的系数为零或一，且旧半旋量陪集的阶为二；公式覆盖旧投影相同的情形，也不假定单个 \(v_i\) 属于 \(L\)。

## A 与 S：符号迫使新的八维根空间

反设同陪集中同时有 \(A\) 点和 \(S\) 点，取式 \(3\) 的根 \(\rho=v_A-\varepsilon v_S\)。它在 \(P\) 上的投影平方范数为

$$
\frac45+\frac34=\frac{31}{20},
$$

故全部正交分量的平方范数为 \(9/20\)。其 \(h\) 坐标却是

$$
t_\rho=-\frac{\sigma}{\sqrt5}
-\frac{\varepsilon\eta\sqrt5}{6}
=-\frac{6\sigma+5\varepsilon\eta}{6\sqrt5}.
$$

若 \(\varepsilon\eta=\sigma\)，则 \(t_\rho^2=121/180>9/20\)，不可能。因此

$$
\varepsilon\eta=-\sigma,
\qquad t_\rho=-\frac{\sigma}{6\sqrt5}.
$$

将整条根乘以 \(\sigma\)，可统一写成

$$
\rho_0=\lambda_o+\mu_e+cg,
\qquad g^2=1,
\qquad g\perp P,
\qquad (h,g)=-\frac19.
\tag{4}
$$

最后一个等式来自 \((h,cg)=-1/(6\sqrt5)\) 及 \(c=3/(2\sqrt5)\)。特别地，\(g\) 不是旧方向 \(h\)，新根的 \(F\) 分量不为零。

指定实际根生成格

$$
Q'=\operatorname{span}_{\mathbb Z}(P,\rho_0)\subset L\cap U
$$

秩为八，行列式由 Schur 补得到

$$
\det Q'=20\cdot\frac9{20}=9.
$$

它由平方范数二根生成，且 \(\rho_0\) 同时连接两个旧不可约块，所以是不可约 ADE 根格。秩八的不可约类型 \(A_8,D_8,E_8\) 的行列式分别为 \(9,4,1\)，故

$$
\boxed{Q'\cong A_8.}
$$

这是实际格 \(L\) 中的新 \(A_8\)，其空间为 \(T'=\operatorname{span}(P,g)\)。不能把原几何向量 \(u_i\) 直接当成它的根；下面精确计算这些向量在 \(T'\) 中的投影。

## 原八点成为新 A8 的路径二元权

为新 \(A_8\) 定义九个端点权

$$
\omega_o=\lambda_o+\frac{2}{3\sqrt5}g
\quad(o\in O),
\qquad
\omega_e=-\mu_e-\frac{\sqrt5}{6}g
\quad(e\in E).
$$

直接核实它们满足

$$
\sum_{j=1}^9\omega_j=0,
\qquad (\omega_i,\omega_j)=\delta_{ij}-\frac19.
$$

同块权差生成旧 \(P\)，跨块权差 \(\omega_o-\omega_e\) 包括式 \(4\) 的根，所以这些正是实际 \(Q'\cong A_8\) 的标准端点权。这里只声称它们属于 \((Q')^*\)，不声称它们单独属于 \(L\)。

由式 \(1\)、\(4\)，每个统一朝向的原 \(Q\) 残量在 \(T'\) 上的投影为

$$
\lambda_o-\mu_e+c(h,g)g
=\lambda_o-\mu_e-\frac1{6\sqrt5}g
=\omega_o+\omega_e.
$$

这是平方范数 \(14/9\) 的 \(A_8\) 二元极小权。它在 \(T'\) 外的部分与边无关，平方范数为

$$
c^2\left(1-\frac1{81}\right)=\frac49.
$$

故存在单位向量 \(\ell\perp T'\)，使全部八条路径边满足

$$
\boxed{U_{oe}=\omega_o+\omega_e+\frac23\ell.}
\tag{5}
$$

它们的二元下标仍是原来的九顶点路径。每个顶点至少属于一条边，也至少不属于一条边。令

$$
F'=(T')^\perp\cap U,
\qquad \dim F'\le2,
\qquad \ell\in F'.
$$

## 新 A8 上的全部低型投影

对任一低型残量 \(v\)，实际根整性给出其投影 \(p=\operatorname{proj}_{T'}v\in(Q')^*\)。由于 \(v^2=3/2\)，对任意 \(Q'\) 根 \(\beta\) 有

$$
(p,\beta)\in\mathbb Z,
\qquad |(p,\beta)|\le\sqrt3<2.
$$

所以 \(p\) 是零权或极小权。\(A_8\) 基本极小权的平方范数为 \(k(9-k)/9\)；除端点的 \(8/9\) 外，最小的非零范数为 \(14/9>3/2\)。因此只有

$$
p=0
\quad\text{或}\quad
p=\sigma\omega_j,
\qquad \sigma\in\{\pm1\}.
\tag{6}
$$

写 \(v=p+\xi\ell+z\)，其中 \(z\in F'\cap\ell^\perp\)。若 \(p=0\)，式 \(5\) 的配对条件给出 \((2/3)\xi=\pm1/2\)，所以

$$
\xi=\pm\frac34,
\qquad z^2=\frac32-\frac9{16}=\frac{15}{16}.
$$

若 \(p=\sigma\omega_j\)，则路径边的两种配对为

$$
\sigma\left(I-\frac29\right)+\frac23\xi,
\qquad I\in\{0,1\}.
$$

两种 \(I\) 都实际出现，且配对都必须为 \(\pm1/2\)。因此 \(I=0\) 时取 \(-\sigma/2\)，得到

$$
\xi=-\frac{5\sigma}{12},
\qquad
z^2=\frac32-\frac89-\frac{25}{144}
=\frac7{16}.
$$

两种情况下 \(z^2>0\)，所以若任一低型点存在，\(F'\) 必为二维。选取单位向量 \(b\perp\ell\) 张成其余一维，则全部低型残量恰受以下必要形式限制：

$$
\begin{array}{c|c}
p&v-p\\ \hline
0&\displaystyle\pm\frac34\ell\ \pm\frac{\sqrt{15}}4b\\[2mm]
\sigma\omega_j&\displaystyle-\frac{5\sigma}{12}\ell\ \pm\frac{\sqrt7}4b
\end{array}
\tag{7}
$$

这些是几何必要形式，不是实际点枚举。

## 两种投影不能混合

若零投影低型与端点投影低型同时出现，由式 \(7\)，两者的残量内积必为

$$
\pm\frac5{16}\ \pm\frac{\sqrt{105}}{16}.
$$

这是无理数，与式 \(2\) 的半整配对矛盾。因此全部二十四个低型点只能全部为零投影，或全部为端点投影。以下分别排除，从而不依赖某个特定点必须具有非零投影的额外断言。

### 全部零投影

逐点切换整个低型向量，使式 \(7\) 中的 \(\ell\) 坐标全部为 \(3/4\)。切换保持原等角条件及残量半整配对；格中的相应操作为 \(y\mapsto r-y\)。

若两点的 \(b\) 坐标符号相反，其残量配对为

$$
\frac9{16}-\frac{15}{16}=-\frac38,
$$

仍与半整性矛盾。因此全部残量相同，平方范数为 \(3/2\)。切换后的旧 \(D_4\) 投影平方范数为一，且不同点间满足

$$
(\alpha_i,\alpha_j)\in\{-1,-2\}.
$$

于是

$$
0\le\left\|\sum_{i=1}^{24}\alpha_i\right\|^2
\le24-24\cdot23<0,
$$

矛盾。

### 全部端点投影

逐点切换整个低型向量，使全部 \(\sigma=1\)。现在它们的自由部分为

$$
-\frac5{12}\ell+\varepsilon_i\frac{\sqrt7}{4}b,
\qquad \varepsilon_i\in\{\pm1\}.
$$

若两个 \(\varepsilon\) 相反，则其完整残量配对为

$$
(v_i,v_j)
=\delta_{k_i k_j}-\frac19+\frac{25}{144}-\frac7{16}
=\delta_{k_i k_j}-\frac38,
$$

不可能是半整数。所以所有自由部分相同，记为 \(z_*\)，其中

$$
z_*^2=\frac{25}{144}+\frac7{16}=\frac{11}{18}.
$$

从切换后的 \(w_i\) 中减去这个共同自由部分，得到

$$
P_i=\alpha_i+\omega_{k_i},
\qquad P_i^2=1+\frac89=\frac{17}{9}.
$$

不同点的配对满足

$$
(P_i,P_j)
\in\left\{-\frac12-\frac{11}{18},\frac12-\frac{11}{18}\right\}
=\left\{-\frac{10}{9},-\frac19\right\}.
$$

因此

$$
0\le\left\|\sum_{i=1}^{24}P_i\right\|^2
\le24\cdot\frac{17}{9}-24\cdot23\cdot\frac19
=\frac{24(18-24)}9=-16,
$$

再次矛盾。两个投影情形都被排除，所以式 \(4\) 产生的新实际 \(A_8\) 不可能存在。由其构造可知，同陪集 \(A\) 与 \(S\) 的共存被排除。

## A 与 D：原八维空间中的实际 D8

反设同陪集中有 \(A\) 点和 \(D\) 点。式 \(3\) 给出实际根 \(\rho=v_A-\varepsilon v_D\)。其 \(P\) 投影平方范数为

$$
\frac45+1=\frac95,
$$

故正交余量平方范数为 \(1/5\)。但 \(D\) 的 \(h\) 坐标为零，\(A\) 的 \(h\) 坐标平方已经为 \(1/5\)。因此 \(\rho\) 的 \(F\) 分量必须为零，实际根属于原八维 \(T\)。

它仍同时连接两个旧根块，加入 \(P\) 后的实际不可约根格秩八、行列式为

$$
20\cdot\frac15=4.
$$

故实际生成根格为 \(D_8\)，并张满 \(T\)。没有把抽象的原 \(Q\) 图直接当成格根；这个 \(D_8\) 是式 \(3\) 的实际点对根产生的。

对任一低型或 \(B\) 型残量，其 \(D_8\) 投影整配对且平方范数至多 \(7/4<2\)，所以只能为零或平方范数一的向量权。\(D_8\) 半旋量极小权的平方范数为二，超出范围。零投影不能与位于 \(T\) 的实际 \(Q\) 残量配对为 \(\pm1/2\)，故所有投影都是 \(D_8\) 的带符号单位坐标权。

剩余空间仍至多二维，低型自由残量平方范数为 \(1/2\)，\(B\) 自由残量平方范数为 \(3/4\)。投影配对是整数，旧 \(D_4\) 投影配对半整，所以低型自由残量再次只能共线或正交。

若它们只有一轴，切换后共同自由部分平方范数为 \(1/2\)，其余二十四个向量在至多十二维空间中平方范数为二、不同配对为零或负一。令负对数为 \(e\)，则

$$
e\le24,
\qquad \operatorname{tr}H=48,
\qquad \operatorname{tr}(H^2)=96+2e\le144,
\qquad \operatorname{rank}H\ge16>12,
$$

矛盾。因此两条低型轴张满自由空间。任意 \(B\) 自由残量与每个平方范数 \(1/2\) 的轴代表半整配对，且 Cauchy–Schwarz 界为 \(\sqrt{3/8}<1\)，故每轴上的平方投影只能为零或 \(1/2\)。总平方范数只能是 \(0,1/2,1\)，与 \(3/4\) 矛盾。

这独立复现了冻结有限 \(D_8\) 排除中的两轴终局，但此处的实际 \(D_8\) 来源是同陪集 \(A,D\) 点对。故同陪集 \(A\) 与 \(D\) 的共存也被排除。

## 审查范围与后续接口

两项完整禁制为

$$
\boxed{\text{同一旧 }D_4\text{ 半旋量陪集中，}
A\text{ 不能与 }S\text{ 或 }D\text{ 共存。}}
$$

实际根成员关系、符号选择、\((h,g)=-1/9\)、新 \(A_8\) 的九个端点权、原八条路径边的共同自由部分、两种低型投影的全部常数及两个终局不等式，均通过独立审查。

本文没有证明任一禁用混合必然发生，也没有分配两个旧半旋量陪集的实际点数。\(A_4\) 中间权与其他类型的兼容性、全图的剩余计数及完整有限 \(A_8\) 闭合不属于本文结论。实际根格与几何投影空间始终分别建立；没有使用饱和性或未经证明的完整根轨道假设。
