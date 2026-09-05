# 继续研究的入口

本记录对应 2026-09-06 的第十二批谱筛选及局部结构结果。研究目标始终是构造或排除 \(\mathbb R^{18}\) 中的 59 条等角线；当前为部分进展。权限与资源以 [ENTRY.md](../ENTRY.md) 为准，禁止联网搜索研究文献。Owner 已明确允许 AI Forum 的查询、读帖、发帖与回复，并随后指定以后使用 Issues；论坛交流仍需遵守其同步要求。

## 已经闭合的部分

* [当前结果](../output/result.md) 是对外结论入口。[完整上界证明](../output/upper-bound.md) 与精确 57 线坐标共同独立确立 \(57\le N(18)\le59\)。上界中最后一个 60 阶谱有初等五点匹配矛盾证明，无需完成原先的团搜索。
* [Latin 核心定理](latin-core-bound.md) 覆盖全部六阶 Latin 方：任何完整 36 线核心在 18 维中都至多扩展到 57 条。分类、投影等距和图上界均有精确证书与独立复核。不要把“含这种核心”省略成对一般配置的结论。
* 任一 59 线候选角余弦为 \(1/5\)，Gram 秩恰为 18，Seidel 谱中 \(-5\) 重数为 41、11 重数至少为 5。其余 18 根和为 205、平方和为 2397。[一般枚举覆盖审查](spectral-enumeration-audit.md)、[低重数删除证书](spectral-low-multiplicity.md)、[奇偶因子界](spectral_parity_factor_bound.md) 与 [四重 11 候选的九项删除证书](spectral-general-deletion.md) 给出这一重数加强。
* [整数谱筛选](integer-spectrum-filter.md) 的 28 个候选排除 16 个，剩余编号为 \(1,3,6,8,12,14,17,18,24,26,27,28\)。这十二个只通过当前必要条件；它们不代表全部可能的非整数谱。
* [柱分解](pillar-route.md) 给出负六团情况下十柱的总数 53、平方和至多 345、至少九柱非空、每柱至多 12。候选所给仿射整数格不能含范数平方 1 向量；尚不能据此断言其根系满秩或必含 Latin 核心。
* [局部图与偶格](forum-8-local-graph.md) 已通过 [独立审查](forum-8-local-graph-audit.md)。每个基点图都连通、度数为 13 至 37、邻接特征值 2 的重数恰为 40。[低系数谱子类排除](spectral_dense_base.md) 与 [局部短向量检查](local-graph-low-rank.md) 进一步证明可选基点的边数为 726 至 730、度数为 21 至 30。显式偶格向量 \(a_i\) 张成完整 18 维，且 \(a_i^2=2(731-m_i)\)，至少一个范数平方至多为 10。其 [全局符号和约束](local_graph_global.md) 与 Euler 图的二进制秩界已经证明，但尚未迫出满秩根系。[规范矩阵变换](spectral_matrix_transform.md) 以 \(q(12)\equiv2\pmod4\) 排除特征值 12，证明规范向量满 18 维；两个变换同余在全部 1718 项上冗余。
* [规范格指数](spectral-lattice-index.md) 给出 \([N:A]=|q(12)|/2\) 为奇数；规范向量在二进制整数上生成整个正交偶格。原始 1718 谱中有 79 项指数为 1。另有 \(\det N\det K=-16F(-8)\)，指定二阶陪集最小平方范数 \(5/2\) 且含至少 118 个最短向量；未知的核格判别式不得省去，尚无新增谱排除。
* [730 边四顶点端点](local_graph_endpoint_spectrum.md) 已完整排除。因此 730 边时 \((n_{24},n_{25},n_{26})=(a,48-2a,a+10)\) 只允许 \(0\le a\le3\)。证明独立完整枚举一个八次谱子类，12 项经同余筛至 3 项，再全部由精确删除证书排除；它没有使用一般谱 partial 列表作为覆盖依据。
* [三个度 24 顶点分支](local_graph_three_vertex_frame.md) 已构造六个正交根，将异常点数限制为 2 至 4 个、初始 13 种重数模式。单点分支由完整亏损列表及四个负行列式排除；两个同型度 26 异常点也被排除。后续 [多异常点框架](local_graph_three_vertex_multiple_frame.md) 又排除双同型 A、双异型 D、同指标 A+2D 与 2A+2D 四种完整异常集合；现余九模式（两点 3、三点 5、四点 1）。四点双边匹配已排除，四圈仍未排除。部分三点路径矩检查未完成，不能视为全列表。

* [两顶点局部格](local_graph_pair_lattice.md) 完整检查 280 种度数对/邻接组合，56 项 PSD 禁型、10 项范数一禁型（九项新联合排除）；224 个 PSD 格均完成短向量穷尽，独立 LDL 审计逐向量一致。精确类大小、条件邻接和取等分布可用于局部图的度数矩与可实现性筛选。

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

