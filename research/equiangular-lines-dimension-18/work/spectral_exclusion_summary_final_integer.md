# 最后整数谱的冻结证据联合

## 结果

本记录固定 **B29** 的完整 1718 个 general source，继承最终 B28 的 1716 项排除。新增完整父谱排除 **source 55**，累计排除 **1717** 谱，仅剩 **source 38**。剩余谱含简单整数根；矩阵存在性仍未解决。

完整逐谱系数键、继承状态和新证据归属见 [spectral_exclusion_summary_final_integer.json](spectral_exclusion_summary_final_integer.json)。此处 source 55 是完整 general 枚举编号，对应整数子枚举 ID 24，二者不能直接互换。

| 排除方法 | 唯一归属谱数 |
| --- | ---: |
| `ordinary_deletion` | 572 |
| `higher_congruence` | 504 |
| `rank_one_general` | 17 |
| `rank_one_odd` | 11 |
| `rank_one_odd_parity` | 3 |
| `rank_one_extension` | 9 |
| `rank_one_tail` | 8 |
| `rank_one_last` | 1 |
| `two_core_geometry` | 1 |
| `rank_two_projection` | 15 |
| `pair_projection` | 1 |
| `pair_next` | 1 |
| `resultant_squareclass` | 236 |
| `projection_support` | 24 |
| `number_field_squareclass` | 3 |
| `number_field_support` | 3 |
| `resultant_squareclass_extension` | 196 |
| `resultant_extension_support` | 12 |
| `number_field_squareclass_extension` | 9 |
| `number_field_projection_frame` | 14 |
| `number_field_projection_frame_extension` | 24 |
| `quadratic_field_norm_frame` | 3 |
| `number_field_projector_zero` | 1 |
| `quadratic_field_norm_frame_extension` | 13 |
| `number_field_pair_capacity` | 1 |
| `quadratic_field_norm_frame_remaining` | 2 |
| `quadratic_field_pair_capacity` | 1 |
| `number_field_pair_capacity_extension` | 1 |
| `number_field_last_high_capacity` | 1 |
| `source676_lattice_rank` | 1 |
| `quadratic_field_norm_frame_tail` | 1 |
| `number_field_pair_capacity_source164` | 1 |
| `number_field_pair_capacity_source280` | 1 |
| `quadratic_field_pair_capacity_no_integer` | 1 |
| `quadratic_field_residual_capacity_source19` | 1 |
| `number_field_projected_graph_rank_source146` | 1 |
| `quadratic_field_count_integrality_source217` | 1 |
| `quadratic_field_border_to_sixty_source334` | 1 |
| `quadratic_field_norm_frame_last` | 3 |
| `integer_zero_projector_rank_source4` | 1 |
| `quadratic_field_four_regime_source13` | 1 |
| `quadratic_field_eigenvector_congruence_source79` | 1 |
| `quadratic_field_count_integrality_source968` | 1 |
| `integer_eigenvector_parity_source24` | 1 |
| `quadratic_field_projector_geometry_source25` | 1 |
| `quadratic_field_eigenvector_l1_source75` | 1 |
| `quadratic_field_pair_capacity_source80` | 1 |
| `quadratic_field_simple_projector_support_source102` | 1 |
| `quadratic_field_projector_parity_source263` | 1 |
| `quadratic_field_count_integrality_source1042` | 1 |
| `quadratic_field_eigenvector_adjacency_source1105` | 1 |
| `integer_rank_seven_projection_source3` | 1 |
| `quadratic_field_integral_projector_parity_source16` | 1 |
| `quadratic_field_projector_closure_source23` | 1 |
| `integer_rank_two_lattice_common_projection_source36` | 1 |
| `quadratic_field_integral_projector_discriminant_source891` | 1 |
| `integer_rank_two_projection_source55` | 1 |

## 完整父谱证明

[整数秩二投影证明](spectral_integer_source55_rank_two_projection.md) 与[独立全文手审](spectral_integer_source55_rank_two_projection_audit.md) 排除 source 55 的全部继承情形。新数学全部由手工证明及独立全文手审完成；联合程序只绑定固定字节、完整类型域、继承分支和已经接受的结论。

