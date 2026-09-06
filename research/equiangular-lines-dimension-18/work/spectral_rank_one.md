# 简单特征值的平方类筛选

本批严格排除 [整数谱筛选](integer-spectrum-filter.md) 中原先保留的编号 **1、17、26**，对应完整 1718 谱源的编号 **113、18、59**。这三项相对于冻结的 594 项删除基线都是新增排除。原先 12 个整数谱缩为 9 个；这项受限结果并未解决其余非整数谱。

[程序](spectral_rank_one.py) 只读原始谱与删除列表，完整枚举所有简单特征值的联合平方类分支，再对各分支检查非负有理删除计数。[结果](spectral_rank_one.json) 保存每个对角值、平方类、允许的删除索引及精确配置证据。依赖的删除状态是永久归档 [594 项检查点](spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594.json)，没有读取运行中不断变化的检查点来建立证书依赖。

已有 [60 阶例外谱论证](upper-exception.md) 使用两个共轭简单根的相容性；本批针对 59 阶整数谱的单根平方类与联合配置，未重复此前的父同余或普通删除配置筛选。

## 秩一整数矩阵

设整数对称矩阵 \(S\) 的特征多项式为 \(\chi\)，平方自由部分为

\[
m(x)=\prod_{\nu}(x-\nu),\qquad c=\chi/m.
\]

本批所有 \(\nu\) 都是整数。对简单特征值 \(\lambda\)，令

