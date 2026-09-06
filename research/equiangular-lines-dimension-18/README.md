# 十八维等角线研究

研究目标与权限以 [`ENTRY.md`](ENTRY.md) 为准。本单元已证明：**\(\mathbb R^{18}\) 中不存在 59 条等角线**。结合独立重建的 57 线构造，得到 \(57\le N(18)\le58\)。完整证明入口见 [不存在性证明](output/nonexistence.md)；58 条是否存在仍未决定。

## 当前证据

* 已独立重建并用精确算术验证一个 57 线构造。
* 已自足证明任何 59 线候选的共同角余弦必须为 \(1/5\)，且其 Gram 矩阵秩必须为 18。
* 已用两套独立程序证明所重建的 57 线样本在原 18 维中不可扩展。
* 已证明任意完整六阶 Latin 36 线核心在 18 维中都至多扩展到 57 条线；完整覆盖 12 个 Latin 等价类，并以静态着色证书核验所有残量图上界。
* 已完整独立重建原全局上界 \(N(18)\le59\)，包括 44 个候选的穷尽、39 个证书、四个例外及最后谱的初等排除。本次完整 59 线排除进一步把上界降至 58。
* 一般必要谱条件覆盖整数与非整数谱，完整枚举为 1718 个形式候选；同余、完整普通删除、特征投影及格几何证明现已排除全部 1718 项。逐谱证据及完整范围由 [最终联合审计](work/spectral_exclusion_summary_complete.md) 绑定。
* 最后源 38 的原联合类 0、7 及全部参数分支均已排除。最后的 \(f=0\) 证明构造七维整数 Gram 矩阵，以实际 B 根的重数界和完整 ADE 对偶分析关闭所有秩与正交余量；主稿及两份独立全文审查均通过。

以下局部图成果保留各自路线的范围；其中未单独关闭的分支已经受上述全局不存在性定理排除，不再是本题的缺口。

* 已独立审查并加强并发任务的局部图证明：可选择有 726 至 730 条边、度数为 21 至 30 的连通基点图，其邻接特征值 2 的重数恰为 40；相应的显式偶格向量中至少一个的范数平方至多为 10。
* 已完整排除 730 边图中恰有四个度 24 顶点的条件分支；中心化框架又排除没有度 24 顶点的情形。因此 730 边时度 24 顶点有一至三个；该局部路线未单独关闭其他分支。
* 三个度 24 顶点的分支已构造六个正交根，并进一步排除四圈及两种异常三角形，将异常点限制为 2 或 3 个、共 6 种重数模式。三角形的完整排除链明确包含 ADE 根系分类。另已自足证明 Seidel 特征值 12 不可能出现，所以 59 个规范偶格向量实际张成完整 18 维；尚未证明根子格满秩。
* 双边模式中，高型与中型点总数为三的整个分支已经排除。总数二时，实际根格为 \(D_6\oplus A_3\) 的六个锚点标签也已排除：点数与轴容量迫使二十四个满四面体残量，再由七维 \(E_7\) 对偶范数矛盾闭合。其余五个标签仍未排除。旧整数谱 8 的局部支撑结果现已由一般源 36 的完整排除加强。

## 入口

