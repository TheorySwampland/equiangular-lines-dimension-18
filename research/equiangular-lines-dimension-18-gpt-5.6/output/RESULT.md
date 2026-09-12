# 十八维等角线问题：阶段性结果

## 结论摘要

本研究单元目前达到的是**部分进展**，而不是对 59 条等角线问题的完整解答。

* 已用有理数精确算术独立复核一个显式的 57 条等角线构造。因此
  \(N(18)\geq57\) 已有可复现实验证据。
* 对锁定输入 arXiv:2206.04267v2 的 60 条情形上界论证进行了逐段审计；该论证的结论是
  \(N(18)\leq59\)。本单元还独立重建了 Jacobi 链末端的有限图计算，并得到
  \(|\mathfrak B_u|=454\)、\(\omega(G_u)=7\)。不过候选多项式枚举、39 个 Farkas/Deck 证书以及 Seidel--正则图 switching 等价仍依赖来源论文或其引用，不能在本报告中伪装成完全自包含证明。
* 对假设的 59 条系统，精确矩条件只把问题压缩到角 \(1/5\)、Seidel 矩阵的 \(-5\) 重数 41 以及 18 个剩余特征根；这些条件仍然可行。没有找到 59 条构造，也没有得到 59 条不存在的证明。

因此当前最强、应当在本单元外部引用的表述是

\[
57\leq N(18)\leq59,
\]

并明确注明：\(N(18)=59\) 的判定仍未闭合。研究问题和“必须给出 59 条构造或不存在证明，否则标为部分进展”的要求见 [`ENTRY.md`](../ENTRY.md):L7-L31。

## 1. 已核验的 57 条构造

### 坐标与向量

构造在

\[
V=(\mathbb R^6)^3\oplus(\mathbb R^2)^4\simeq\mathbb R^{26}
\]

中进行。取

\[
\alpha _5=(1/6,1/6,1/6,1/6,1/6,-5/6),\qquad
\alpha _1=(1/2,-1/2),
\]

并令 \(\alpha _5^{(i)}\) 表示把 \(-5/6\) 移到第 \(i\) 个位置，

\[
\alpha_I=\frac12\left(\sum_{j\notin I}e_j-\sum_{j\in I}e_j\right).
\]

这些定义、根格 \(A_5^3\oplus A_1^4\)、四个 \(\beta_i\) 和 switching root

\[
\rho=(0^{18},0,0,0,1,-1)
\]

见 [`construction_formula.md`](../work/construction_formula.md):L11-L58。

第一组 36 个向量使用循环 Latin 方阵

\[
S_{ij}=1+((i+j-2)\bmod 6),qquad
x_{i,j,k}=(\alpha_5^{(i)},\alpha_5^{(j)},\alpha_5^{(k)},0,0,0,\alpha_1),
\]

其中 \(k=S_{ij}\)。另外三组各取 7 个向量。两个可选的 7 元代表为

\[
\begin{aligned}
C_1={}&\{(135,-),(146,-),(236,-),(245,-),\\
       &(123,+),(345,+),(156,+)\},\\
C_2={}&\{(135,-),(146,-),(236,-),(245,-),\\
       &(126,+),(234,+),(456,+)\}.
\end{aligned}
\]

三个位置可独立选择 \(C_1\) 或 \(C_2\)，故向量数为 \(36+7+7+7=57\)。完整公式和来源对应关系见 [`construction_formula.md`](../work/construction_formula.md):L60-L108；一个具体的全 \(C_1\) 复本见 [`construct57.md`](../work/construct57.md):L37-L60。

### 精确算术证据

对每个 affine 向量 \(u\)，令 \(q_u=2u-\rho\)。基于 `fractions.Fraction` 的检查不使用浮点容差，验证了

\[
(u,u)=3,\qquad (u,\rho)=1,\qquad (u,v)\in\{0,1\}\quad(u\ne v),
\]

以及

\[
(q_u,\rho)=0,\qquad (q_u,q_u)=10,qquad
(q_u,q_v)\in\{-2,+2\}.
\]

因此 \(\widetilde u=q_u/\sqrt{2}\) 的平方范数为 5，任意不同向量的内积为 \(\pm1\)。精确行化简还给出

\[
\operatorname{rank}\langle q_u\rangle=18,
\]

且没有两个 \(q_u\) 互为相反数；故投影后的无向直线确实位于某个 18 维子空间，公共角为 \(\arccos(1/5)\)。这些检查和 1596 个成对内积的范围记录在 [`construct57.md`](../work/construct57.md):L62-L106。

对全 \(C_1\) 选择，坐标侧非零特征多项式为

\[
(x+5)^8(x-13)^8(x-9)^8(x^2-19x+72).
\]

