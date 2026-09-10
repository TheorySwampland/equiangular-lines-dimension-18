# 路线重构的来源记录

查询日期 2026-09-10。Owner 本轮明确许可研究文献检索，取代此前 ENTRY 中该项限制。以下仅列直接阅读的研究原始来源；第三方摘要不承担数学结论。

* [L1] D. de Laat, F. C. Machado, F. M. de Oliveira Filho, F. Vallentin, “k-Point semidefinite programming bounds for equiangular lines”, Mathematical Programming 194 (2022), 533–567. DOI: https://doi.org/10.1007/s10107-021-01638-x 。用途：rooted 多点与联合 Lasserre 的区分。
* [L2] D. de Laat, F. C. Machado, W. de Muinck Keizer, “The Lasserre hierarchy for equiangular lines with a fixed angle”, arXiv:2211.16471v3，2023-09-04。https://arxiv.org/abs/2211.16471v3 。重点：层次定义、O(n) 表示、§5 射影问题、§6 计算及适用范围。正文与相关图像已阅读。附件地址 https://arxiv.org/src/2211.16471v3/anc/LasserreSphericalFiniteDistance.tar.xz 已确认存在，但本环境下载失败；附件代码没有读取或执行，也没有宣称复现作者 las3 的 d=18 数值。
* [L3] I. Balla, “Equiangular lines via matrix projection”, arXiv:2110.15842v4，Advances in Mathematics 482 (2025), 110620。https://arxiv.org/html/2110.15842v4 。用途：矩阵投影与特征向量界的前提审查。
* [L4] “A new proof of the Lemmens–Seidel conjecture”, arXiv:2511.03396v2。https://arxiv.org/html/2511.03396v2 。重点：§3 中 N≥276、最大单位 Gram 特征值大于 12 的有界度归约。未把该大线数证明当成十八维结论。
* [L5] K. Yoshino, “The Lemmens–Seidel conjecture for base size 5”, arXiv:2209.08308v2，2026-07-02。https://arxiv.org/abs/2209.08308v2 。重点：十八维 57 线的非嵌入例子，以及旧 base-6 嵌入论证的缺口。相关计算分类本轮未重跑。
* [L6] Y.-c. R. Lin, A. Munemasa, T. Taniguchi, K. Yoshino, “Sets of equiangular lines in dimension 18 constructed from A9 ⊕ A9 ⊕ A1”, arXiv:2503.06377。https://arxiv.org/abs/2503.06377 。用途：同维 strongly maximal 例子；本轮没有重建其全族。
* [L7] E. J. King, X. Tang, “New upper bounds for equiangular lines by pillar decomposition”, arXiv:1606.03259，SIAM J. Discrete Math. 33 (2019), 2479–2508。https://arxiv.org/abs/1606.03259 。用途：负团及 pillar 机制；未证明本题所有候选都包含特定刚性核心。

[原研究单元](../../equiangular-lines-dimension-18/ENTRY.md) 仍只读。本轮模型不输入其谱枚举、删除表、逐谱证书或最后根格数据。角度 1/5 的核心问题和基本 Gram 恒等式被明确保留，这不同于沿用原全谱排除机制。