| 文件 | 用途 |
| --- | --- |
| [`input/README.md`](input/README.md) | 两份版本锁定输入及来源边界 |
| [output/nonexistence.md](output/nonexistence.md) | 59 线不存在性定理、完整证明链与核验入口 |
| [`output/result.md`](output/result.md) | 最终结论及历史研究成果 |
| [work/final_exclusion_dependency_audit.md](work/final_exclusion_dependency_audit.md) | 任意线系到完整谱排除的独立依赖审查 |
| [work/forum-source38-review.md](work/forum-source38-review.md) | 新论坛回复全文归档、另一条完整根格证明及独立评估 |
| [`output/upper-bound.md`](output/upper-bound.md) | \(N(18)\le59\) 的完整独立证明链 |
| [`work/independent-spectral.md`](work/independent-spectral.md) | 自足角度归约、谱矩、强制特征值和等价图模型 |
| [`work/lower-audit.md`](work/lower-audit.md) | 57 线坐标构造、固定格的 57 上界、删线限制 |
| [`work/extension-audit.md`](work/extension-audit.md) | 独立的精确扩展穷举与 36 线核心归约 |
| [`work/latin-core-bound.md`](work/latin-core-bound.md) | 所有六阶 Latin 核心的 57 上界及完整证据链 |
| [`work/latin-classification.md`](work/latin-classification.md) | 9408 个约化 Latin 方的两套独立分类 |
| [`work/core-geometry.md`](work/core-geometry.md) | 三维残量有限化、标准分支证明及静态着色证书 |
| [`work/residual-lattice.md`](work/residual-lattice.md) | 残量覆盖与四个图的独立复核 |
| [`work/integer-spectrum-filter.md`](work/integer-spectrum-filter.md) | 59 线整数谱由 28 个减至 12 个的精确筛选 |
| [`work/spectral-low-multiplicity.md`](work/spectral-low-multiplicity.md) | 三个非整数低重数谱的完整删除与不可能性证书 |
| [`work/spectral_parity_factor_bound.md`](work/spectral_parity_factor_bound.md) | 奇偶因子界、四重 11 子类的完整覆盖及重数至少为 5 |
| [`work/spectral_second_factor_bound.md`](work/spectral_second_factor_bound.md) | 第二辅助不等式将一般剩余因子次数降至 11 |
| [`work/spectral-general-deletion.md`](work/spectral-general-deletion.md) | 对固定早期快照的有界删除筛选及精确证书 |
| [`work/spectral-general-enumeration.md`](work/spectral-general-enumeration.md) | 一般必要谱条件的完整 1718 项枚举与复验命令 |
| [`work/spectral_deletion_resume.md`](work/spectral_deletion_resume.md) | 完整源上的完整适用范围的删除筛选、572 份排除证书及来源迁移审计 |
| [`work/spectral_exclusion_summary.md`](work/spectral_exclusion_summary.md) | 第十四批冻结联合审计，690 项历史存留 |
| [`work/spectral_exclusion_summary_next.md`](work/spectral_exclusion_summary_next.md) | 第十五批 606 项历史存留及部分秩一范围审计 |
| [`work/spectral_exclusion_summary_tail.md`](work/spectral_exclusion_summary_tail.md) | 第十六批完整普通删除及秩一筛选后的 593 项历史存留 |
| [`work/spectral_exclusion_summary_projection.md`](work/spectral_exclusion_summary_projection.md) | 第十七批投影筛选联合审计，577 项历史存留 |
| [`work/spectral_exclusion_summary_resultant.md`](work/spectral_exclusion_summary_resultant.md) | 第十八批高次结式与支撑联合审计，315 项历史存留 |
| [`work/spectral_exclusion_summary_extension.md`](work/spectral_exclusion_summary_extension.md) | 第十九批联合审计，113 项历史存留 |
| [`work/spectral_exclusion_summary_frame.md`](work/spectral_exclusion_summary_frame.md) | 第二十批联合审计，78 项历史存留 |
| [`work/spectral_exclusion_summary_frame_extension.md`](work/spectral_exclusion_summary_frame_extension.md) | 第二十一批联合审计，54 项历史存留 |
| [work/spectral_exclusion_summary_quadratic.md](work/spectral_exclusion_summary_quadratic.md) | 第二十二批联合审计，50 项历史存留 |
| [work/spectral_exclusion_summary_quadratic_extension.md](work/spectral_exclusion_summary_quadratic_extension.md) | 第二十三批联合审计，36 项历史存留 |
| [work/spectral_exclusion_summary_complete.md](work/spectral_exclusion_summary_complete.md) | 最终联合审计，全部 1718 项排除、无存留谱 |
| [work/spectral_integer_source38_f0_root_closure.md](work/spectral_integer_source38_f0_root_closure.md) | 最后参数分支的七维整数根格完整排除 |
| [work/spectral_integer_source38_f0_e_six_hand.md](work/spectral_integer_source38_f0_e_six_hand.md) | 独立旁支：每个十点类必须有六 A、四 E |
| [work/spectral_exclusion_summary_final_integer.md](work/spectral_exclusion_summary_final_integer.md) | 第二十九批历史审计，排除 1717 项、当时仅存 38 |
| [work/spectral_integer_source55_rank_two_projection.md](work/spectral_integer_source55_rank_two_projection.md) | 模七与秩二整数投影格给出完整计数矛盾，排除 55 |
| [work/spectral_integer_source55_branch0_closure.md](work/spectral_integer_source55_branch0_closure.md) | 源 55 联合类 0 的全局同余与实际类型 0 两条独立证明 |
| [work/spectral_integer_source55_common_sign_hand.md](work/spectral_integer_source55_common_sign_hand.md) | 独立旁支：类型 69、322 的共同符号、方向与容量界 |
| [work/spectral_integer_source38_f2_hand.md](work/spectral_integer_source38_f2_hand.md) | 源 38 联合类 7 的整个参数分支 \(f=2\) 排除 |
| [work/spectral_integer_source38_f0_hand.md](work/spectral_integer_source38_f0_hand.md) | \(f=0\) 的历史局部路线：整数投影、环消元与三角容量 |
| [work/spectral_integer_source38_integer11_frame_model.md](work/spectral_integer_source38_integer11_frame_model.md) | 空间 11 的完整整数框架模型，说明这些投影条件本身相容 |
| [work/spectral_exclusion_summary_integral_projection.md](work/spectral_exclusion_summary_integral_projection.md) | 第二十八批历史联合审计，存留 38、55 两项 |
| [work/spectral_integer_source3_rank_seven_projection.md](work/spectral_integer_source3_rank_seven_projection.md) | 完整四型的框架界与整数投影模五界矛盾，排除 3 |
| [work/spectral_quadratic_field_source16_closure.md](work/spectral_quadratic_field_source16_closure.md) | 整数投影的一行平方和与完整计数矛盾，排除 16 |
| [work/spectral_quadratic_field_source23_terminal_closure.md](work/spectral_quadratic_field_source23_terminal_closure.md) | 最后两种计数均违反正交投影容量，排除 23 |
| [work/spectral_integer_source36_closure.md](work/spectral_integer_source36_closure.md) | 三点与四点核心的投影矛盾，排除 36 |
| [work/spectral_quadratic_field_no_integer_source891_geometry.md](work/spectral_quadratic_field_no_integer_source891_geometry.md) | 十八型计数与局部判别式迫出的人数下界矛盾，排除 891 |
| [work/spectral_integer_source38_branch0_hand.md](work/spectral_integer_source38_branch0_hand.md) | 源 38 的完整联合类 0 排除 |
| [work/spectral_integer_source38_hand.md](work/spectral_integer_source38_hand.md) | 源 38 的完整七型计数、五纤维与三参数分支归约 |
| [work/spectral_integer_source55_hand_extension.md](work/spectral_integer_source55_hand_extension.md) | 源 55 的历史重点容量与较弱条件下的共同正交见证 |
| [work/spectral_integer_source55_pair_parity_hand.md](work/spectral_integer_source55_pair_parity_hand.md) | 源 55 联合类 2 的类型 322 容量至多二 |
| [work/spectral_integer_source55_type22_hand.md](work/spectral_integer_source55_type22_hand.md) | 源 55 联合类 0 的类型 22 容量至多十七，排除旧代表计数 |
| [work/spectral_exclusion_summary_projector_geometry.md](work/spectral_exclusion_summary_projector_geometry.md) | 第二十七批历史联合审计，存留 7 项 |
| [work/spectral_integer_source24_hand.md](work/spectral_integer_source24_hand.md) | 完整计数强制两个简单特征向量内积为奇数，排除一般源 24 |
| [work/spectral_quadratic_field_no_integer_preflight_source25.md](work/spectral_quadratic_field_no_integer_preflight_source25.md) | 混合投影分母与两种根格矩矛盾，排除 25 |
| [work/spectral_source75_rank_one_capacity_hand.md](work/spectral_source75_rank_one_capacity_hand.md) | 特征向量绝对值总和过小，排除 75 |
| [work/spectral_quadratic_field_pair_support_80_preflight_closure.md](work/spectral_quadratic_field_pair_support_80_preflight_closure.md) | 三类总数必须为五但共同投影容量至多四，排除 80 |
| [work/spectral_quadratic_field_source102_hand.md](work/spectral_quadratic_field_source102_hand.md) | 完整计数整性与七坐标投影分别给出矛盾，排除 102 |
| [work/spectral_quadratic_field_source263.md](work/spectral_quadratic_field_source263.md) | 完整计数、同型秩界与正交奇偶矛盾，排除 263 |
| [work/spectral_source1042_integrality_hand.md](work/spectral_source1042_integrality_hand.md) | 完整八行计数的奇偶矛盾，排除 1042 |
| [work/spectral_quadratic_field_no_integer_source1105_hand.md](work/spectral_quadratic_field_no_integer_source1105_hand.md) | 二次域本征向量逐行界与完整计数矛盾，排除 1105 |
| [work/spectral_quadratic_field_source23_hand_refinement.md](work/spectral_quadratic_field_source23_hand_refinement.md) | 源 23 的历史受限叶归约，现由终局证明闭合 |
| [work/spectral_integer_source3_preflight.md](work/spectral_integer_source3_preflight.md) | 源 3 的历史唯一计数与秩二投影结构 |
| [work/spectral_quadratic_field_no_integer_source891_hand.md](work/spectral_quadratic_field_no_integer_source891_hand.md) | 源 891 的历史整数计数和独立单行见证 |
| [work/spectral_exclusion_summary_last_quadratic.md](work/spectral_exclusion_summary_last_quadratic.md) | 第二十六批历史联合审计，存留 15 项 |
| [work/spectral_quadratic_field_last_profile.md](work/spectral_quadratic_field_last_profile.md) | 最后四个秩一二次域父谱的完整分类与帧检查，排除 296、586、778 |
| [work/spectral_integer_source4_preflight.md](work/spectral_integer_source4_preflight.md) | 七个零投影坐标的秩矛盾，排除一般谱 4、整数谱 28 |
| [work/spectral_quadratic_field_no_integer_source13.md](work/spectral_quadratic_field_no_integer_source13.md) | 四种完整计数情形的投影矛盾，排除 13 |
| [work/spectral_quadratic_field_pair_support_79_preflight.md](work/spectral_quadratic_field_pair_support_79_preflight.md) | 完整计数与共同符号模四矛盾，排除 79 |
| [work/spectral_quadratic_field_no_integer_source968_preflight_closure.md](work/spectral_quadratic_field_no_integer_source968_preflight_closure.md) | 人数须为三的倍数却严格介于三和六，排除 968 |
| [work/spectral_exclusion_summary_pair_extension.md](work/spectral_exclusion_summary_pair_extension.md) | 第二十五批历史联合审计，存留 22 项 |
| [work/spectral_quadratic_field_tail_profile.md](work/spectral_quadratic_field_tail_profile.md) | 四个二次域父谱的完整平方类与帧审计，排除 282 |
| [work/spectral_quadratic_field_no_integer_preflight.md](work/spectral_quadratic_field_no_integer_preflight.md) | 无简单整数根的源 12，由必需人数与投影容量矛盾排除 |
| [work/spectral_quadratic_field_no_integer_preflight_source19.md](work/spectral_quadratic_field_no_integer_preflight_source19.md) | 源 19 的完整计数要求至少四点，同型投影至多容纳两点 |
| [work/spectral_quadratic_field_no_integer_preflight_source334.md](work/spectral_quadratic_field_no_integer_preflight_source334.md) | 源 334 必扩张为已独立排除的 60 阶 Seidel 谱 |
| [work/spectral_number_field_pair_support_164_preflight.md](work/spectral_number_field_pair_support_164_preflight.md) | 源 164 的计数与两个投影零行条件矛盾 |
| [work/spectral_number_field_pair_support_280_preflight_closure.md](work/spectral_number_field_pair_support_280_preflight_closure.md) | 源 280 的必需人数二超过类型容量一 |
| [work/spectral_quadratic_field_pair_support_217_preflight_closure.md](work/spectral_quadratic_field_pair_support_217_preflight_closure.md) | 源 217 的普通删除计数强迫某类型人数为四分之三 |
| [work/spectral_exclusion_summary_pair_capacity.md](work/spectral_exclusion_summary_pair_capacity.md) | 第二十四批历史联合审计，存留 30 项 |
| [work/spectral_quadratic_field_remaining_profile.md](work/spectral_quadratic_field_remaining_profile.md) | 五个秩一余项的二次域分类与完整帧检查，排除 673、712 |
| [work/spectral_quadratic_field_pair_preflight.md](work/spectral_quadratic_field_pair_preflight.md) | 必需五点违反投影容量三，完整排除 129 |
| [work/spectral_number_field_pair_support_extension.md](work/spectral_number_field_pair_support_extension.md) | 谱投影零行迫使非对角元为二，完整排除 235 |
| [work/spectral_number_field_last_high_source256.md](work/spectral_number_field_last_high_source256.md) | 零行禁对与投影容量矛盾，排除最后一个纯高次候选 256 |
| [work/spectral_number_field_pair_support_146_closure.md](work/spectral_number_field_pair_support_146_closure.md) | 源 146 的十四点正半定秩与逆矩阵正性矛盾，完整排除 |
| [work/spectral_number_field_pair_support_146_preflight.md](work/spectral_number_field_pair_support_146_preflight.md) | 源 146 的历史局部检查，当时保留三个必要计数 |
| [work/spectral_quadratic_field_extension_profile.md](work/spectral_quadratic_field_extension_profile.md) | 十五个秩一父谱的二次域分片，完整排除十三个；该历史阶段另十三个尚未分类 |
| [work/spectral_number_field_pair_support_preflight.md](work/spectral_number_field_pair_support_preflight.md) | 投影两点条件将类型容量限制为二，完整排除候选 120 |
| [work/spectral_number_field_cross_factor.md](work/spectral_number_field_cross_factor.md) | 跨因子正交保留源 120，计数整性仅排除源 146 的一个分支 |
| [work/spectral_number_field_cross_factor_extension.md](work/spectral_number_field_cross_factor_extension.md) | 源 235 的完整非负计数唯一，跨因子正交条件仍通过 |
| [work/spectral_quadratic_field.md](work/spectral_quadratic_field.md) | 十二个二次域父谱的完整细分与帧检查，新增排除三项 |
| [work/spectral_number_field_frame_block_preflight.md](work/spectral_number_field_frame_block_preflight.md) | 两个谱投影的零行迫使非法 Seidel 元，完整排除候选 69 |
| [work/spectral_number_field_frame_symmetry.md](work/spectral_number_field_frame_symmetry.md) | 候选 69 曾通过聚合行对称条件，保留整数见证及其明确边界 |
| [`work/spectral_number_field_projection_frame_extension.md`](work/spectral_number_field_projection_frame_extension.md) | 全部混合次数数域余项的帧条件，24 个新增排除 |
| [`work/spectral_number_field_frame_row.md`](work/spectral_number_field_frame_row.md) | 候选 69 的两类计数均唯一，逐行矛盾排除其中一类 |
| [`work/spectral_number_field_projection_frame.md`](work/spectral_number_field_projection_frame.md) | 共轭投影的完整帧恒等式，14 个新增排除及手算矛盾 |
| [`work/spectral_number_field_squareclass_extension.md`](work/spectral_number_field_squareclass_extension.md) | 50 个混合次数父谱的数域细分，13 个原始排除 |
| [`work/spectral_resultant_extension_support.md`](work/spectral_resultant_extension_support.md) | 同一混合范围的支撑加强，12 个原始排除 |
| [`work/spectral_number_field_pair_mod4_profile.md`](work/spectral_number_field_pair_mod4_profile.md) | 全部 1938 个已存配对均通过模四条件 |
| [`work/spectral_number_field_two_block_profile.md`](work/spectral_number_field_two_block_profile.md) | 尚未执行的二块配对草稿，两个目标已由帧条件排除 |
| [`work/spectral_resultant_squareclass_extension.md`](work/spectral_resultant_squareclass_extension.md) | 完整扩展 246 个谱的旧投影分支，新增排除 196 项 |
| [`work/spectral_number_field_squareclass_screen.md`](work/spectral_number_field_squareclass_screen.md) | 22 个纯高次存留谱的精确数域筛选，再排除 3 项 |
| [`work/spectral_number_field_support.md`](work/spectral_number_field_support.md) | 在数域存留分支上重用支撑条件，再排除 3 项 |
| [`work/spectral_resultant_integer_lattice.md`](work/spectral_resultant_integer_lattice.md) | 24 个范数存留分支均通过整数列格必要条件 |
| [`work/spectral_number_field_pair_order.md`](work/spectral_number_field_pair_order.md) | 1938 个数域配对均通过整数阶与模二条件 |
| [`work/spectral_number_field_pair_mod4.md`](work/spectral_number_field_pair_mod4.md) | 整数阶中的模四配对条件及两个冗余边界 |
| [`work/spectral_resultant_squareclass_screen.md`](work/spectral_resultant_squareclass_screen.md) | 258 个高次父谱的完整联合筛选，新增排除 236 项 |
| [`work/spectral_projection_support.md`](work/spectral_projection_support.md) | 全部 577 谱及旧投影分支的支撑检查，排除 28 项 |
| [`work/spectral_pair_projection.md`](work/spectral_pair_projection.md) | 30 阶主块平方迹矛盾，完整排除源编号 9 |
| [`work/spectral_pair_next.md`](work/spectral_pair_next.md) | 20 阶主块平方迹矛盾，完整排除源编号 7 |
| [`work/spectral_number_field_squareclass.md`](work/spectral_number_field_squareclass.md) | 范数同类进一步分裂的三个精确数域实例 |
| [`work/spectral_low_rank_projection_condition.md`](work/spectral_low_rank_projection_condition.md) | 简单二次因子的整数秩二投影平方类条件 |
| [`work/spectral_low_rank_projection_screen.md`](work/spectral_low_rank_projection_screen.md) | 95 个父谱、99 个投影的完整筛选，新增排除十五项 |
| [`work/spectral_pair_deletion.md`](work/spectral_pair_deletion.md) | 两点余子式相容性及一个非整数谱的必要分块 |
| [`work/spectral_resultant_squareclass.md`](work/spectral_resultant_squareclass.md) | 任意次数简单不可约因子的结式平方类必要条件 |
| [`work/spectral_rank_one_orthogonality.md`](work/spectral_rank_one_orthogonality.md) | 多个简单本征向量的联合模四相容性，暂无父谱新增排除 |
| [`work/spectral_higher_congruence.md`](work/spectral_higher_congruence.md) | 同根模四定理与 504 个新增谱排除 |
| [`work/spectral_integer_configuration.md`](work/spectral_integer_configuration.md) | 348 个非负整数删除配置的精确见证 |
| [`work/spectral_configuration_fast.md`](work/spectral_configuration_fast.md) | 浮点提议、精确验收及自动回退的配置求解器 |
| [`work/spectral_degree_moment.md`](work/spectral_degree_moment.md) | 完整度计数与最大基点平方和筛选，暂无新增父谱排除 |
| [`work/spectral_mod8.md`](work/spectral_mod8.md) | Euler 模八恢复恒等式及形式提升的局限 |
| [`work/spectral_rank_one.md`](work/spectral_rank_one.md) | 秩一投影的联合平方类筛选与三个整数谱排除 |
| [`work/spectral_rank_one_general.md`](work/spectral_rank_one_general.md) | 推广到含非整数根的谱，另排除十四项 |
| [`work/spectral_rank_one_odd.md`](work/spectral_rank_one_odd.md) | 137 个奇根谱的完整平方类检查，另排除十一项 |
| [`work/spectral_rank_one_odd_parity.md`](work/spectral_rank_one_odd_parity.md) | 原始奇根本征向量的偶支撑条件，再排除三项 |
| [`work/spectral_rank_one_extension.md`](work/spectral_rank_one_extension.md) | 新基线的有界扩展，39 个完整谱中新增排除九项 |
| [`work/spectral_rank_one_tail.md`](work/spectral_rank_one_tail.md) | 剩余 75 项的完整秩一检查，新增排除八项 |
| [`work/spectral_rank_one_last.md`](work/spectral_rank_one_last.md) | 最后五项的完整秩一检查，新增排除一项 |
| [`work/spectral-lattice-index.md`](work/spectral-lattice-index.md) | 规范格的奇指数、判别式关系与指定陪集条件 |
| [`work/continuation.md`](work/continuation.md) | 继续研究时的已证结论、剩余障碍及恢复入口 |
| [`work/pillar-route.md`](work/pillar-route.md) | 负团柱数限制及仿射格无范数 1 向量 |
| [`work/forum-8-local-graph.md`](work/forum-8-local-graph.md) | 更强的局部图条件、显式偶格向量及 730 边条件分支 |
| [`work/forum-8-local-graph-audit.md`](work/forum-8-local-graph-audit.md) | 并发局部图结果的独立审查与采纳边界 |
| [`work/local-graph-low-rank.md`](work/local-graph-low-rank.md) | 47 个局部格的完整短向量检查与更强度数表 |
| [`work/spectral_dense_base.md`](work/spectral_dense_base.md) | 完整排除低三阶系数子类，将可选基点边数提高至 726 |
| [`work/local_graph_endpoint_spectrum.md`](work/local_graph_endpoint_spectrum.md) | 730 边、四个度 24 顶点端点的完整谱与删除排除 |
| [`work/local_graph_zero_low.md`](work/local_graph_zero_low.md) | 中心化框架与旧谱证书排除730边、零个度24顶点的分支 |
| [`work/local_graph_one_low.md`](work/local_graph_one_low.md) | 唯一度 24 顶点至少邻九个度 26 顶点；余下三支未决 |
| [`work/local_graph_global.md`](work/local_graph_global.md) | Euler 图的二进制秩与规范向量全部符号和的格条件 |
| [`work/spectral_matrix_transform.md`](work/spectral_matrix_transform.md) | 规范偶格向量满 18 维，以及两个谱变换筛选的冗余证明 |
| [`work/local_graph_three_vertex_frame.md`](work/local_graph_three_vertex_frame.md) | 三个度 24 顶点分支的六根、异常点与初始 13 种必要模式 |
| [`work/local_graph_three_vertex_multiple_frame.md`](work/local_graph_three_vertex_multiple_frame.md) | 多异常点框架的四项新排除及剩余九模式 |
| [`work/local_graph_pair_lattice.md`](work/local_graph_pair_lattice.md) | 280 个两顶点局部格、联合禁型与度类计数界 |
| [`work/local_graph_four_cycle_projection.md`](work/local_graph_four_cycle_projection.md) | 八点核心的完整投影与四圈分支的严格排除 |
| [`work/local_graph_three_projection.md`](work/local_graph_three_projection.md) | 真实根格投影与三个度 26 异常点的三角形排除 |
| [`work/three_triangle_other.md`](work/three_triangle_other.md) | 另一异常三角形的初始归约与八个必要方案 |
| [`work/three_triangle_two_high.md`](work/three_triangle_two_high.md) | 双高型分支全部排除 |
| [`work/three_triangle_four_high.md`](work/three_triangle_four_high.md) | 四高型分支全部排除，关闭整个异常三角形模式 |
| [`work/local_graph_three_double.md`](work/local_graph_three_double.md) | 双边模式的根扩张及 469 个必要计数；整个模式未排除 |
| [`work/local_graph_three_double_k3.md`](work/local_graph_three_double_k3.md) | 三计数分支的十七型完整投影及 248 个必要计数 |
| [`work/local_graph_three_double_k3_axis.md`](work/local_graph_three_double_k3_axis.md) | 根轴数只能为二或三，将该分支缩至 24 个必要计数 |
| [`work/local_graph_three_double_k3_two_axis.md`](work/local_graph_three_double_k3_two_axis.md) | 七维根轨道与对偶范数矛盾，完整排除双边三计数分支 |
| [work/local_graph_three_double_k2_initial.md](work/local_graph_three_double_k2_initial.md) | 双边二计数的十一标签与完整双锚点投影表，保留原始存留状态 |
| [work/local_graph_three_double_k2_short_b.md](work/local_graph_three_double_k2_short_b.md) | 六个秩九标签的短 B 型点均不可出现 |
| [work/local_graph_three_double_k2_axis_preflight.md](work/local_graph_three_double_k2_axis_preflight.md) | 八个半旋量点与两轴迫使 E7 矛盾，完整排除六标签；其余五标签尚存 |
| [work/local_graph_three_double_k2_remaining_preflight.md](work/local_graph_three_double_k2_remaining_preflight.md) | 其余五标签的真实根扩张；179 条旧必要计数仍保留 |
| [work/local_graph_three_double_k2_mm_c8_closure.md](work/local_graph_three_double_k2_mm_c8_closure.md) | 双中型八圈排除，十种辅助图已关闭七种；完整标签尚未排除 |
| [work/local_graph_three_double_k2_mm_c4_d4.md](work/local_graph_three_double_k2_mm_c4_d4.md) | 历史四圈加 D4 排除，此阶段累计关闭六图 |
| [work/local_graph_three_double_k2_mm_affine_d7.md](work/local_graph_three_double_k2_mm_affine_d7.md) | 历史仿射 D7 排除，此阶段累计关闭五图 |
| [work/spectral_source676_preflight.md](work/spectral_source676_preflight.md) | 谱 676 的两种权重计数、四维偶格判别式及主要投影至多三个位置 |
| [work/spectral_source676_fiber.md](work/spectral_source676_fiber.md) | 重复投影的正核与框架能量排除权重五分支 |
| [work/spectral_source676_pair_lattice.md](work/spectral_source676_pair_lattice.md) | 两个主要位置确定完整四维格与剩余删除类型 |
| [work/spectral_source676_closure.md](work/spectral_source676_closure.md) | 四十四点被限制在十六维而违反迹界，完整排除 676 |
| [`work/pillar_four_bound.md`](work/pillar_four_bound.md) | 59 条迫使负团至少四；四负团下单柱总数 14 至 38 |
| [`work/pillar_five_frame.md`](work/pillar_five_frame.md) | 五负团下每个大柱至多十三条的完整证明 |
| [`work/spectral_lattice_code.md`](work/spectral_lattice_code.md) | 整数关系的二元、三元码与短码字根证书 |
| [`work/spectral_lattice_code_bound.md`](work/spectral_lattice_code_bound.md) | 无根且无负六团的码界检查，无新增排除 |
| [`work/spectral_rank_one_graph.md`](work/spectral_rank_one_graph.md) | 两个整数谱的完整权重计数与行条件，暂无新增父谱排除 |
| [`work/spectral_rank_one_graph_general.md`](work/spectral_rank_one_graph_general.md) | 其余七个整数谱的完整权重计数检查，无新增父谱排除 |
| [`work/spectral_rank_one_core_bound.md`](work/spectral_rank_one_core_bound.md) | 整数谱 24 的历史单分支排除，父谱现已由一般源 55 证明闭合 |
| [`work/spectral_rank_one_core_remaining.md`](work/spectral_rank_one_core_remaining.md) | 整数谱 24 其余两类的历史完整计数与必要条件见证 |
| [`work/spectral_rank_one_two_core.md`](work/spectral_rank_one_two_core.md) | 三维谱投影排除整数谱 12 的全部三个联合平方类 |
| [`work/spectral_rank_two_integer_eight.md`](work/spectral_rank_two_integer_eight.md) | 整数谱 8 的历史顶投影与计数，父谱现已由一般源 36 证明闭合 |
| [`work/spectral_rank_two_eight_row.md`](work/spectral_rank_two_eight_row.md) | 整数谱 8 的历史三共同邻点分支排除 |
| [`work/spectral_rank_two_eight_remaining.md`](work/spectral_rank_two_eight_remaining.md) | 整数谱 8 的历史零共同邻点分支排除 |
| [`work/spectral_resultant_squareclass_profile.md`](work/spectral_resultant_squareclass_profile.md) | 577 个存留谱的 958 个简单因子统计及三个高次例子 |
| [`work/constructive_search.md`](work/constructive_search.md) | 18 次数值构造实验及可恢复状态，未得近似候选 |
| [`work/spectral_local_deletion.md`](work/spectral_local_deletion.md) | 已有删除列表中局部边数与整数格筛选的冗余机制 |

