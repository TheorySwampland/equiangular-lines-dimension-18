# 配对约束与完整局部证据的冻结谱排除联合

## 结果

本记录固定 **B25** 的完整 1718 谱源，继承最终 B24 的 1688 项排除。新增完整父谱排除 **`[12, 19, 146, 164, 217, 280, 282, 334]`**，共 **8** 项，均属于 B24 的三十个存留谱，互不重叠。因此累计排除 **1696** 谱，剩余 **22 = 16 含简单整数根 + 6 无简单整数根** 谱。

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

完整逐谱系数键、历史证据、当前状态及待办范围见 [spectral_exclusion_summary_pair_extension.json](spectral_exclusion_summary_pair_extension.json)。六十六份历史 summary 文件保持原字节；普通有理谱域的 289/353 简单整数根分类沿已审来源继承。

当前存留 source 为：

`[3, 4, 13, 16, 23, 24, 25, 36, 38, 55, 75, 79, 80, 102, 263, 296, 586, 778, 891, 968, 1042, 1105]`

## 二次域 tail 的完整局部范围

[二次域 tail](spectral_quadratic_field_tail_profile.md) 从 B24 尚未检查的八父中完成 `[80,263,282,23]`。生产与独审核对这四父的全部继承分支、支撑拒绝和联合叶，本阶段排除 source 282，保留 source 80、263、23。

| 冻结证据 | 数量 |
| --- | ---: |
| 完成父谱 | 4 |
| 简单二次因子 | 5 |
| 继承保留分支 | 13 |
| 既有支撑拒绝分支 | 1 |
| 平方类 | 1103 |
| Cartesian 签名 | 6757 |
| 非空联合叶 | 1121 |
| 全零遗漏签名 | 5636 |
| 按叶列使用数 | 1355 |
| 范数帧新增行 | 1293 |
| Farkas 证书 | 1116 |
| 有理见证 | 5 |

独审核对 62909 份保存的平方类决定，其中正证书 439、负证书 62470，并覆盖两个零因子类型。source 282 的两个简单二次因子产生 5808 个 Cartesian 签名，全部进入签名与全零遗漏的覆盖核对。每份证书使用其自身继承分支与联合叶允许域；逐父允许类型并集不代替联合叶域。

五份有理见证分属三个保留父谱，其中三份计数全为整数、两份含非整数计数；五份均通过完整二乘二帧恒等式检查。保留类型逐父并集数为 42，按保留叶带重为 47。整数计数也只满足该阶段必要条件，尚未构造共同符号或 Seidel 矩阵。

累积 R1 二次域全域为 **28 父，已审 24 父，未查 4 父**。未查项 **`[296,586,778,1042]`** 保持 `pending-unexamined`；全域 `assessment_complete=false`、`independent_audit_complete=false`，完成范围的标志为 true。

二次域阶段累计排除 16 父，阶段保留 **`[23, 75, 79, 80, 102, 129, 217, 263]`**。其中 **`[129, 217]`** 已由后续完整证据全局排除。JSON 明确区分阶段保留与全局存留，保存此前的 `r1_quadratic_latest_classification_status`，再写出本批截至时点的对应状态。

## Source 164 的两对容量矛盾

[完整证明](spectral_number_field_pair_support_164_preflight.md) 与[独立数值审计](spectral_number_field_pair_support_164_preflight_audit.json) 覆盖其唯一继承存留叶：norm class 0、number-field class 0、继承分支 0、原支撑 case 1、`spectral_rank_one_odd.json` 的 joint class 0。全部十三个允许类型和十三个原始计数行均保留，系数秩 8、仿射维数 5。

两份原始行乘子证书给出

\[
\begin{aligned}
n_0-2n_{74}-4n_{144}-2n_{181}-2n_{233}-2n_{267}&=10,\\
n_{29}+n_{74}-n_{233}-2n_{267}&=-4.
\end{aligned}
\]

非负性先迫使 `n0≥10`。type 267 的 `P7`、`P11`、`P13` 对角均为零，相应整个投影行列为零，而与必有的 type 0 配对的加权三次核值为零，迫使 Seidel 非对角元为零。因此 `n267=0`，第二个恒等式继而给出 `n233≥4`。

