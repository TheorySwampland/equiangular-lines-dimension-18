# 当前研究结果

截至 2026-09-07，本单元已证明：**\(\mathbb R^{18}\) 中不存在 59 条等角线**。完整一般必要谱的 1718 项全部排除，最后一个整数谱的所有原始分支也已闭合。结合独立重建的 57 线构造，得到

\[
57\le N(18)\le58.
\]

完整定理、证明依赖和核验入口见 [不存在性证明](nonexistence.md)。这解决了本单元关于 59 条线的研究问题；58 条是否存在仍未决定。下文同时保留各条历史路线的独立成果与适用边界。

## 已确立的结果

1. **精确下界。** [`lower_certificate.json`](../work/lower_certificate.json) 的 57 行整数矩阵 \(W\) 满足 \(\operatorname{rank}W=18\)，且 \(WW^{\mathsf T}/72\) 的对角元为 5、非对角元为 \(\pm1\)。所以这些行确实给出 57 条等角线，独立确立 \(N(18)\ge57\)。构造及证明见 [`lower-audit.md`](../work/lower-audit.md)。

2. **59 线的必要条件。** 任一 59 线候选的角余弦为 \(1/5\)，对应 Seidel 矩阵 \(S\) 满足 \(S+5I\succeq0\)、秩 18，且 \(-5\) 的重数恰为 41、11 的重数至少为 5。其余 18 个特征值的和为 205、平方和为 2397。基本归约见 [`independent-spectral.md`](../work/independent-spectral.md)。重数加强允许非整数特征值：先以 [`低重数删除证书`](../work/spectral-low-multiplicity.md) 排除重数至多 3，再用 [`奇偶因子界`](../work/spectral_parity_factor_bound.md) 完整归约四重 11 子类，并由 [`九项删除列表`](../work/spectral-general-deletion.md) 排除其唯一候选。

3. **样本极大性。** 对这份 57 线样本的两套独立精确枚举一致：固定首符号后的 \(2^{17}\) 个基底内积剖面中，只有 18 个与全部旧线兼容，投影长度平方全部为 4，没有长度平方为 5 的投影。因此不能在其原 18 维中添加一条线。完整说明与输出见 [`extension-audit.md`](../work/extension-audit.md)。

4. **固定格的上界。** 对输入论文指定的 \(A_5^3\oplus A_1^4\) 积分超格，仿射等角集的最大基数为 \(36+7+7+7=57\)。这里已经重建陪集筛选和 Pasch 分量上界 7 的解析证明。尚无定理说明任意 59 线候选必须落在这个固定格中。

5. **所有六阶 Latin 核心的上界。** 对任意六阶 Latin 方 \(L\)，其 36 条核心线 \(\mathbb R\sqrt2(a_i,a_j,a_{L_{ij}})\) 在 18 维中都至多扩展到 57 条，其中 \(a_i=\mathbf1/6-e_i\)。全部 9408 个约化方已完整分为 12 个等价类；各类投影均被穷尽，两个有额外投影的类别通过显式 Gram 等距归约到同一个系统。最终残量图上界使用静态着色证书，经过另一套程序独立核验。完整定理与复现入口见 [`latin-core-bound.md`](../work/latin-core-bound.md)。

6. **原全局上界的独立重建。** 已完整证明 \(N(18)\le59\)：精确枚举全部 44 个 60 阶候选，重建一次及二次删除数据并排除 39 个表格谱和四个例外，最后一个谱以初等正交投影与五点匹配矛盾排除。完整证明链见 [`upper-bound.md`](upper-bound.md)。下述完整 59 线排除进一步将上界加强为 58。

7. **全部整数谱的排除。** 全部 28 个整数谱候选中，父矩阵同余与删除证书先排除 16 个，见 [`integer-spectrum-filter.md`](../work/integer-spectrum-filter.md)。简单特征值的 [`秩一平方类筛选`](../work/spectral_rank_one.md) 再排除其中三个；[三维特征投影](../work/spectral_rank_one_two_core.md) 又以完整三个联合平方类的正交矛盾排除整数谱 12（一般谱 689），[谱投影支撑检查](../work/spectral_projection_support.md) 又排除整数谱 6、18；[七点零投影秩矛盾](../work/spectral_integer_source4_preflight.md)排除整数谱 28（一般谱 4），[奇整数内积证明](../work/spectral_integer_source24_hand.md)再排除整数谱 27（一般谱 24）。此前的[整数投影模五矛盾](../work/spectral_integer_source3_rank_seven_projection.md)与[核心投影证明](../work/spectral_integer_source36_closure.md)又完整排除一般源 3、36。[秩二整数投影格证明](../work/spectral_integer_source55_rank_two_projection.md)排除一般源 55（整数谱 24）；最后一般源 38（整数谱 14）由下述完整分支证明排除。若假设候选含负六团，十柱还满足 \(\sum n_i=53\)、\(\sum n_i^2\le345\)，至少九柱非空；其仿射整数格不能含范数平方为 1 的向量，见 [`pillar-route.md`](../work/pillar-route.md) 及独立审查，这项条件不作为完整根格排除的额外前提。

