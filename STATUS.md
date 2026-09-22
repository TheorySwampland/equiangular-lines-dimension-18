# Research Status

本文件综合仓库证据与人类评价。

未经人类授权，禁止修改此文档 `STATUS.md`。

字段如下，尚未评价的字段可以省略：

* `Program`: 各研究单元之间的研究阶段关系。
* `Status`: 生命周期状态。
* `Quality`: 人类给出的质量评价，取值范围为 1–10。
* `Human alignment`: 人类审核或对齐状态。

## Research Unit

### equiangular-lines-dimension-18

* `Program`: 首轮独立探索（GPT-6）。
* `Status`: 已完成（按仓库结果报告）。截至提交 `33cf5536f1ca536177d533cb34f3925263bd3c3a`，1718 个必要形式谱已全部排除，报告结论为十八维不存在 59 条等角线，58 条是否存在仍未决定。见[结果报告](research/equiangular-lines-dimension-18/output/result.md)与[不存在性证明](research/equiangular-lines-dimension-18/output/nonexistence.md)。

### equiangular-lines-dimension-18-gpt-5.6

* `Program`: GPT-5.6 独立重跑 59 条问题，与首轮 GPT-6 结果对照。
* `Status`: 主会话受阻（2026-09-22 核验，goal 仍为 blocked）。已交付来源候选多项式审计及固定 57 条构造的不可扩展性搜索，最新研究提交为 6c7f9b4；本独立重跑的一般 59 条判定尚未闭合。历史子任务残留的 inProgress 标记不作为当前活跃证据。见[研究入口](research/equiangular-lines-dimension-18-gpt-5.6/ENTRY.md)。

### equiangular-lines-dimension-18-58-feasibility

* `Program`: 承接 [equiangular-lines-dimension-18](#equiangular-lines-dimension-18)，尝试简化 59 条证明、分析方法迁移、评估 58 条候选空间与规模，并实际推进。
* `Status`: 研究未完成，实时运行未核实（2026-09-22 核验）。最新研究提交 5534de6（09-15）在固定 240 项父谱中排除 89 项、存留 151 项；其中 95 项有连续模型精确 PSD 见证，并非实际 58 线构造。58 条一般问题仍开放，59 条证明优化 pending。见[单元状态](research/equiangular-lines-dimension-18-58-feasibility/STATUS.md)。见[研究入口](research/equiangular-lines-dimension-18-58-feasibility/ENTRY.md)。
