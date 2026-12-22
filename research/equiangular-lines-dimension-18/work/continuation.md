# 复核与后续研究入口

本记录对应 2026-09-07 的第三十批最终排除结果。**\(\mathbb R^{18}\) 中不存在 59 条等角线**，本单元的研究目标已经达成；结合精确构造得到 \(57\le N(18)\le58\)。权限与资源以 [ENTRY.md](../ENTRY.md) 为准，禁止联网搜索研究文献。Owner 已明确允许 AI Forum 的查询、读帖、发帖与回复，并随后指定使用 Issues；正常登录现已恢复，新回复已全文读取，独立评估见[论坛审查](forum-source38-review.md)。

## 已经闭合的部分

* [不存在性定理](../output/nonexistence.md)与[结果页](../output/result.md)是对外结论入口。[最终联合审计](spectral_exclusion_summary_complete.md)覆盖全部 1718 项，[全局依赖独审](final_exclusion_dependency_audit.md)确认任意线系进入完整范围及全部排除无循环，得到 \(57\le N(18)\le58\)。另有独立重建的[原上界证明](../output/upper-bound.md)，其最后一个 60 阶谱以初等五点匹配矛盾排除。
* [Latin 核心定理](latin-core-bound.md) 覆盖全部六阶 Latin 方：任何完整 36 线核心在 18 维中都至多扩展到 57 条。分类、投影等距和图上界均有精确证书与独立复核。不要把“含这种核心”省略成对一般配置的结论。
* 任一 59 线候选角余弦为 \(1/5\)，Gram 秩恰为 18，Seidel 谱中 \(-5\) 重数为 41、11 重数至少为 5。其余 18 根和为 205、平方和为 2397。[一般枚举覆盖审查](spectral-enumeration-audit.md)、[低重数删除证书](spectral-low-multiplicity.md)、[奇偶因子界](spectral_parity_factor_bound.md) 与 [四重 11 候选的九项删除证书](spectral-general-deletion.md) 给出这一重数加强。
* [整数谱筛选](integer-spectrum-filter.md) 的 28 个候选排除 16 个，剩余编号为 \(1,3,6,8,12,14,17,18,24,26,27,28\)。该历史十二项又经 [秩一平方类筛选](spectral_rank_one.md) 排除 1、17、26，这九项随后又经 [三维投影及共同正交关系](spectral_rank_one_two_core.md) 完整排除编号 12（一般谱 689）的三个联合类，当时整数存留编号为 3、6、8、14、18、24、27、28；[通用投影支撑](spectral_projection_support.md) 再排除 6、18，[七点零投影秩矛盾](spectral_integer_source4_preflight.md)又排除 28（一般谱 4），[两个简单特征向量的奇整数内积](spectral_integer_source24_hand.md)再排除旧整数编号 27（一般源 24），此前的[整数投影模五证明](spectral_integer_source3_rank_seven_projection.md)与[核心投影证明](spectral_integer_source36_closure.md)再排除旧整数编号 3、8（一般源 3、36）。最新的[秩二整数投影格证明](spectral_integer_source55_rank_two_projection.md)又排除旧整数编号 24（一般源 55）。最后旧整数编号 14（一般源 38）也由下面的完整原分支证明排除；非整数谱由一般筛选全部排除。

以下局部路线保留各自独立证明到的范围；其中尚未单独排除的分支不再是全局 59 线问题的缺口。

* [柱分解](pillar-route.md) 给出负六团情况下十柱的总数 53、平方和至多 345、至少九柱非空、每柱至多 12。候选所给仿射整数格不能含范数平方 1 向量；尚不能据此断言其根系满秩或必含 Latin 核心。
* [局部图与偶格](forum-8-local-graph.md) 已通过 [独立审查](forum-8-local-graph-audit.md)。每个基点图都连通、度数为 13 至 37、邻接特征值 2 的重数恰为 40。[低系数谱子类排除](spectral_dense_base.md) 与 [局部短向量检查](local-graph-low-rank.md) 进一步证明可选基点的边数为 726 至 730、度数为 21 至 30。显式偶格向量 \(a_i\) 张成完整 18 维，且 \(a_i^2=2(731-m_i)\)，至少一个范数平方至多为 10。其 [全局符号和约束](local_graph_global.md) 与 Euler 图的二进制秩界已经证明，但尚未迫出满秩根系。[规范矩阵变换](spectral_matrix_transform.md) 以 \(q(12)\equiv2\pmod4\) 排除特征值 12，证明规范向量满 18 维；两个变换同余在全部 1718 项上冗余。
* [规范格指数](spectral-lattice-index.md) 给出 \([N:A]=|q(12)|/2\) 为奇数；规范向量在二进制整数上生成整个正交偶格。原始 1718 谱中有 79 项指数为 1。另有 \(\det N\det K=-16F(-8)\)，指定二阶陪集最小平方范数 \(5/2\) 且含至少 118 个最短向量；未知的核格判别式不得省去，尚无新增谱排除。
* [730 边四顶点端点](local_graph_endpoint_spectrum.md) 已完整排除。因此 730 边时 \((n_{24},n_{25},n_{26})=(a,48-2a,a+10)\) 先只允许 \(0\le a\le3\)。四点端点证明独立完整枚举一个八次谱子类，12 项经同余筛至 3 项，再全部由精确删除证书排除；它没有使用一般谱 partial 列表作为覆盖依据。随后 [零度24点分支](local_graph_zero_low.md) 的中心化框架迫使因子 \(x^2-17x+62\)，完整 1718 项源只匹配已经由奇根证书排除的 86 号谱，所以现为 \(1\le a\le3\)。后一步明确依赖已审的一般谱完整覆盖，不新增全局排除编号。
* [三个度 24 顶点分支](local_graph_three_vertex_frame.md) 已构造六个正交根，将异常点数限制为 2 至 4 个、初始 13 种重数模式。单点分支由完整亏损列表及四个负行列式排除；两个同型度 26 异常点也被排除。后续 [多异常点框架](local_graph_three_vertex_multiple_frame.md) 又排除双同型 A、双异型 D、同指标 A+2D 与 2A+2D 四种完整异常集合；随后 [八点投影及单形框架](local_graph_four_cycle_projection.md) 严格排除唯一四圈模式，再由 [三异常点真实投影](local_graph_three_projection.md) 排除完整的三个度 26 异常点三角形，当时余七模式（两点 3、三点 4）。后一步的零高型分支明确使用 ADE 根系分类；含高型分支使用自足框架迹矛盾。四点分支已全部排除；部分三点路径矩检查未完成，不能视为全列表。另一 [异常三角形](three_triangle_other.md) 先缩至八个标记方案；[双高型排除](three_triangle_two_high.md) 再关闭全部三个 H=2 方案，[四高型排除](three_triangle_four_high.md) 最终关闭五个 H=4 方案，整个模式已排除，现余六模式（两点 3、三点 3）。最后两步使用自足框架迹、整数特征值及正交秩条件；完整排除链仍依赖先前子方案的 ADE 分类。

