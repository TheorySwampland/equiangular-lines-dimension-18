# 一般谱的有界删除筛选

## 范围

本批次只处理提交 `a33a4a8` 中保存的 1639 个一般谱候选。输入是该提交的 `spectral_general_strong.partial.json`，由 `git show` 提取到临时目录，未读取或修改正在继续枚举的快照。

该输入本身标记为未完成，因而本次结果不覆盖全部可能的 59 阶谱。所有编号均为固定提交中 `polynomial` 列表从 1 起的位置。输入 SHA-256 为：

```text
5cda5235e913261beb5a1c55141486b3f243622873dab2d2ef80deb055c6d222
```

完整难度统计见 [spectral_general_deletion_stats.json](spectral_general_deletion_stats.json)，有界计算结果见 [spectral_general_deletion_result.json](spectral_general_deletion_result.json)。

## 难度统计与顺序

候选多项式 $F$ 首项为 2、次数为 17；规范化父谱为

\[
P(t)=\frac12(t+8)^{41}tF(t),\qquad t=(x-11)/2.
\]

设 $e=\deg\operatorname{rad}(P)$，即不同 Seidel 特征值的个数。58 阶删除特征多项式含强制因子 $R=P/\operatorname{rad}(P)$，余下首一多项式 $h$ 的次数是 $e-1$。前两阶迹固定前三个系数，所以自由整数系数有 $e-3$ 个。

| 不同特征值数 $e$ | 候选数 | $\deg h$ | 自由整数系数数 |
| ---: | ---: | ---: | ---: |
| 4 | 1 | 3 | 1 |
| 5 | 28 | 4 | 2 |
| 6 | 101 | 5 | 3 |
| 7 | 299 | 6 | 4 |
| 8 | 470 | 7 | 5 |
| 9 | 550 | 8 | 6 |
| 10 | 182 | 9 | 7 |
| 11 | 8 | 10 | 8 |