57 阶线侧 Seidel 矩阵还包含 31 个来自零坐标的 \(-5\) 特征值，因而完整因子为

\[
(x+5)^{39}(x-13)^8(x-9)^8(x^2-19x+72).
\]

这一区分及谱计算见 [`construct57.md`](../work/construct57.md):L80-L106。

### 可复现输出

从仓库根目录运行：

```text
uv run --cache-dir /private/tmp/uv-cache python research/equiangular-lines-dimension-18-gpt-5.6/scripts/verify_57.py
```

关键输出为：

```text
PASS: 57 vectors; norms={3}; (u,rho)={1}; pair products={0,1}
PASS: rank(span(u))=19, rank(span(2u-rho))=18
PASS: Seidel nonzero-coordinate characteristic polynomial =
      (x+5)^8 (x-13)^8 (x-9)^8 (x^2-19x+72)
PASS: all 57 induced lines lie in R^18 and have angle arccos(1/5)
```

八种 \((C_1,C_2,C_3)\) 选择的更宽检查可运行：

```text
uv run --cache-dir /private/tmp/uv-cache python research/equiangular-lines-dimension-18-gpt-5.6/work/verify_57_construction.py
```

该命令对八种选择均报告 `57 vectors`、affine Gram 非对角元为 `{0,1}`、line-Gram rank 为 18；逐行输出见 [`construction_formula.md`](../work/construction_formula.md):L153-L173。该结果只建立 57 条下界，原记录明确说明不决定 59（同文件:L175-L176）。

## 2. 59 条假设的当前状态

### 必要的角度和谱条件

锁定输入对 \(n=59,d=18\) 的角度约束使用 Neumann 观察、相对界和来源中给出的 \(N_{1/3}(18)=34\)。在这些引用结果成立的前提下，奇数参数只留下公共内积绝对值 \(1/5\)（\(1/3\) 被排除）。这一步及其条件性见 [`spectral-59.md`](../work/spectral-59.md):L15-L34。

设 \(S\) 是 59 阶 Seidel 矩阵，\(G=I+S/5\)。正定半定性和秩不超过 18 先给出 \(-5\) 的重数至少 41；Cauchy 矩不等式再强制重数恰为 41，故剩余 18 个特征根决定满秩 18 的 Gram 矩阵。若记这些根为 \(\lambda_i\)，则精确地

\[
\sum_i\lambda_i=205,\qquad \sum_i\lambda_i^2=2397,
\]

且

\[
\phi(x)=x^{18}-205x^{17}+19814x^{16}+\cdots.
\]

等价地，\(H=S+5I\) 的 18 个非零根之和与平方和分别为 295 和 4897；Cauchy 差为

\[
18\cdot4897-295^2=1121>0.
\]

所以基本矩条件没有矛盾；根区间约为 \(3.72\leq\lambda_i\leq19.06\)。完整推导见 [`spectral-59.md`](../work/spectral-59.md):L36-L108。

### 诊断性枚举不是不存在性证明

脚本还枚举了在额外强加“剩余根全为正整数”条件下的 722 个多重集。这一整数性假设不是一般 Seidel 矩阵的必要条件，故该结果只能作为诊断，不能用于排除 59 条系统；原记录在 [`spectral-59.md`](../work/spectral-59.md):L110-L117 明确标注了这一点。

运行命令：

```text
uv run --cache-dir /private/tmp/uv-cache python research/equiangular-lines-dimension-18-gpt-5.6/scripts/spectral_59.py
```

本次运行的关键行是：

```text
a=5,m=41: residual r=18, sum=205, sum_sq=2397, surplus=1121/18
Conditional integer residual spectra: 722
```

结论是：当前没有 59 条构造，也没有从这些谱矩条件推出不存在；59 条问题保持开放。

## 3. 60 条上界审计及其证据边界

### 来源论文的逻辑链

输入源 arXiv:2206.04267v2 在原文件 L93-L107 声称 \(N(18)\leq59\)：假设存在 60 条线，转为 60 阶 Seidel 矩阵并排除所有特征多项式。固定重根和 Newton 恒等式给出

\[
\operatorname{Char}_S(x)=(x+5)^{42}(x-11)^6\phi(x),
\quad b_1=-144,\quad b_2=9486,
\]

并要求 \(\phi(x-1)\) 满足 type-2 条件（原文件 L149-L173）。随后列出 \(39+4+1=44\) 个候选（原文件 L176-L193）。候选枚举算法、全实性筛选和 type-2 计算在源文中被引用而没有完整展开；本单元的审计说明见 [`source-audit.md`](../work/source-audit.md):L26-L60 和 [`paper2206_extract.md`](../work/paper2206_extract.md):L25-L79。

前四个显式候选的来源位置和矛盾类型如下：

