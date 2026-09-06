# 整数投影与共同几何的冻结谱联合

## 结果

本记录固定 **B28** 的完整 1718 个 general source，继承最终 B27 的 1711 项排除。新增完整父谱排除 `[3, 16, 23, 36, 891]`，共 **5** 项，累计排除 **1716** 谱，剩余 **2** 谱：`[38, 55]`。其中 2 谱含简单整数根，0 谱无简单整数根。矩阵存在性仍未解决。

完整逐谱系数键、继承状态和新证据归属见 [spectral_exclusion_summary_integral_projection.json](spectral_exclusion_summary_integral_projection.json)。所有 source ID 都是完整 general 枚举编号；整数子枚举另有独立编号，不能直接互换。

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

## 完整父谱证明

本批新增数学全部为手工证明及独立全文手审。联合程序只绑定固定字节、完整类型域、继承分支和已经接受的证明结论，不执行数学验证程序或旧证明重放。

### Source 3

[主证明](spectral_integer_source3_rank_seven_projection.md)、[独立手审](spectral_integer_source3_rank_seven_projection_audit.md) 与[清单](spectral_integer_source3_rank_seven_projection_manifest.json) 覆盖完整十型 ordinary deck、唯一秩一联合类及其完整四型 `[0,3,6,7]`。五行原始计数给出 `(a,102−3a,3a−81,38−a)`，其中 `27≤a≤34`。

实际向量的 Frobenius 框架界要求 `a≤4900/171<29`。另一方面，整数谱投影 `K=40E11` 满足 `0≤K≤40I` 及模五恒等式 `K≡2wwᵀ`。这迫使完整 B、D 主块为一个秩一矩阵，容量上界给出 `nB+nD≤20`，即 `a≥30`，矛盾。证明无需挑选一个计数，也不依赖二维投影分类。

### Source 16

[完整格归约](spectral_quadratic_field_source16_hand.md) 与[前置手审](spectral_quadratic_field_source16_hand_audit.md)，连同[整数投影闭合](spectral_quadratic_field_source16_closure.md) 和[独立闭合审查](spectral_quadratic_field_source16_closure_audit.md)，覆盖一条继承支撑拒绝、一个旧不可行的二型叶以及唯一存留的完整十五型叶。

原七行完整计数和整数秩二投影 `G=84E9` 的格归约穷尽八种判别式平方类，只留下 `2A2`；因此实际 G 为偶整数矩阵，若干零计数由完整归约导出。闭合证明进一步给出 `M=72E11` 和 `H=18E13` 为整数矩阵。完整计数迫使类型 5 至少三个，固定任意一个实际坐标后，整性先排除类型 91、147，再由行奇偶与半正定界把 H 的该行平方和固定为 `6+8n212`。

但投影恒等式要求此值等于 18，迫使整数计数 `n212=3/2`，矛盾。论证覆盖完整剩余格情形，不依赖旧记录的类型 31 根图分类或后续个别计数论证。冻结前置手稿的历史未完成状态保持原文。

### Source 23

[最后叶闭合](spectral_quadratic_field_source23_terminal_closure.md) 及[独立手审](spectral_quadratic_field_source23_terminal_closure_audit.md) 接续六份已冻结的前置手稿。完整继承范围为两分支、349 个叶与一条更早的支撑拒绝；其中 346 叶已有旧排除，三个存留叶的完整域分别有七型、八型、十型。

首叶由完整计数奇偶矛盾排除，次叶由类型 270 的下界六与容量四矛盾排除。最后叶先在完整十型上证明类型 464、295 为零，再对全部余下计数与共同符号约束得到两种必要计数；它们共有十七个类型 22 坐标和至少四个类型 86 坐标。