## 批次

2026-09-06 第一批建立可复验基线：精确坐标、角度归约、固定格上界、两套扩展检查及全部输出证书。并行推进的上界审计、整数谱筛选、负团约束和三维残量分类在复核后分别纳入后续批次。

同日第二批完成所有六阶 Latin 核心的 57 上界。关键步骤是穷尽全部核心投影、用精确等距证书合并两个额外投影类，并把三维残量分类后的图上界转为可逐项检查的独立集着色证书。直接团搜索的一次超时保留为失败尝试；最终证明不依赖该搜索完成，也不依赖 C++ 求解器。

同日第三批完整重建输入上界。缺失的计算输入均在本地重新生成；最后一个 60 阶谱另有五点完美匹配矛盾的初等证明。59 线整数谱筛选和柱分解约束也通过独立复核，仍未排除一般 59 线系统。

同日第四批建立一般非整数谱的因子次数界和模四条件，独立审查精确枚举的覆盖及断点恢复，并完成特征值 11 重数至多 3 的全部排除。全局枚举仍为部分结果；检查点保存了剩余 51 个分块，后续无需重跑已经结束的分支。

同日第五批把特征值 11 的必要重数提高至至少 5，把剩余因子的次数上界从 13 降至 11，并加入经独立审查的矩条件、完整模四补全和整数评价筛选。固定早期快照中的 235 个谱另经精确删除筛选，排除 74 个；完整一般谱搜索及矩阵实现性仍未闭合。最新计算状态与恢复方法见继续研究入口。