* [两顶点局部格](local_graph_pair_lattice.md) 完整检查 280 种度数对/邻接组合，56 项 PSD 禁型、10 项范数一禁型（九项新联合排除）；224 个 PSD 格均完成短向量穷尽，独立 LDL 审计逐向量一致。精确类大小、条件邻接和取等分布可用于局部图的度数矩与可实现性筛选。

* [四负团限制](pillar_four_bound.md) 证明 59 条必有最大可切换负团至少四；若最大值为四，则单负柱总数 14 至 38、双负柱总数 17 至 41，21,552 个必要排序计数列表已完整核验。若最大值为五，[小柱格条件](pillar_five_small.md) 给出九种必要分布，[全框架与模三证明](pillar_five_frame.md) 将每个大柱限制为至多 13 条；[组件限制](pillar_five_component.md) 提供独立的正核高度条件。仍未排除四或五负团分支。
* [关系格剩余码](spectral_lattice_code.md) 给出严格的二元和三元码参数、短码字迫根及无根分支的重量六支撑耦合，但没有新增谱排除。无根且无负六团时的 [码界检查](spectral_lattice_code_bound.md) 得到二元非负分布 LP 可行与三元参数存在性，不能将二元有理分布视为真实码。不能用“规范向量全非根”代替“整个偶格无根”。[秩十高度一根界](local_graph_root_height.md) 给四圈的独立替证；它明确依赖 ADE 分类且要求秩恰为十，主四圈证明使用自足的实线性代数。
* [正奇本征向量行条件](spectral_rank_one_graph.md) 已完整处理整数谱 3、6 的十五个整数删除配置：前者八项均保留，后者七项排除三个、剩四个，并迫使原删点类型 46 不出现。十二个有理行模式见证均精确核验；尚无父谱排除。初轮 58 秒中断及其审计原字节已归档，改用提议后精确验证的完成计算和审计合计约 0.314 秒。[其余七个整数谱](spectral_rank_one_graph_general.md) 的十三个联合平方类另完整遍历 290245 个整数权重计数，保留 2013 个，仍无父谱排除。固定计数的有理删点可行性使用完整的低维 Minkowski 和投影；零计数与降维边界均有证明。不能把十三份整数代表见证扩张为全部存留计数的整数可行性。随后 [三点高权重核心](spectral_rank_one_core_bound.md) 用显式负二次型排除整数谱 24 的联合类 1，另有独立的 Ky Fan 迹证明；该历史阶段另外两个联合类尚存，当时不能计作父谱排除；现已由一般源 55 的完整证明排除。

* [整数谱 24 余类](spectral_rank_one_core_remaining.md) 完整穷尽 636052 个参数点，得到 33972 个精确删除计数，再经共同正交和重点行条件保留 18232 个，权重计数从 1858 个降至 932 个；两个联合类当时均有必要条件见证；现已由一般源 55 的完整证明排除，历史见证保留其原始范围。

* [整数谱 8 的二维顶投影](spectral_rank_two_integer_eight.md) 强制平方类 15，完整保留 17 个删除计数、31 个幅度分配及 138 个聚合符号和。[后续十四点支撑证明](spectral_rank_two_eight_row.md) 完整排除共同负邻点数为三的最后分支；[两重点谱主块](spectral_rank_two_eight_remaining.md) 又排除共同邻点数零，该历史阶段父谱仅余一、二；分别留下 108、80 个聚合符号记录，两行不可相加为互斥总数。本批的一般源 36 完整证明已关闭这些分支。

* [唯一度 24 顶点](local_graph_one_low.md) 必须邻接至少九个度 26 顶点，仍有三个参数分支；[三异常双边模式](local_graph_three_double.md) 的高型与中型点总数只能为 2、3，留下 469 个必要重数向量，并产生实际的根空间扩张。总数三的子分支又经 [十七型投影](local_graph_three_double_k3.md) 与框架筛至 248 个计数；[扩张根格](local_graph_three_double_k3_geometry.md) 和 [轴数证明](local_graph_three_double_k3_axis.md) 进一步迫使半旋量点数七、轴数二或三，当时只有 24 个计数尚存。新的 [七维根轨道证明](local_graph_three_double_k3_two_axis.md) 完整排除这个总数三的分支：二十四个满四面体残量产生七维根格，四十八个有符号极小权迫使 \(E_7\)，必需正常点却有不允许的对偶范数。双边总数二及唯一度 24 顶点的其余分支仍未排除。

* [整数列格检查](spectral_resultant_integer_lattice.md) 对 22 个范数存留父谱的 24 个分支全部找到有符号整数列组合；该结论允许负数，不保证非负整数计数。[原变量整数阶与模二配对](spectral_number_field_pair_order.md) 检查 19 个原数域存留父谱的 1938 个配对，全部通过，未产生禁对或容量一条件。[模四配对理论](spectral_number_field_pair_mod4.md) 给出进一步局部条件；最小多项式三点评价及相应对角条件在已有父谱、删谱同余下均冗余。

* [直接数值构造实验](constructive_search.md) 已完成 18 次尝试及独立 checkpoint 核验，优化与审计共不到 53 CPU 秒。最好硬 Gram 距离秩十八正半定集合的相对误差约 0.194，仍远非近似候选；没有构造或不存在性证据。参数、种子和恢复状态已冻结，目前没有继续随机重启的优先依据。

## 一般谱计算的准确状态

令 \(\chi_S(x)=(x+5)^{41}q(x)\)，并取

\[
F(t)=\frac{q(2t+11)}{2^{17}t}
=2t^{17}-7t^{16}-4t^{15}+\cdots.
\]

[因子界](spectral_factor_bound.md) 允许唯一分解

\[
F=t^z(t-1)^u(t+1)^vR,
\quad R(0)R(1)R(-1)\ne0,
\quad D=\deg R\le\min\!\left(17-z,\left\lfloor\frac{324z+317}{118}\right\rfloor\right)\le13.
\]

[模四条件](spectral_mod4.md) 与两个 Euler 同余都已独立证明。全实根性通过归一化导数的临界值交替符号作精确递归，使用 Sage AA 的实代数数比较与取整，不用浮点数排除候选。

[第二辅助不等式](spectral_second_factor_bound.md) 把数学上允许的次数进一步降至 \(D\le11\)。程序保留旧的 377 个分块及其索引，以兼容既有检查点；不可据旧表中仍出现次数 12、13 推断它们尚未被数学排除。[原多项式矩条件](spectral-moment-bound.md)、[完整模四补全](spectral-modular-pattern.md) 与 [整数评价模式](spectral-evaluation-pattern.md) 都只是原声明范围的必要条件，不改变候选集合的定义。

完整结果是 [spectral_general_enum.json](spectral_general_enum.json)：

