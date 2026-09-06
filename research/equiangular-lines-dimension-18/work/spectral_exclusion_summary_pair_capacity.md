# 配对容量与余下二次域证据的冻结谱排除联合

## 结果

本记录固定 **B24** 的完整 1718 谱源，继承最终 B23 的 1682 项排除。新增完整父谱排除 **`[129, 235, 256, 673, 676, 712]`**，六项均属于原来 36 个存留谱，互不重叠。因此累计排除 **1688** 谱，剩余 **30 = 21 含简单整数根 + 9 无简单整数根** 谱。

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

完整逐谱系数键、历史字段、新证据来源及当前待办状态见 [spectral_exclusion_summary_pair_capacity.json](spectral_exclusion_summary_pair_capacity.json)。所有六十份历史 summary 文件保持原字节；普通有理谱域的 289/353 简单整数根分类沿已审来源继承。

当前三十个存留 source 为：

`[3, 4, 12, 13, 16, 19, 23, 24, 25, 36, 38, 55, 75, 79, 80, 102, 146, 164, 217, 263, 280, 282, 296, 334, 586, 778, 891, 968, 1042, 1105]`

## 余下二次域分类的范围

[本批二次域记录](spectral_quadratic_field_remaining_profile.md) 从 B23 尚未检查的十三父中完成 `[75, 712, 79, 217, 673]`。生产与独审均完成这五父的全部继承分支及联合叶，排除 source 673、712，本阶段保留 source 75、79、217。

| 冻结证据 | 数量 |
| --- | ---: |
| 完成父谱 | 5 |
| 简单二次因子 | 6 |
| 继承保留分支 | 11 |
| 既有支撑拒绝分支 | 7 |
| 平方类 | 642 |
| Cartesian 签名 | 1313 |
| 非空联合叶 | 629 |
| 全零遗漏签名 | 684 |
| 按叶列使用数 | 887 |
| 范数帧新增行 | 710 |
| Farkas 证书 | 626 |
| 有理见证 | 3 |

冻结独审核对 21482 次平方类决定，其中正证书 341、负证书 21141，并核对 17 个零值、全部继承支撑分支、Cartesian 签名与全零遗漏、完整普通删除行及二乘二帧。三份有理见证均含非整数计数，仅证明该阶段有理可行。汇总只核对已保存身份、哈希和覆盖字段，没有重新分类或求解。

累积二次域全域为 **28 父，已审 20 父，未查 8 父**。未查项为 **`[23, 80, 263, 282, 296, 586, 778, 1042]`**，仍明确标为 `pending-unexamined`。全域的 `assessment_complete=false` 和 `independent_audit_complete=false`，只对完成范围给出完整结论。本批五父的局部完成不能代替二十八父的全域完成。

二次域阶段累计排除 15 父，阶段保留 `[75, 79, 102, 129, 217]`。其中 source 129 随后由本批独立配对容量证明排除，所以这些已完成项中当前仍在全局存留集的只有 `[75, 79, 102, 217]`。JSON 保留此前阶段字段，另以 `r1_quadratic_latest_classification_status` 和累积覆盖对象给出本批截至时点的分类状态。

## Source 129 的配对容量

[完整证明与数值结果](spectral_quadratic_field_pair_preflight.md) 及其独立理论、数值审计覆盖 source 129 的全部十七个继承联合叶。十六叶已排除，唯一存留叶为 joint leaf 1、field class `[1]`，允许删除类型 `[2, 7, 41, 60]`。

完整计数系统唯一确定 `[50, 5, 3, 1]`，故 type 7 必须出现五次。逐坐标的一维投影符号独立保留。对 type 7 的两个坐标，正半定投影条件导出的容量为至多三；五坐标的全一向量给出未缩放二次型上界 `-15/28`，矛盾。独审核对完整计数、所有投影迹与对角身份、九个局部类型对和二十八个符号情形，并确认完整父谱覆盖。

## Source 235 的零残量配对

[完整证明与数值结果](spectral_number_field_pair_support_extension.md) 及其独审覆盖 source 235 的唯一继承可行叶 `(source, norm class, field class)=(235,9,0)`，包括原支撑 case 2、继承分支 1 和旧奇秩一 joint class 1 的身份。

完整普通删除加帧方程及非负性在允许类型 `[1,9,10,33,82,169,261,338,360,434,519]` 上唯一确定计数 `[10,33,12,0,0,0,0,1,0,2,1]`。type 338 与 type 1 均必须出现，但零残量投影把两者之间的 Seidel 非对角元强制为 2，与其必须属于 `{-1,1}` 矛盾。本批依据完整父谱配对证明计数，先前跨因子限制仅作来源依赖。

