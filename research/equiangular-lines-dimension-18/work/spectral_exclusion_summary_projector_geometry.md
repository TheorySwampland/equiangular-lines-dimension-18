# 投影几何与整数计数的冻结谱联合

## 结果

本记录固定 **B27** 的完整 1718 个 general source，继承最终 B26 的 1703 项排除。新增完整父谱排除 **`[24,25,75,80,102,263,1042,1105]`** 共八项；这些谱都是 B26 的存留谱，彼此没有重复归属。累计排除 **1711** 谱，剩余 **7 = 5 含简单整数根 + 2 无简单整数根** 谱：

`[3, 16, 23, 36, 38, 55, 891]`

完整逐谱系数键、继承状态和新证据归属见 [spectral_exclusion_summary_projector_geometry.json](spectral_exclusion_summary_projector_geometry.json)。source ID 一律沿完整 general 谱枚举编号，不与另一个整数谱列表的编号混用。矩阵存在性仍未解决。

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

## 完整父谱证据

本批各项先核对完整继承范围，再接入新的独立证明。所有计数域均保留其原始允许类型；零计数若用于后续论证，来自完整方程和非负性。

### Source 24

[完整手证](spectral_integer_source24_hand.md)、[独立手审](source24_hand_audit.md) 和[清单](spectral_integer_source24_hand_manifest.json) 覆盖五个显式秩一联合类及三个因零迹而省略的类。唯一存留域为 `[1,2,16,24]`，完整五行四列系统的实仿射解为 `(14,45,0,0)+d(-3,4,-2,1)`。非负性迫使完整计数 `(14,45,0,0)`。

两个简单特征值为 14 和 5。实际特征向量可以归一化为整数坐标，四十五个 type 2 坐标分别在两向量中都有幅值一，其他实际坐标的乘积为零。因此它们的内积是四十五个符号之和，为奇数；对称矩阵不同特征值的正交性却要求内积为零。该论证及所有分支均经独立手核，没有新增数学程序。

### Source 25

[完整证明](spectral_quadratic_field_no_integer_preflight_source25.md)、[完整理论审查](spectral_quadratic_field_no_integer_preflight_source25_root_theory_audit.md) 和[独立数值审计](spectral_quadratic_field_no_integer_preflight_source25_numeric_audit.json) 覆盖三个旧投影联合类及唯一 B22 存留叶。完整六型 `[0,3,26,35,78,80]` 的六行计数方程迫使 `n80=1`，并给出二参数实仿射空间。

共同二次域切换后，唯一 type 80 坐标对应一条全正的 Seidel 行。删除它得到 58 阶矩阵。图的邻接加权和先排除参数 `e=1`；在 `e=0` 中，投影矩阵条目的二进分母约束排除 `d=0,1,2,3`。剩余 `d=4` 产生十八个根、秩至多五的整 Gram 矩阵。

完整手证穷尽高度四的根格，仅保留 `A4+A1` 与 `A2+A2+A1`。独审核对六个原始列、二十一个指定二次核项及两个固定根代表。根格分类和所有对偶向量的整性论证依赖已接受的完整手审，数值程序没有枚举根格或对偶向量。两个最终矩条件分别要求整数平方和为 `208/5`，或整数计数满足 `6n=40`，均矛盾。[执行记录](spectral_quadratic_field_no_integer_preflight_source25_execution.md) 保留唯一生产与独审的实际计时；历史 `_hand.md` 不属于本项十三份整谱证据。

### Source 75

[手证](spectral_source75_rank_one_capacity_hand.md)、[独立手审](spectral_source75_rank_one_capacity_hand_audit.md) 与[清单](spectral_source75_rank_one_capacity_input.json) 继承 142 个完整二次域叶，其中 141 个已排除。唯一存留叶的完整域有十三型，完整计数系统为八行十三列。

两条原始行乘子证书分别给出简单特征值 15 的实际特征向量绝对值总和 `L≤44`，以及 `n65≥10`。type 65 处的幅值为三，故特征方程要求 `45≤L−3≤41`，矛盾。二十六个列值与两个目标值均经独立手核；没有运行新的数值检查。

### Source 80

[闭合证明](spectral_quadratic_field_pair_support_80_preflight_closure.md)、[独立理论审查](spectral_quadratic_field_pair_support_80_preflight_theory_audit.md) 和[独立数值审计](spectral_quadratic_field_pair_support_80_preflight_audit.json) 覆盖全部 281 个继承叶及唯一八型存留域 `[0,7,13,117,123,190,205,379]`。完整七行八列系统秩五、仿射维数三；原始行乘子 `(45,0,0,3,4,−1,1)` 给出 `n117+n190+n379=5`。

五个指定类型对的投影约束覆盖四种出现情形，容量上界依次为 `[4,4,4,3]`。其最大值四与所需总数五矛盾。新数值审计只核对指定类型对，完整计数空间及既存 281 叶的身份，不执行全类型对扫描或符号配置搜索。

### Source 102

[完整手证](spectral_quadratic_field_source102_hand.md)、[独立投影手审](spectral_quadratic_field_source102_hand_audit.md)、[独立计数手审](spectral_quadratic_field_source102_count_hand_audit.md) 和[清单](spectral_quadratic_field_source102_hand_manifest.json) 覆盖 83 个二次域叶及更早的支撑拒绝。唯一存留叶完整包含十二型，计数矩阵为八行十二列。

在此完整域上，简单特征值 9 的投影对角只能为零或 `1/7`。迹为一迫使恰有七个支持坐标，Seidel 支持主块的每行绝对值和却只有六，与特征值九矛盾。另一个独立手证从完整八行方程得到奇偶与半整数矛盾。两项均为手证，汇总不将其标记为新数值程序的结果。