共同三次域切换后，每个实际坐标的 7 特征向量符号仍独立。两个 type 233 坐标若有相同的该符号，其已知谱贡献为 `10/3`，余下正半定投影的对角为 `5/3`，故 Cauchy 条件要求 Seidel 元至少 `5/3>1`。每个符号类至多一个坐标，两个符号类合计容量至多二，与至少四个矛盾。独审仅计算规定的两对 `(267,0)`、`(233,233)`，并核对全部计数与投影前提。

## Source 280 的强制重复类型

[最终闭合证明](spectral_number_field_pair_support_280_preflight_closure.md) 与[独立数值审计](spectral_number_field_pair_support_280_preflight_audit.json) 覆盖其唯一继承存留叶：norm class 7、number-field class 0、继承分支 2、原支撑 case 6、旧奇秩一 joint class 5。完整计数矩阵为 13 行、11 列，秩 7、仿射维数 4。

六个冻结帧行的乘子 `(0,-2,-42,-11,-356,-2625)` 给出 `128 n742=256`，故 type 742 必须出现两次。其加权三次核对角为 4，余下正半定投影在这两个坐标上的对角为 1；两个可能的 Seidel 符号分别给出非对角元 `-5`、`-3`，二阶行列式分别为 `-24`、`-8`，均矛盾。因此同类型容量至多一。

独审核对全部十一类的投影对角、六十六个无序核对与 528 个局部三符号情形。每个实际坐标在 9、15 特征方向的符号均保持独立。生产 JSON 的当时独审待定字段原样保留，最终排除依据随后冻结的完整独审与理论审查。

## Source 12 的二次投影容量

[完整证明](spectral_quadratic_field_no_integer_preflight.md) 与[独立数值审计](spectral_quadratic_field_no_integer_preflight_numeric_audit.json) 覆盖 B22 中的两个继承叶。它们共享继承分支 0、原支撑 case 1 和 rank-two joint class 5；field class `[1]` 的 type `[25]` 叶已排除，field class `[0]` 的唯一存留叶允许 `[0,4,6,10,47]`。

完整七行五列计数系统的秩为五，唯一确定 `[3,36,9,6,5]`。因此 type 47 必须出现五次。在统一的二次域切换后，同类型加权二次投影项恒为 `15/7`；type 47 的 `P9`、`P13` 对角为零。余下正半定投影在五个该类型坐标上的对角为 `20/7`，非对角元至多 `-8/7`，全一向量给出

\[
\mathbf1^{\mathsf T}R\mathbf1
\le 5\cdot\frac{20}{7}+5\cdot4\cdot\left(-\frac{8}{7}\right)
=-\frac{60}{7}<0,
\]

矛盾；同类型整数容量至多三。独审完整核对两个继承叶身份、全部五类、七个计数行、十五个无序二次核对及投影迹。旧不可行叶直接继承其已审状态，没有重放其数学程序。

## Source 19 的重复类型残量容量

[完整证明](spectral_quadratic_field_no_integer_preflight_source19.md)、[独立理论审查](spectral_quadratic_field_no_integer_preflight_source19_theory_audit.md) 与[独立数值审计](spectral_quadratic_field_no_integer_preflight_source19_numeric_audit.json) 覆盖全部三个 B22 域叶及此前支撑拒绝。field class `[1]` 的 type `[8]` 与 field class `[2]` 的 type `[27]` 已经排除；唯一存留叶的身份是继承分支 0、原支撑 case 1、旧 rank-two joint class 0、field class `[0]`，完整允许类型为 `[1,4,10,49,82,107]`。

六个普通计数行加一个二次域有符号范数行的乘子 `(-236,0,0,-38,-2,-27,5)/146`，在全部六列上给出 `[0,0,1,0,0,-3]`，在目标上给出 `−12`。故

\[
n_{10}-3n_{107}=-12,\qquad n_{107}\ge4.
\]

type 107 的 `P9`、`P13` 对角为零，`P11` 对角为 `1/8`。该类型实际坐标上的同一个共轭相容切换使加权二次投影块恒为三。因此正半定残量 `R=14P9+16P11+18P13` 的对角为二，非对角至多负二。若该类型有 `k` 个坐标，则

