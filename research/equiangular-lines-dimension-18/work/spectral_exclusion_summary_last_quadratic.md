# 最后四父二次域分类与完整局部证据的冻结谱联合

## 结果

本记录固定 **B26** 的完整 1718 谱源，继承最终 B25 的 1696 项排除。新增完整父谱排除 **`[4,13,79,296,586,778,968]`** 共七项，均属于 B25 的二十二个存留谱，互不重叠。因此累计排除 **1703** 谱，剩余 **15 = 11 含简单整数根 + 4 无简单整数根** 谱。

当前存留 source 为：

`[3, 16, 23, 24, 25, 36, 38, 55, 75, 80, 102, 263, 891, 1042, 1105]`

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

完整逐谱系数键、历史证据与当前状态见 [spectral_exclusion_summary_last_quadratic.json](spectral_exclusion_summary_last_quadratic.json)。七十二份历史 summary 文件保持原字节。普通有理存留域的 289/353 简单整数根分类沿已审来源继承。

## R1 二次域分类完成

[最后四父的完整记录](spectral_quadratic_field_last_profile.md) 与[独立审计](spectral_quadratic_field_last_audit.json) 完成 `[296,586,778,1042]`。全部继承分支、支撑拒绝、联合叶与全零遗漏均已独审核对：source 296、586、778 排除；source 1042 保留唯一分数有理见证。

| 完成范围 | 数量 |
| --- | ---: |
| 父谱 | 4 |
| 简单二次因子 | 6 |
| 继承保留分支 | 9 |
| 既有支撑拒绝分支 | 4 |
| 平方类 | 1760 |
| 保存的平方判定 | 205446 |
| Cartesian 签名 | 22227 |
| 全零遗漏签名 | 20219 |
| 因子加权零类型 | 29 |
| 非空联合叶 | 2008 |
| 允许列使用次数 | 2554 |
| 范数帧行 | 2918 |
| 已审不可行证书 | 2007 |
| 分数有理见证 | 1 |

2007 个不可行证书中，1837 个来自范数行严格同号条件；生产过程另执行 171 次 LP。唯一有理见证的完整二乘二帧恒等式也已独审。本次汇总只核对保存的元数据与哈希，不重复这些计算。

source 1042 的唯一存留叶为继承分支 0、原支撑 case 1、旧奇秩一 joint class 0、joint leaf 2、field class `[2]`。其完整允许域有十六型：

`[6,13,21,22,77,82,124,170,195,257,330,381,385,458,545,605]`

完整计数系统为八行十六列。保存见证的正坐标为 `n6=3, n13=115/6, n21=49/6, n77=103/6, n124=32/3, n330=5/6`；其余允许坐标在这个见证中为零。此见证不证明计数唯一，也没有删除这些零坐标类型。

累计 R1 二次域全域现在为 **28 父全部完成、零父待查**，全域 `assessment_complete=true`、`independent_audit_complete=true`。范数帧阶段累计排除十九父、保留九父 **`[23, 75, 79, 80, 102, 129, 217, 263, 1042]`**；其中 `[79,129,217]` 已由后续完整证据全局排除。当前该域仍全局存留 **`[23, 75, 80, 102, 263, 1042]`**。

JSON 保存 B25 的历史全域记录：当时仍为 24/28、四父待查，两项全域完成标志均为 false；此前的逐谱最新分类状态同样单独保留。当前的完成标志只说明这二十八父的有理二次域必要条件分类完成，不说明矩阵存在性已经解决。

## Source 4 的七坐标秩矛盾

[主证明](spectral_integer_source4_preflight.md)、[独立理论审查](spectral_integer_source4_preflight_theory_audit.md) 与[独立数值审计](spectral_integer_source4_preflight_audit.json) 覆盖全部三个旧秩一分支。支撑 case 2 的 joint class 1 已被支持迹界排除，joint class 2 已被完整计数证书排除；唯一存留的 case 1 / joint class 0 允许 `[3,4,13,20,28,43]`。

完整五行六列计数方程迫使 type 3 与 20 合计五十二个，其他四型合计七个。后七坐标的 `P11` 对角为零，正半定性使相应整行列为零。对 Gram 矩阵 `H=S+5I` 的这七阶主块，余下投影秩之和至多 `1+2+2=5`。另一方面，主块有七个对角元五、四十二个非对角元的绝对值为一，故

\[
\operatorname{rank}H_Z\ge
\frac{(\operatorname{tr}H_Z)^2}{\operatorname{tr}(H_Z^2)}
=\frac{35^2}{217}=\frac{175}{31}>5,
\]

矛盾。该主块无需是原矩阵的不变坐标空间；秩上界只使用各投影主块的秩不超过其全局秩。

## Source 13 的四个解析情形

[主证明](spectral_quadratic_field_no_integer_source13.md)、[独立理论审查](spectral_quadratic_field_no_integer_source13_theory_audit.md) 与[独立数值审计](spectral_quadratic_field_no_integer_source13_numeric_audit.json) 覆盖唯一 B22 存留叶：继承分支 0、原支撑 case 1、旧 rank-two joint class 3、field class `[0]`。完整允许域为 `[1,2,7,11,13,19,27]`，七行七列系统秩五、仿射维数二。

原始行乘子 `(-52,0,0,8,7,4,-1)/17` 强制 type 13 出现十八次。完整计数与投影容量条件将两个自由计数参数限制为四个解析情形 `(f,g)=(6,2),(4,3),(2,4),(3,4)`。独立计数核对使用固定五阶子式的 Cramer 行列式 68，并核对全部七行。