原始 ordinary record 的完整域有 **381** 型，七行目标为 `(59,59,−472,−226,1004,116,−432)`。旧 general 与整数秩一记录分别保留完整二十个联合类，其中十七类有旧 Farkas 排除、三类旧有理可行；两个独立旧审计还核实三十六个零迹省略备选和七十三个算术类排除。

支撑筛选保留完整四种原始情形：ordinary case 0，以及秩一 joint 0、1、2 对应的 support case 1、2、3。旧 joint 1 已因 15 特征向量支撑固定为十五而低于必要最小十六被排除。新的数学覆盖另外两个完整域：

- joint 0：`[0,6,7,22,25,34,59,68,97,102,148,216,263,294]`，完整十四型；
- joint 2：`[0,6,7,17,25,34,42,53,69,97,113,263,322]`，完整十三型。

这两个域始终保留全部列，任何旧有理见证的零坐标都没有被用来删型。新证明对同一个实际矩阵使用共同简单特征向量 `z,b,c`，根次序为 `(14,7,15)`，并固定 `z>0`。

手证首先证明 `G=210P9`、`M=96P11`、`N=54P13` 全部为整数矩阵。谱分解给出模五恒等式 `G≡2zzᵀ`，另一个整数多项式矩阵给出模七恒等式 `bbᵀ≡zzᵀ`。因此存在一个全局符号使 `u=z±b` 的全部坐标均被七整除，且 `∥u∥²=2499=49·51`。

在完整 joint 0 上，z 的每个坐标都为奇数而 b 的每个坐标都为偶数。因此 u 的五十九个坐标都是非零的七倍数，平方范数至少 `49·59`，与 `49·51` 矛盾。此论证无需假定某个特别类型实际出现。

在完整 joint 2 上，G 的非零对角值只有十二和十八。共同整数秩二格、模五配对和紧框架恒等式，穷尽给出必要计数对

`(N12,N18)∈[(2,22),(8,18),(14,14),(20,10)]`。

因此 `N18≥10`。回到同一个实际共同特征向量，模七恒等式固定全部十三型的可用符号；它的范数、完整 c 范数和完整七行 ordinary 方程进一步给出

`N18/2+n25+n113+n97=3`。

所有计数非负，故 `N18≤6`，矛盾。这排除 joint 2，与 joint 0 和旧支撑排除一起覆盖整个父谱。证明不依赖先前高坐标容量、类型 322 容量或某个保存的可行点。

## 历史分类与冻结范围

R1 二次域阶段的 **28 个完整父谱、十九个阶段排除、九个有理阶段保留** 均不改变。九个阶段保留仍为 `[23,75,79,80,102,129,217,263,1042]`，且在 B28 时就已全部全局排除。本批只增加 source 55 的独立完整手证，保留每个旧候选的完整分类字段。

历史 ordinary 可行分类域中的 **353 个无简单整数根谱** 均已全局排除；剩余 source 38 是含简单整数根的谱。source 38 的部分分支证明不计入本次整谱排除。

| 整谱证据组 | 文件数 |
| --- | ---: |
| `source55` | 4 |

输入快照继承 B28 的全部 **2530** 项输入、两份嵌入普通记录和 **90** 份历史 summary，共绑定 **2540** 项输入。完整输入清单见 [spectral_exclusion_summary_final_integer_input.json](spectral_exclusion_summary_final_integer_input.json)。压缩分类记录只核对原始字节哈希，不解压；旧数学程序及旧独审均未重放。B27 的五份 C8 条件几何文件按既有输入继续继承，不增加本批整谱排除。

主生成和独立元数据审计的执行预算及实测计时在最终执行后另行冻结。本记录的新排除依赖已接受的完整手证及独立手审，元数据审计不被标记为新数学数值证明。`admissible_deletion_complete=true`、`deletion_complete=false` 的既有含义不变。

**完整证据联合已经完成；source 38 的矩阵实现问题仍未解决。**