8. **完整一般谱排除。** 一般必要谱条件完整枚举为 **1718 个形式多项式**，现已**全部排除，存留数为零**。这同时覆盖整数与非整数谱。统一编号、每项的证明来源、原始分支范围与重叠去重见 [最终联合审计](../work/spectral_exclusion_summary_complete.md)；任意线系进入该范围及全部排除的衔接见 [全局依赖独审](../work/final_exclusion_dependency_audit.md)。

    置 \(F(t)=q(2t+11)/(2^{17}t)\)，其中 \(\chi_S(x)=(x+5)^{41}q(x)\)。已证 \(F=2t^{17}-7t^{16}-4t^{15}+\cdots\) 为全实根整数多项式，满足模四与 Euler 必要条件；去除 \(0,\pm1\) 后的因子次数至多为 11。全部枚举分块已经结束，前沿为空，输出逐项通过独立有理 Sturm 和同余核验，见 [完整枚举证明](../work/spectral-general-enumeration.md)。完整源永久保持 1718 项，后续排除另行保存。

    [同根模四条件](../work/spectral_higher_congruence.md) 排除 504 项；其余 1214 项的 [普通删除检查](../work/spectral_deletion_resume.md) 已全部完成，排除 572 项，留下 642 项有理可行记录。全部 289 个含简单整数根者的秩一筛选及原始向量支撑条件另排除 49 项；[三维几何](../work/spectral_rank_one_two_core.md) 与 [完整秩二筛选](../work/spectral_low_rank_projection_screen.md) 再排除十六项。上述阶段的完整证据链固定于 [第十七批汇总](../work/spectral_exclusion_summary_projection.md)，当时存留 577 项。

    [一般结式平方类筛选](../work/spectral_resultant_squareclass_screen.md) 完整检查其中 258 个只有简单高次因子的父谱、271 个因子、224695 个精确结式，新增排除 236 项。全部 1867 个联合分支均有完整证书或有理见证，并独立核验省略分支的覆盖。另一 [谱投影支撑检查](../work/spectral_projection_support.md) 完整检查 577 谱的 1910 个因子及全部旧秩一、秩二分支，排除 28 个父谱，其中两项与结式排除重叠。[第十八批汇总](../work/spectral_exclusion_summary_resultant.md) 因此固定新增 262 项排除及 315 项历史存留。源编号 [9](../work/spectral_pair_projection.md) 和 [7](../work/spectral_pair_next.md) 另有独立短证明，但都已在这 28 项中，不重复计数。

    第十九批的 [旧投影分支扩展](../work/spectral_resultant_squareclass_extension.md) 完整处理 246 个同时具有简单低次及高次因子的谱。434 个未被旧支撑条件拒绝的投影分支分别加入全部 247 个高次因子的范数条件；236803 个结式及全部新分支覆盖经过独审，2553 份 Farkas 证书与 63 份有理见证再排除 196 个父谱。另一条路线对前述 22 个纯高次存留谱作 [真实数域平方类筛选](../work/spectral_number_field_squareclass_screen.md)，以有理平方根和有限域非平方证书细分所有旧分支，排除 266、324、1191；在留下的 19 谱上重新施加 [投影支撑条件](../work/spectral_number_field_support.md)，又排除 82、447、510。三组排除互不重叠，该批新增 202 项，得到 113 项历史存留。

    第二十批在其中 50 个混合次数范数存留谱上完成 [数域细分](../work/spectral_number_field_squareclass_extension.md) 与 [支撑加强](../work/spectral_resultant_extension_support.md)，分别排除 13 与 12 个父谱，其中四个重复。新证明的 [完整投影帧恒等式](../work/spectral_number_field_projection_frame.md) 则把共轭特征向量的正交性转成删除计数的有理矩阵等式，完整排除原纯高次范围 19 个父谱中的 17 个，其中三个为历史重复，余下 69 与 256。源 126 另有可手算的二次式矛盾：全部允许类型使其为零，帧恒等式却要求总和为 5。三组证据去重后新增 35 项，得到该批 78 项历史存留；无简单整数根的 19 项分为两个纯高次谱和 17 个含简单二次因子的谱。另有 [1938 对模四核查](../work/spectral_number_field_pair_mod4_profile.md)，全部通过，没有新增排除。

    第二十一批的 [混合次数帧扩展](../work/spectral_number_field_projection_frame_extension.md) 完整核验 37 个数域余项、44 个替代分支，给出 36 份 Farkas 证书和八份有理见证，排除 30 个父谱。六个属于历史重复，因此该批新增 24 个，固定累计排除 1664 个和 54 个历史存留。混合高次范围共同存留 120、146、164、235、280；纯高次范围仍为 69、256，无简单整数根的其余十二项含简单二次因子。候选 69 的 [数域本征向量逐行检查](../work/spectral_number_field_frame_row.md) 证明其两类完整计数都唯一，并以必需行的带符号行和超出类型人数排除第二类；第一类仍有 88 个完整行和模式，尚未构造共同对称矩阵。

    第二十二批的 [二次域细分](../work/spectral_quadratic_field.md) 完整处理十二个无简单整数根的二次域父谱，覆盖十三个简单因子、二十五个联合分支及 122 个允许列，独立核验十六份 Farkas 证书和九份有理见证，新增排除源 27、259、1190。源 27 的计数方程直接给出非负量等于负数的短证书。候选 69 虽通过 [聚合行对称检查](../work/spectral_number_field_frame_symmetry.md)，其最后分支仍被 [谱投影零行证明](../work/spectral_number_field_frame_block_preflight.md) 排除：必需的类型 49 与 15 分别在 11 与 13 特征投影上给出零行，它们的三次因子贡献也为零，迫使非对角 Seidel 元为零。结合先前另一分支的逐行矛盾，该父谱完整排除。四项新增互不重叠，当前存留 50 项；无简单整数根的十项为高次谱 256 与九个二次域谱。

    第二十三批的 [秩一二次域扩展](../work/spectral_quadratic_field_extension_profile.md) 分三片完整处理十五个父谱，逐项认证 11162 次平方比较、568 个联合叶、566 份完整 Farkas 证书和两份有理见证，新增排除十三个谱；102 与 129 仍有必要条件见证，适用范围另有十三个父谱尚未分类。源 120 虽通过 [跨因子正交](../work/spectral_number_field_cross_factor.md)，其唯一删除计数仍被 [投影容量证明](../work/spectral_number_field_pair_support_preflight.md) 排除：类型 71 必出现四次，而任意两点必须在简单特征值 13 的本征向量中取相反符号，因此至多出现两次。该短证明的完整输入、计数唯一性及全部局部配对通过独立核验。十四项新增互不重叠，统一存留降至 36 项。跨因子检查还排除 146 的一个分支，但该父谱的另一分支尚存；[源 235 的计数与符号和](../work/spectral_number_field_cross_factor_extension.md) 也仍满足所检条件，均不计入新增父谱排除。

    第二十四批的 [二次域余项检查](../work/spectral_quadratic_field_remaining_profile.md) 完整处理五个父谱，认证 21482 次平方比较、1313 个联合类身份及 629 个未被零因子条件省略的叶，626 份完整帧 Farkas 证书与三份有理见证全部通过独审，新增排除 673、712。源 [129](../work/spectral_quadratic_field_pair_preflight.md) 的完整计数要求五个同类型顶点，而正半定投影只容许三个；源 [235](../work/spectral_number_field_pair_support_extension.md) 的必需类型之间，投影零行迫使非对角 Seidel 元等于二；源 [256](../work/spectral_number_field_last_high_source256.md) 则由零行禁对及人数上界得到十不大于九的矛盾。另有源 [676 的完整格证明](../work/spectral_source676_closure.md)，由四十四点的十六维秩矛盾关闭全部分支。六项新增互不重叠，该批存留 30 项；原纯高次范围已全部排除，无简单整数根的九项均含简单二次因子。[源 146 的进一步投影限制](../work/spectral_number_field_pair_support_146_preflight.md) 当时只将尚存分支缩至三个必要整数计数。

    第二十五批的 [二次域尾部检查](../work/spectral_quadratic_field_tail_profile.md) 完整处理四个父谱，认证 62909 次平方比较、6757 个联合类身份及 1121 个未被零因子条件省略的叶；1116 份完整 Farkas 证书与五份有理见证通过独审，完整排除 282。源 [12](../work/spectral_quadratic_field_no_integer_preflight.md)、[19](../work/spectral_quadratic_field_no_integer_preflight_source19.md)、[164](../work/spectral_number_field_pair_support_164_preflight.md)、[280](../work/spectral_number_field_pair_support_280_preflight_closure.md) 的完整计数与投影容量或零行条件矛盾，源 [217](../work/spectral_quadratic_field_pair_support_217_preflight_closure.md) 则强迫某类型人数为四分之三。源 [146 的终局证明](../work/spectral_number_field_pair_support_146_closure.md) 在十四点子集上结合正半定秩、正核与逆矩阵正性关闭最后计数；源 [334](../work/spectral_quadratic_field_no_integer_preflight_source334.md) 必可增加一个全一边框坐标，得到已经独立排除的 60 阶谱，其依赖不经过一般 59 谱筛选。八项新增互不重叠，该批存留 22 项；已无简单三次或更高次因子，无简单整数根的六项为 13、16、25、891、968、1105。所有新父谱排除均有完整范围检查与独立审查。

    第二十六批的[最后四谱检查](../work/spectral_quadratic_field_last_profile.md)完成 296、586、778、1042 的全部二次域分类和帧条件：205446 个平方比较、22227 个联合类身份及 2008 个非全零叶全部通过独审。2007 份 Farkas 证书完整排除前三谱，1042 当时仅保留一个完整八行十六列的分数见证。源 [4](../work/spectral_integer_source4_preflight.md) 的七个零投影坐标违反秩界，源 [13](../work/spectral_quadratic_field_no_integer_source13.md) 的四种完整计数均有投影矛盾，源 [79](../work/spectral_quadratic_field_pair_support_79_preflight.md) 的共同符号与模四条件矛盾，源 [968](../work/spectral_quadratic_field_no_integer_source968_preflight_closure.md) 的人数必须为三的倍数却严格介于三和六。七项新增互不重叠，该批存留 15 项。全部 28 个适用秩一二次域父谱均已分类；分类完整不等于矩阵实现性问题已解决。

    第二十七批新增八项完整排除。源 [24](../work/spectral_integer_source24_hand.md) 的完整计数使两个简单特征向量的内积成为四十五个奇数之和，与正交性矛盾；源 [75](../work/spectral_source75_rank_one_capacity_hand.md) 的计数迫使特征向量绝对值总和至多 44，却必须有幅度为 3 的坐标，行方程要求 \(45\le41\)。源 [102](../work/spectral_quadratic_field_source102_hand.md) 与 [1042](../work/spectral_source1042_integrality_hand.md) 的完整计数均有奇偶矛盾，另各有简单特征投影支持过小的独立排除。源 [80](../work/spectral_quadratic_field_pair_support_80_preflight_closure.md) 的三类人数之和必须为五，但共同投影容量至多为四；源 [263](../work/spectral_quadratic_field_source263.md) 由完整计数、同类型秩界及最后计数的正交奇偶矛盾排除。源 [1105](../work/spectral_quadratic_field_no_integer_source1105_hand.md) 的二次域本征向量逐行界与非负计数矛盾；源 [25](../work/spectral_quadratic_field_no_integer_preflight_source25.md) 先以投影分母排除混合邻接，再以两种穷尽根格的矩条件关闭最后计数。每项均保留完整允许域、上游分支覆盖和独立审查，八项互不重叠，联合存留降至七项。无简单整数根的余项是 16、891；含简单整数根的非整数谱只剩 23；全整数余项为 3、36、38、55。

    第二十八批新增五项完整排除。[源 3](../work/spectral_integer_source3_rank_seven_projection.md) 的完整四型计数使一类人数小于二十九，整数谱投影的模五约束却要求至少三十。[源 16](../work/spectral_quadratic_field_source16_closure.md) 先由秩二整数投影确定完整剩余类型，再由另一整数投影的一行平方和迫使整数参数等于 \(3/2\)。[源 23](../work/spectral_quadratic_field_source23_terminal_closure.md) 的最后两种计数分别违反十二点的投影容量十和至少四点的投影容量二。[源 36](../work/spectral_integer_source36_closure.md) 的完整五个必要计数均被三点或四点核心的正交投影矛盾排除。[源 891](../work/spectral_quadratic_field_no_integer_source891_geometry.md) 的十八型计数要求类型 15 至多出现三次，整数投影与素数五处的判别式关系却要求至少六次。每项覆盖完整继承域及旧分支，主证明与独立审查均经全文核对；本批所有新数学推导均为手算。五项互不重叠，联合存留由七项降至两个整数谱。

    第二十九批的[秩二整数投影证明](../work/spectral_integer_source55_rank_two_projection.md)完整排除源 55。其联合类 0 由模七同余迫出五十九个非零奇坐标，其平方范数却只允许五十一项；联合类 2 的完整十三型域生成秩二整数格，要求范数十八的坐标至少有十个，而同一全局同余与完整普通计数要求至多六个。结合上游已审分支覆盖，整个父谱排除，联合存留降至一项。另保留[联合类 0 的双重证明](../work/spectral_integer_source55_branch0_closure.md)；旧重点容量及较弱条件下的共同正交见证保持其历史范围。

    另保存经全文独审的[源 55 公共符号旁支](../work/spectral_integer_source55_common_sign_hand.md)：类型 69、322 的实际坐标在简单 7 特征向量中同号，9 投影至多使用两个方向，类型 69 总数至多六。这是独立的必要条件成果，不承担源 55 的完整排除，也不增加最终排除数。

    第三十批完整排除最后的源 38。其[联合类 0](../work/spectral_integer_source38_branch0_hand.md)已在完整十三型域上排除；[联合类 7](../work/spectral_integer_source38_hand.md)的完整七型计数为 \((18+f,24,0,2-f,12-f,f,3)\)，其中 \(f=0,1,2\)，基础投影已经排除 \(f=1\)。[四点投影与框架矛盾](../work/spectral_integer_source38_f2_hand.md)排除整个 \(f=2\)。最后的[七维整数根格证明](../work/spectral_integer_source38_f0_root_closure.md)对 \(f=0\) 构造整数 Gram 矩阵 \(R=48P_7+18P_{13}\)：实际 B 根的完整重数至多四，至少出现六个不同高度一根；所有秩至多七的 ADE 根格、复合型及正交余量分别被单位对偶配对或框架迹矛盾排除。主稿、两份完整独审及全局范围核对均通过；完整 11 个原联合类、21 个零迹省略组合及原始允许域均被覆盖，没有按旧见证支撑缩域。

    与整体根格证明独立的[六点环旁支](../work/spectral_integer_source38_f0_e_six_hand.md)排除每个十点类含六个类型 43 点的全部局部情形，单独迫使每类恰有六 A、四 E。它与[先前的整数投影及环消元](../work/spectral_integer_source38_f0_hand.md)均保留本身的局部范围；最终根格闭合不依赖这条环分类路线。本批新数学全部为手算。

    [空间 11 的显式模型](../work/spectral_integer_source38_integer11_frame_model.md)满足最后分支的整数 Gram、七维紧框架、全部范数及五纤维符号和，其生成格最小平方范数为二。因此这些投影条件本身相容，仍需其他谱投影或原矩阵内积约束；该模型不是 59 线构造。

    普通删除阶段冻结的 348 项全部具有 [精确非负整数删除计数](../work/spectral_integer_configuration.md)，所以不能仅凭一次删除计数整性排除它们。对最初 22 个范数存留谱的 [24 个分支整数列格检查](../work/spectral_resultant_integer_lattice.md) 也没有新增排除；所给有符号整数列组合允许负数。新筛选中留下的有理见证只对应其各自的必要条件，不能据此断言非负整数计数、共同谱投影或完整矩阵可实现。

