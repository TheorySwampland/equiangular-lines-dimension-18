# 58 条等角线：全局覆盖与方法迁移

目标与权限见 [ENTRY.md](ENTRY.md)。**58 存在性为 active；59 证明优化为 pending。** 当前主线已从逐项清理整数谱转为一般候选的全局覆盖，决定和执行边界见 [STATUS.md](STATUS.md)。

## 最新结果

[58-global-transfer.md](output/58-global-transfer.md) 给出三个有明确范围的结果：任意基础矩候选的不可约因子次数至多十一，次数大于四的因子总次数也至多十一；完整排除非整数谱 `(-5)^40,11^16,12±sqrt(41)`；结合三个已有整数排除，关闭至多四个不同Seidel特征值的整个层。

[完整证明](work/global-transfer-2026-09-11/proof.md) · [标准库回放](work/global-transfer-2026-09-11/README.md) · [验证摘要](work/global-transfer-2026-09-11/verification.json) · [来源及继承边界](input/58-global-transfer-source.md)。

十一阶圆分因子给出了基础矩域内的紧例，说明高次非整数部分不能仅靠前三个多项式系数删去。这不是线系构造。新两点余因子接口完全在整数或有理多项式系数中工作，不再要求全部谱根为整数；一般系数盒仍可能很大。

一般58存在性尚未判定，非整数高次层未全部枚举。已经交付的“十个整数谱存留”只描述整数子域，不能作为总进度或结束标准。当前读取基线仍有此前附件阶段尚未完全归档的证据，详见STATUS；本轮新回放不依赖这些附件。

## 既有研究

[支撑容量](output/58-support-capacity.md)、[dyadic框架](output/58-dyadic-frame.md)、[ID20框架奇偶证明](work/frame-parity-2026-09-11/)、[Kron归约](output/58-k11-kron.md)均保留。已经关闭的整数谱不再投入其局部扩展。

59优化的最后研究入口仍为 [跨领域连接](output/59-cross-connections.md)。pending 不表示完成或取消；不得静默恢复为独立主任务。原59研究单元及既有数学文件不修改。
