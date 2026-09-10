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
* `Status`: 已初始化；当前单元仅含入口与输入材料，尚无研究结果记录。见[研究入口](research/equiangular-lines-dimension-18-gpt-5.6/ENTRY.md)。

### equiangular-lines-dimension-18-58-feasibility

* `Program`: 承接 [equiangular-lines-dimension-18](#equiangular-lines-dimension-18)，尝试简化 59 条证明、分析方法迁移、评估 58 条候选空间与规模，并实际推进。
* `Status`: 进行中，Owner 已确认启动。见[研究入口](research/equiangular-lines-dimension-18-58-feasibility/ENTRY.md)。