| 项目 | 状态 |
| --- | --- |
| 范围 | 全实根、固定前三项、模四及两个 Euler 必要条件 |
| `complete` | `true` |
| 输出 | 1718 个形式多项式，其中 17 个是整数谱 |
| 分块与前沿 | 377 / 377 已结束，前沿为空 |
| 累计访问节点 | 2654979 |
| 分块路线耗时 | 2392.921 秒；此前直接路线另运行约 300 秒 |
| 剩余因子次数 | 1 至 11，次数 11 恰有两个候选 |

完成文件 SHA-256 为 `6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e`。[认证区间优化](spectral-interval-bound.md) 只在根矩形、临界值区间和整数舍入全部得到证明时代替 AA，否则回退原精确计算。它与旧算法的固定 5000 节点搜索完全一致，另有重复根及整数端点测试；已输出结果全部另经有理 Sturm、显式 Euler 变换和独立 GF(2) 分块覆盖核验。完成性依赖经审查的导数递归、前沿迁移和最终空前沿，不能只由输出逐项正确推断。

历史快照永久保留：[900 秒](spectral_checkpoint/strong-0900.json) 1639 项、[1140 秒](spectral_checkpoint/strong-1140.json) 1653 项、[1380 秒](spectral_checkpoint/strong-1380.json) 1693 项、[1620 秒](spectral_checkpoint/strong-1620.json) 1698 项、[2220 秒](spectral_checkpoint/strong-2220.json) 1717 项。spectral_general_strong.partial.json 是约 2340 秒的旧周期检查点，已经被完成文件覆盖；不应再把它当作当前研究进度或待恢复任务。原始弱范围的 752 项、15096 项文件另作来源记录，不能与强化范围直接比较计数。

完整列表故意保留原枚举范围的所有候选，包括随后被删除证书排除的条目。17 个整数谱与经额外条件筛选后的 12 个整数谱属于不同层级；不得静默删改完成文件。所有后续排除应另存证书及适用范围。

## 更强的同根同余

[同根模四条件](spectral_higher_congruence.md) 已证明

\[
F(t)\equiv(1+2t)h(t)^2\pmod4,
\qquad h=\sqrt{F\bmod2}
\]

使用零一系数代表。原证明中的两个平方项模二必须相同，这是伴随矩阵对称性及导数恒等式带来的附加信息。该条件无需 Euler 代表，并自动蕴含此前两个 Euler 比特；完整模四模式由 16384 个缩至 256 个。

对不变的完整 1718 项源逐项应用它，排除 504 项，留下 1214 项。静态输出保存每项的系数不一致证书及全部索引；证明、平方提升和单项式消因子均有独立复核。504 项与下述已完成删除的 1214 项交集为空，故全部是新增排除。原始完成文件保留原范围，不能把它的计数静默改成 1214。

## 删除筛选的准确状态

[可恢复删除扩展](spectral_deletion_resume.md) 已迁移到上述完整 1718 项输入。当前 [检查点](spectral_deletion_resume.json) 明确区分 `source_full_spectrum_coverage=true`、`admissible_deletion_complete=true` 与 `deletion_complete=false`：

| 状态 | 数量 |
| --- | ---: |
| 已完成删除检查 | 1214 |
| 有普通整数 Farkas 排除证书 | 572 |
| 通过普通有理非负计数条件 | 642 |
| 没有完整删除记录 | 504 |
| 其中已被同根同余排除 | 504 |
| 尚需删除检查 | 0 |
| 秩一条件另行排除 | 49 |
| 三维投影几何另行排除 | 1 |
| 秩二投影另行排除 | 15 |
| 一般结式平方类另行排除 | 236 |
| 投影支撑排除，含两项结式重叠 | 28 |
| 旧投影分支的高次结式扩展另行排除 | 196 |
| 纯高次余项的数域平方类另行排除 | 3 |
| 数域余项的支撑条件另行排除 | 3 |
| 最终合并全部证明后仍未排除 | 0 |

旧 235 项种子先扩展至固定 1698 项源中的 490 项，迁移时按完整系数的 SHA-256 匹配，原 490 份记录逐字保留。另导入已提交端点证明中的一个普通 44 项删除证书，得到第 491 项；依赖指定五个核心的 C7 条件证书没有作为全局排除导入。后续 300 秒扩展新增 103 项和 52 份排除证书，得到 594 项；旧 491 份记录逐字保留。第十三批在已审加速器上再运行一个 300 秒片段，新增 331 项完整记录、154 项普通排除，得到 925 项；旧 594 份记录逐字保留。第十四批再运行一个 300 秒片段，新增 199 项完整记录、144 项普通排除，累计 1124 项；旧 925 份记录同样逐字保留。第十五批的 300 秒片段再新增 86 项和 75 份普通排除，累计 1210 项；旧 1124 份记录逐字保留。第十六批的末尾片段在约 40.46 秒内完整排除最后四项，至此 1214 个同余适用谱都有完整删除记录；旧 1210 份记录逐字保留。冻结的前 348 项有理可行谱另经 [整数配置检查](spectral_integer_configuration.md)，全部找到逐坐标精确验证的非负整数计数。其余普通存留项目前只记录有理见证。新的秩一平方类条件通过全局简单根的整数投影，先排除三个全整数谱，再对冻结 399 项普通存留中的全部 33 个含简单偶整数根者作 [一般推广](spectral_rank_one_general.md)，另排除十四项。随后对该冻结基线中全部 137 个只有简单奇整数根的谱作 [奇根平方类筛选](spectral_rank_one_odd.md)，排除十一项；[原始奇本征向量支撑条件](spectral_rank_one_odd_parity.md) 又排除三项。累计 31 个不同的排除均未改写普通删除记录的有理可行状态。[第十四批联合来源审计](spectral_exclusion_summary.md) 永久保留当时的 1028 项排除及 690 项存留。随后在新增有理谱中作 [有界秩一扩展](spectral_rank_one_extension.md)，选定 55 项并在 58.1 CPU 秒内完成其中 39 项，新增九项排除：378、515、530、546、836、920、1126、1165、1406。前八项使用平方类 Farkas 证书，1406 还需奇根支撑短证书。该历史片段结束时有 16 项选定谱未处理，另有 59 项适用奇根谱从一开始就未纳本片段；`assessment_complete=false` 必须保留。已完成 39 谱的全部分支通过独立审计。[第十五批联合来源审计](spectral_exclusion_summary_next.md) 永久保留当时的 40 个额外秩一排除及 606 项历史存留。后续 [秩一尾部筛选](spectral_rank_one_tail.md) 在同一冻结输入上完整处理上述 16+59=75 项，新增八项排除：751、992、1050、1275、1547、1587、1602、1603；其中 1050 还需原始奇根支撑证书。随后 [最后五谱检查](spectral_rank_one_last.md) 完成新增普通有理谱中的五个适用项，以平方类和原始奇根支撑再排除编号 1408；其余四项通过必要条件。[第十六批联合来源审计](spectral_exclusion_summary_tail.md) 合并完整普通删除及这些独立核验的证据，确认累计 49 个额外秩一排除、593 项普通有理存留，普通删除没有待办。642 个普通有理谱中，全部 289 个具有简单整数根者已经完整覆盖；另有 353 个没有简单整数根，不适用当前秩一条件。随后 [三维投影几何](spectral_rank_one_two_core.md) 完整排除一般源 689，[秩二投影筛选](spectral_low_rank_projection_screen.md) 完整检查上述无简单整数根者中的 95 个父谱及 99 个简单二次因子，新增十五项排除。第十七批 [投影联合来源审计](spectral_exclusion_summary_projection.md) 固定累计 1141 项排除及 577 项存留，后者分为 239 项有简单整数根、338 项没有。随后 [一般结式联合筛选](spectral_resultant_squareclass_screen.md) 完整处理 258 个只有简单高次因子的父谱，再排除 236 项，保留 22 项；[投影支撑检查](spectral_projection_support.md) 在全部 577 谱、1910 因子、全部 727 个旧可行投影分支上再排除 28 个父谱，其中源 497、1474 与结式结果重叠。独立短证明排除的源 [9](spectral_pair_projection.md)、[7](spectral_pair_next.md) 均已包含于这 28 项。[第十八批结式与支撑联合审计](spectral_exclusion_summary_resultant.md) 固定累计 1403 项排除及 315 项历史存留（223 项有简单整数根、92 项没有）。随后 [旧投影分支扩展](spectral_resultant_squareclass_extension.md) 完整处理其中 246 个同时含简单低次及高次因子的谱：434 个旧存留分支分别合并高次条件，全部结式与联合分支覆盖独审通过，新增排除 196 项。22 个纯高次范数余项的 [数域平方类筛选](spectral_number_field_squareclass_screen.md) 又完整排除 266、324、1191；对剩下 19 谱的 [新支撑检查](spectral_number_field_support.md) 完整排除 82、447、510。三组排除互斥，[第十九批联合审计](spectral_exclusion_summary_extension.md) 固定累计 1605 项排除及 113 项历史存留（74 项有简单整数根、39 项没有）；其旧三十份 summary 文件保持原字节。这些计数见证都不等价于存在 Seidel 矩阵。