### Source 263

[完整证明](spectral_quadratic_field_source263.md)、[独立手审](spectral_quadratic_field_source263_theory_audit.md) 和[独立数值审计](spectral_quadratic_field_source263_numeric_audit.json) 覆盖六分支、319 个继承叶，其中 318 个旧叶已经排除。唯一存留域的十四型为 `[0,1,32,57,75,83,148,229,363,605,696,755,926,1099]`，完整八行十四列系统秩六、仿射维数八。

十五个指定加权类型对及投影正交性排除 type 1099，并把 type 32 的容量限制为 36。完整计数方程随后迫使 `(5,1,36,0,14,0,0,2,0,0,0,0,1,0)`。实际坐标符号的终局正交行产生奇数 39，与必要的偶性矛盾。计数零坐标来自这项完整推导。

### Source 1042

[手证](spectral_source1042_integrality_hand.md)、[独立手审](spectral_source1042_integrality_hand_audit.md)、[独立数值审计](spectral_source1042_integrality_audit.json) 和[清单](spectral_source1042_integrality_input.json) 继承 B26 的 599 个叶及其中 598 个旧排除，完整保留唯一存留叶的十六型。

对完整八行十六列矩阵，原始行乘子 `(0,0,0,1,0,1,0,1)` 在十六列上的值全为偶数，在目标上的值却为 `−209`，故不存在整数计数解。另一独立矛盾是简单特征值 13 的投影对角迫使九个支持坐标，而 Seidel 支持主块的每行绝对值和为八。新审计核对 128 个矩阵元素、十六个范数、十六个原始删除多项式及十六个投影对角，没有解压 B26 的压缩分类记录。

### Source 1105

[完整手证](spectral_quadratic_field_no_integer_source1105_hand.md)、[独立手审](spectral_quadratic_field_no_integer_source1105_hand_audit.md) 和[清单](spectral_quadratic_field_no_integer_source1105_hand_manifest.json) 覆盖全部三个 B22 叶。两个单型叶已排除；唯一存留叶完整有八型 `[4,6,26,41,69,98,140,159]`，计数系统为七行八列。

完整计数恒等式排除 type 140，并给出 type 98 的数量至多一。共同二次域切换产生整数坐标向量 `V`，使图的邻接矩阵满足 `TV=16·1−6V`。只有 type 98 的权为负，因此每个邻接和至少为负一；type 69 与 159 所要求的值分别为负二、负八，均不能出现。余下计数又迫使 type 69 至少七个，矛盾。新增证明全部由独立手审覆盖，没有新数值程序。

## R1 阶段与全局状态

B26 完成的 **28 个 R1 父谱、十九个范数帧阶段排除、九个阶段保留** 均保持原状。九个阶段保留为 `[23,75,79,80,102,129,217,263,1042]`。本批的后续完整证明改变全局排除状态；目前其中仅 `[23]` 仍全局存留。

JSON 保存完整 B26 的历史 R1 覆盖对象和逐谱分类标志。source 75、80、102、263、1042 的历史分类仍是有理可行，本批新方法将其全局状态改为排除。这些分类完成标志与矩阵存在性结论保持区分。

## 冻结范围

八个整谱证据组共 **53** 份固定文件，manifest 自身的字节也进入清单：

| 整谱证据组 | 文件数 |
| --- | ---: |
| `source25` | 13 |
| `source24` | 3 |
| `source102` | 4 |
| `source75` | 3 |
| `source263` | 6 |
| `source80` | 10 |
| `source1042` | 11 |
| `source1105` | 3 |

另以独立的 `separate_input_sha256` 绑定 [MM 的 C8 条件图闭合](local_graph_three_double_k2_mm_c8_closure.md) 及 [spin](local_graph_three_double_k2_mm_c8_closure_spin_audit.md)、[middle](local_graph_three_double_k2_mm_c8_closure_middle_audit.md)、[A7](local_graph_three_double_k2_mm_c8_closure_a7_audit.md)、[terminal](local_graph_three_double_k2_mm_c8_closure_terminal_audit.md) 四份审查。该条件图排除不增加本批八项全局谱排除。MM 十图现已闭合七图，仍余 `C4+A4`、`C6+A2`、`2C4`；35 个 MM 行及 179 个 K2 行保持原状。

输入快照继承 B26 的 2429 项固定输入、两份嵌入普通生产字节与七十八份历史 summary，共绑定 **2493** 项输入。原始压缩记录只核对字节哈希，不解压、不重新分类、不重放旧数学证明。完整输入清单见 [spectral_exclusion_summary_projector_geometry_input.json](spectral_exclusion_summary_projector_geometry_input.json)。

成功生成和独立元数据审计各执行一次；此前两次生成尝试在 source 80 的整数与字符串表示比较处退出，没有写入输出或重算数学证书。主生成工作截止为 2.5 CPU 秒、整进程硬上限为三秒，独审工作截止为 1.5 CPU 秒、硬上限为两秒，包括导入与输出。`admissible_deletion_complete=true`、`deletion_complete=false` 的历史含义不变：1214 个同余适用谱完成普通删除，504 个同余排除谱没有删除 deck。

source 3、16、23、891 的部分进展不计入本批排除。source 23 的三个存留叶已闭合两个，尚余一个；条件局部图闭合也不能替代全局谱排除。**本记录只完成固定证据的联合，剩余七谱的矩阵实现问题仍未解决。**
