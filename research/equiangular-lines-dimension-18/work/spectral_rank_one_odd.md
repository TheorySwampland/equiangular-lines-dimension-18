# 仅含简单奇整数根的平方类筛选

本批完整检查永久冻结的 399 个普通删除配置存留谱中，**137 个至少有一个简单奇整数根、且没有简单偶整数根的谱**。新增排除 11 个、保留 126 个。新增源编号为

\[
77,86,137,163,215,245,276,279,302,332,636.
\]

它们与 [33 谱批次](spectral_rank_one_general.md) 排除的 17 项不交，两批合计给出 28 个不同的秩一平方类排除。这里的编号都属于原始完整 1718 谱源，不代表全部尚未排除的谱已被覆盖。

[程序](spectral_rank_one_odd.py) 复用已冻结的一般整数投影实现；[结果](spectral_rank_one_odd.json) 保存全部选择、记录哈希、对角值、平方类分支及配置证据。完整计算使用 25.63 CPU 秒，低于 58 CPU 秒限额；`assessment_complete=true`，没有未处理项或中断项。

## 适用的必要条件

沿用前一批的定义，\(m\in\mathbb Z[x]\) 是 Seidel 特征多项式的首一平方自由部分。对简单整数根 \(\lambda\)，

\[
P_\lambda(x)=\frac{m(x)}{x-\lambda},\qquad
R_\lambda=\operatorname{sgn}(m'(\lambda))P_\lambda(S).
\]

矩阵 \(R_\lambda\) 是整数半正定秩一矩阵，迹为 \(C_\lambda=|m'(\lambda)|\)。采用保存的删除多项式 \(q_i\)、\(e=\deg m\)，其对角值为

\[
D_{i,\lambda}=
\operatorname{sgn}(m'(\lambda))\,2^{e-1}
q_i\!\left(\frac{\lambda-11}{2}\right).
\]

因此实际坐标的全部正对角值必须属于同一个正平方自由类 \(\delta_\lambda\)，且 \(\delta_\lambda\mid C_\lambda\)。零对角值允许出现在任意平方类分支中。对每个谱的所有简单整数根联合选择这些类后，实际删除计数必须满足全部系数等式 \(\sum_i n_iq_i=T\)、\(n_i\ge0\)。

本批的投影模二都是零矩阵。程序逐一核对 \((P_\lambda(0),P_\lambda(1))\equiv(0,0)\pmod2\)，没有使用偶根批次的“59 个非零奇平方”范数条件，也没有加入原始本征向量的附加奇偶条件。

模二零矩阵现象有独立解释。59 阶 Seidel 的 \(\overline\chi=x(x+1)^{58}\)。在首一整数不可约因子分解 \(\chi=\prod_j f_j^{a_j}\) 中，\(x\) 在 \(\overline\chi\) 的重数一意味着

\[
1=\sum_j a_j\,\operatorname{ord}_x(\overline f_j).
\]

所以删除重复因子之后，\(x\) 在 \(\overline m\) 中的重数仍恰为一。因此 \(\overline m=x(x+1)^{e-1}\)；对奇整数根 \(\lambda\)，\(\overline P_\lambda=x(x+1)^{e-2}\)。本批 \(e\ge3\)，于是 \(P_\lambda(0),P_\lambda(1)\) 都为偶数。由 \(\overline S=I+J\) 得 \(P_\lambda(\overline S)=0\)。

## 完整配置结果

137 个谱共有 85056 个完整删除列表项。程序在 168 个简单奇整数根处重建 109297 个整数对角值，生成 1386 个联合平方类分支；其中 975 个有精确整数 Farkas 证书，411 个有全系数精确有理计数见证。

每份分离证书都对该分支允许的全部删除多项式给出非负内积，而对原导数目标给出严格负内积。只有一个谱的所有联合分支均有矛盾时，才排除该谱。这里没有把某个删除类型、某份计数解或某个单独符号选择误认作实际可实现对象。

新增排除的详细规模为：

| 源编号 | 简单奇整数根 | 不同根数 \(e\) | 删除类型数 | 联合分支数 |
| ---: | --- | ---: | ---: | ---: |
| 77 | 9, 17 | 7 | 588 | 36 |
| 86 | 15 | 6 | 96 | 4 |
| 137 | 7, 9 | 8 | 144 | 8 |
| 163 | 9, 15 | 8 | 595 | 44 |
| 215 | 7, 9, 15 | 8 | 1239 | 77 |
| 245 | 9, 13 | 8 | 883 | 15 |
| 276 | 9 | 7 | 85 | 2 |
| 279 | 9, 15, 17 | 7 | 779 | 211 |
| 302 | 7, 13, 15 | 7 | 615 | 60 |
| 332 | 7, 15 | 6 | 301 | 14 |
| 636 | 17 | 7 | 590 | 11 |

本批与前一批合起来，完整检查了固定基线中全部 170 个含简单整数根的谱；其余 229 个基线存留谱不在这种投影筛选的当前适用范围。126 个本批存留谱只有必要的有理计数解，不构成 Seidel 矩阵的存在证书。

## 冻结与独立审计

检查点固定为 [594 项永久归档](spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594.json)，并与其 [匹配审计](spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594-audit.json) 绑定。每个读取的删除记录都与旧审计的 SHA-256 核对。此前两个秩一批次的文件、完整 1718 谱源和生产删除记录均保持不变。

[独立审计程序](spectral_rank_one_odd_audit.py) 与 [审计结果](spectral_rank_one_odd_audit.json) 重新验证 399 到 137 的完整选择、所有整数投影和对角值、联合分支覆盖、分离证书与有理见证；它不调用生产分组函数或重新求解线性规划。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_rank_one_odd.py
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_rank_one_odd_audit.py
```