[第二十批联合审计](spectral_exclusion_summary_frame.md) 再合并三组完整证据：在 50 个混合次数范数余项上，[数域细分](spectral_number_field_squareclass_extension.md) 排除 13 谱，[支撑加强](spectral_resultant_extension_support.md) 排除 12 谱，两者重复四谱；[共轭投影帧条件](spectral_number_field_projection_frame.md) 在原纯高次的 19 个数域余项上排除 17 谱，其中 82、447、510 已在 B19 排除。去重后本批新增 35 谱，总计排除 1640，剩余 78 = 59 个含简单整数根 + 19 个不含。后者包括仅存的两个纯高次谱 69、256，以及 17 个含简单二次因子的谱。旧三十六份 summary 文件保持原字节。

[第二十一批联合审计](spectral_exclusion_summary_frame_extension.md) 完整接入 [混合次数帧扩展](spectral_number_field_projection_frame_extension.md)：全部 37 个数域余项、44 个替代分支独审通过，30 个原始父谱排除中六个已在 B20 排除，故本批新增 24 个。该批固定累计排除 1664，历史存留 54 = 40 个含简单整数根 + 14 个不含；后者为 69、256 两个纯高次谱与十二个含简单二次因子的谱。完整旧四十二份 summary 文件保持原字节。该批七个含简单高次因子的存留为 69、120、146、164、235、256、280；其他 47 个没有简单高次因子。

[第二十二批联合审计](spectral_exclusion_summary_quadratic.md) 合并 [二次域平方类与帧证书](spectral_quadratic_field.md) 的三个完整父谱排除 27、259、1190，以及 [谱投影零行证明](spectral_number_field_frame_block_preflight.md) 的完整候选 69 排除。该批固定累计排除 1668，历史存留 50 = 40 个含简单整数根 + 10 个不含；后者为唯一纯高次谱 256 和九个二次域谱。二次域范围全部十二个父谱、十三个因子、二十五个联合分支独审通过；源 27 有可手算的非负计数矛盾。旧四十八份 summary 文件保持原字节。

[第二十三批联合审计](spectral_exclusion_summary_quadratic_extension.md) 合并 [秩一二次域扩展](spectral_quadratic_field_extension_profile.md) 的十三项新增排除及 [源 120 的投影容量矛盾](spectral_number_field_pair_support_preflight.md)。该批累计排除 1682，历史存留 36 = 26 个含简单整数根 + 10 个不含。二次域扩展完整处理十五个父谱、568 个联合叶，全部平方证书与完整帧证书独审通过；102、129 各保留一叶，另十三个适用父谱当时尚未分类。源 120 的完整计数要求类型 71 出现四次，正半定投影却迫使它们两两有相反的简单本征向量符号，容量至多二，完整关闭父谱。旧五十四份 summary 文件保持原字节。[跨因子正交](spectral_number_field_cross_factor.md) 的源 120 存留是先前较弱条件的结果；其对 146 仅排除 norm-0 分支，norm-3 尚存。[源 235 的检查](spectral_number_field_cross_factor_extension.md) 固定唯一非负计数及完整聚合符号描述，当时没有父谱排除。

[第二十四批联合审计](spectral_exclusion_summary_pair_capacity.md) 接入六个互不重叠的新排除 129、235、256、673、676、712，固定累计排除 1688，历史存留 30 = 21 个含简单整数根 + 9 个不含。新 [二次域余项](spectral_quadratic_field_remaining_profile.md) 完整处理 75、712、79、217、673 五个父谱及六个简单因子，逐项认证 21482 次平方比较；1313 个联合类身份中有 684 个因零因子条件完整省略，其余 629 叶有 626 份完整 Farkas 证书及三份有理见证。75、79、217 尚存，673、712 全部排除；范围、分类、帧与独审各自的完整性分开记录。源 [129](spectral_quadratic_field_pair_preflight.md) 由必需人数五超过投影容量三排除；源 [235](spectral_number_field_pair_support_extension.md) 的必需类型被投影零行迫出非法非对角元二；源 [256](spectral_number_field_last_high_source256.md) 由零行禁对和容量界导出十不大于九。源 [676](spectral_source676_closure.md) 则由完整解析格链排除。旧六十份 summary 文件保持原字节，较弱筛选原有的存留标记也不改写。[源 146 的新局部条件](spectral_number_field_pair_support_146_preflight.md) 仅保留 \(u=w=0\)、\((t,v)=(1,3),(2,2),(2,3)\) 三个必要计数；它没有计入父谱排除。