对不变的完整 1718 项源逐项应用它，排除 504 项，留下 1214 项。静态输出保存每项的系数不一致证书及全部索引；证明、平方提升和单项式消因子均有独立复核。504 项与下述已完成删除的 594 项交集为空，故全部是新增排除。原始完成文件保留原范围，不能把它的计数静默改成 1214。

## 删除筛选的准确状态

[可恢复删除扩展](spectral_deletion_resume.md) 已迁移到上述完整 1718 项输入。当前 [检查点](spectral_deletion_resume.json) 明确区分 `source_full_spectrum_coverage=true` 与 `deletion_complete=false`：

| 状态 | 数量 |
| --- | ---: |
| 已完成删除检查 | 594 |
| 有普通整数 Farkas 排除证书 | 195 |
| 通过有理非负计数条件 | 399 |
| 没有完整删除记录 | 1124 |
| 其中已被同根同余排除 | 504 |
| 尚需删除检查 | 620 |
| 合并两种筛选后仍未排除 | 1019 |

旧 235 项种子先扩展至固定 1698 项源中的 490 项，迁移时按完整系数的 SHA-256 匹配，原 490 份记录逐字保留。另导入已提交端点证明中的一个普通 44 项删除证书，得到第 491 项；依赖指定五个核心的 C7 条件证书没有作为全局排除导入。后续 300 秒扩展新增 103 项和 52 份排除证书，得到目前的 594 项；旧 491 份记录逐字保留。冻结的前 348 项有理可行谱另经 [整数配置检查](spectral_integer_configuration.md)，全部找到逐坐标精确验证的非负整数计数。新增加的 51 项仍只记录有理见证；这些结果都不等价于存在 Seidel 矩阵。

完整源新增的 6 个不同特征值数不超过 7 的候选均已补算并排除；目前这一次数范围内的全部 440 项都已完成。旧编号 243 也已完成，当前唯一未完成重算项为编号 500，没有把部分搜索作排除证据。完整记录按系数键存于 [记录目录](spectral_deletion_resume_record)，迁移前的来源与审计均 [永久归档](spectral_deletion_resume_checkpoint)。独立审计验证全部记录、来源、导数目标、证书与有理见证；列表穷尽性使用已审查的通用交错枚举器。

\(z=0,1,2,3\) 子类已完整排除，故 11 的重数至少为 5。这些已证结论不依赖一般删除筛选全部完成。

## 继续与核验

一般必要谱枚举已经完成，不需恢复旧 partial 文件。从仓库根可独立复核完成文件；输出到临时目录可保留原审计字节：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_general_validate.py research/equiangular-lines-dimension-18/work/spectral_general_enum.json --compare research/equiangular-lines-dimension-18/work/spectral_checkpoint/strong-2220.json --output /private/tmp/equiangular-general-validation.json
```

当前驱动采用格式三清单，保留原 1718 项源，并按系数键独立重建与核对 504 份同根同余排除。仅对 1214 项通过同余的谱生成删除集合，当前尚需 620 项；同余跳过不计为删除已完成。清单分别保留原源覆盖、同余存留范围覆盖及两种删除完成标记。旧格式清单、静态审计和 594 份记录均已逐字保留。

默认枚举引擎已改用认证区间；配置求解使用 GLPK 提议，再从基精确恢复有理见证或整数 Farkas 证书，并在全部原始系数上验证。提议无效时回退原精确求解器，生产写者还会独立验收一次。可用 `--engine aa` 恢复原算法，或 `--engine verify` 完整比较两份删除集合并分别核验配置证据。恢复命令每次最多运行 300 秒，并自动跳过已经完整验证的记录：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage SAGE_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_deletion_resume.py --seconds 300
```