独立复核从 $F/\gcd(F,F')$ 重新计算不同根数，并检查全部 1639 项的父谱规范化、前两阶矩、强制因子整性和 11 重数，得到同一统计。优先处理 $e\leq6$ 的 130 个候选，可以先完成只有一至三个自由系数的部分；本批次随后按同一规则继续 $e=7$。

## 方法与时限

[spectral_general_deletion_check.py](spectral_general_deletion_check.py) 按 $(e,\text{原始编号})$ 递增处理。每个候选复用已经审计的 59→58 精确导数交错枚举：

* 偶数阶 Seidel 的 type 2 条件及首一整系数强制因子给出 $h\in\mathbb Z[t]$。
* 固定坐标矩 $-11/2$、$179/4$ 确定前三个系数。
* 精确实代数临界点给每个后续整数系数的完整区间，终层检查原始交错条件。
* 完整删除列表满足必要配置方程 $\sum_i h_i=P'/R$，然后以精确有理 Phase-I 计算寻找配置或整数 Farkas 证书。

每个保留的结果都包含定义父谱的 $F$、完整删除列表、导数目标，以及整数不可能性证书或有理配置见证。

脚本设定 58 秒墙钟截止，为 60 秒总预算保留余量。截止在单个候选的枚举或配置计算中发生时，该候选整体列为未处理；没有从它的部分搜索推导任何排除。实际筛选墙钟为约 58.001 秒，截止编号为 250。

## 结果

| $e$ | 完整处理 | 严格排除 | 有理配置存留 | 删除列表总条目 | 最大单谱列表 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 1 | 1 | 0 | 5 | 5 |
| 5 | 28 | 9 | 19 | 1285 | 113 |
| 6 | 101 | 31 | 70 | 13296 | 480 |
| 7 | 105 | 33 | 72 | 36139 | 1784 |
| 合计 | 235 | 74 | 161 | 50725 | 1784 |

因此，本次在固定的 1639 个已存候选中，严格排除了 74 个；161 个通过有理删除配置这一必要条件，另有 1404 个尚未处理。潜在存留部分为后两组的并集，不能只保留已经运行过的 161 项。

JSON 的 `excluded_id`、`rationally_feasible_id`、`unprocessed_id` 完整列出三组，互不混淆；截止候选 250 包含在未处理组。所有完整结果均有 `complete: true`，但总体谱覆盖始终记录为 `global_spectrum_coverage: false`。

每个排除证书 $c$ 都满足全部删除候选系数向量与 $c$ 的内积非负，而导数目标与 $c$ 的内积为负。通过配置的候选保存有理计数，只表示没有被本轮必要条件排除，不证明存在 Seidel 矩阵。

## 编号 6 的独立可读证书

固定快照编号 6 为

\[
F(t)=t^3(t+1)^4(t-1)^8(2t^2+t-4),
\]

对应 Seidel 特征多项式

\[
\chi_S(x)=(x+5)^{41}(x-9)^4(x-11)^4(x-13)^8(x^2-21x+102).
\]

这一具体谱的 11 重数恰为 4。本次完整枚举得到九个 58 阶删除约化多项式，均为

\[
h(t)=t^5+3t^4-t^3+at^2+bt+c.
\]

其完整系数列表为

\[
\begin{array}{c|rrr}
 & a&b&c\\ \hline
1&-6&0&2\\
2&-6&0&3\\
3&-5&0&1\\
4&-5&0&2\\
5&-5&1&1\\
6&-4&0&0\\
7&-4&0&1\\
8&-4&1&0\\
9&-3&0&0
\end{array}
\]

每项都满足 $4+a+c\geq0$。但导数目标为

\[
T(t)=59t^5+177t^4-59t^3-319t^2+6t+64,
\]

其相应线性组合为

\[
4\cdot59-319+64=-19<0.
\]

所以 $\sum_{i=1}^{59}h_i=T$ 不可能成立，严格排除编号 6。整数证书为 $(4,0,0,1,0,1)$。这证明了一个具体四重 11 谱的排除；若要推出所有 59 条线候选的 11 重数至少为 5，还需要独立完成额外的奇偶因子界和四重 11 子类覆盖审查。本段不以这些正在审查的全局前提代替本次局部证明。

## 独立审计范围

[spectral_general_deletion_audit.py](spectral_general_deletion_audit.py) 在约 0.54 秒内，独立核对全部 235 项的固定快照来源、父谱规范化、强制因子、平方自由部分、导数目标、初始矩及删除列表整性与唯一性。74 个整数 Farkas 证书和 161 个有理配置见证均逐系数核验通过；后者的计数总和也均为 59。

另以三点支撑谱测度的系数盒法重枚举编号 30、1、5 的删除列表，分别代表 $e=4,5,6$，得到 5、1、4 项，与生成器逐项相同。追加的编号 6 审计从六个谱测度顶点得到系数盒 $[-6,-3]\times[0,1]\times[0,3]$，完整检验 32 个整数格点，独立重得上节的九项列表。四个样本和全部静态证据的审计总耗时约 0.55 秒；结果见 [spectral_general_deletion_audit.json](spectral_general_deletion_audit.json)。

本轮独立重枚举覆盖这四个抽样列表，其余 231 个列表的穷尽性依赖已经审核的通用生成器；全部 235 项的代数条件及静态证书则均已独立检查。审计未继续筛选，也未扩大本批次候选范围。

## 复现

先从固定提交提取输入并生成统计：

```sh
git show a33a4a8:research/equiangular-lines-dimension-18/work/spectral_general_strong.partial.json > /private/tmp/spectral_general_deletion_a33a4a8.json
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_general_deletion_stats.py
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_general_deletion_check.py --seconds 58
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_general_deletion_audit.py --seconds 10
```

按时间截止的重跑可能完成不同数量的候选，所以应比较每个共同完成候选的精确删除列表和证书，而非要求截止编号完全相同。原始结果完整保留了本次实际完成范围。

## 后续价值

这一小批次已完整处理最小不同根数的 130 个谱，并展示删除列表规模在 $e=7$ 时上升。继续筛选可以沿未处理清单推进；对 161 个有理配置存留项，更强的整数配置、二次删除或特征投影相容性可能有帮助。后续投入应同时保留主枚举的未完成状态，避免把形式谱筛选误作 59 条线存在性的最终判断。