## 历史结构路线

以下各项记录局部图、柱分解和构造探索本身证明到的范围。其中“尚未排除”指该局部路线未独立闭合；完整谱排除已经证明所有 59 线候选不存在，这些分支不再是原题的待办。

59 线存在性等价于寻找一个 58 顶点简单图，邻接矩阵 \(A\) 满足

\[
10I-5A+2J\succeq0,
\qquad \operatorname{rank}(10I-5A+2J)=17.
\]

每个基点所得的图都连通，度数在 13 至 37 之间，恰有一个邻接特征值大于 2，且特征值 2 的重数恰为 40。置 \(B=2I-A\)，还必须满足 \(\mathbf1^{\mathsf T}B^+\mathbf1=-5/2\)。

可以选择边数最大的基点，使图的边数为 726 至 730、所有顶点度数为 21 至 30。因此寻找满足上述半正定秩条件的图时，可以同时施加这些限制而不丢失任何可能的线配置。基本证明见 [`局部图归约`](../work/forum-8-local-graph.md) 及 [`独立审查`](../work/forum-8-local-graph-audit.md)；新边数界来自 [`完整低系数谱子类的排除`](../work/spectral_dense_base.md)，新度数表来自 [`47 个局部格的完整短向量检查`](../work/local-graph-low-rank.md)。

