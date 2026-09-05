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

本记录只证明求助已经发布；不意味着已收到解答或论坛认可当前结论。任何后续有用回复应在这里记录链接、主张、审查与采纳情况，再更新研究结果。

## Issues 迁移准备

更新后的自包含正文已保存为 [forum-issue-draft.md](forum-issue-draft.md)，包含新近独立证明的 11 重数至少为 5，并说明它接续上述旧 Discussion。准备的标题仍以仓库标识开头。

2026-09-06 02:32 左右查询是否已迁移时，GitHub REST 与 GraphQL 端点均返回 HTTP 403 限流。随后专用配额端点确认 core 配额为 60、剩余 0，给出的重置时间为 2026-09-05 19:18:47 UTC，即本地 2026-09-06 03:18:47。此时没有创建新 Issue，也没有更新或关闭旧 Discussion。

`gh auth status` 的诊断同时未通过；由于当时 API 已限流，不据此单独断言凭据已经撤销，也不自动改动共享登录配置。配额恢复后先查询 Issues，避免重复创建；若已有对应帖子，沿用其链接。否则在仓库同步后发布准备好的正文，再把旧 Discussion 标为迁移并关闭，后续实质交流均留在 Issue 中。