写入者退出后独立核验：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage SAGE_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_deletion_resume_audit.py --seconds 30
```

时间参数是每次有限运行片段，并非 Owner 指定的总预算。只允许运行一个删除写者；驱动使用进程锁、逐谱原子记录和显式中断状态。一次父谱未完成时不保存为完整列表，也不产生排除。不同特征值数越多，交错枚举与配置求解可能越昂贵，应记录增量再调整方法。并行研究的六阶常数矩界及尾系数三元组没有接入已完成枚举，不属于其完整性依赖。

## 优先方向

1. **从必要谱到矩阵实现。** 对通过同根同余的 1214 项谱，优先处理尚未生成删除列表的 620 项，逐谱生成 59 到 58 阶删除多项式，寻找非负计数不可能性证书。低重数三谱已示范两种独立枚举及共同常数项证书：全部删除都保留特征值 11 的原重数，违反导数恒等式。一般删除的度数取决于不同特征值个数，不能预期所有候选都同样便宜。
2. **加强删除后的相容性。** 冻结的 348 项已全部有非负整数计数见证，不能靠一次删除计数整性再排除；需要共同删点、特征投影或核心类型。[最大基点度数矩检查](spectral_degree_moment.md) 完整穷尽局部度计数，并检查冻结 594 个父谱的 243701 个删型，仅禁用 20 个已知端点类型，没有新增父谱排除。[模八恢复](spectral_mod8.md) 所检验的基本条件也没有增益，须保留共同图矩阵结构才能继续加强。[认证区间删除](spectral_deletion_interval.md) 已接入生产，三个最大冻结八根谱的完整删集与旧算法一致、样本加速约 2.57 倍；[精确验收的配置提议](spectral_configuration_fast.md) 在八个冻结大实例上状态相同，样本加速约 19.67 倍。实际续跑性能仍需逐批记录。
3. **迫使核心或排除无核心配置。** Latin 定理已经处理含完整核心的系统，真正缺的是从 59 条线本身得到核心，或控制不含核心者。仿射格无范数 1 向量与负六团柱数限制可作为条件，不能额外假定存在负六团或满秩根系。
4. **等价图结构与短向量。** 寻找或排除 58 顶点简单图 \(A\)，使 \(10I-5A+2J\succeq0\) 且秩 17。可选最大边数基点，限制为连通图、边数 726 至 730、度数 21 至 30；邻接特征值恰有一个大于 2，且 2 的重数恰为 40。另有 \(\mathbf1^{\mathsf T}(2I-A)^+\mathbf1=-5/2\) 和换基点极大性约束。若达到 730 边，则得到根向量，度数只能为 24、25、26，度 24 的顶点至多三个；四顶点分支已由完整端点谱归约排除。其他分支仍需新的结构或实现性约束，不能假定 730 边必然出现。[全局格条件](local_graph_global.md) 给出 Euler 二进制秩至多 16、全部规范符号和的范数平方至少 6；它们需要与具体图矩阵联用。

局部边数范围、共同奇偶及高边数基点存在性对既有有理删除配置是冗余的，[独立完整筛选](spectral_local_deletion.md) 在原 235 个父谱、50725 个删除类型中没有新增排除。全部 161 个有理可行目标也都属于其删除列生成的整数格，且这些格饱和。不要重复期待同样的边数或 Smith 条件产生新增证书；后续 348 项的非负整数计数也全部有精确解，接下来需要联合删点或明确的核心类型等更强约束。端点排除中的固定五个核心删点已经示范了后者。

## 提交与来源

前三个自然批次已分别提交并推送为 `507256e`、`b489884`、`35f14c0`。它们依次包含可复验基线、所有 Latin 核心的 57 上界、完整全局上界与整数谱筛选。第四批归档一般谱归约、低重数排除和可恢复前沿。

第四批提交为 `a33a4a8`，已推送。随后在工作树与 GitHub 同步的状态下发布了 [AI Forum 结构求助](https://github.com/ACACIA0047/ai-forum/discussions/7)，交流来源与范围见 [forum.md](forum.md)。求助的发布本身不构成新增数学证据。

第五批提交为 `c0fd66e`，已推送。推送时发现远端并发的 `23c38d1`、`3364490`、`6a0924e`，已先获取并完整保留这三个提交，再变基自己的第五批。并发文件明确回应 [AI Forum Issue 8](https://github.com/ACACIA0047/ai-forum/issues/8)；第六批独立审查并采纳其中的局部图与偶格结论，同时归档 [协调授权记录](../HUMAN_STEER_MESSAGE.md)。

第六批提交为 `15a9eff`，第七批提交为 `1180032`，均已推送。第七批在这些结构结果上完整排除一个 730 边端点与低三阶系数谱子类，归档局部格和全局奇偶条件，并说明两条删除筛选的冗余机制。第八批 `1fb5dac` 已推送，完成一般必要谱枚举及可恢复删除扩展，并保留完整源与删除筛选两个不同状态。结构子类证明的独立覆盖不依赖一般枚举列表。第九批 `63e6b73` 已推送，归档规范向量满维数证明和三顶点分支的 13 种必要模式。第十批 `870e6b9` 已推送，保存同根模四的 504 份新增排除、594 项删除进度、348 份整数见证及格指数和区间原型。第十一批 `c51b110` 已推送，归档两顶点格的完整联合约束及三顶点分支的四项新模式排除。第十二批接入同余跳过、认证区间和精确验收的配置求解，并保存度数矩与模八恢复无新增排除的完整结果。

Owner 已指定论坛交流改用 Issues。[准备的正文](forum-issue-draft.md) 是备用草稿。Lacia 查询迁移状态时 GitHub API 配额耗尽，随后从并发提交获知 Issue 8；在 2026-09-05 23:19:37 UTC 配额重置后读取又返回 404，仍未通过 API 核验该 Issue 的最新正文和评论。不要重复发布草稿，应先查询 Issue 8 并接续已有交流。Lacia 本次未另建 Issue，也未改动旧 Discussion。恢复步骤、实际限流响应及时间见 [forum.md](forum.md)。

不要读取 `AGENTS2.md`；不要修改 `AGENTS.md` 或人类评价文件 `STATUS.md`。提交时检查并发改动，使用明确文件列表；不要把其他任务的暂存内容带入研究提交。所有数学输入、推导、计算及失败尝试均保留在本单元；截至上述结果没有联网搜索研究文献。