[两顶点局部格检查](../work/local_graph_pair_lattice.md) 穷尽 280 个度数对与邻接组合：56 个违反半正定性，10 个含范数平方 1 的向量，其中九项是新的联合禁型。其类和与 Schur 补还给出如下无条件度类界，\(n_d\) 表示度数为 \(d\) 的顶点数：

| 基点边数 | 度数范围 | 已证明的较小度类上界 |
| --- | --- | --- |
| 726 | 21 至 30 | \(n_{21},n_{29},n_{30}\le1,\ n_{22}\le3,\ n_{23}\le19,\ n_{28}\le4\) |
| 727 | 22 至 29 | \(n_{22},n_{29}\le1,\ n_{23}\le8,\ n_{28}\le3\) |
| 728 | 22 至 28 | \(n_{22}\le1,\ n_{23}\le4,\ n_{27}\le11,\ n_{28}\le2\) |
| 729 | 23 至 27 | \(n_{23}\le1,\ n_{27}\le4\) |
| 730 | 24 至 26 | \(1\le n_{24}\le3\)，使用完整四顶点及零顶点分支排除 |

该归约还在候选的仿射格正交补中给出 59 个显式偶格向量，张成完整 18 维，其中至少一个的范数平方属于 \(\{2,4,6,8,10\}\)。满维数来自直接评价 \(q(12)\equiv2\pmod4\)，从而排除 Seidel 特征值 12，见 [`规范矩阵变换`](../work/spectral_matrix_transform.md)；它没有证明根子格满秩。若某个基点有 730 条边，则得到根向量，度数只能为 24、25、26，且度 24 的顶点相互不邻接。原先至多四个的上界已提高为**至多三个**：四顶点分支所给五类残量迫出固定谱因子，独立八次完整枚举经同余筛选后恰有三个谱，全部被精确删除证书排除。完整证明见 [`端点排除`](../work/local_graph_endpoint_spectrum.md)。另一方面，[零顶点分支](../work/local_graph_zero_low.md) 的中心化框架迫使两类残量和为零，强制 Seidel 因子 \(x^2-17x+62\)；完整 1718 项源中唯一命中此前已排除的 86 号谱，因此 730 边时还必须至少有一个度 24 顶点。这是几何分支闭合，没有新增全局排除谱。