\[
0\le\mathbf1^{\mathsf T}R\mathbf1\le2k-2k(k-1)=2k(2-k),
\]

迫使 `k≤2`，与至少四个矛盾。该计数下界只用非负性，不需要整数性或唯一计数解。独审重建完整六列七行、全部继承身份、计数乘子与 type 107 投影；较早的两个域叶、支撑拒绝及原投影拒绝结论均由固定已审来源继承。

## Source 146 的十四点秩矛盾

[最终闭合证明](spectral_number_field_pair_support_146_closure.md)、两份独立理论审查与[独立标量审计](spectral_number_field_pair_support_146_closure_numeric_audit.json) 覆盖全部三个旧帧叶。norm class 7 已由旧帧证明排除，norm class 0 已由旧整数计数证明排除；本次关闭 norm class 3、number-field class 0 的最后一个叶，其身份为继承分支 1、原支撑 case 2、旧奇秩一 joint class 1。

该叶的完整允许域为 `[0,2,3,10,12,16,25,29,44,101,110,132]`。继承 B24 的 `u=w=0` 范围后，新的配对 Cauchy 条件与十二列跨因子正交泛函排除任意同号 type-110 配对，强制 `(t,u,v,w)=(2,0,2,0)`，从而唯一确定计数 `[24,10,0,4,0,10,6,2,1,0,2,0]`。旧 B24 六份局部记录及其当时未排除整父的标志全部保持不变。

取十个 type 16、两个 type 29、两个 type 110，共十四点。切换 type 110 后，三次核余项为 `C′−J=(8/7)bbᵀ+(1/2)aaᵀ`，其中 `a` 指示 type 110，`b` 等于 type 29 指示向量加 `a/4`。因此

\[
R=4I-2A=18P'_{13}+16P'_{11}+12P'_7+\frac87bb^{\mathsf T}+\frac12aa^{\mathsf T}\succeq0.
\]

受限投影秩分别至多 6、3、1，加上两个秩一项，得到 `rank R≤12`。每个奇异连通分量的正 Perron 核强制该分量只有 type 16，三点三角形又被三个独立符号的奇数和排除，所以每个奇异分量至少四点。十个 type-16 点至多产生两个奇异分量，因此 `rank R=12`。

十二列 Gram 因子满列秩迫使 `aᵀR⁺b=0`。但 `a` 非零且位于正定分量上，有限分量的逆矩阵逐项非负，而 `b≥a/4≥0`，所以 `aᵀR⁺b≥aᵀR⁺a/4>0`，矛盾。独立数值审计核对所用新标量、计数、分解与秩常数；Perron 核和逆矩阵的结构推理由独立理论审查覆盖，没有构造未知图或伪逆。

## Source 217 的整数计数矛盾

[最终闭合证明](spectral_quadratic_field_pair_support_217_preflight_closure.md) 与[独立数值审计](spectral_quadratic_field_pair_support_217_preflight_audit.json) 覆盖其三个继承分支的全部 179 个联合叶，以及更早的三个支撑拒绝分支。178 叶已经排除，唯一存留叶为继承分支 0、原支撑 case 1、旧奇秩一 joint class 0、joint leaf 4、field class `[4]`。

完整允许类型 `[8,9,20,49,194,211,226,273]` 的八行八列计数系统秩为六，仿射维数二。原来七个普通计数行的整数乘子 `(-13,0,0,1,3,1,3)` 对全部八列的值为 `[0,0,0,0,0,0,16,0]`，对目标的值为 12。因此

\[
16n_{226}=12,\qquad n_{226}=\frac34,
\]

与出现次数必须为整数矛盾。此结论适用于完整计数空间；它没有把旧有理见证的六个正坐标当作全部允许域。source 217 在 R1 二次域范数帧阶段的有理可行结论仍作为历史阶段结果保留，本次整数性证明给出后续全局排除。独审核对原始多项式、完整八列与八行、全部继承身份及整数乘子，不重放旧不可行证书。

## Source 334 的六十阶补边矛盾