`g=2` 时，三个 type 11 的进一步残量对角为 `18/7`，非对角至多 `−10/7`，全一向量的二次型至多 `−6/7`，矛盾。`g=3` 时，十八个 type 13 的 `V` 分量 Gram 秩至少十二，却必须至多八，矛盾；此处奇异分量的零度界由独立理论审查覆盖。`g=4` 的两个情形都迫使某个 type 19 向量范数平方为 `4/13`，而实际值为 `30/13`，再次矛盾。

独审核对全部四十三个生产证书字段、七个域平方恒等式、二十八个无序二次核项和三个重复整数特征方向的投影对角。四情形穷尽来自解析限制，没有枚举未知图或共同坐标符号。

## Source 79 的实际特征向量符号同余

[主证明](spectral_quadratic_field_pair_support_79_preflight.md)、[独立理论审查](spectral_quadratic_field_pair_support_79_preflight_theory_audit.md) 与[独立数值审计](spectral_quadratic_field_pair_support_79_preflight_audit.json) 覆盖全部 112 个旧联合叶及更早的支撑拒绝。唯一存留叶为继承分支 1、原支撑 case 3、旧一般秩一 joint class 2、joint leaf 0、field class `[0]`，完整允许域为 `[2,4,8,31,70,98,169,246,552,805]`。

八行十列计数系统秩六、仿射维数四。六份原始行乘子证书与非负整数计数给出活跃类型 `[8,98,169]` 的必要限制；该系统本身存在非负整数见证，所以这里不把计数可行性当成排除。

9 特征向量与两个简单二次域特征向量的正交条件，强制三个活跃类型内的 9 方向符号和为零，因此各活跃计数均为偶数。随后同时使用实际坐标的 9、14 方向符号及其乘积符号。它们满足的关系不能由三个独立的聚合符号和替代。

对同一个带符号整数和 `T=3W8+W98+3W169`，整数特征向量的正交条件给出 `T≡2 (mod 4)`，二次域特征向量的正交条件给出 `T≡0 (mod 4)`，矛盾。独审核对六份完整计数行证书、所有十类域平方及投影归一化、实际乘积符号关系和两个冲突余数；没有运行配对核扫描或符号配置搜索。

## Source 968 的整数区间矛盾

[最终闭合证明](spectral_quadratic_field_no_integer_source968_preflight_closure.md)、[独立理论审查](spectral_quadratic_field_no_integer_source968_preflight_theory_audit.md) 与[独立数值审计](spectral_quadratic_field_no_integer_source968_preflight_audit.json) 覆盖 B22 中的两个继承叶。field class `[1]` 的 type `[2]` 已排除；唯一存留叶属于继承分支 0、原支撑 case 1、旧 rank-two joint class 3、field class `[0]`，完整允许域为 `[1,3,5,13,14,25,59,75]`。

完整八行八列系统秩六、仿射维数二。三个原始整数行乘子证书给出

\[
3n_{13}=4n_{75},\qquad
17n_{75}=54+2n_1+n_{25},\qquad
7n_{75}=30-2n_{14}-n_{25}.
\]

于是 `n75` 是三的倍数，同时 `54/17≤n75≤30/7`，严格落在相邻倍数三与六之间，不可能。此结论覆盖全部八列的非负整数计数，未把旧有理见证中的零坐标类型移除。独审从原始多项式保留重复二次因子的真实重数，核对完整矩阵、三份行证书与整个仿射空间。

## 输入与冻结

本批绑定五个完整证据组，共 **104** 份固定文件；组内 manifest 自身字节也进入清单。

| 证据组 | 文件数 |
| --- | ---: |
| `last_r1` | 75 |
| `source4` | 7 |
| `source13` | 6 |
| `source79` | 6 |
| `source968` | 10 |

last 组的七个生产压缩分片合计 9,991,881 字节，完整未压缩父记录的既有长度为 87,865,628 字节。独立数学审计已经核对其解码、完整父身份及所有证书。本次汇总比对保存的 `storage`、压缩哈希与物理长度，并绑定四十份 codec 测试分片；**不解压、不重新分类，也不重放旧数学程序**。

本批另以 `conditional_mm_input_sha256` 绑定 [MM 的 C4+D4 条件图证明](local_graph_three_double_k2_mm_c4_d4.md) 及独立 [投影审查](local_graph_three_double_k2_mm_c4_d4_projection_audit.md)、[根审查](local_graph_three_double_k2_mm_c4_d4_root_audit.md)、[终局审查](local_graph_three_double_k2_mm_c4_d4_terminal_audit.md) 四份文档。这项条件图排除不属于上述 104 份完整父谱证据，不增加本批七项全局谱排除。

输入快照继承 B25 的 2315 项固定输入、两份嵌入普通生产字节及七十二份历史 summary，共核对 **2429** 项输入。完整列表见 [spectral_exclusion_summary_last_quadratic_input.json](spectral_exclusion_summary_last_quadratic_input.json)。外部字节保持固定哈希，嵌入的历史字节不被后续同名生产状态替换。

本批生成与独立元数据审计各运行一次，使用包括导入与输出的完整进程 CPU 上限。普通删除继续保持 `admissible_deletion_complete=true`、`deletion_complete=false`：1214 个同余适用谱完成普通删除，504 个同余排除谱没有删除 deck。普通删除及本批 R1 分类待办均为零。

本批选择八父、完成八父，七父排除，source 1042 保留。`summary_complete` 仅表示固定证据的联合完成，R1 的完成标志仅表示其有理必要条件分类完成。**矩阵存在性仍未解决。** 后续 source 16、25、80、263、3 的研究、未闭合的局部几何和条件 MM 图排除均未计入本批谱排除。