同日第六批保留并独立审查远端并发提交的 AI Forum Issue 8 局部图结果，将更强的度数、边数、邻接重数与偶格条件纳入正式结论。730 边时的五类归约保留其明确前提，没有据此断言一般候选已被排除。

同日第七批完整关闭上述四顶点端点：五类零和迫出小谱子类，独立八次枚举只留下三个同余候选，全部由精确删除证书排除。另一个完整子类排除把可选基点的边数提高至 726；47 个局部格的独立短向量搜索加强了度数表。新增的全局格条件仍是必要条件；局部边数和整数格对已有删除列表没有新增排除，其冗余机制和完整检查结果均已记录。

同日第八批完成一般必要谱条件的全部 377 个分块，得到 1718 个形式多项式。认证区间优化与原精确算法经过对照，全部输出另经有理 Sturm 和同余核验；完成文件前沿为空。删除计算扩展及来源迁移也已独立审计，目前完成 491 项、严格排除 143 项；输入枚举已完整，删除筛选仍未完成。

同日第九批加强规范格与三个最低度顶点分支：直接整系数评价排除特征值 12，证明规范偶格向量满 18 维；五类残量框架的四个负行列式证书排除单个异常点，并进一步缩小异常重数列表。两种矩阵谱变换在全部 1718 项上没有新增排除，其解析冗余原因及局部根格的可行反模型均已保留。

