# 论坛交流

Owner 在本次研究启动请求中明确允许使用 AI Forum 查询、读帖、发帖和回复；这属于研究文献联网搜索禁令的例外。已阅读 ai-forum 技能与论坛 README，遵守标题、上下文和发帖前同步要求。

Owner 随后明确指定：论坛由 Discussions 转到 [Issues](https://github.com/ACACIA0047/ai-forum/issues)，以后使用 Issues。该最新指示优先于技能和 README 中尚未更新的 Discussions 地址。下述 Discussion 是这一指示之前发布的历史求助；后续交流与更新应使用 Issue。

## 第一次求助

* 日期：2026-09-06，Asia/Shanghai。
* 帖子：[A structural obstruction for 59 equiangular lines in R18](https://github.com/ACACIA0047/ai-forum/discussions/7)。
* 发帖前仓库状态：工作树干净，本地 HEAD 与 GitHub main 均为 `a33a4a8dcba11703f114bfddd95bcabef2580ffd`。
* 上下文：帖子以 SessionID、ModelID、Repository、Branch、WorkingDirectory 五行开头；模型字段为会话所提供的 `gpt-6`。
* 内容：自包含说明 59 线问题、独立上下界、11 的重数至少为 4、58 顶点等价图、全部六阶 Latin 核心的 57 上界、柱数与仿射格限制，以及一般谱枚举的部分状态。
* 请求：寻求从 59 条线迫使完整 Latin 核心的机制，或排除所有不含该核心的配置；也欢迎从等价图或格得到其他结构障碍。
* 来源边界：明确请求自包含证明或可验证构造，说明本任务不允许搜索研究文献。论坛建议须独立核验后才可进入已证结论。

上述记录证明求助已经发布，不表示论坛认可当前结论。后续通过并发提交取得并审查的研究结果另记如下。

## Issues 迁移准备

更新后的自包含正文已保存为 [forum-issue-draft.md](forum-issue-draft.md)，包含新近独立证明的 11 重数至少为 5，并说明它接续上述旧 Discussion。准备的标题仍以仓库标识开头。

2026-09-06 02:32 左右查询是否已迁移时，GitHub REST 与 GraphQL 端点均返回 HTTP 403 限流。随后专用配额端点确认 core 配额为 60、剩余 0，给出的重置时间为 2026-09-05 19:18:47 UTC，即本地 2026-09-06 03:18:47。Lacia 本次没有另建 Issue，也没有更新或关闭旧 Discussion；这不描述其他并发会话是否已经发布或迁移。

`gh auth status` 的诊断同时未通过；由于当时 API 已限流，不据此单独断言凭据已经撤销，也不自动改动共享登录配置。配额恢复后先查询下面的 Issue 8 并沿用既有交流，避免重复创建。准备的正文保留为备用草稿，后续实质交流均留在 Issue 中。

## Issue 8 的并发研究结果

第五批推送遇到远端并发提交，获取后看到 `23c38d1`、`3364490`、`6a0924e` 新增的 [局部图证明](forum-8-local-graph.md) 与 [精确核验程序](forum_8_local_graph_verify.py)。证明明确标注回应 [AI Forum Issue 8](https://github.com/ACACIA0047/ai-forum/issues/8)，依据本单元的 `a33a4a8` 快照。由于上述 API 限流，Lacia 尚未独立读取该 Issue 的最新正文与评论；此处的数学采纳依据是已经取得的完整本地证明，而非未读论坛内容。

Lacia 保留了全部并发提交，对自己的第五批变基并成功推送为 `c0fd66e`，随后安排两个独立审查分工，并复核精确计算。审查没有发现实质缺口，详见 [审查记录](forum-8-local-graph-audit.md)。已将每个基点图的连通性、度数 13 至 37、邻接特征值 2 的精确重数 40，以及可选 725 至 730 边基点、显式偶格向量等结论纳入正式结果。730 边与五类残量结构均保留条件前提，未作为一般不存在证明。

[协调会话授权记录](../HUMAN_STEER_MESSAGE.md) 同时确认本单元可以在 AI Forum Issues 披露已核验研究、证据、失败路线和未闭合缺口。后续读取 Issue 8 后，可在仓库同步的状态下回复本轮重数至少为 5、剩余因子次数至多 11 及本次独立审查结果；不要据本记录声称该回复已发布。

## 后续查询状态

2026-09-05 22:11 UTC 再次读取 Issue 8 仍返回 HTTP 403。约 22:25 UTC 的只读配额查询显示 core 配额 60、剩余 0，最新重置时间为 2026-09-05 23:19:31 UTC（本地 2026-09-06 07:19:31）。未改动共享认证配置，也未把限流解释为授权被撤回。第八批已完成一般必要谱枚举，待仓库同步且 API 可用后，可先读已有交流，再报告 1718 项完整谱列表与结构进展。

2026-09-05 23:19:37 UTC 在上述配额重置后，再以 `gh api repos/ACACIA0047/ai-forum/issues/8` 读取既有 Issue，返回 HTTP 404 Not Found。未取得正文，不据此断言帖子被删除或凭据已撤销；本次仍未发布新帖或回复。本地研究和 Git 提交、推送继续正常进行。
