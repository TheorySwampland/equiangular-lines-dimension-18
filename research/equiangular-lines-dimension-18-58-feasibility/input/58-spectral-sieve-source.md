# 来源与执行边界

读取远端：`67f3db08ceb0ba8b0ff4d672a8a8d25ec4c5234a`，根树 `45bbea7e28b7fbafe0c227cce29d238d2239ccd7`。该提交已含C12完整禁型，未含完整基础谱附件。本轮先按实际ENTRY、README、STATUS恢复，未将前序报告当作独立验证。

完整谱生成来自同会话已交付的complete-spectrum附件，数学源码按原字节导入；certificate.json只压缩空白，解析内容不变。证明和辅助函数源自此前研究，重新执行全部585根任务及算术审计后才用于本轮。附件文件SHA256：

* `equiangular58-complete-spectrum.zip`：`3acb541bf9b10bda5cc14a4c2497dbd12f75fb1476fad287de184ba74d455d54`。
* `equiangular58-basic-polynomials.json.gz`：`ddbfcb05321d66d3dc9ad479265d25412fef72aba620e25380027e980ff778cc`。

基础表解压JSON哈希 `d4d6ff3565f300616834bf1cb5ad5b61721d9309141e4abef80040923dda5fa7`。新筛选和整个(1,3,1)终局均在本轮当前执行环境推导、编程及回放；没有GitHub Actions计算。

单删模四及伴随整除参考并核对读取提交中的 `work/global-transfer-2026-09-11/proof.md` 第5节与 `work/high-factor-frontier-2026-09-11/proof.md`。没有直接导入全部旧谱排除标签。旧奇单位轴／范数二、三研究提供背景，新的端点长度删除和周期终局在本轮proof.md中完整给出。

上游真实57线控制的三个未改源码Git blob分别为：

* `route-review-2026-09-12/exact.py`：`6c0bfd88aa517947972d5dec03f4c912be76cf91`。
* `route-review-2026-09-12/completion.py`：`6ad86613990ca9269260b221ca4040c87fa53549`。
* `route-review-2026-09-12/construction.py`：`b36e6a7cf4a620e6afe0b4d9558d8facb506da59`。

完整运行、阶段发现、失败试探、profile证据、色表和稳定余域ID随会话材料包保留；默认回放从头生成证据，不依赖旧探索缓存或发布摘要成功字段。旧59和C12大图本轮未重跑；没有Lean形式化或独立子智能体。