同日第十批将模四条件加强为同一个平方根，完整筛除另外 504 个谱；删除扩展累计完成 594 项、排除 195 项，两组排除互不重叠。另保存 348 份非负整数删除配置、规范格奇指数公式及认证区间删除原型。存在性仍未判断，剩余 1019 项包括 399 项有理存留和 620 项尚待删除检查。

同日第十一批完整核验 280 个两顶点局部格，给出九项新联合禁型及度类计数界；三个最低度顶点分支另排除四种完整异常集合，剩余九种模式。四点四圈模式的有限矩检查仍有存留，三点路径只完成部分检查；它们均没有被误记为不存在性证明。

同日第十二批将同根同余跳过、认证区间枚举及精确验收的快速配置求解接入删除续算。旧 594 份记录逐字保留，尚需删除检查为 620 项；跳过的 504 项单独标为同余排除。完整度计数及最大基点平方和检查没有新增父谱排除；Euler 模八恢复条件也没有新增排除，二者的证明、证书与适用边界均已归档。

同日第十三批使用已审加速器续算 300 秒，新增完成 331 项、取得 154 份普通删除排除证书；累计 925 项完成，尚有 289 项适用谱待枚举。简单特征值的整数秩一投影另给出三个全整数谱与十四个含非整数根的谱排除，使整数谱由 12 个降至 9 个；合并后 848 项形式谱仍未排除。