[补边证明](spectral_quadratic_field_no_integer_preflight_source334.md)、[独立理论审查](spectral_quadratic_field_no_integer_preflight_source334_theory_audit.md) 与[独立标量审计](spectral_quadratic_field_no_integer_preflight_source334_numeric_audit.json) 覆盖其唯一完整 B22 叶：继承分支 0、原支撑 case 1、旧 rank-two joint class 1、field class `[0]`。全部类型为 `[0,2,3,16]`，没有其他继承叶、支撑拒绝或全零遗漏。

完整六行四列计数系统秩为四，唯一解为 `(n₀,n₂,n₃,n₁₆)=(17,40,2,0)`。在同一个共轭相容的 Seidel 切换后，简单二次因子 `q(x)=x²−21x+94` 的特征向量写作 `a+θb`；三个实际出现的类型都满足 `aⱼ+10bⱼ=1`。type 16 的该值为三，但其计数已经证明为零。因此实际全一向量为 `1=a+10b`，位于二次谱空间，且

\[
\mathbf1^{\mathsf T}\mathbf1=59,\qquad
\mathbf1^{\mathsf T}S\mathbf1=414,\qquad
\mathbf1^{\mathsf T}(xI-S)^{-1}\mathbf1=\frac{59x-825}{x^2-21x+94}.
\]

用该全一向量给实际 59 阶 Seidel 矩阵补边。Schur 补与恒等式 `xq(x)−59x+825=(x+5)(x−11)(x−15)` 强制补边矩阵具有特征多项式

\[
\chi_{\widehat S}(x)=(x+5)^{42}(x-11)^{15}(x-15)^3.
\]

这一精确六十阶谱已经由 [regularization](regularization.md)、[四圈证明](regularization-cycle.md) 及两份独立 [投影审查](regularization-audit.md)、[支撑审查](regularization-support-audit.md) 排除。该条件证明只使用指定六十阶谱及 Seidel 几何，最终得到五坐标上不可能的完美匹配，不依赖任何五十九阶候选过滤，所以本次补边论证没有循环依赖。四份证明均以固定 SHA-256 进入本次证据组；标量审计核对计数、域平方、全一泛函、两个矩、预解式及三次因子恒等式。

## 输入与冻结

本批绑定以下完整证据组，共 **88** 份文件；存在组内 manifest 时，其自身字节也进入固定哈希清单。

| 证据组 | 文件数 |
| --- | ---: |
| `tail_r1` | 18 |
| `source164` | 6 |
| `source280` | 9 |
| `source12` | 12 |
| `source19` | 11 |
| `source146` | 7 |
| `source217` | 10 |
| `source334` | 15 |

输入快照继承最终 B24 的 2214 项固定输入和两份嵌入普通生产字节，绑定六十六份历史 summary、新增完整证据及必要来源依赖。共检查 **2315** 项输入。完整清单见 [spectral_exclusion_summary_pair_extension_input.json](spectral_exclusion_summary_pair_extension_input.json)。所有外部字节都按固定哈希读取，后续同名生产状态不能替换本快照的嵌入历史字节。

谱编号为固定 1718 多项式列表的一基位置；谱键为原始降幂系数紧凑 JSON 字节的 SHA-256。本批生成与独立汇总审计各运行一次，设有包括导入和输出的进程 CPU 上限。汇总只核对保存的元数据、身份、覆盖、哈希和集合，不执行平方类分类、LP、符号枚举或旧数学审核。

## 语义与边界

普通删除保持 `admissible_deletion_complete=true`、`deletion_complete=false`：1214 个同余适用谱完成普通删除，504 个同余排除谱没有删除 deck。普通删除待办为零；R1 二次域分类另有四父未查。

本批新证据选择 **15** 父，完成 **11** 父，待查四父。完成范围中排除 8 父，本次二次域阶段保留三父。新排除的原始计数与去重计数均为 8，全部历史方法的唯一归属不变。

部分叶限制、未闭合的局部几何、条件 K2/K3 结论及未获本批最终准入的后来证据不构成额外父谱排除。MM 理论文档只在完整证明明确依赖时作为前提来源，不单独形成新谱计数。**矩阵存在性仍未解决。** 有理计数和投影帧保留不能替代整数重数、共同符号和 Seidel 矩阵实现；`summary_complete` 仅表示这些冻结证据的联合与范围核对完成。