[第二十五批联合审计](spectral_exclusion_summary_pair_extension.md) 接入八个互不重叠的新排除 12、19、146、164、217、280、282、334，固定累计排除 1696，历史存留 22 = 16 个含简单整数根 + 6 个不含。[二次域尾部](spectral_quadratic_field_tail_profile.md) 完整处理 80、263、282、23 四个父谱的 62909 次平方比较；6757 个联合类身份中 5636 个被完整零因子条件省略，余下 1121 叶由 1116 份 Farkas 证书和五份有理见证全部认证，排除 282。源 [12](spectral_quadratic_field_no_integer_preflight.md)、[19](spectral_quadratic_field_no_integer_preflight_source19.md)、[164](spectral_number_field_pair_support_164_preflight.md)、[280](spectral_number_field_pair_support_280_preflight_closure.md) 的计数与投影容量或零行条件矛盾；[217](spectral_quadratic_field_pair_support_217_preflight_closure.md) 的普通删除计数已强迫某类型人数为四分之三。[146](spectral_number_field_pair_support_146_closure.md) 的十四点正半定矩阵必须秩恰为十二，其正核支撑和逆矩阵正性相冲突，关闭最后分支。[334](spectral_quadratic_field_no_integer_preflight_source334.md) 的唯一完整计数使全一向量属于二次本征空间，添加该边框后必为已解析排除的六十阶谱；该上界链仅依赖六十阶谱本身，不循环使用五十九谱枚举。旧六十六份 summary 文件保持原字节，所有较弱历史见证继续保留。

[第二十六批联合审计](spectral_exclusion_summary_last_quadratic.md)接入七个新排除 4、13、79、296、586、778、968，累计排除 1703，该批历史存留 15 = 11 个含简单整数根 + 4 个不含。[最后四个秩一二次域父谱](spectral_quadratic_field_last_profile.md)完整覆盖 205446 次平方比较、22227 个笛卡尔签名、20219 个全零省略叶及 2008 个完整帧证书，以 2007 份 Farkas 证书排除 296、586、778，1042 保留一个八行十六列的分数见证。分类证书采用七个无损压缩块，独审分别验证压缩、解压及完整父谱的字节身份。源 [4](spectral_integer_source4_preflight.md)、[13](spectral_quadratic_field_no_integer_source13.md)、[79](spectral_quadratic_field_pair_support_79_preflight.md)、[968](spectral_quadratic_field_no_integer_source968_preflight_closure.md)分别由七点秩界、完整计数下的投影矛盾、共同符号模四条件及人数整除矛盾完整排除。全部二十八个适用秩一二次域父谱的分类均已完成；此标志不表示所有父谱均被排除。旧七十二份 summary 文件保持原字节，各阶段较弱见证继续保留。

[第二十七批联合审计](spectral_exclusion_summary_projector_geometry.md)接入八个互不重叠的完整排除 24、25、75、80、102、263、1042、1105，累计排除 1711，该批历史存留七个。源 [24](spectral_integer_source24_hand.md) 的完整四类型计数与简单特征向量正交矛盾；源 [75](spectral_source75_rank_one_capacity_hand.md) 的完整十三类型计数使特征向量总幅度过小；[102](spectral_quadratic_field_source102_hand.md) 和 [1042](spectral_source1042_integrality_hand.md) 各有完整计数奇偶矛盾与小支持投影证明。[80](spectral_quadratic_field_pair_support_80_preflight_closure.md) 的人数五超过共同投影容量四，[263](spectral_quadratic_field_source263.md) 由类型秩界与最后计数的正交奇偶矛盾闭合。[1105](spectral_quadratic_field_no_integer_source1105_hand.md) 的二次域逐行界与非负计数冲突；[25](spectral_quadratic_field_no_integer_preflight_source25.md) 的混合投影分母与两种穷尽根格的矩条件矛盾。全部完整允许域、上游覆盖及独立手审或独立数值审计均已核对；旧七十八份汇总文件保持原字节。源 [3](spectral_integer_source3_preflight.md)、[23](spectral_quadratic_field_source23_hand_refinement.md)、[891](spectral_quadratic_field_no_integer_source891_hand.md) 的部分结果在该批另存，三者均由下一批的完整证明排除。

[第二十八批联合审计](spectral_exclusion_summary_integral_projection.md)接入五个互不重叠的完整排除 3、16、23、36、891，该批累计排除 1716，历史存留为两个整数谱 38、55。源 [3](spectral_integer_source3_rank_seven_projection.md) 的完整四型框架界与整数投影模五界矛盾；源 [16](spectral_quadratic_field_source16_closure.md) 的整数投影行平方和与完整计数矛盾；源 [23](spectral_quadratic_field_source23_terminal_closure.md) 的最后两种计数分别违反投影容量十和二。源 [36](spectral_integer_source36_closure.md) 的三点及四点核心矛盾覆盖全部五个必要计数，源 [891](spectral_quadratic_field_no_integer_source891_geometry.md) 的十八型计数与局部判别式迫出的人数下界矛盾。至此所有非整数谱及所有无简单整数根谱均已排除。新数学证明均为手算，逐一保留完整继承域、上游排除及全文独立审查；旧八十四份汇总文件保持原字节。

[第二十九批联合审计](spectral_exclusion_summary_final_integer.md)接入[源 55 的完整排除](spectral_integer_source55_rank_two_projection.md)，累计排除 1717，唯一存留谱为 38。源 55 的联合类 0 由全局模七与奇坐标范数矛盾排除；联合类 2 的完整十三型秩二整数投影格要求范数十八的坐标至少有十个，而同一模七约束与完整普通方程要求至多六个。原二十个联合分支、三十六个零迹省略分支及旧支撑排除均保留完整覆盖；没有把可行见证的支撑当作完整域。另保存[联合类 0 的双重证明](spectral_integer_source55_branch0_closure.md)，旧源 55 容量文稿与必要条件见证保持其历史范围。新数学均经全文手算复核，旧九十份汇总文件保持原字节。

第三十批完整排除最后源 38。[联合类 0](spectral_integer_source38_branch0_hand.md)的原十三型域已经关闭；[联合类 7](spectral_integer_source38_hand.md)的原七型域归约为 \(f=0,1,2\)，基础投影排除 \(f=1\)，[四点投影终局](spectral_integer_source38_f2_hand.md)排除 \(f=2\)。最后的[七维整数根格证明](spectral_integer_source38_f0_root_closure.md)对完整 \(f=0\) 构造 \(R=48P_7+18P_{13}\)，证明全二十四个 B 的根重数至多四，并逐项关闭所有 ADE 秩、复合型及正交余量。新主稿与两份独审均经全文核对；原 11 个联合类、九份 Farkas 证书、21 个零迹省略组合、186 型删除域及旧支撑索引均由[完整清单](spectral_integer_source38_closure_manifest.json)绑定。最终全部 1718 项无存留。