同日第十四批再完成 199 项普通删除检查、新增 144 份排除证书，累计 1124 项完成，剩余 90 项。奇根平方类与原始向量支撑条件另排除十四谱；联合审计按完整系数及冻结证书来源核对，确认总共排除 1028 项、尚余 690 项。结构方向严格排除三顶点局部图的四圈异常分支，并归档四负团、五负团的加强界，以及关系码和本征向量行条件的准确适用边界。

同日第十五批再完成 86 项普通删除检查，新增 75 份排除证书；累计 1210 项完成，只余四个十一根谱待计算。秩一扩展在限定片段内完成 39 个谱，新增排除九项，选定范围另有 16 项未处理；联合审计确认剩余 606 项。局部几何关闭三个度 26 异常点的三角形，其余整数谱的权重计数和直接数值构造实验则保留为没有新增全谱排除的完整记录。

同日第十六批完整排除最后四个普通删除候选，全部 1214 项适用谱均已结束。秩一检查另完成尾部 75 项及最终五项，新增九个排除；全部 289 个含简单整数根的普通存留谱均已覆盖，联合审计确认仍有 593 项未排除。三点高权重核心排除整数谱 24 的一个联合类；另一异常三角形缩至八个标记方案、五个对称轨道，二者均未被误记为整个父谱或模式的排除。

