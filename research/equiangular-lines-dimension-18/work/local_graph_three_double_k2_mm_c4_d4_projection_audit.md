# 双中型 C4 加 D4 图的投影审查

审查结论：**PASS**。对双中型标签的辅助图 \(C_4\sqcup D_4\)，完整七维投影有四十八种低型允许值及六十种 \(B\) 允许值。实际边根只生成 \(A_1^5\)，而四个树分量 \(Q\) 点的和补出第六个正交实际根。因此可使用实际 \(A_1^6\)，不能把三个树边和误认为 \(A_3\)。低型两族都必须出现；十二个高范数 \(B\) 投影全部不可能。

本文已完整阅读 [ENTRY.md](../ENTRY.md)，沿用冻结的[双锚点入口](local_graph_three_double_k2_initial.md)、[双中型预审](local_graph_three_double_k2_remaining_preflight_mm_audit.md)和[仿射 D7 主文](local_graph_three_double_k2_mm_affine_d7.md)的尺度与旧陪集。本文还核实低型 \(C\) 族自由轴的标签分类及每条轴只能属于一个旧陪集。后续实际根、尾部及终端容量分别见[根审查](local_graph_three_double_k2_mm_c4_d4_root_audit.md)、[终端审查](local_graph_three_double_k2_mm_c4_d4_terminal_audit.md)和[主文](local_graph_three_double_k2_mm_c4_d4.md)。

所有推导为纯手算，没有数学程序执行、配置枚举、优化、候选重放或联网研究，没有修改旧冻结文件。下文的有限坐标分类是必要投影的符号推导，不声称所有投影能共同实现，也不重新分配旧必要重数。

## 实际点与七维 Q 空间

旧实际根格及其剩余空间为

$$
R=D_4^{(A)}\oplus A_3^{(B)}\oplus\mathbb Zq
\subset L\cap r^\perp,
\qquad \operatorname{rank}R=8,
\qquad U=\operatorname{span}(R)^\perp\cap r^\perp,
\qquad \dim U\le10.
$$

原十八维空间为 \(r^\perp\)，其中 \(r^2=q^2=2\)。实际点满足

$$
\begin{aligned}
y_{Q,i}&=(r+q)/2+u_i,&u_i^2&=2,\\
y_{L,i}&=r/2+\alpha_i+v_i,&\alpha_i^2&=1,&v_i^2&=3/2,\\
y_{B,j}&=r/2+\nu_j+b_j,&\nu_j^2&=3/4,&b_j^2&=7/4.
\end{aligned}
\tag{1}
$$

这些 \(y\) 均属于实际整格 \(L\)，\(u,v,b\in U\)。旧 \(\alpha\) 与旧 \(\nu\) 位于相互正交的 \(D_4^{(A)}\)、\(A_3^{(B)}\) 中，且

$$
(v_i,u_j),(b_i,u_j),(v_i,b_j)\in\{\pm1/2\}.
\tag{2}
$$

二十四个低型仿射尺度原向量 \(w_i=\alpha_i+v_i\) 的平方范数为 \(5/2\)，不同点配对为 \(\pm1/2\)。旧 \(D_4\) 的低型权分成两个半旋量陪集，每陪集四个正交单位权，每型至多四点，所以每陪集有八至十六个实际低型点。

逐点作 \(y\mapsto r-y\in L\)，会同时反转所有原空间分量，保持旧半旋量陪集。切换后每个旧陪集有八种带符号旧权。同旧陪集的 \(\alpha\) 配对为整数，异旧陪集为半整数，因此

$$
(v_i,v_j)\equiv
\begin{cases}
1/2\pmod{\mathbb Z},&\text{旧陪集相同},\\
0\pmod{\mathbb Z},&\text{旧陪集不同}.
\end{cases}
\tag{3}
$$

取相互正交的单位向量 \(a,b,c,e_1,e_2,e_3,e_4\)。四个循环分量残量及四个树分量残量分别取为

$$
a+b,\quad -a+c,\quad a-b,\quad -a-c,
\tag{4}
$$

$$
e_1-e_2,\quad e_2-e_3,\quad e_3-e_4,\quad e_3+e_4.
\tag{5}
$$

式 \(4\) 张成三维，式 \(5\) 张成四维，二者正交。其 Gram 恰为指定 \(C_4\sqcup D_4\) 图。因此完整几何空间为

