# 跨领域连接的来源记录

查询日期：2026-09-11。Owner 已明确允许文献检索。仅下列原始研究文献承担本轮外部数学依据。

* Ron Peled, *Simple Universal Bounds for Chebyshev-Type Quadratures*, [arXiv:0903.4625v2](https://arxiv.org/abs/0903.4625v2), 2010-04-01。实际阅读定义 1.1、定理 1.6、1.8 及相关背景；PDF 第七页已图像核对。用途是正权与等权求积的区分、由端点质量/矩估计节点数的机制。本轮短多项式证书另给自足证明，没有将文章的全部结论用于本题。
* Mathieu Dutour and Michel Deza, *The hypermetric cone on seven vertices*, [arXiv:math/0108177v4](https://arxiv.org/abs/math/0108177v4), 2002-04-07。实际阅读第 1、2 节，核对平方距离、空球和 hypermetric 不等式的恒等式。没有使用其六维 Delaunay 分类来推断十八维结构。
* Mathieu Dutour, *Adjacency method for extreme Delaunay polytopes*, [arXiv:math/0401004](https://arxiv.org/abs/math/0401004)。本轮只读取摘要，用作 CVP 与 Delaunay 可行域连接的背景线索；未读取或运行其枚举实现，未作为已证结论的依赖。

旧研究参考：`work/spectral_lattice_code_bound.md` 的 MacWilliams 可行分布，及本研究单元上一轮的 `output/59-hybrid.md`。本轮核心输入为冻结的 `hybrid_integer` 构型计数，不使用原完整谱列表；旧编码 LP 未在本轮重跑。

没有把一般正权测度当成矩阵的普通迹，也没有从 hypermetric 性推出 cut-cone 成员性、Hamming 嵌入、Leech 补全或满秩根格。
