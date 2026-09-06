# 秩一筛选的首个扩展区块

从冻结的 1124 项普通删除检查点中，选取新增有理可行谱的全部 10 个简单偶整数根谱，再选取 45 个具有八个不同特征值、只有简单奇整数根的谱。本轮在 58.1 CPU 秒内完整处理 **39/55 个谱**，严格新增排除 **9 个谱**：

\[
378,515,530,546,836,920,1126,1165,1406.
\]

其中前八个由联合平方类与精确配置证书排除，编号 1406 还需奇根原始整数本征向量的支撑条件。所有编号均指向原始完整 1718 谱源；它们属于此前 399 项有理可行基线之外的新增谱，与此前秩一排除没有交集。

**本轮不是完整的 55 项筛选。** [结果](spectral_rank_one_extension.json) 的 `assessment_complete` 明确为 `false`。完成范围为全部 10 个偶根谱和按源编号排列的前 29 个奇根谱。编号 593 计算到约 0.54 CPU 秒时触发时间限额，其不完整内部结果没有用来排除任何谱。尚未处理的 16 项为

\[
593,594,595,597,712,778,1194,1199,
1235,1236,1237,1238,1241,1249,1404,1420.
\]

另外 59 个具有至少九个不同特征值的适用奇根谱从一开始就不在本轮范围内。它们与上述 16 项分别列于结果，不能计入本轮存留或排除。

## 冻结范围

[分类结果](spectral_rank_one_extension_profile.json) 从历史 594/399 状态到冻结的 1124/631 状态识别出 232 个新增普通有理存留谱，其中 114 个具有简单整数根。本轮 55 项由这份分类确定，总删除列表大小为 66532；已完成 39 项实际读取 53407 个删除多项式。

输入固定为 [1124 项原始清单快照](spectral_rank_one_extension_manifest.json) 与 [匹配审计快照](spectral_rank_one_extension_source_audit.json)。[程序](spectral_rank_one_extension.py) 固定核对两份快照、分类和原始 1718 谱源的 SHA-256，再逐项核对消费的删除记录与冻结审计保存的指纹。生产任务之后增加的记录不改变本批的范围。

每个完整谱保存单独 CPU 用量。本轮完整谱用量之和约 57.48 秒，计入中断谱与循环开销后的筛选用量为 58.022115 秒，计入读取和分类准备的总测量用量为 58.095333 秒。58 秒的进程 CPU 定时器通过异常丢弃当前未完成谱；因信号交付和收尾开销，实测筛选用量可以略超定时器数值，但本轮总测量仍低于 60 秒。最慢的完整单谱为编号 571，约 6.57 CPU 秒。

## 平方类条件

沿用 [一般谱的整数秩一投影证明](spectral_rank_one_general.md)。设 \(m\in\mathbb Z[x]\) 为父特征多项式的首一平方自由部分，\(\lambda\) 是父谱中真实重数为一的整数根，则

