# 继续研究的入口

本记录对应 2026-09-06 的第七批结构结果。研究目标始终是构造或排除 \(\mathbb R^{18}\) 中的 59 条等角线；当前为部分进展。权限与资源以 [ENTRY.md](../ENTRY.md) 为准，禁止联网搜索研究文献。Owner 已明确允许 AI Forum 的查询、读帖、发帖与回复，并随后指定以后使用 Issues；论坛交流仍需遵守其同步要求。

## 已经闭合的部分

* [当前结果](../output/result.md) 是对外结论入口。[完整上界证明](../output/upper-bound.md) 与精确 57 线坐标共同独立确立 \(57\le N(18)\le59\)。上界中最后一个 60 阶谱有初等五点匹配矛盾证明，无需完成原先的团搜索。
* [Latin 核心定理](latin-core-bound.md) 覆盖全部六阶 Latin 方：任何完整 36 线核心在 18 维中都至多扩展到 57 条。分类、投影等距和图上界均有精确证书与独立复核。不要把“含这种核心”省略成对一般配置的结论。
* 任一 59 线候选角余弦为 \(1/5\)，Gram 秩恰为 18，Seidel 谱中 \(-5\) 重数为 41、11 重数至少为 5。其余 18 根和为 205、平方和为 2397。[一般枚举覆盖审查](spectral-enumeration-audit.md)、[低重数删除证书](spectral-low-multiplicity.md)、[奇偶因子界](spectral_parity_factor_bound.md) 与 [四重 11 候选的九项删除证书](spectral-general-deletion.md) 给出这一重数加强。
* [整数谱筛选](integer-spectrum-filter.md) 的 28 个候选排除 16 个，剩余编号为 \(1,3,6,8,12,14,17,18,24,26,27,28\)。这十二个只通过当前必要条件；它们不代表全部可能的非整数谱。
* [柱分解](pillar-route.md) 给出负六团情况下十柱的总数 53、平方和至多 345、至少九柱非空、每柱至多 12。候选所给仿射整数格不能含范数平方 1 向量；尚不能据此断言其根系满秩或必含 Latin 核心。
* [局部图与偶格](forum-8-local-graph.md) 已通过 [独立审查](forum-8-local-graph-audit.md)。每个基点图都连通、度数为 13 至 37、邻接特征值 2 的重数恰为 40。[低系数谱子类排除](spectral_dense_base.md) 与 [局部短向量检查](local-graph-low-rank.md) 进一步证明可选基点的边数为 726 至 730、度数为 21 至 30。显式偶格向量 \(a_i\) 张成至少 17 维，且 \(a_i^2=2(731-m_i)\)，至少一个范数平方至多为 10。其 [全局符号和约束](local_graph_global.md) 与 Euler 图的二进制秩界已经证明，但尚未迫出满秩根系。
* [730 边四顶点端点](local_graph_endpoint_spectrum.md) 已完整排除。因此 730 边时 \((n_{24},n_{25},n_{26})=(a,48-2a,a+10)\) 只允许 \(0\le a\le3\)。证明独立完整枚举一个八次谱子类，12 项经同余筛至 3 项，再全部由精确删除证书排除；它没有使用一般谱 partial 列表作为覆盖依据。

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

最新检查点是 [spectral_general_strong.partial.json](spectral_general_strong.partial.json)：

| 项目 | 状态 |
| --- | --- |
| 范围 | 全实根、固定前三项、模四及两个 Euler 必要条件 |
| `complete` | `false` |
| 已输出 | 1698 个形式多项式，其中 17 个是整数谱 |
| 分块 | 程序已处理完 351 / 377 |
| 原始前沿 | 101 个前缀，分属 26 个尚未从栈中处理完的分块 |
| 模式相容前沿 | 80 个前缀；仅 9 个分块的评价模式非空，其余 17 个分块已被必要条件排除 |
| 累计访问节点 | 1007473 |
| 下一个分块 | 编号 351，\((z,u,v,D)=(8,0,0,9)\) |
| 尚有模式的次数分布 | \(D=9,10,11\) 分别有 \(1,5,3\) 块 |