$$
T=\operatorname{span}(a,b,c,e_1,e_2,e_3,e_4),
\qquad \dim T=7,
\qquad F=U\cap T^\perp,
\qquad \dim F\le3.
\tag{6}
$$

以下写 \(v=p+z\)、\(b=p_B+z_B\)，完整投影 \(p,p_B\in T\)，自由部分 \(z,z_B\in F\)。辅助 \(u_i\) 本身不预设属于 \(L\)。

## 实际边根及四点和补根

图边的和满足

$$
u_i+u_j=y_{Q,i}+y_{Q,j}-r-q\in L,
\qquad (u_i+u_j)^2=2.
$$

循环边和是 \(\pm(b+c),\pm(b-c)\)，生成两个正交 \(A_1\)。树边和是

$$
e_1-e_3,\quad e_2-e_4,\quad e_2+e_4,
$$

三者两两正交，生成 \(A_1^3\)。所以仅由图边已得到的实际根格是 \(A_1^5\)。

定义正交单位坐标

$$
\begin{aligned}
f_0&=(e_1+e_3)/\sqrt2,&f_1&=(e_1-e_3)/\sqrt2,\\
f_2&=(e_2+e_4)/\sqrt2,&f_3&=(e_2-e_4)/\sqrt2,\\
g_1&=(b+c)/\sqrt2,&g_2&=(b-c)/\sqrt2.
\end{aligned}
\tag{7}
$$

边根为 \(\sqrt2 f_1,\sqrt2 f_2,\sqrt2 f_3,\sqrt2 g_1,\sqrt2 g_2\) 及其取负。还必须保留四个实际树点的和：式 \(5\) 的和为

$$
e_1+e_3=\sqrt2 f_0
=\sum_{i\text{ 属于树分量}}y_{Q,i}-2r-2q\in L.
\tag{8}
$$

它的平方范数为二，且正交于上述五根。因此已知的实际根格进一步包含

$$
P=\bigoplus_{j=0}^3\mathbb Z(\sqrt2 f_j)
\oplus\bigoplus_{k=1}^2\mathbb Z(\sqrt2 g_k)
\cong A_1^6,
\qquad \operatorname{rank}P=6,
\qquad \det P=64.
\tag{9}
$$

\(P\) 在完整 \(T\) 中缺少的方向只有 \(a\)。式 \(8\) 是实际成员关系，不是对辅助树根格作饱和假设。

## 循环和树的单点方程

设一个完整投影在循环空间中为 \(A a+B b+C c\)。式 \(4\) 的四个配对要求

$$
A+B=\pm1/2,\quad -A+C=\pm1/2,
\quad A-B=\pm1/2,\quad -A-C=\pm1/2.
$$

这迫使循环投影恰为

$$
\pm a/2
\qquad\text{或}\qquad
(\pm b\pm c)/2=\pm g_k/\sqrt2\quad(k=1,2).
\tag{10}
$$

两类的平方范数分别为 \(1/4\)、\(1/2\)。

对树投影 \(t=\sum_j t_j e_j\)，令 \(s_j=2t_j\)。叉端与链的条件为

$$
s_3-s_4=\pm1,\quad s_3+s_4=\pm1,
\qquad s_2-s_3=\pm1,\quad s_1-s_2=\pm1.
\tag{11}
$$

所以 \((s_3,s_4)\) 恰有一个零、另一个为 \(\pm1\)，其余坐标也是整数。由于循环投影至少消耗 \(1/4\)，\(B\) 的界只允许 \(t^2\le3/2\)，即 \(\sum s_j^2\le6\)。

若 \(s_3=0,s_4=\varepsilon\)，则 \(s_2=\delta\)，而 \(s_1=0\) 或 \(2\delta\)。这给出四个平方范数 \(1/2\) 的树投影和四个平方范数 \(3/2\) 的树投影。

若 \(s_3=\varepsilon,s_4=0\)，则 \(s_2=0\) 或 \(2\varepsilon\)。前者给出 \(s_1=\pm1\)，即另四个平方范数 \(1/2\) 的投影；后者只允许 \(s_1=\varepsilon\)，因为 \(s_1=3\varepsilon\) 超出范数界，即另两个平方范数 \(3/2\) 的投影。

因此完整树投影恰为

$$
\pm f_j/\sqrt2\quad(0\le j\le3),
\qquad t^2=1/2,
\tag{12}
$$

