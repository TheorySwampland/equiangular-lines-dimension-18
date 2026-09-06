# 全部候选谱的冻结证据联合

## 结果

本记录固定 **B30** 的完整 1718 个 general source，继承 B29 的 1717 项排除，并加入最后的完整父谱 **source 38**。累计 **1718 项排除，零项剩余**。在所枚举的全部允许谱域内，不存在对应 Seidel 矩阵。

完整逐谱系数键、继承状态与新证据归属见 [spectral_exclusion_summary_complete.json](spectral_exclusion_summary_complete.json)。source 38 对应整数子枚举 ID 14，二者不能直接互换。从任意五十九条等角线归约到此谱域的数学论证及整体定理审查另行记录；此处的联合程序只绑定已接受的证据。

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
| `integer_root_lattice_source38` | 1 |

## 完整 source 38 证明

原始 ordinary record 包含 **186** 型，完整七行目标为 `(59,177,−177,−729,−216,288,112)`。旧 general 与整数秩一记录一致保留完整 **11** 个联合类：九类已由旧 Farkas 证书排除，两类保留。两个旧独审还覆盖 **21** 个零迹省略备选和 **62** 个算术类排除。支撑筛选没有再排除这两个继承类。

* joint 0 的完整十三型域为 `[0,3,14,25,28,41,42,74,87,98,105,154,169]`，由[branch0 全域证明](spectral_integer_source38_branch0_hand.md)及[独立全文手审](spectral_integer_source38_branch0_hand_audit.md)排除。
* joint 7 的完整七型域为 `[3,5,28,41,43,101,154]`。[基础证明](spectral_integer_source38_hand.md)及[基础独审](spectral_integer_source38_hand_audit.md)从完整计数方程得到 `f∈{0,1,2}`，并排除 `f=1`。
* `f=2` 由[完整证明](spectral_integer_source38_f2_hand.md)及[独立全文手审](spectral_integer_source38_f2_hand_audit.md)排除。
* `f=0` 由[实际 B 根格证明](spectral_integer_source38_f0_root_closure.md)、[独立全文手审](spectral_integer_source38_f0_root_closure_audit.md)及[第二份独立全文手审](spectral_integer_source38_f0_root_closure_independent_audit.md)排除。

这些证明覆盖全部原允许列；旧有理见证中的零坐标没有用于删型。新 f=0 证明直接构造整数半正定 Gram 矩阵 `R=18P13+(2/3)bbᵀ`，其秩为七，非零谱为 `48,18⁶`。完整二十四个 B 的实际重数至多四，实际 B 生成的 ADE 根格与单位对偶投影随后排除全部秩和复合类型，包括所有正交余空间。此证不依赖旧局部 f=0、六 E 环或单独空间 11 相容框架的发展。

另有[六 E 局部排除](spectral_integer_source38_f0_e_six_hand.md)及其[独立手审](spectral_integer_source38_f0_e_six_hand_audit.md)，将 f=0 的每个 M 纤维强迫为六 A、四 E。它们作为旁支成果保存，不属于上述九份整谱核心证明，也不增加本批谱排除数。

## 历史分类与冻结范围

R1 二次域阶段的 **28 个完整父谱、十九个阶段排除、九个有理阶段保留** 均不改变。九个阶段保留仍为 `[23,75,79,80,102,129,217,263,1042]`，它们在 B28 时已全部全局排除。全部 **353** 个历史无简单整数根谱以及 **289** 个历史有简单整数根谱现在都已全局排除；历史 ordinary 阶段的有理可行标记完整保留。

| 整谱证据组 | 文件数 |
| --- | ---: |
| `source38` | 11 |

输入快照继承 B29 的全部 **2540** 项输入、两份嵌入普通记录及 **96** 份历史 summary，共绑定 **2557** 项输入，详见 [spectral_exclusion_summary_complete_input.json](spectral_exclusion_summary_complete_input.json)。压缩分类记录仅核验固定字节哈希，没有解压；旧数学程序及旧独审没有重放。五份既有 C8 条件几何文件继续继承，不新增全局排除。

主生成和独立元数据审计的执行预算及实测计时在最终执行后另行冻结。新排除依赖已接受的完整手证与独立全文手审，元数据审计不被标记为新数学数值证明。`admissible_deletion_complete=true`、历史 `deletion_complete=false` 的既有含义不变；后者描述 ordinary 阶段，不能解释为仍有未排除的总谱。