* \(p_1=(x+5)^{42}(x-9)^3(x-11)^6(x-13)^9\)：原文件 L326-L348，主子矩阵给出 \(992<1076\) 的 trace-square 矛盾。
* \(p_2=(x+5)^{42}(x-11)^{14}(x-13)^3(x-17)\)：原文件 L350-L375，给出 \(702<732\) 的 trace-square 矛盾；其中一个 Deck 先由 Farkas 证书排除。
* \(p_3=(x+5)^{42}(x-9)^2(x-11)^9(x-13)^6(x-15)\)：原文件 L408-L435，warranty 与 infeasibility 证书冲突。
* \(p_4=(x+5)^{42}(x-11)^{10}(x-13)^6(x^2-22x+109)\)：原文件 L492-L522，唯一配置包含非整数 \((207/4,6,9/4)\)。

剩余

\[
p_*=(x+5)^{42}(x-11)^{15}(x-15)^3
\]

在来源原文件 L527-L538、L568-L1242 中通过引用的 switching 等价转为 60 点 22-正则图，谱为

\[
\{22^1,2^{42},(-6)^{15},(-8)^2\}.
\]

Jacobi 恒等式和 Schur 补链迫使三个等价类各有 20 个点、每个类诱导 \(5C_4\)，外点在一个类中的邻域为 \(3K_2+4K_1\)，并把两点兼容对限制为

\[
\{(4,14),(5,10),(6,6)\}.
\]

源文最后报告 \(|\mathfrak B_u|=454\)、\(\omega(G_u)=7\)，而另一类的 \(5C_4\) 要求一个 9-团，得到矛盾。上述结构和来源行号的逐步审计见 [`paper2206_extract.md`](../work/paper2206_extract.md):L178-L370 以及 [`source-audit.md`](../work/source-audit.md):L94-L120。

### 本单元的局部精确重建

为避免把源文中未附的 Magma/Mathematica 输出当作黑箱，本单元保留了两类可执行复核。

首先，Wolfram Language 脚本逐项检查 resolvent、Schur 标量、Lemma 21/22 的模 \((x+6)^2\) 方程和 \(\omega(-6)\) 极限：

```text
WolframKernel -script research/equiangular-lines-dimension-18-gpt-5.6/scripts/jacobi_symbolic_check.wl
```

本次输出包括：四个谱块 residual 均为 `0`、`Schur scalar residual: 0`、

```text
Lemma21 solve: {{alpha -> 28, beta -> 6}}
Lemma22 Groebner basis: {(-30 + 4*a + b)*(-130 + 9*b),
                         (-10 + 36*a - 9*b)*(-30 + 4*a + b)}
omega first-term limit at -6: 5
```

脚本行号和审计解释见 [`jacobi-audit.md`](../work/jacobi-audit.md):L33-L97、L149-L202，以及脚本 [`jacobi_symbolic_check.wl`](../scripts/jacobi_symbolic_check.wl):L1-L48。

其次，纯 Python 标准库脚本 [`reconstruct_Gu.py`](../scripts/reconstruct_Gu.py):L1-L147 直接按 5 个四圈、三个二次矩约束和三种兼容对枚举 \(G_u\)，再用整数 bitset 分支限界求最大团：

```text
uv run --cache-dir /private/tmp/uv-cache python research/equiangular-lines-dimension-18-gpt-5.6/scripts/reconstruct_Gu.py
```

本次输出为：

```text
vertices 454
edges 18540
clique_number 7
search_nodes 28367
```

另有三种兼容对的顶点数 \((15,424,15)\)，与 [`upper-bound.md`](../work/upper-bound.md):L97-L114 的记录一致。`contains fixed U False` 是预期行为：固定 \(u\) 的自配对为 \((10,6)\)，不属于允许的三种配对（[`jacobi-audit.md`](../work/jacobi-audit.md):L219-L240）。这一步是本单元可独立运行的有限重建，但不补齐上游的 44 候选枚举、39 个证书或 switching 引理。

### 上界的适用范围

因此，若接受来源论文的候选完备性、39 个 Deck/Farkas 证书和 Seidel--正则图 switching 等价，则“60 条线 \(\Rightarrow\) 矛盾”链条成立，给出条件性的 \(N(18)\leq59\)。本单元的 [`upper-bound.md`](../work/upper-bound.md):L116-L126 明确列出这些 provenance 缺口；[`jacobi-audit.md`](../work/jacobi-audit.md):L242-L261 也将局部已核验内容与外部依赖分开。

不能把这个 60 条审计误写成 59 条不存在性证明：排除 60 只给上界 59，而不是排除 59。

## 4. 结果与缺口清单