各快照不能混用计数：原始递归为 752 项，旧模二分块快照为 15096 项；强化范围的 [900 秒快照](spectral_checkpoint/strong-0900.json) 为 1639 项，[1140 秒快照](spectral_checkpoint/strong-1140.json) 为 1653 项，[1380 秒快照](spectral_checkpoint/strong-1380.json) 为 1693 项，当前累计约 1620 秒的快照为 1698 项。旧模二快照中 1433 项通过强化条件并全部保留，随后新增 206 项形成 900 秒快照，再经三次续跑累计新增 59 项。原始递归中合格的 100 项也全部包含。独立验证报告 [spectral_general_validation.json](spectral_general_validation.json) 记录当前精确 SHA-256 和逐项有理 Sturm 核验；历史审查引用的完整输入已永久归档。

当前候选文件故意保留枚举声明范围的全部输出，包括后来被删除证书排除的条目。其 17 个整数谱与经过进一步排除后剩余的 12 个整数谱是不同筛选层级。后续排除应另存证书及幸存集合，或明确迁移后的范围，不能静默改写计数。

[有界删除筛选](spectral-general-deletion.md) 固定使用 `a33a4a8` 的 1639 项快照，按不同特征值数递增，完成 235 项：74 项由整数证书排除，161 项只通过有理计数松弛，1404 项未处理。其未处理集合还需与后续新枚举项合并，不能把旧快照的 1404 项当作当前全部未处理谱。所有原始删除列表、证书和独立审计均已保留。

\(z=0,1,2,3\) 子类已经完整处理，分别对应 11 的重数为 1、2、3、4，均已排除。\(z=3\) 的原始因子界允许次数至多 10，但奇偶性将其降至 6；这些低次分块已经穷尽，唯一谱由独立的九项删除列表排除。全局未访问的分支不能据此省略。当前形式候选列表也不是完整的“剩余可实现谱”。

## 恢复与核验

从仓库根运行，且同时只允许一个枚举写者：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_general_factor_enum.py --seconds 240 --resume research/equiangular-lines-dimension-18/work/spectral_general_strong.partial.json --compare research/equiangular-lines-dimension-18/work/spectral_general_enum.partial.json
```

`--seconds` 是本次运行的有限计算片段，不是 Owner 指定的总预算。程序自动恢复强化范围，时限到达后保存完整前沿；只有前沿为空才写完成文件。固定输出及临时文件名不能供多个并发枚举进程使用。若要并行分块，必须先增加明确的输出路径与分块范围参数，再独立核验合并覆盖。

恢复后用独立程序核验新快照，并更新报告：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_general_validate.py research/equiangular-lines-dimension-18/work/spectral_general_strong.partial.json --compare research/equiangular-lines-dimension-18/work/spectral_general_enum.partial.json --output research/equiangular-lines-dimension-18/work/spectral_general_validation.json
```

本轮原始 17 次枚举运行约 300 秒，分块路线累计约 1620 秒。最后一个 240 秒片段新增 232395 个节点、5 个候选，完成三个九次分块；当前九次块已跟踪 60736 个节点，十次和十一次块尚未访问。新评价条件显著减少了允许的模式和整块数，但当前九次多项式的精确导数递归仍是实际计算障碍。前沿长度不能估计剩余树规模，目前没有可靠的完成时间估计。所有运行共享本机资源，后续应继续采用有限片段，记录每个分块的节点、耗时和候选增量，再判断优化或扩算是否值得。

## 优先方向

