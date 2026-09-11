# 小范数阶段的来源、继承与复核

日期：2026-09-11。远端读取基线：`d148a4e2d1e252a437555285bccd9ec12c9b1368`。完整阅读本单元ENTRY、README、STATUS，58仍active，59优化pending。

本轮继承的数学入口是 [高因子与单位余因子证明](../work/high-factor-frontier-2026-09-11/proof.md) 的多项式规范化、模四条件、最高十一阶边界，以及 [全局次数界](../work/global-transfer-2026-09-11/proof.md)。本轮开始实际重放了上一阶段 `replay.py --with-cpp`，所有检查通过。高次库与组合代码的Git blob和SHA-256核对见 [inherited-audit.json](../work/small-norm-2026-09-11/inherited-audit.json)。

新低次因子库由两个独立方法恢复。额外使用此前成本阶段附件中的 `factor_library4.json` 和 `domain58_le4.json` 作对照，后者每个因子、乘积、零根重数和唯一性都重新检查。该历史列表不作为默认新验证的输入；记录见 [legacy-list-audit.json](../work/small-norm-2026-09-11/legacy-list-audit.json)。候选基本条件和低次计数不解释为Seidel可实现性。

外部原始来源仅提供方法背景，不承担本篇新的谱族排除：

* Igor Balla, *Equiangular lines via matrix projection*, arXiv:2110.15842，正式版本 Advances in Mathematics 482 (2025), 110620。https://arxiv.org/abs/2110.15842 。用于Frobenius投影能量方法；本轮所需不等式在证明中自足给出，不使用大线数推论。
* Norman Biggs, *Some Properties of Strongly Regular Graphs*, arXiv:1106.0889。https://arxiv.org/abs/1106.0889 。本轮查阅元数据与摘要，作为图参数可行性视角的背景；没有引用未读取正文中的定理。共同邻点恒等式直接展开证明，不依赖任何分类表。

伪行列式与本原像格引理、本轮模三秩一归约、整行矛盾均在 [新证明](../work/small-norm-2026-09-11/proof.md) 完整展开，未宣称一般框架理论或有限域方法是新理论。范数条件辅助函数仅作有限数值探索；没有全轴证书，不能用于排除。

本轮的E7向量坐标完整显式生成并独立验算；它只验证投影子模型的可行性，不引用根系分类来穷尽范数二边界，也不构造58条等角线。