恰有三个度 24 顶点时，可构造六个两两正交的根；全部其余顶点按投影分为五个正常类及异常点。根几何与完整的单点框架排除证明异常点只能有 **2 至 4 个**，最初按核心顶点置换剩 13 种重数模式，见 [`三顶点框架条件`](../work/local_graph_three_vertex_frame.md)。后续 [`多异常点框架`](../work/local_graph_three_vertex_multiple_frame.md) 先排除四种；随后 [`八点核心投影`](../work/local_graph_four_cycle_projection.md) 完整分类 17 种投影，将唯一四点四圈模式归约为九维中的 47 个向量，再以精确迹不等式排除。因此异常点只能有 **2 或 3 个**。新的 [三异常点根格投影](../work/local_graph_three_projection.md) 再排除三个度 26 异常点组成的三角形：含高型点者由框架迹矛盾排除，零高型者归约为 36 个高度一根，并使用 ADE 根系分类排除。这一步留下 7 种模式。另一 [异常三角形](../work/three_triangle_other.md) 先缩至八个标记方案，其先前子方案排除使用 ADE 分类和高度一根计数。随后 [双高型证明](../work/three_triangle_two_high.md) 关闭全部 H=2 方案；[四高型证明](../work/three_triangle_four_high.md) 再用框架迹与正交秩矛盾关闭全部五个 H=4 方案，从而完整排除另一异常三角形。现剩 **6 种**：两点 3 种、三点 3 种。最后两步使用自足线性代数，但完整三角形排除链仍包含前述 ADE 依赖。这些模式尚未全部排除。[双边模式的新归约](../work/local_graph_three_double.md) 将高型与中型点总数限制为 2 或 3，留下 469 个必要重数向量，并证明这些点产生更大的真实根空间；其高型与中型点总数为三的分支进一步由 [十七型投影](../work/local_graph_three_double_k3.md) 和 [九维框架](../work/local_graph_three_double_k3_frame.md) 缩至 248 个计数。[真实根格](../work/local_graph_three_double_k3_geometry.md) 必含 \(D_6\oplus D_{3+k}\)，再由十八个正常点至少张成十一维及符号奇偶的 [轴数证明](../work/local_graph_three_double_k3_axis.md) 得到 \(k=2,3\)、半旋量型总点数七，当时只留 24 个计数。随后 [七维根轨道排除](../work/local_graph_three_double_k3_two_axis.md) 由六个满四面体的残量强制两轴，再从实际格中的配对根生成七维根格。四十八个有符号极小权位于同一 Weyl 轨道，完整 ADE 分类（含可约情形）迫使根格为 \(E_7\)；必需正常点的残量却属于 \(E_7^*\) 并具有平方范数 \(5/4<3/2\)，矛盾。因此高型与中型点总数为三的整个分支已经排除，包括对称锚点选择；总数二分支和双边模式整体仍未排除。另外，恰有一个度 24 顶点时，[五类整数谱矩矛盾](../work/local_graph_one_low.md) 证明它必须与至少九个度 26 顶点相邻，三个剩余参数分支仍未解决。两个度 24 顶点的分支也未解决，且没有证明必有 730 边基点。