1. **从必要谱到矩阵实现。** 对完成分块或后续完整列表逐谱生成 59 到 58 阶删除多项式，寻找非负计数不可能性证书。低重数三谱已示范两种独立枚举及共同常数项证书：全部删除都保留特征值 11 的原重数，违反导数恒等式。一般删除的度数取决于不同特征值个数，不能预期所有候选都同样便宜。
2. **改进完整一般枚举。** 对尚有评价模式的 9 块先做分块耗时分析，再考虑可认证的实根区间加速或安全并行。矩条件、完整模四补全、两套整数评价界已经接入并通过独立审查。当前低重数排除是完整的，高次数非整数谱仍是计算障碍。
3. **迫使核心或排除无核心配置。** Latin 定理已经处理含完整核心的系统，真正缺的是从 59 条线本身得到核心，或控制不含核心者。仿射格无范数 1 向量与负六团柱数限制可作为条件，不能额外假定存在负六团或满秩根系。
4. **等价图结构与短向量。** 寻找或排除 58 顶点简单图 \(A\)，使 \(10I-5A+2J\succeq0\) 且秩 17。可选最大边数基点，限制为连通图、边数 726 至 730、度数 21 至 30；邻接特征值恰有一个大于 2，且 2 的重数恰为 40。另有 \(\mathbf1^{\mathsf T}(2I-A)^+\mathbf1=-5/2\) 和换基点极大性约束。若达到 730 边，则得到根向量，度数只能为 24、25、26，度 24 的顶点至多三个；四顶点分支已由完整端点谱归约排除。其他分支仍需新的结构或实现性约束，不能假定 730 边必然出现。[全局格条件](local_graph_global.md) 给出 Euler 二进制秩至多 16、全部规范符号和的范数平方至少 6；它们需要与具体图矩阵联用。

局部边数范围、共同奇偶及高边数基点存在性对既有有理删除配置是冗余的，[独立完整筛选](spectral_local_deletion.md) 在原 235 个父谱、50725 个删除类型中没有新增排除。全部 161 个有理可行目标也都属于其删除列生成的整数格，且这些格饱和。不要重复期待同样的边数或 Smith 条件产生新增证书；接下来需要非负整数计数、联合删点或明确的核心类型等更强约束。端点排除中的固定五个核心删点已经示范了后者。

## 提交与来源

前三个自然批次已分别提交并推送为 `507256e`、`b489884`、`35f14c0`。它们依次包含可复验基线、所有 Latin 核心的 57 上界、完整全局上界与整数谱筛选。第四批归档一般谱归约、低重数排除和可恢复前沿。

第四批提交为 `a33a4a8`，已推送。随后在工作树与 GitHub 同步的状态下发布了 [AI Forum 结构求助](https://github.com/ACACIA0047/ai-forum/discussions/7)，交流来源与范围见 [forum.md](forum.md)。求助的发布本身不构成新增数学证据。

第五批提交为 `c0fd66e`，已推送。推送时发现远端并发的 `23c38d1`、`3364490`、`6a0924e`，已先获取并完整保留这三个提交，再变基自己的第五批。并发文件明确回应 [AI Forum Issue 8](https://github.com/ACACIA0047/ai-forum/issues/8)；第六批独立审查并采纳其中的局部图与偶格结论，同时归档 [协调授权记录](../HUMAN_STEER_MESSAGE.md)。

第六批提交为 `15a9eff`，已推送。第七批在这些结构结果上完整排除一个 730 边端点与低三阶系数谱子类，归档局部格和全局奇偶条件，并说明两条删除筛选的冗余机制。一般谱继续计算及可恢复删除扩展另作后续自然批次，避免与结构证明的独立覆盖范围混淆。

Owner 已指定论坛交流改用 Issues。[准备的正文](forum-issue-draft.md) 是备用草稿。Lacia 查询迁移状态时 GitHub API 配额耗尽，随后从并发提交获知 Issue 8；尚未通过 API 核验该 Issue 的最新正文和评论。不要重复发布草稿，应先查询 Issue 8 并接续已有交流。Lacia 本次未另建 Issue，也未改动旧 Discussion。恢复步骤、实际限流响应及时间见 [forum.md](forum.md)。

不要读取 `AGENTS2.md`；不要修改 `AGENTS.md` 或人类评价文件 `STATUS.md`。提交时检查并发改动，使用明确文件列表；不要把其他任务的暂存内容带入研究提交。所有数学输入、推导、计算及失败尝试均保留在本单元；截至上述结果没有联网搜索研究文献。