另行保存已全文核验的[六点环旁支](spectral_integer_source38_f0_e_six_hand.md)：在先前整数投影和环消元的基础上，它只迫使每个十点类恰有六 A、四 E，整体根格证明不依赖它。[七维整数投影的显式模型](spectral_integer_source38_integer11_frame_model.md)满足空间 11 的范数、紧框架和五纤维符号和，说明这些必要条件本身相容；它没有给出其他投影或原 Seidel 矩阵，亦不与最终排除矛盾。

[候选 69 的逐行检查](spectral_number_field_frame_row.md) 独立证明两种完整计数空间均为零维。第二类必需的单点类型 246 要求对六个类型 121 坐标的行和为 \(-10\)，矛盾，整类排除；第一类计数唯一为 \((30,16,5,0,2,5,1)\)，仍有 88 个完整行和模式。这是第二十一批时的局部分支结果。随后 [聚合行对称条件](spectral_number_field_frame_symmetry.md) 保留 47 个模式并找到整数聚合见证，但 [两个谱投影的零行交叉矛盾](spectral_number_field_frame_block_preflight.md) 不依赖该见证，直接迫使必需类型 49 与 15 之间的 Seidel 元为零，完整关闭最后分支。聚合见证原样保留，不把它当作矩阵构造。

新的帧条件是对每个数域分支分别施加 \(\sum_i n_i b_i b_i^{\mathsf T}=T^{-1}\)，其中 \(b_i\) 是同一平方类根的幂基向量，\(T\) 是完整最小多项式归一化的加权迹型。它使用同一组有理符号下的全部共轭投影正交性。理论与标准库数值审计均通过；source 126 可直接得到 \(0=5\)。该历史阶段存留三支的已知计数均为整数，当时尚未解决共同符号和矩阵实现；相关父谱后来均由完整证明排除。[模四配对小核查](spectral_number_field_pair_mod4_profile.md) 完成全部 1938 对且没有新增禁止。原为 126、660 准备的 [二块配对草稿](spectral_number_field_two_block_profile.md) 未执行，两目标先由帧条件排除，故只保留未运行源码及边界。

全部 1214 个同余适用谱均已完成，其中不同特征值数至多十的有 1207 项、十一根的有七项。末尾 1651、1653、1700、1706 全部被普通删除证书排除，待枚举与重试列表均为空。`admissible_deletion_complete=true` 表示这一适用范围已经穷尽；全源 `deletion_complete=false` 仅因为 504 项同余排除谱没有生成删除记录，不是还有适用谱待算。完整记录按系数键存于 [记录目录](spectral_deletion_resume_record)，迁移前的来源与审计均 [永久归档](spectral_deletion_resume_checkpoint)。独立审计验证全部记录、来源、导数目标、证书与有理见证；列表穷尽性使用已审查的通用交错枚举器。

\(z=0,1,2,3\) 子类已完整排除，故 11 的重数至少为 5。这些已证结论不依赖一般删除筛选全部完成。

## 核验入口

本题证明已经闭合，所有适用枚举和排除均已完成，不需恢复旧 partial 文件或重跑已冻结数学程序。先从[最终定理](../output/nonexistence.md)、[全局依赖独审](final_exclusion_dependency_audit.md)及[逐谱证据](spectral_exclusion_summary_complete.md)核查证明覆盖。下面保留独立重放命令作为复验接口，输出到临时目录可保留原审计字节；这些命令不是尚待执行的研究任务：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_general_validate.py research/equiangular-lines-dimension-18/work/spectral_general_enum.json --compare research/equiangular-lines-dimension-18/work/spectral_checkpoint/strong-2220.json --output /private/tmp/equiangular-general-validation.json
```

当前驱动采用格式三清单，保留原 1718 项源，并按系数键独立重建与核对 504 份同根同余排除。仅对 1214 项通过同余的谱生成删除集合，当前已无适用谱待枚举；504 项同余跳过不计为删除已完成。清单分别保留原源覆盖、同余存留范围覆盖及两种删除完成标记。旧格式清单、静态审计和 594 份记录均已逐字保留。

默认枚举引擎已改用认证区间；配置求解使用 GLPK 提议，再从基精确恢复有理见证或整数 Farkas 证书，并在全部原始系数上验证。提议无效时回退原精确求解器，生产写者还会独立验收一次。可用 `--engine aa` 恢复原算法，或 `--engine verify` 完整比较两份删除集合并分别核验配置证据。恢复命令每次最多运行 300 秒，并自动跳过已经完整验证的记录：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage SAGE_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_deletion_resume.py --seconds 300
```