固定 57 构造的精确扩展搜索见 [`scripts/search_58_extension.py`](../scripts/search_58_extension.py) 及 [`work/search-58-extension.md`](../work/search-58-extension.md)。该脚本穷举 262144 个符号模式；36 个模式满足全部 +/-2 内积约束，但重建范数均为 8（要求为 10），所以此固定构造没有 58 条扩展。这一结果不排除其他 58 或 59 条构造。

| 命题 | 当前证据 | 状态 |
| --- | --- | --- |
| 存在 57 条等角线于 \(\mathbb R^{18}\) | `verify_57.py` 的 Fraction 全检、rank 18、角度和无反向重复；八种 clique 选择复核 | **已精确核验** |
| \(N(18)\geq57\) | 上一项直接推出 | **已核验** |
| 60 条情形在来源论文链条下不可能 | 44 候选、前 43 项来源证书/算术排除，末项 Jacobi 链；末端 \(G_u\) 已本地重建 | **条件性审计** |
| \(N(18)\leq59\) | 接受上述来源计算和 switching 等价后成立 | **条件性上界** |
| 存在 59 条等角线 | 没有显式坐标或 Gram/Seidel 实例 | **未解决** |
| 不存在 59 条等角线 | 59 的必要矩条件仍可行，未得到矛盾 | **未解决** |

尚待补齐的关键证据为：

* 44 个候选多项式的完整、可独立重放的 enumeration/type-2 记录；
* 39 个 Deck 的中间系数矩阵及 Farkas 证书的独立检查；
* Seidel switching 到正则图的等价性（来源引自 GG18）；
* 若要把上界写成完全自包含证明，还需把所有上游计算与引用引理纳入可审计证据链。

整数谱 722 组、随机生成 \(|\mathscr P_{59,7}|=2048\) 的来源报告，以及源文未附的原始有限图数据，都不能单独承担 59 条不存在性结论。缺口总表见 [`paper2206_extract.md`](../work/paper2206_extract.md):L372-L397。

## 5. 复现命令总表

所有命令均从仓库根目录运行；Python 命令遵循本仓库的 `uv` 约定。

```text
# 57 条单一构造：Fraction 精确算术、谱和秩
uv run --cache-dir /private/tmp/uv-cache python research/equiangular-lines-dimension-18-gpt-5.6/scripts/verify_57.py

# 57 条构造的八种 C1/C2 组合
uv run --cache-dir /private/tmp/uv-cache python research/equiangular-lines-dimension-18-gpt-5.6/work/verify_57_construction.py

# 59 条假设的必要谱矩和（含条件性的整数谱诊断）
uv run --cache-dir /private/tmp/uv-cache python research/equiangular-lines-dimension-18-gpt-5.6/scripts/spectral_59.py

# Jacobi 末端有限图：454 顶点、18,540 边、最大团 7
uv run --cache-dir /private/tmp/uv-cache python research/equiangular-lines-dimension-18-gpt-5.6/scripts/reconstruct_Gu.py

# Jacobi/resolvent 与局部多项式恒等式
WolframKernel -script research/equiangular-lines-dimension-18-gpt-5.6/scripts/jacobi_symbolic_check.wl
```

脚本只在本研究单元目录内读取输入；没有使用其他研究单元或其 Git 历史。输入版本、哈希和来源边界见 [`input/README.md`](../input/README.md):L3-L25。

## 6. 来源行号索引

* 研究目标与完成判据：[`ENTRY.md`](../ENTRY.md):L7-L21；输入区间与独立性限制：同文件 L23-L43。
* 57 条坐标、公式和精确检查：[`work/construction_formula.md`](../work/construction_formula.md):L11-L151；复现输出与范围：同文件 L153-L176；具体全检说明：[`work/construct57.md`](../work/construct57.md):L62-L120。
* 59 条必要谱条件：[`work/spectral-59.md`](../work/spectral-59.md):L15-L108；整数诊断和未决结论：同文件 L110-L123。
* 60 条来源候选和上界审计：[`work/paper2206_extract.md`](../work/paper2206_extract.md):L7-L79、L120-L176、L178-L397；[`work/source-audit.md`](../work/source-audit.md):L7-L60、L62-L128。
* 本地 Jacobi 恒等式与有限图重建：[`work/jacobi-audit.md`](../work/jacobi-audit.md):L33-L97、L149-L248；[`work/upper-bound.md`](../work/upper-bound.md):L97-L126。
* 原始锁定来源中的主定理、候选定理和末端 Jacobi 证明：[`input/arxiv-2206.04267v2/source/arXivJV.tex`](../input/arxiv-2206.04267v2/source/arXivJV.tex):L93-L110、L149-L193、L326-L375、L527-L538、L568-L1242。

这份报告的“部分进展”标记是有意保留的：在获得 59 条可复核构造或一个不依赖未审计上游计算的 59 条不存在性证明之前，不能把当前结果升级为完整解答。