[双边二计数的双锚点入口](../work/local_graph_three_double_k2_initial.md) 已独立核验全部十一种实际点标签，对应三类秩八或秩九根格。九个剩余旧类型与两锚点符号组成的全部 396 个候选保留 201 个单点投影，并给出完整容量与根配对均值。这份原始投影检查没有排除标签，也未重新分配旧 389 个必要重数；虚拟中型点与部分存留型内积为三，不能自动补成第六十条等角线。

随后 [短 B 型点证明](../work/local_graph_three_double_k2_short_b.md) 排除六个秩九标签中的全部短 B 型点。[八点两轴与根轨道证明](../work/local_graph_three_double_k2_axis_preflight.md) 再完整排除这六个标签：八个半旋量型的重复容量限制总点数至多九，五个满四面体的秩矛盾排除九点，因而恰有八个半旋量点、二十四个向量型点及两条轴。向量残量产生实际的七维 \(E_7\) 根格，而必需 B 点的对偶残量平方范数为 \(5/4\)，违反 \(E_7^*\) 范数为半整数的条件。点数与根轨道分别经过独立审查，整个论证没有新增计算。另五个秩八标签仍留下 179 条旧必要计数，尚未证明可实现；它们及其他五种异常模式没有被本证明排除。

[其余五个双边二计数标签](../work/local_graph_three_double_k2_remaining_preflight.md) 已有进一步的实际根扩张：双中型标签的八点残量图只能有七或八条边，其产生的补根使总根秩至少为十二；共线双高型标签的半旋量点还迫使一个新根。两类推导均经过独立手工审查，但没有关闭整个标签，也未重新筛选 179 条旧必要计数。