以及

$$
\frac{\varepsilon}{\sqrt2}(f_0+f_i+f_j)
\quad(1\le i<j\le3,\ \varepsilon=\pm1),
\qquad t^2=3/2.
\tag{13}
$$

式 \(13\) 的三个非零 \(f\) 系数同号，这是选定坐标下的确切六个投影，不是任意三符号组合。它们在原坐标中也可写成

$$
\varepsilon e_1+(\varepsilon e_2+\delta e_4)/2
\quad(\varepsilon,\delta=\pm1),
\qquad
\varepsilon(e_1+e_3)/2+\varepsilon e_2
\quad(\varepsilon=\pm1).
$$

## 四十八种低型与六十种 B 投影

低型总平方范数至多为 \(3/2\)，故树投影只能为式 \(12\)。结合式 \(10\)，得到两族：

| 族 | 完整 \(T\) 投影 | 投影数 | 投影平方范数 | 低型自由平方范数 | \(B\) 自由平方范数 |
| --- | --- | ---: | ---: | ---: | ---: |
| \(A\) | \(\varepsilon f_j/\sqrt2+\delta a/2\) | \(16\) | \(3/4\) | \(3/4\) | \(1\) |
| \(C\) | \((\varepsilon f_j+\delta g_k)/\sqrt2\) | \(32\) | \(1\) | \(1/2\) | \(3/4\) |

其中 \(0\le j\le3\)、\(k=1,2\)，两个符号独立。这里 \(A,C\) 只是低型投影族名，不表示另一个旧标签或图分量。

\(B\) 还允许树高投影与循环 \(\pm a/2\) 的组合，恰有十二个：

$$
p_H=\frac{\varepsilon}{\sqrt2}(f_0+f_i+f_j)+\frac\delta2 a,
\quad 1\le i<j\le3,
\quad \varepsilon,\delta\in\{\pm1\}.
\tag{14}
$$

它们的平方范数为 \(7/4\)，自由部分为零。树高投影加循环 \(C\) 投影会达到平方范数二，不允许。因而低型共 \(16+32=48\) 个允许投影，\(B\) 共 \(16+32+12=60\) 个。各公式直接代回八个单点配对方程均成立。

## C 自由轴的标签分类

将每个 \(C\) 点的标签记为 \((\chi,j,k)\)，其中 \(\chi\in\mathbb F_2\) 是旧半旋量陪集，\(j\in\{0,1,2,3\}\) 是树下标，而 \(k\in\mathbb F_2\) 依次表示 \(g_1,g_2\)。符号不影响以下模一配对。记

$$
\zeta=\chi+k\in\mathbb F_2.
$$

两个 \(C\) 投影满足

$$
(p_i,p_j)\equiv\frac12(\delta_{j_i,j_j}+\delta_{k_i,k_j})
\pmod{\mathbb Z}.
$$

结合式 \(3\)，自由配对的二倍模二等于 \(\zeta_i+\zeta_j+\delta_{j_i,j_j}\)。自由平方范数均为 \(1/2\)，所以

$$
\begin{array}{c|c}
\text{标签关系}&\text{自由余量关系}\\\hline
j_i=j_j,\ \zeta_i=\zeta_j&\text{平行}\\
j_i\ne j_j,\ \zeta_i\ne\zeta_j&\text{平行}\\
j_i=j_j,\ \zeta_i\ne\zeta_j&\text{正交}\\
j_i\ne j_j,\ \zeta_i=\zeta_j&\text{正交}.
\end{array}
\tag{15}
$$

平行情形的配对是 \(\pm1/2\)，正交情形是零。每个出现的 \((j,\zeta)\) 标签占据一条确定的自由轴；不同轴正交，故轴数至多三。

一条轴最多有两个不同 \((j,\zeta)\) 标签。若有两个，必为 \((j,\zeta),(l,1-\zeta)\)，\(j\ne l\)。与它们都正交的标签只能是 \((j,1-\zeta),(l,\zeta)\)，而后两者又彼此平行。因此这种情形最多有两条轴，且全部 \(C\) 只使用树下标 \(j,l\)。

如果每条轴只有一个标签，且至少有三条轴，那么任意两条轴的 \(\zeta\) 必相同。否则正交关系迫使那一对的树下标相同，第三个标签无法同时正交于两者。所以至少三轴时，树下标两两不同、\(\zeta\) 共同固定。