## Source 256 的最后高次分支

[最终证明](spectral_number_field_last_high_source256.md) 与[独立数值审计](spectral_number_field_last_high_source256_audit.json) 关闭其唯一旧联合叶。完整计数矩阵为 17 行、22 列，秩 11、仿射维数 11；独审核对全部 253 个类型对、506 份精确 Cauchy 符号证书和 22 个同类型容量。

固定计数行的有理组合给出

\[
n_{33}-n_{182}+n_{522}+n_{550}+n_{1331}=10.
\]

容量为 `n33≤8` 且 `n522,n550,n1331≤1`，先得 `n33≥7`。`P13` 在 type 33 上的对角为零，而 `P11` 在 type 550、1331 上的对角为零；正半定性使各自相应行列为零。因此 33–550、33–1331 两对的两个剩余投影项均为零，分别强制 Seidel 非对角元为 `G33,550=2`、`G33,1331=0`，均不属于 `{-1,1}`，故排除 type 550、1331。计数恒等式左侧于是至多 `8+1=9`，与 10 矛盾。历史 preflight 的 `parent_excluded=false` 和当时尚未独审的标志保持原样；最终计数依据随后冻结的完整证明及独审。

source 256 是 B23 无简单整数根存留中唯一只有高次简单因子的谱。排除后，九个无简单整数根存留全部含简单二次因子。

## Source 676 的完整理论排除

[最终闭合证明](spectral_source676_closure.md) 与[独立终审](spectral_source676_closure_audit.md) 完成特征多项式

\[
(x+5)^{41}(x-14)(x-11)^{13}(x^2-24x+131)^2
\]

的全部权重分支。权重 5 分支由大纤维的加权矩矛盾排除；剩余权重计数为 `(45,14,0)`。完整整数格分析与取向分类强制删除类型 `[0,3,10,14]` 的计数为 `[8,36,9,6]`，进而使 44 个原向量落在至多 16 维空间，但其 Gram 秩至少为 `275/17>16`，矛盾。

此组绑定 preflight、纤维、格分类、闭合证明及各自独审共八份文档。type 14 的十二个向量取向均保留，只归并六种配对排列。全链是独审通过的纯理论证明，没有待执行的数值步骤；JSON 明确设 `numerical_audit_applicable=false`，没有虚构数值审计完成标志。

## 输入与冻结

本批绑定下列完整新证据组共四十九份文件；两份组内 manifest 自身也在哈希清单中。

| 证据组 | 文件数 |
| --- | ---: |
| `remaining_r1` | 18 |
| `source129` | 6 |
| `source235` | 6 |
| `source256` | 11 |
| `source676` | 8 |

输入快照继承 B23 的 2151 项固定输入及两份嵌入普通生产字节，并绑定六十份历史 summary 与新增证据的必要依赖。共检查 **2214** 项输入。完整清单与字节哈希见 [spectral_exclusion_summary_pair_capacity_input.json](spectral_exclusion_summary_pair_capacity_input.json)；数值生产结果、其独审与理论证明各自保持历史字节。

谱编号是固定 1718 多项式列表的一基位置，谱键为原始降幂系数的紧凑 JSON 字节 SHA-256。本程序的默认模式读取冻结快照，仅比较本批重新组合的元数据与已有输出；`--freeze-input` 拒绝覆盖已有本批三份输出。冻结生成与独立汇总审计各仅运行一次，不执行旧数学程序、旧审计、平方类分类、LP 或新搜索。

## 语义与边界

普通删除保留 `admissible_deletion_complete=true`、`deletion_complete=false`：1214 个同余适用谱完成普通删除，504 个同余排除谱没有删除 deck。普通删除待办为 0；本批二次域分类另有 8 父待查，两个范围互不混淆。

本批新证据共选择 17 父，完成 9 父，待查 8 父；完成九父中排除六父，阶段保留三父。六项新排除均为 B23 存留，原始计数与去重计数同为六，所有历史方法的归属保持不变。

source 146 的部分叶限制、条件 K2/K3 几何和后续 B25 证据不进入本批联合。**矩阵存在性仍未解决。** 有理计数或投影帧存留不能替代整数重数、共同符号和 Seidel 矩阵实现；`summary_complete` 只表示这些冻结证据的汇总与范围核对完成。