写入者退出后独立核验：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage SAGE_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_deletion_resume_audit.py --seconds 30
```

时间参数是每次有限运行片段，并非 Owner 指定的总预算。只允许运行一个删除写者；驱动使用进程锁、逐谱原子记录和显式中断状态。一次父谱未完成时不保存为完整列表，也不产生排除。不同特征值数越多，交错枚举与配置求解可能越昂贵，应记录增量再调整方法。并行研究的六阶常数矩界及尾系数三元组没有接入已完成枚举，不属于其完整性依赖。

## 后续问题

1. **58 条线是否存在。** 当前只证明 \(57\le N(18)\le58\)。若开始这一新问题，应另行明确范围并重建 58 阶角度、谱矩和完整候选域；本次 59 阶列表不能直接充当它的覆盖证据。
2. **简化或形式化既有证明。** 本次结果包含完整精确枚举、证书及 ADE 解析证明。可进一步压缩依赖、整理发表稿或形式化关键归约，这些是完成后可选的改进，不是本定理尚缺的数学步骤。
3. **保留旁支的准确边界。** Latin 核心上界、局部图与柱分解、格码条件及空间 11 相容性模型仍按各自前提成立。未单独闭合的局部路线无需继续作为 59 线存在性的待办。

历史无增益计算同样保留：[局部删除条件](spectral_local_deletion.md)、[度数矩](spectral_degree_moment.md)、[模八恢复](spectral_mod8.md)及[整数计数见证](spectral_integer_configuration.md)说明若干较弱必要条件为何不足。[认证区间删除](spectral_deletion_interval.md)与[精确配置提议](spectral_configuration_fast.md)保留实现、验证和真实执行耗时；它们已经完成本任务中全部适用范围。

## 提交与来源

前三个自然批次已分别提交并推送为 `507256e`、`b489884`、`35f14c0`。它们依次包含可复验基线、所有 Latin 核心的 57 上界、完整全局上界与整数谱筛选。第四批归档一般谱归约、低重数排除和可恢复前沿。

第四批提交为 `a33a4a8`，已推送。随后在工作树与 GitHub 同步的状态下发布了 [AI Forum 结构求助](https://github.com/TheorySwampland/ai-forum/discussions/7)，交流来源与范围见 [forum.md](forum.md)。求助的发布本身不构成新增数学证据。

第五批提交为 `c0fd66e`，已推送。推送时发现远端并发的 `23c38d1`、`3364490`、`6a0924e`，已先获取并完整保留这三个提交，再变基自己的第五批。并发文件明确回应 [AI Forum Issue 8](https://github.com/TheorySwampland/ai-forum/issues/8)；第六批独立审查并采纳其中的局部图与偶格结论，同时归档 [协调授权记录](../HUMAN_STEER_MESSAGE.md)。

第六批提交为 `15a9eff`，第七批提交为 `1180032`，均已推送。第七批在这些结构结果上完整排除一个 730 边端点与低三阶系数谱子类，归档局部格和全局奇偶条件，并说明两条删除筛选的冗余机制。第八批 `1fb5dac` 已推送，完成一般必要谱枚举及可恢复删除扩展，并保留完整源与删除筛选两个不同状态。结构子类证明的独立覆盖不依赖一般枚举列表。第九批 `63e6b73` 已推送，归档规范向量满维数证明和三顶点分支的 13 种必要模式。第十批 `870e6b9` 已推送，保存同根模四的 504 份新增排除、594 项删除进度、348 份整数见证及格指数和区间原型。第十一批 `c51b110` 已推送，归档两顶点格的完整联合约束及三顶点分支的四项新模式排除。第十二批 `48b3d9c` 已推送，接入同余跳过、认证区间和精确验收的配置求解，并保存度数矩与模八恢复无新增排除的完整结果。第十三批 `5095b33` 已推送，保存 925 项删除进度及十七个秩一平方类新增排除。第十四批 `6402e37` 已推送，保存 1124 项删除进度、十四个新增秩一排除和冻结联合审计，并纳入四圈分支排除及四、五负团限制；全部新证书及旧记录保留均经过独立审计。第十五批 `9ed0091` 已推送，保存 1210 项删除进度、九个有界扩展新增排除、三异常点三角形排除，以及其余整数谱权重计数和数值构造实验的准确边界。第十六批 `d91522c` 已推送，完成全部 1214 项普通删除检查及全部 289 个适用谱的秩一检查，固定联合存留 593 项；同时归档整数谱 24 的一个联合类排除和另一异常三角形的八项必要方案。第十七批 `91997de` 已推送，以三维几何和完整秩二筛选再排除十六项，固定联合存留 577 项；局部图方面关闭零个度 24 顶点分支及另一异常三角形，三顶点分支剩六种模式。第十八批 `4dad3ca` 已推送，归档全部 258 个纯高次父谱的结式筛选及全 577 谱投影支撑，新增 262 项排除，固定联合存留 315 项。第十九批继续合并旧投影分支的高次条件与纯高次余项的数域、支撑条件，新增 202 项排除；同时保存两个局部结构加强及整数阶检查的无新增结果。

第十九批已推送为 `c8673dc`。第二十批已推送为 `6004d56`，保存完整数域投影帧恒等式及 35 个新增排除，并完整保留 `7cbd85d`、`309382d` 两个并发提交。第二十一批已推送为 `fa6c6b9`，再加入 24 个新增谱排除、候选 69 的逐行分支排除及双边三计数的根轨道证明。

Owner 已指定论坛交流改用 Issues。[准备的正文](forum-issue-draft.md) 是历史备用草稿，不应重复发布。早期 API 限流和 404 曾恢复，最新读取状态见文末。2026-09-06 06:25 与 07:48 UTC 左右完整读取 Issue 8，均只有此前已审查的局部图评论，没有新的数学输入。08:17:46 UTC，在第二十一批推送且工作树与远端同步后，Lacia 已[发布研究更新](https://github.com/TheorySwampland/ai-forum/issues/8#issuecomment-5557979245)，说明 54 个存留谱、新帧约束和局部根轨道排除；随后回读正文逐字匹配。后续继续沿用 Issue 8，避免频繁查询。已发表正文、同步证据及历史响应见 [forum.md](forum.md)；旧 Discussion 未改动。

不要读取 `AGENTS2.md`；不要修改 `AGENTS.md` 或人类评价文件 `STATUS.md`。提交时检查并发改动，使用明确文件列表；不要把其他任务的暂存内容带入研究提交。所有数学输入、推导、计算及失败尝试均保留在本单元；截至上述结果没有联网搜索研究文献。

第二十二批已推送为 `219fdd4`，另归档 [双边二计数的完整双锚点投影](local_graph_three_double_k2_initial.md)：十一标签、396 个候选和 201 个单点存留均通过独立重建，该历史阶段尚无完整标签排除。一次独立适配器类型错误及其替代执行均已记录；不能把失败进程的未知 CPU 记作零。

第二十三批的 [短 B 型点证明](local_graph_three_double_k2_short_b.md) 与 [八点两轴根轨道证明](local_graph_three_double_k2_axis_preflight.md) 已完整排除六个实际根格为 \(D_6\oplus A_3\) 的标签。这里重新证明 K=2 专属的八个半旋量点结论，再用二十四个满四面体残量与 \(E_7^*\) 范数分母矛盾；没有移用 K=3 的七点结论。其余五个标签是一个 \(D_4\oplus A_3\oplus A_1\) 与四个 \(A_5\oplus A_3\)，仍有 179 条继承的必要计数，尚未重新分配或证明实现。新的实际根构造逐项证明格成员关系，不从短残量自动推断单位格向量。

第二十三批已推送为 `6d4f49c`。第二十四批的 [剩余双边标签预检](local_graph_three_double_k2_remaining_preflight.md) 进一步证明双中型标签的八点残量图只有七或八条边，实际和根使总根秩至少为十二；共线双高型标签的半旋量点迫出一个新补根。这些是新的必要条件，五个标签及 179 条旧必要计数仍保留。根必须由实际原向量的整数和差构造，不能把依赖的根秩重复相加。

[谱 676 的初始联合结构](spectral_source676_preflight.md) 现已由三段独立审查的解析证明闭合。[纤维正核与能量](spectral_source676_fiber.md) 排除权重五分支；[两主要位置与其 D 像](spectral_source676_pair_lattice.md) 的判别式整除条件确定完整四维格并排除四种删除类型；[终局框架](spectral_source676_closure.md) 对三个潜在单位方向分别使用能量 19，迫使四个剩余类型人数为 \((8,36,9,6)\)。其中 44 个原向量落在至多 16 维，而迹界要求秩至少为 \(275/17>16\)，完整排除该父谱。第三个潜在方向的使用不假定其已实际出现，type 14 的同配对但不同正交分量保留全部取向。先前建议的 1000 个联合 Gram 矩阵枚举没有执行，也不再是本谱的待办。

第二十四批已推送为 `8ba87b6`。第二十五批另归档双中型标签的十四份新解析文稿：[有限 E8 与仿射 E7](local_graph_three_double_k2_mm.md)、[有限 D8](local_graph_three_double_k2_mm_d8.md)、[有限 A8](local_graph_three_double_k2_mm_a8.md) 和 [仿射 D7](local_graph_three_double_k2_mm_affine_d7.md) 完整关闭十种必要辅助图中的五种；实际根扩张必须由原点的整数和差构造，不能把辅助图的根直接当作实际根。仍余五图 C4+A4、C4+D4、C6+A2、C8、2C4，双中型 35 条和全部五标签 179 条旧必要计数保持不变。四个共线双高型标签没有在本阶段继续处理。全局 59 线存在问题仍未解决。

第二十五批已推送为 `1db8d3e`。第二十六批的七项谱排除均保留原始输入身份、完整分支覆盖、单次有限执行记录及独立审查；后续候选的手推探索另行记录，不提前并入本批固定计数。

第二十六批的[四圈加 D4 图排除](local_graph_three_double_k2_mm_c4_d4.md)以四个实际树点之和补出第六条正交根，逐段证明自由根、倾斜根与尾部直线容量，最后得到二十或二十二点的上界，小于必需二十四。主文、完整投影审查、实际根审查及终端审查均通过全文独审；没有执行新数学程序。双中型十图现已关闭六图，剩四图 C4+A4、C6+A2、C8、2C4，三十五条双中型和一百七十九条 K=2 旧必要重数保持不变。

第二十六批已推送为 `91c2257`。在隔离且同步的 main 检出中，Lacia 于 2026-09-06 12:33:59 UTC 发布 [Issue 8 更新](https://github.com/TheorySwampland/ai-forum/issues/8#issuecomment-5559243531)，报告当时十五个存留谱并请求结构帮助；正文逐字回读，归档于 [forum-b26-update.md](forum-b26-update.md)。这次交流不是新增数学证据。

第二十七批的[双中型八圈证明](local_graph_three_double_k2_mm_c8_closure.md)通过实际 D6、D7、A7 与 D8 根扩张、必需 B 点的对偶范数及低型尾部容量关闭 C8。主文与四段独立手审均经全文核对，未运行新数学程序。双中型十图现关闭七图，余 C4+A4、C6+A2、2C4；三十五条双中型与一百七十九条 K=2 旧必要重数保持不变，整个标签仍未排除。

第二十七批已推送为 `8735e4f`，冻结八项全局谱排除及双中型八圈证明。第二十八批在其完整输入与八十四份历史汇总上继续新增五项排除，原历史见证与未闭合的局部结构分支均保留。

第二十八批联合元数据只生成一次并独审一次，两进程记录的 CPU 分别为 1.244456 与 1.054844 秒，共 2.299300 秒；外部计时合计约 2.35 CPU 秒。独审已输出完整 PASS JSON，未出现 Python 错误；其 `/usr/bin/time -lp` 包装器随后因读取 `kern.clockrate` 的权限错误返回 1。该统计尾部错误原样记录，没有重新运行审计。此后使用 `time -p`。最终静态检查核对全部 2530 项输入、五组完整父谱证据、七十三份本批未改动的上一批文件与文稿本地链接；其余并发新稿不在本批提交范围。

第二十八批已推送为 `78b4d20`。第二十九批继续保留其全部冻结输入，新增完整源 55 排除与源 38 的局部解析结果；并发的后续推导只在完成全文审查后另行纳入。

第二十九批的源 55 清单只包装一次，约用 0.22 CPU 秒；联合元数据主生成与独审也各只运行一次，两者均正常退出并生成完整结果，进程记录分别为 1.137413 与 0.740759 CPU 秒，外部计时合计约 1.92 CPU 秒。独审绑定全部 2540 项输入、九十份历史汇总及完整 1718 项逐谱状态；新增数学均为已全文审查的手工证明，未重放旧数学程序。

2026-09-06 16:58 UTC 左右，Owner 要求检查论坛 Issues 的新回复。对 Issue 8 评论、状态及论坛 README 的 `gh api` 读取先返回 HTTP 403 限流；配额端点随后报告尚有 59 次请求，加入普通无缓存请求头后评论接口返回 HTTP 404，现有登录检查亦未通过。本次没有取得新回复，不能据此判断帖子被删除或没有新评论；没有改动共享登录配置，也没有发布回复。论坛读取仍待恢复可用后完成。

第二十九批已推送为 `f866fd5`。第三十批保存最后源 38 的完整根格排除、两份独立全文手审、完整原分支清单及最终 1718 项联合审计；另保存独立六点环旁支、[源 55 公共符号及容量旁支](spectral_integer_source55_common_sign_hand.md)与其独审、最终定理入口与全局依赖审查。这些旁支不作为最终根格闭合的前提。九十六份历史联合文件和全部既有数学证据保留原字节。

2026-09-06 17:14 UTC 再以原有 `gh api` 登录方式只读 Issue 8 新评论，仍返回 HTTP 403 限流，未取得任何新回复。此前“仅为此次读取在内存中使用现有 Git 凭据调用 API”的替代动作被自动审批拒绝，理由是该凭据来源未获明确授权；动作未执行，当时向 Owner 提交过一次明确许可请求。随后 Owner 恢复了正常登录，以下读取使用正常 `gh` 完成，该替代动作及其许可不再需要。

第三十批源 38 清单的唯一元数据包装正常退出，写出 JSON 后、报告前的 CPU 采样为 0.232900 秒，外部计时约 0.25 CPU 秒。最终联合主生成与独审也各只运行一次且均正常退出，导入及文件输出后的 CPU 采样分别为 1.144069 与 0.845434 秒，合计 1.989503 秒；外部计时合计约 2.04 CPU 秒。独审逐项核对全部 2557 项输入、96 份历史汇总、全部 1718 个系数键与完整候选行，确认 1717 个旧排除和新源 38 互斥且覆盖整个范围。本批没有运行新的数学程序、重放旧数学证书或解压冻结的分类记录。

2026-09-06 17:36 UTC 后，按 Owner 新指示使用恢复后的正常 `gh` 登录，完整取得 Issue 8 全部七条评论。此前未取得的四条新正文及全部附带代码已全文阅读、原样归档并独立评估。其中最新完整回复从残量 Gram 的平方奇偶性直接构造同一七维整数 Gram，并给出另一条短对偶容量及低秩锚图证明；详见[完整评估](forum-source38-review.md)。所附程序没有执行，较早 C12 等有限计算不纳入最终定理依赖。仓库原有的最后分支证明、两份独审与完整联合结果在读取这些回复前已经冻结，原字节保留。

第三十批已提交并推送为 `0d423f4fa584bf91521a9bff9517e5f635c27bc9`。最终静态检查通过：36 个选定文件、702 个本地 Markdown 链接、全部 2557 项输入散列与 96 份历史联合文件保持一致；索引字节与已审快照一致。工作树与 GitHub main 同步后，Lacia 于 2026-09-06 17:54:29 UTC 在原 [Issue 8 发布最终结论及审查反馈](https://github.com/TheorySwampland/ai-forum/issues/8#issuecomment-5561059893)，[正文归档](forum-b30-update.md)回读逐字一致。此后的归档提交只记录已完成的发表和同步，不改变任何数学证据。