\[
P_\lambda(x)=\frac{m(x)}{x-\lambda},\qquad
C_\lambda=|m'(\lambda)|,
\qquad R_\lambda=\operatorname{sgn}(m'(\lambda))P_\lambda(S).
\]

\(P_\lambda\) 是整数多项式，故 \(R_\lambda\) 是整数矩阵。谱分解又给

\[
R_\lambda=C_\lambda E_\lambda\succeq0,
\qquad \operatorname{rank}R_\lambda=1,
\qquad\operatorname{tr}R_\lambda=C_\lambda.
\]

若删除坐标 \(i\) 后的多项式为 \(\chi_i=c\,h_i\)，预解式留数公式给

\[
(E_\lambda)_{ii}=\frac{h_i(\lambda)}{m'(\lambda)},
\qquad D_{i,\lambda}:=(R_\lambda)_{ii}
=\operatorname{sgn}(m'(\lambda))h_i(\lambda).
\]

原始 [整数谱数据](upper_integer_spectrum.json) 的每个删除列表项采用

\[
q_i(t)=2^{-d}h_i(2t+11),\qquad d=\deg m-1.
\]

因此程序精确计算

\[
D_{i,\lambda}=
\operatorname{sgn}(m'(\lambda))\,2^d
q_i\!\left(\frac{\lambda-11}{2}\right)\in\mathbb Z_{\ge0}.
\]

这里的因子 \(2^d\) 不能省略，尤其当 \(\lambda\) 为偶数时，代入点是半整数。

整数半正定秩一矩阵满足 \(D_iD_j=(R_{ij})^2\)。所以全部正对角元属于同一个有理平方类。等价地，存在正平方自由整数 \(\delta_\lambda\)，使

\[
D_{i,\lambda}=\delta_\lambda a_i^2,
\qquad a_i\in\mathbb Z_{\ge0},
\qquad C_\lambda=\delta_\lambda\sum_i a_i^2.
\]

特别地 \(\delta_\lambda\mid C_\lambda\)。零对角元不指定平方类，在每一个全局平方类分支中都必须保留；程序没有把它们误删。

## 唯一偶根

这 12 个谱各有一个简单偶整数根 \(\lambda_e\)，其余特征值都是奇数。于是

\[
P_{\lambda_e}(S)\equiv(S+I)^d\equiv J^d\equiv J\pmod2,
\]

其中矩阵阶数为 59，故 \(J^2\equiv J\pmod2\)。因此这个根的每个对角元都是正奇数，全部 \(a_i\) 为奇数，并有额外必要条件

\[
\delta_{\lambda_e}\text{ 为奇数},\qquad
\frac{C_{\lambda_e}}{\delta_{\lambda_e}}\ge59,
\qquad
\frac{C_{\lambda_e}}{\delta_{\lambda_e}}\equiv59\equiv3\pmod8.
\]

## 联合配置

对每个简单根分别选择全局 \(\delta_\lambda\)，只允许在每个根处对角为零或属于所选平方类的删除类型。所有实际坐标必然同时落在某个这样的联合分支中。若某根的正平方类在当前列表中从未出现，则整个分支只能给该投影零迹，故不能出现。

每个分支仍须满足原来的全系数恒等式

\[
\sum_i n_iq_i=T,\qquad n_i\ge0,
\]

其中首项给出 \(\sum_i n_i=59\)。程序先放宽到有理计数。对不可行分支，保存整数向量 \(v\)，逐一验证 \(v\cdot q_i\ge0\)，而 \(v\cdot T<0\)。只有每个联合分支都被排除时，才排除父谱；没有假设任意允许的删除类型本身可实现。

12 个谱总共留下 61 个需要检查的联合分支，其中 46 个有精确分离证书，15 个有全系数精确有理见证。另有编号 26 在平方范数条件处直接失败。

| 整数谱编号 | 联合分支数 | 有理可行分支数 |
| ---: | ---: | ---: |
| 1 | 3 | 0 |
| 3 | 1 | 1 |
| 6 | 7 | 1 |
| 8 | 1 | 1 |
| 12 | 3 | 3 |
| 14 | 11 | 2 |
| 17 | 2 | 0 |
| 18 | 5 | 1 |
| 24 | 20 | 3 |
| 26 | 0 | 0 |
| 27 | 5 | 1 |
| 28 | 3 | 2 |

## 三个新排除

以下删除索引均从零开始，对应 `upper_integer_spectrum.json` 的原始列表顺序；证书按降幂系数排列。

编号 1 的谱为 \((-5)^{41},6,11^{13},13^2,15^2\)。简单根 6 的 \(C=3465\)，仅平方类 \(3,11,35\) 留下可能配置；三个完整分支分别有：

| 平方类 | 允许删除索引 | 分离向量 | 目标内积 |
| ---: | --- | --- | ---: |
| 3 | 0, 13, 19, 37 | \((8,0,0,0,-1)\) | -48 |
| 11 | 1, 2, 33, 54 | \((13,0,0,-4,-5)\) | -209 |
| 35 | 6, 20, 40 | \((40,0,0,10,3)\) | -140 |

编号 17 的谱为 \((-5)^{41},5,10,11^9,13^7\)。按简单根 \((10,5)\) 排列，只有两个联合平方类分支：

| 联合平方类 | 允许删除索引 | 分离向量 | 目标内积 |
| --- | --- | --- | ---: |
| \((3,2)\) | 0 | \((-1,0,0,1,-2)\) | -6 |
| \((3,3)\) | 4, 8 | \((2,0,0,1,1)\) | -153 |

编号 26 的谱为 \((-5)^{41},7^2,11^9,13^6,14\)。简单根 14 给 \(C=399\)。删除列表中唯一既出现又整除 \(C\) 的平方类是 \(\delta=21\)，于是必须有

\[
\sum_{i=1}^{59}a_i^2=399/21=19,
\]

但每个 \(a_i\) 都是非零奇整数，左边至少 59，矛盾。

## 验证与范围

[独立审计程序](spectral_rank_one_audit.py) 不调用作者的分组或线性规划函数，重新计算对角与平方类，核对所有分支的覆盖、46 份分离证书、15 份有理见证及输入指纹；报告保存在 [审计结果](spectral_rank_one_audit.json)。

存留编号为 \(3,6,8,12,14,18,24,27,28\)。存留分支是必要的有理计数解，尚不是整数矩阵或图的实现。本批没有把某一份配置失败当作整个谱失败，也没有覆盖所有非整数谱。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_rank_one.py
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_rank_one_audit.py
```
