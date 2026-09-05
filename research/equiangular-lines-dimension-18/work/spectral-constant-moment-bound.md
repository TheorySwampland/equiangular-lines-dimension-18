# 常数项的六阶矩界

[spectral_constant_moment_bound.py](spectral_constant_moment_bound.py) 提供一个独立的必要前缀条件。它只使用前六阶矩和兼容完整模四模式给出的非零常数项下界，不展开搜索节点、不调用实根隔离，也不修改主枚举程序或检查点。

## 对数上界

设 \(R(t)=2\prod_{i=1}^{D}(t-r_i)\) 的根全部实，且 \(R(0)\ne0\)。允许重根。令 \(H\) 为 \(\log x\) 在 \(x=1,4\) 两点的三次 Hermite 插值多项式，值和一阶导数均相同。直接展开得到

\[
H(x)=\frac{5x^3}{36}-\frac{7x^2}{6}+\frac{35x}{12}-\frac{17}{9}
+\log2\left(-\frac{4x^3}{27}+\frac{10x^2}{9}-\frac{16x}{9}+\frac{22}{27}\right).
\]

对任意 \(x>0\)，Hermite 余项定理在包含 \(x,1,4\) 的正区间上给出

\[
\log x-H(x)
=\frac{(\log)^{(4)}(\xi)}{4!}(x-1)^2(x-4)^2
=-\frac{(x-1)^2(x-4)^2}{4\xi^4}\le0.
\]

因此上界在 \((0,\infty)\) 全域成立，并不要求 \(x\in[1,4]\)。在插值点由相等性直接成立。代入 \(x=r_i^2>0\)，便有

\[
\log|R(0)|=\log2+\frac12\sum_i\log(r_i^2)
\le\log2+\frac12\sum_iH(r_i^2).
\]

## 整数形式

沿用 [spectral_moment_bound.py](spectral_moment_bound.py) 的整数矩

\[
N_j=\sum_i(2r_i)^j,\qquad N_0=D.
\]

它们由 \(R\) 的前 \(j+1\) 个降幂系数通过 Newton 恒等式精确计算。定义

\[
X=5N_6-168N_4+1680N_2-4352D,
\]

\[
Y=-N_6+30N_4-192N_2+352D.
\]

展开上式即为

\[
\sum_iH(r_i^2)=\frac{X}{2304}+\frac{Y}{432}\log2,
\]

\[
\log|R(0)|\le\frac{X}{4608}+\left(1+\frac{Y}{864}\right)\log2.
\]

若已知 \(|R(0)|\ge2^k\)，其中 \(k\in\{0,1,2\}\)，则必要条件为

\[
3X+\left[16Y+13824(1-k)\right]\log2\ge0.
\tag{1}
\]

`constant_minimum_prefixes` 对每个现存前缀枚举兼容的完整模四模式。模式常数项余数为 \(0,1,2,3\) 时，其非零绝对值下界分别为 \(4,1,2,1\)。取所有兼容模式的最小值，得到所需 \(2^k\)。空模式仍应由现有模式条件先行拒绝；不能据此赋予虚假的常数项下界。

## 精确实现

`constant_moment_test(prefix, degree, minimum)` 在前缀不足七个系数时直接保留；其余情况只计算 \(N_0,\ldots,N_6\)，忽略更后的系数。必要条件依然适用于所有更长前缀；兼容模式给出的常数项下界可能随前缀增长而变强。

程序复用已审查的二十项正级数与几何尾界，获得 \(L<\log2<U\)。记式 (1) 的常数项为 \(P\)，对数系数为 \(C\)。当 \(C\ge0\) 时，以 \(P+CU\) 为上界；当 \(C<0\) 时，以 \(P+CL\) 为上界。只有这个有理上界严格小于零才拒绝。区间未分开的情况保留。

运行时将 \(L,U\) 的分子分母缓存为整数，比较仅用整数加法和乘法。六阶矩表达式使用最多 \(4096\) 项的缓存，以 \((D,\text{前七个系数})\) 为键，供较深的兄弟前缀共享。每个前缀无分数消元、对数浮点计算或实代数根调用。调用方已经取得矩时，也可以用 `constant_comparison(moment, minimum)` 避免重复 Newton 计算。

## 冻结前沿核验

[spectral_constant_moment_bound.json](spectral_constant_moment_bound.json) 对永久归档 [strong-2220.json](spectral_checkpoint/strong-2220.json) 进行只读核验，并记录输入 SHA-256。

| 核验范围 | 数量 |
| --- | ---: |
| 原前沿节点 | 174 |
| 原模式条件拒绝 | 43 |
| 原矩条件再拒绝 | 55 |
| 原条件后保留 | 76 |
| 本条件额外拒绝 | 6 |
| 全部条件后保留 | 70 |
| 已输出候选全部保留 | 1717 |
| 已输出候选前缀全部保留 | 7975 |
| 其中长度至少七个系数的前缀 | 1604 |

六个新拒绝节点均为分块 \(372\)、\(D=11\)，前缀为

\[
[2,-7,-4,33,-8,-54,20,c],\qquad
c\in\{60,64,68,72,76,80\}.
\]

这些前缀的兼容模式均要求 \(|R(0)|\ge4\)。它们共享前六阶矩，式 (1) 都化为

\[
-21249+29520\log2\ge0,
\]

但有理对数上界精确证明左端小于零。对应常数项对数上界约为 \(1.329343\)，小于 \(\log4\)。其余六个现有七阶前缀只要求 \(|R(0)|\ge1\)，此次保留。两个现有六阶前缀也保留。

证明及全部展开常数已经由另一独立代理审核。此处报告的是冻结前沿上的净排除数，尚不是主程序计时收益；主程序尚未接入本模块。

在仓库根目录复算：

```shell
UV_CACHE_DIR=/private/tmp/lacia-uv-cache uv run python research/equiangular-lines-dimension-18/work/spectral_constant_moment_bound.py research/equiangular-lines-dimension-18/work/spectral_checkpoint/strong-2220.json
```
