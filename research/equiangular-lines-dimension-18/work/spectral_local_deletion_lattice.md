# 完整删除列表的整数格检查

## 范围

本批次只读取 [spectral_general_deletion_result.json](spectral_general_deletion_result.json) 已完整枚举且通过有理配置检查的 161 个 59→58 删除列表，不继续一般谱枚举，不改变原删除列表。输入文件 SHA-256 为：

```text
296bdcbe9678699d2599064d289c87aee9eb9909a013649af825ff5c3f72fff8
```

该输入源自固定提交 `a33a4a8` 的 1639 个已存谱候选；原枚举并不完整。本轮未取得新的全局谱覆盖结论，也未处理原先尚未完成删除检查的 1404 个候选。

## 必要条件

设一个父谱的完整删除列表系数向量为 $d_1,\ldots,d_m\in\mathbb Z^e$，导数目标为 $b\in\mathbb Q^e$。若该谱来自实际的 59 阶 Seidel 矩阵，则删除计数满足

\[
\sum_{j=1}^{m} n_jd_j=b,\qquad n_j\in\mathbb Z_{\geq0},\qquad\sum_{j=1}^{m}n_j=59.
\]

每个约化删除多项式首一，故首坐标已包含最后一个计数等式。本轮只检验其较弱的整数格必要条件

\[
b\in\mathbb Z^e,
\qquad
b\in L:=\sum_{j=1}^{m}\mathbb Z d_j.
\]

此条件允许负整数系数，因此通过不代表存在非负整数删除配置，更不代表存在 Seidel 矩阵。

## 精确算法

[spectral_local_deletion_lattice.py](spectral_local_deletion_lattice.py) 先完整扫描 161 个目标的整性，再对每个删除矩阵 $A$ 计算去零行的整数行 Hermite 基底 $H$，随后计算小矩阵的 Smith 分解

\[
UHV=D,
\]

其中 $U,V$ 为整数幺模矩阵。记 $r=\operatorname{rank}H$。格成员关系等价于 $(bV)_i$ 被非零对角元 $D_{ii}$ 整除，并且 $i>r$ 的坐标为零。对于通过者，脚本保存 $H$ 和整数系数 $c$，逐项检查 $cH=b$。

若某个非零对角元不整除相应目标坐标，则 $V$ 的相应列给出整数线性函数，模 $|D_{ii}|$ 在全部删除向量上为零、在目标上非零。若目标在有理张成之外，则零对角列也可选取适当模数形成同类证书。脚本在记录排除前直接检查全部原始删除向量的模余数；不依赖浮点不可行判断，也不进行 MILP 或非负整数配置搜索。本轮没有产生这样的排除证书。

## 结果

本轮用单核设置完整处理全部 161 项、共 45389 个删除向量，实际计算耗时约 0.428 秒；脚本预算为 58 秒，总命令墙钟约 2.41 秒。

| 格秩 | 候选数 | 非零 Smith 不变量 | 新排除数 |
| ---: | ---: | --- | ---: |
| 3 | 19 | $(1,1,1)$ | 0 |
| 4 | 70 | $(1,1,1,1)$ | 0 |
| 5 | 72 | $(1,1,1,1,1)$ | 0 |
| 合计 | 161 | 全部为 1 | 0 |

161 个目标全部为整数，全部属于其完整删除列表生成的整数格。所有非零 Smith 不变量都是 1，说明每个格在其有理线性张成中均饱和：本轮的目标整性和已有有理配置已足以保证整数格成员关系。因此，对这 161 个完整列表，单纯寻找额外整数线性同余障碍不会加强现有筛选。

[spectral_local_deletion_lattice.json](spectral_local_deletion_lattice.json) 保存全部输入编号、格基底、Smith 不变量及目标整数基底系数。本轮 `unprocessed_selected_id` 为空；原 1404 个尚未完成删除检查的编号完整保存在 `original_unprocessed_id`。原 74 个严格排除编号保存在 `previously_excluded_id`，本轮 `excluded_id` 为空。原候选范围内仍是 161 个通过必要条件、1404 个尚未处理；更大范围的一般谱枚举仍未闭合。

## 独立复核

另一智能体以 Sage 的 $\mathbb Z$ 子模块成员判定接口重新检查全部 161 项，未复用上述 Smith 整除判据。复核确认全部目标为整数且属于原始删除列表生成的子模块，并检查存储基底与原删除列表双向生成同一整数格、所有 `target_basis_coefficient` 精确重构目标。来源哈希、所选编号和三类范围清单也全部一致。独立复核使用约 4.344 秒单核 CPU，没有修改原始数据或本轮证据。

## 复现

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage SAGE_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_local_deletion_lattice.py --seconds 58
```

本轮只消除了一个可能的线性整性障碍方向；非负整数计数、二次删除相容性及 Seidel 符号相容性仍是更强且未由本轮处理的必要条件。