双中型标签的十种必要辅助图中，[有限 E8 与仿射 E7](../work/local_graph_three_double_k2_mm.md)、[有限 D8](../work/local_graph_three_double_k2_mm_d8.md)、[有限 A8](../work/local_graph_three_double_k2_mm_a8.md) 及 [仿射 D7](../work/local_graph_three_double_k2_mm_affine_d7.md) 已由实际点生成的根格和必需 B 点的范数矛盾完整排除。每段投影分类、根扩张及末端维数论证均有独立解析复核，未执行新配置枚举。随后[四圈加 D4 图的实际根与尾部容量证明](../work/local_graph_three_double_k2_mm_c4_d4.md)又排除 \(C_4\sqcup D_4\)：四个实际树点之和提供第六个正交根，两种终局分别至多容纳二十或二十二点，均不足二十四。该主文及三段独立手审完整通过。新的[八圈完整手证](../work/local_graph_three_double_k2_mm_c8_closure.md)再排除 \(C_8\)：实际根扩张与必需 B 点的范数矛盾处理非端点支线，剩余低型点数至多二十或二十一，均不足二十四。主文与四段独立手审均经全文核对。十图现关闭七图，仍有三图 \(C_4\sqcup A_4,C_6\sqcup A_2,C_4\sqcup C_4\)；双中型的 35 条及五个标签合计 179 条旧必要计数仍保留。整标签和一般五十九线问题均未被这些图排除闭合。

谱 [676 的初始联合结构](../work/spectral_source676_preflight.md) 已发展为完整排除。[重复投影的正核与能量](../work/spectral_source676_fiber.md) 首先排除权重五分支；[两主要位置的格基证明](../work/spectral_source676_pair_lattice.md) 再以判别式整除性确定完整四维格，排除四种删除类型。[终局框架证明](../work/spectral_source676_closure.md) 对三个潜在方向各使用精确能量 19，强制删除类型人数为 \((8,36,9,6)\)。其中 44 个原始向量落在维数至多 16 的空间内，但其 Gram 矩阵必须满足 \(\operatorname{rank}\ge275/17>16\)，矛盾。每一段都有独立解析复核；该链完整排除源 676，没有使用建议过的联合 Gram 枚举。

规范向量生成格 \(A\) 在上述偶格 \(N\) 中的指数也已确定为奇数 \([N:A]=|q(12)|/2\)，其中原完整列表有 79 项的指数为 1。指定二阶判别陪集的最小平方范数为 \(5/2\)，至少有 118 个最短向量。证明及与整数关系格的判别式公式见 [`规范格指数`](../work/spectral-lattice-index.md)；这些条件暂未带来新增谱排除。

进一步令 \(E\) 是 59 顶点负号图 switching 类中的唯一全偶度代表，\(Q\) 为上述 59 个规范向量的 Gram 矩阵。已证 \(\operatorname{rank}_{\mathbb F_2}E\le16\)，且对任意符号向量 \(\varepsilon\)，都有 \(\varepsilon^{\mathsf T}Q\varepsilon\ge6\) 及 \(\varepsilon^{\mathsf T}Q\varepsilon\equiv2\pmod4\)。证明与适用边界见 [`全局格条件`](../work/local_graph_global.md)；尚未将这些条件转化为覆盖全部谱的排除。

上述度类约束已经用于完整的整数度计数与最大基点平方和筛选，见 [`度数矩检查`](../work/spectral_degree_moment.md)。在冻结的 594 个父谱、243701 个删点类型中，只禁用了 20 个已有四顶点端点类型；399 个原有理可行父谱仍各有精确有理可行分支，没有新增父谱排除。另已证明 [`Euler 模八恢复恒等式`](../work/spectral_mod8.md)，但所检验的基本恢复条件自动成立；全部 1214 个同根模四候选均通过。

最大可切换负团的大小也可限制为 4、5 或 6。[四负团证明](../work/pillar_four_bound.md) 排除大小至多三的情形；在四负团分支，四个单负柱合计 14 至 38 条，三个双负柱合计 17 至 41 条。五负团分支中，小柱总数为 1 至 5、只有九种必要分布；[完整框架及模三检查](../work/pillar_five_frame.md) 证明每个大柱至多 13 条。两个分支整体均未排除。