固定任意类型 86 点，它在类型 22 大块中的负邻点数只能为四或五。五点情形的二元标签容量至多十，与十二个余量坐标矛盾；四点情形的完整四圈投影几何迫使类型 86 至多两个，又与至少四个矛盾。因此最后叶也排除。此前手稿中“尚未排除”的历史状态保持原文，新闭合通过独立证据接续。

### Source 36

[完整八型归约](spectral_integer_source36_hand.md) 及[前置手审](spectral_integer_source36_hand_audit.md)，连同[核心闭合](spectral_integer_source36_closure.md)、[闭合手审](spectral_integer_source36_closure_audit.md)、[四点依赖](spectral_integer_source36_u4_hand.md) 与[清单](spectral_integer_source36_closure_manifest.json)，覆盖完整十七型 ordinary deck 和唯一八型 `[1,3,5,8,9,12,15,16]` 的秩一分支。

完整六行方程、秩二偶整数格与实际坐标同余，先强制两型为零并保留五个必要参数对 `(e,u)=[(0,4),(1,3),(1,4),(2,3),(2,4)]`。闭合逐一覆盖四点核心全部符号、三点核心混合符号、三点核心共同符号，也保留全部尚未固定的 `e′`。

三种情形都迫使完整 A 组的 9 特征投影相同，正交投影容量要求 `a≤21`，而完整计数要求 `a≥25`，矛盾。零计数来自完整手推归约，不来自一个旧有理见证的支撑。

### Source 891

[整数投影与局部判别式证明](spectral_quadratic_field_no_integer_source891_geometry.md)、[独立手审](spectral_quadratic_field_no_integer_source891_geometry_audit.md) 和[清单](spectral_quadratic_field_no_integer_source891_geometry_manifest.json) 覆盖全部三个 B22 叶。两个单型叶沿用旧排除；唯一存留叶完整有十八型，联合程序逐项绑定其八行十八列及二次域数据。

完整计数与非负性要求类型 15 至多三个。实际整数谱投影 `M=45P13` 满足 `M²=45M`；素数五处的正交谱分解迫使二维特征空间的判别式赋值为奇数。一条投影平方行随后要求至少六个类型 15 坐标，矛盾。这里使用完整类型计数与同一个实际投影矩阵。

## 历史分类与冻结范围

R1 阶段的 **28 个完整父谱、十九个阶段排除、九个有理阶段保留** 均不改变。九个阶段保留仍为 `[23,75,79,80,102,129,217,263,1042]`；在下游完整证明后，这九个父谱现在都已全局排除。JSON 保存完整 B27 的覆盖对象和全部逐谱分类标志，历史“有理可行”仍表示该阶段的分类结果。

历史普通可行分类域中的 **353 个无简单整数根谱** 也都已全局排除。剩余 `[38,55]` 均含简单整数根；这些原分类标志没有重新计算。

本批固定证据组如下，组内 manifest 及元数据包装源码本身也绑定其字节：

| 整谱证据组 | 文件数 |
| --- | ---: |
| `source3` | 3 |
| `source16` | 6 |
| `source23` | 10 |
| `source36` | 7 |
| `source891` | 3 |

输入快照继承 B27 的全部 **2493** 项输入、两份嵌入普通记录和 **84** 份历史 summary，共绑定 **2530** 项输入。压缩分类记录只核对原始字节哈希，不解压；所有原始系数键和 1718 个完整候选行分别保存并独立核对。完整清单见 [spectral_exclusion_summary_integral_projection_input.json](spectral_exclusion_summary_integral_projection_input.json)。B27 的五份 C8 条件几何文件继续按既有输入继承，不增加本批整谱排除。

主生成和独立元数据审计的执行预算及实测计时在最终执行后另行冻结。本记录的所有新排除依赖已接受的完整手证及独立手审，元数据审计不被标记为新数学数值证明。`admissible_deletion_complete=true`、`deletion_complete=false` 的既有含义不变。

剩余谱的部分约束不计入整谱排除。**完整证据联合已经完成；剩余矩阵实现问题仍未解决。**