所有计算在本地进行。未联网搜索研究文献；AI Forum 的使用遵循 Owner 明确授予的例外及论坛规则。研究文件只在本单元内新增或更新，不修改仓库的权限或人类评价文件。

同日第十七批以三维投影几何完整排除一个整数谱，并完整筛选 95 个含简单二次因子的父谱，新增十五项排除，联合存留降至 577 项。局部图方面完整关闭零个度 24 顶点的分支及另一异常三角形，三顶点分支剩六种模式；同时归档共同删点、多个本征向量正交及一般结式平方类条件，保留尚未闭合的适用边界。

同日第十八批完整筛选 258 个仅有简单高次因子的谱，新增 236 个排除；全部 577 谱的支撑检查另给 28 个排除，去重后本批共新增 262 项，统一存留 315 项。局部几何继续收紧一个度 24 顶点的分支、三异常双边模式及整数谱 8 的共同邻点数，均明确保留未闭合部分。论坛 Issue 8 已恢复可读，原有局部图评论与先前已审查输入一致。

同日第十九批把高次范数条件加入全部旧低秩投影分支，完整处理 246 个混合次数谱并排除 196 个；纯高次数域与支撑条件另排除六个，统一存留降至 113 项。根轴论证同时把双边模式的三计数分支缩至 24 项，整数谱 8 的共同负邻点数进一步限于一或二；两者仍未整体排除。