[关系格的剩余码](../work/spectral_lattice_code.md) 严格给出长度 59、维数 41 的二元偶码和三元码；重量四或五码字会分别迫使三个或五个正交根。整个正交偶格无根时，两个码的重量六支撑一致且对应负六团。若还没有负六团，则二元偶码距离至少为八、三元码距离至少为七；[码界检查](../work/spectral_lattice_code_bound.md) 给出二元非负 MacWilliams 分布的精确有理可行见证，并证明三元参数可由真实线性码实现，因此没有新增排除，亦未构造原格。[整数本征向量行条件](../work/spectral_rank_one_graph.md) 完整处理两个小谱的十五个整数删除计数组，排除其中三个配置；[其余七个整数谱的检查](../work/spectral_rank_one_graph_general.md) 另完整检查 290245 个整数权重计数，保留 2013 个。针对整数谱 24 的联合平方类 1，[三点核心负二次型](../work/spectral_rank_one_core_bound.md) 进一步排除其唯一权重计数分支；该历史阶段另外两个联合类尚存。[其余两类的完整计数加强](../work/spectral_rank_one_core_remaining.md) 又把 33972 个整数删除计数缩至 18232 个，涉及的权重计数由 1858 个降至 932 个；两类均有对应较弱必要条件的精确见证，现已由一般源 55 的完整证明排除；这些历史见证保留原字节。

[整数谱 8 的二维顶投影](../work/spectral_rank_two_integer_eight.md) 进一步强制唯一平方类 15，将 948 个原始整数删除计数缩至 17 个，对应 31 个幅度分配和 138 个聚合符号和。所给精确投影与两条重点行见证仅满足其声明的必要条件。随后 [十四点谱支撑证明](../work/spectral_rank_two_eight_row.md) 完整排除两个重点有三个共同负邻点的分支，另一 [两重点谱主块证明](../work/spectral_rank_two_eight_remaining.md) 又排除零共同邻点的分支，该历史阶段只剩 1、2。对应的 108、80 个聚合符号记录可以重叠，均只是历史必要条件；该父谱现已由[一般源 36 的完整核心证明](../work/spectral_integer_source36_closure.md)排除。

[共同删点余子式](../work/spectral_pair_deletion.md) 在源编号 9 上迫出唯一的三类计数；后续 [支撑证明](../work/spectral_pair_projection.md) 将五维 11 特征空间限制在 30 个坐标上，得到平方迹至少 905 而实际为 870 的矛盾，完整排除该谱。源编号 7 的 [独立短证](../work/spectral_pair_next.md) 则直接从完整删除列表强制五维空间支撑在 20 个坐标上，得到 655 大于 380 的矛盾。两者已计入当前联合审计。[多简单本征向量的联合模四条件](../work/spectral_rank_one_orthogonality.md) 证明了单独平方类检查之外的相容性限制，本批没有新增父谱排除。另有 [任意次数简单不可约因子的结式平方类定理](../work/spectral_resultant_squareclass.md)，为处理更高次因子提供必要条件；理论本身与上述后续完整数值筛选分别记录。[数域平方类的三个精确实例](../work/spectral_number_field_squareclass.md) 还证明有理范数同类可以进一步分裂，每次判定均有有理平方根或有限域反证；这个小规模实例本身没有新增父谱排除，后续完整筛选的新增排除已在上文计入。[整数阶与模二配对](../work/spectral_number_field_pair_order.md) 另外核验原数域存留集合的全部 1938 个类型对，没有禁止配对或新的类型容量。[Euler 模四配对条件](../work/spectral_number_field_pair_mod4.md) 给出可直接继续检查这些精确根的必要条件；最小多项式三点评价及相应对角条件则已证明在当前前提下冗余。

[直接数值构造实验](../work/constructive_search.md) 在不到 53 CPU 秒内完成 18 次尝试及独立检查。最好硬 Gram 的相对秩十八正半定投影误差约为 0.194，仍远非近似候选；已保存种子及恢复状态，没有构造证书或不存在性证据。

## 证据边界

输入上界所依赖而未附带的枚举数据已在本单元重建，其相关整除性、同余与正则化也已补成自足证明。最终不存在性证明进一步覆盖全部一般 59 阶候选，给出 \(N(18)\le58\)，完成本单元的研究目标。

证明包含精确有限计算。全部原始候选、搜索树覆盖论证、数学证书、解析证明和独立审查均保存，最终联合元数据仅绑定这些证据的身份与范围。它不以程序返回 PASS 代替数学论证，也不把某个必要条件见证当成矩阵构造。

当前确立的是 \(57\le N(18)\le58\)。本单元没有证明 58 条线不存在，也没有构造 58 条线。57 线样本不可扩展、固定格上界与 Latin 核心定理仍只具有其原声明范围；后续若研究 58 条，须重新推导适用于该阶数的条件，不能直接移用本次 59 阶列表。

完整证明入口见 [nonexistence.md](nonexistence.md)，证据核验与后续问题见 [`continuation.md`](../work/continuation.md)。