\[
P_\lambda(x)=\frac{m(x)}{x-\lambda}\in\mathbb Z[x],\qquad
R_\lambda=\operatorname{sgn}(m'(\lambda))P_\lambda(S)
\]

是整数半正定秩一矩阵，迹为 \(C_\lambda=|m'(\lambda)|\)。若 \(e=\deg m\)，保存的删除类型为规范化首一多项式 \(q_i\)，则相应对角值是

\[
D_{i,\lambda}=\operatorname{sgn}(m'(\lambda))\,2^{e-1}
q_i\!\left(\frac{\lambda-11}{2}\right).
\]

任一实际配置的全部正 \(D_{i,\lambda}\) 必须在同一平方自由类 \(\delta_\lambda\) 中，并且 \(\delta_\lambda\mid C_\lambda\)。零对角类型在所有类中保留；没有正对角类型的类无法提供正迹，因而不可用。

简单偶整数根还满足 \(P_\lambda(S)\equiv J\pmod2\)，所以所有实际对角为奇数，继而要求

\[
\frac{C_\lambda}{\delta_\lambda}\ge59,
\qquad
\frac{C_\lambda}{\delta_\lambda}\equiv59\equiv3\pmod8.
\]

程序同时枚举所有简单整数根的联合平方类，并对其允许的完整删除类型列表检验必要的有理计数恒等式 \(\sum_i n_iq_i=T\)、\(n_i\ge0\)。不可行分支保存精确整数分离向量 \(y\)，满足每个允许类型上的 \(y\cdot q_i\ge0\) 而 \(y\cdot T<0\)；可行分支保存逐系数精确有理见证。只有全部分支均被排除，才能在这一阶段排除父谱。

已完成部分包含 48 个简单整数根、63456 个重建对角值和 198 个联合分支。其中 96 个分支有 Farkas 证书，102 个分支有精确有理见证。平方类阶段排除以下八个谱：

| 源编号 | 简单整数根 | 不同特征值数 | 删除类型数 | 联合分支数 |
| ---: | --- | ---: | ---: | ---: |
| 378 | 10, 9 | 9 | 263 | 2 |
| 515 | 7 | 8 | 1706 | 8 |
| 530 | 10 | 8 | 917 | 3 |
| 546 | 14 | 8 | 853 | 1 |
| 836 | 10 | 9 | 1094 | 2 |
| 920 | 10 | 9 | 656 | 2 |
| 1126 | 10, 15 | 8 | 571 | 3 |
| 1165 | 14 | 8 | 897 | 1 |

## 奇根支撑证书

平方类阶段之后，单独应用 [原始奇根本征向量支撑条件](spectral_rank_one_odd_parity.md)。对简单奇整数根，令 \(u\) 为对应核空间的原始整数生成向量，则

\[
R_\lambda=c\,uu^T,\qquad c\in\mathbb Z_{>0},\qquad
C_\lambda=c\|u\|^2.
\]

\(c\) 的整性可由 \(z^Tu=1\) 推出：\(c=z^TR_\lambda z\)。原始性意味着 \(u\bmod2\ne0\)，而 \(\overline S=I+J\) 和奇数 \(\lambda\) 给出 \(J\overline u=0\) 于 \(\mathbb F_2\)。因此 \(u\) 的奇数坐标构成非空偶数支撑，\(\|u\|^2\) 为偶数，必有

\[
\min_{D_{i,\lambda}>0}v_2(D_{i,\lambda})
=v_2(c)<v_2(C_\lambda).
\]

若某个有理可行联合分支在某个奇根处没有任何允许类型满足 \(0<D_{i,\lambda}\) 且 \(v_2(D_{i,\lambda})<v_2(C_\lambda)\)，该分支不能来自真实矩阵。此处检查的是分支允许的全部类型，不能只检查某个选定有理见证使用的类型。偶整数根不使用此奇根支撑结论。

102 个有理可行分支中，有 22 个被这条条件排除，留下 80 个。新增父谱排除仅有编号 **1406**：它有简单整数根 \(10,13\)、八个不同特征值及 255 个删除类型。三个联合平方类分支中，分支 0、2 已有 Farkas 证书，分支 1 是唯一的有理可行分支，但在奇根 \(13\) 处有

\[
C_{13}=6912,\qquad v_2(C_{13})=8,
\qquad \{D_{i,13}>0:i\text{ 属于允许列表}\}=\{768\}.
\]

因为 \(v_2(768)=8\)，没有任何更低赋值的正对角类型，支撑必要条件矛盾。等价地，所有正对角均为 768，迹恒等式要求恰有 \(6912/768=9\) 个非零坐标；相应原始整数向量只有 \(0,\pm1\) 坐标，却有奇数个奇坐标，与奇根方程模二矛盾。

结果中，`rationally_feasible_joint_class_index` 保留平方类阶段的原列表；`primitive_odd_support_branch` 单独保存每个有理可行分支的全部奇根低赋值索引及排除标记；`retained_joint_class_index_after_primitive_parity` 才是本轮最后留下的列表。两类证明没有混作 Farkas 证书。

完整处理的 39 个谱最终留下 30 个，表示它们尚通过本次必要条件；没有证明其有整数配置、本征向量符号实现或 Seidel 矩阵。

## 独立审计

[独立审计程序](spectral_rank_one_extension_audit.py) 从冻结谱源重建原变量的平方自由多项式、全部简单整数根、投影与对角值，核对 55 项选择和已完成 39 项前缀，再逐项检查联合分支、精确 Farkas 证书、有理见证及单独保存的奇根支撑证书。[审计结果](spectral_rank_one_extension_audit.json) 将作者输出和其使用的冻结输入以 SHA-256 绑定。审计不重新求解线性规划，也不将未完成的 16 项计入完成范围。

独立审计在约 1.08 CPU 秒内通过：重新计算 63456 个对角值、669 个算术拒类及 84 个因前缀正迹不可能而省略的笛卡尔分支，核对 96 个 Farkas 证书覆盖的 12492 列、102 个完整有理见证，以及全部 102 个奇根支撑分支。审计的 `audit_complete=true` 表示已完成 39 项的证书已全部核验；`audited_assessment_complete=false` 明确保留原筛选尚未覆盖 16 项的事实。每个已审计谱另有完整性及两类证书覆盖字段。

以下审计命令核验本次冻结的 39 项前缀。重跑预算程序时，完整谱数量取决于本机 CPU 用量，可能得到不同前缀；示例将重跑结果另存于临时目录，不覆盖冻结证据。不同前缀应另行审计，不能直接沿用本次专用审计的完成计数。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_rank_one_extension.py --output /private/tmp/spectral_rank_one_extension_replay.json
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_rank_one_extension_audit.py
```