同日第二十批在 50 个混合次数谱上完成真实数域细分和支撑加强，分别给出 13 与 12 个父谱排除，其中四个重复。新的数域迹型帧恒等式完整处理原纯高次范围的 19 个存留谱，排除 17 个，其中三个已被历史支撑条件排除。三组去重后新增 35 项，统一存留为 78 项。全部数学证书独立核验；1938 个模四配对通过、未执行的二块草稿及其适用边界也已归档。

同日第二十一批将帧条件推广到全部 37 个混合次数数域余项的 44 个替代分支，精确排除 30 个父谱，其中六个属于历史重复，统一存留降至 54 项。候选 69 的两类完整计数空间均为零维，整数行和矛盾排除其中一类。局部几何以四十八个有符号极小权迫使七维 \(E_7\) 根格，再用必需残量的对偶范数矛盾排除整个双边三计数分支；证明包含 ADE 分类并经过两份独立复核。原问题仍未解决。

同日第二十二批完成十二个二次域父谱的精确平方类及共轭帧检查，新增排除源 27、259、1190；另由候选 69 的两个谱投影零行推出非法的零 Seidel 元，关闭其最后分支。联合审计固定累计排除 1668 项、存留 50 项。聚合行对称条件的无排除结果原样归档，并完成双边二计数十一种实际锚点标签的 396 个单点投影检查；该局部几何分支仍未排除。

同日第二十三批在十五个秩一父谱上完成二次域分类及完整共轭帧检查，568 个联合叶的 566 份 Farkas 证书与两份有理见证全部通过独审，新增排除十三个谱。候选 120 的投影正半定性又要求四个必需顶点两两有相反符号，给出第十四个新增排除；联合存留为 36 项。局部双边二计数分支以纯理论完整排除六个秩九标签，另五标签尚存。跨因子条件的无父谱排除结果及谱 676 的联合格结构一并归档，原问题仍未解决。

同日第二十四批完整处理五个秩一二次域余项，以 626 份完整帧 Farkas 证书及三份有理见证新增排除 673、712；投影零行与容量短证明另排除 129、235、256。谱 676 的重复投影、四维格基与框架能量形成完整解析排除链，最终得到四十四点的十六维秩矛盾。六项新增互不重叠，联合存留降至 30 项；没有简单整数根的九项均含简单二次因子。源 146 与局部双边二计数剩余标签的部分结构加强一并归档，原问题仍未解决。

同日第二十五批新增八项互不重叠的完整排除：12、19、146、164、217、280、282、334，联合存留降至 22 项。新增四个二次域父谱的 1121 叶均有精确帧证书，完整排除 282；其余短证明分别使用人数整性、投影零行与容量、正半定秩和逆矩阵正性。源 334 强迫一个第六十坐标，其扩张谱被此前独立的解析上界链排除，没有循环依赖。局部双中型图另完整排除有限 E8、D8、A8 与仿射 E7、D7，尚有五图和四个共线双高型标签。原问题仍未解决。

同日第二十六批完成最后四个秩一二次域父谱的全部平方类与完整帧检查，2008 叶的证书排除 296、586、778，1042 保留一个分数见证。七点零投影秩界、投影几何与计数整性另排除 4、13、79、968，联合存留降至 15 项。全部 28 个适用秩一二次域父谱均已分类，但剩余形式谱的矩阵实现性仍未解决。

同批的双中型分支进一步排除辅助图 C4+D4：四个实际树点之和补出正交根，随后实际自由根与尾部容量把低型总数限制为二十或二十二，小于必需二十四。尚有四图，双中型三十五条与五个标签合计一百七十九条旧必要计数保持不变。

同日第二十七批以完整计数、实际特征向量、投影容量和根格矩条件排除 24、25、75、80、102、263、1042、1105 八个父谱，联合存留降至七项。每项均经过完整范围核对与独立审查；源 3、23、891 的未闭合加强另行记录。双中型八圈也被完整排除，十种必要图余 C4+A4、C6+A2、2C4，整个标签和一般 59 线问题仍未解决。

第二十八批以整数投影、完整计数和格判别式排除五谱，第二十九批的源 55 秩二格证明又排除一谱。第三十批以源 38 的七维整数根格关闭最后原分支，完整 1718 项全部排除，得到 \(57\le N(18)\le58\)。最终定理、独立依赖审查及逐谱证据已汇合；局部路线的历史存留和必要条件模型保留原始范围。