综上，\(C\) 族在所有情形下最多使用三个树下标。这里的标签数不是实际点数。

## 两族都存在及高范数 B 排除

二十四个低型 \(w_i\) 的 Gram 满足

$$
\operatorname{tr}G=60,
\qquad\operatorname{tr}(G^2)=288,
\qquad\operatorname{rank}G\ge\frac{60^2}{288}=\frac{25}{2}.
$$

因此低型完整向量至少张成十三维。

若全部为 \(A\)，其空间维数至多为旧 \(D_4\) 四维、四个树方向、循环 \(a\) 一维及 \(F\) 三维，共十二。若全部为 \(C\)，上一节限制其树方向至多三个，加上旧 \(D_4\) 四维、两个 \(g\) 方向及 \(F\) 三维，仍至多十二。两者均矛盾，所以 \(A,C\) 都必须实际出现。

任取一个实际 \(A\) 点。式 \(14\) 的高范数 \(B\) 没有自由部分，其与该 \(A\) 的残量配对由树部分的半整数及 \(a\) 部分的 \(\pm1/4\) 构成，必为奇数的四分之一，不能为式 \(2\) 要求的 \(\pm1/2\)。所以十二个高范数 \(B\) 全部排除；所有十八个实际 \(B\) 点只能使用表中的 \(A,C\) 两族。

## 每个 C 自由轴都是实际根方向

对任一 \(C\) 点，旧半旋量权满足 \(2\alpha\in D_4^{(A)}\)。由实际点式 \(1\)，

$$
2v=2y_L-r-2\alpha\in L.
$$

其完整投影为 \((\varepsilon f_j+\delta g_k)/\sqrt2\)，式 \(9\) 又提供全部 \(\sqrt2 f_j,\sqrt2 g_k\) 实际根，包括 \(j=0\)。所以

$$
2z=2v-\varepsilon\sqrt2 f_j-\delta\sqrt2 g_k\in L\cap F,
\qquad (2z)^2=2.
\tag{16}
$$

每条 \(C\) 自由轴因此都有一个实际平方范数二根。不同轴的这些根正交。

## 每条 C 轴只属于一个旧陪集

一个 \(A\) 点和一个 \(C\) 点的完整投影配对模一为 \(\delta_{h,j}/2\)，其中 \(h,j\) 是各自树下标。由式 \(3\) 及 Cauchy–Schwarz 界 \(\sqrt{3/8}<1\)，自由配对满足

$$
\begin{array}{c|cc}
&h=j&h\ne j\\\hline
\text{旧陪集相同}&0&\pm1/2\\
\text{旧陪集不同}&\pm1/2&0.
\end{array}
\tag{17}
$$

反设一条 \(C\) 轴包含不同旧陪集的点。其自由余量平行；由式 \(15\)，这两个点恰有树下标与循环下标中的一个相同。

若树下标相同，任取已经证明存在的 \(A\) 点。式 \(17\) 要求它与这两个平行自由余量中的一个配对为零、另一个为非零，矛盾。

若树下标不同，记为 \(j,l\)，循环下标相同。要使式 \(17\) 对两个平行余量一致，任一 \(A\) 的树下标都必须在 \(\{j,l\}\) 中。这条 \(C\) 轴已有两个不同标签，前面的标签分类又使所有 \(C\) 树下标也在 \(\{j,l\}\) 中。于是全部低型完整向量至多处于旧 \(D_4\) 四维、两个树方向、循环三维及 \(F\) 三维的十二维空间，与秩十三矛盾。

因此每条 \(C\) 自由轴的实际点都属于同一个旧半旋量陪集。此结论没有要求不同轴属于不同陪集。

## 审查范围

本稿证明完整坐标分类、六个正交实际根、两个低型族的实际存在、高范数 \(B\) 排除、\(C\) 轴标签分类、实际轴根及每轴单一旧陪集。后续[根审查](local_graph_three_double_k2_mm_c4_d4_root_audit.md)排除两条实际自由根轴及低型活动尾部，再由[终端审查](local_graph_three_double_k2_mm_c4_d4_terminal_audit.md)完成最后的一轴情形。

本稿不修改旧三十五条双中型必要重数，也不将该分图的投影审查单独宣称为完整双中型标签的排除。
