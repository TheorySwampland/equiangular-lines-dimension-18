# 联合柱研究的来源与核验范围

冻结基线 `136029d7fe9267b94fb499342ec8224deb6b2ba3`，研究日期2026-09-12。58 active，59优化pending。

* 本单元 `five-clique-2026-09-12/proof.md` 和标准库回放：任意58存在负五元核心、一负号柱合计至多五。原回放本轮已执行成功。新七点模型只读复用 `model.py`。
* 原59单元 `output/nonexistence.md`：不存在十八维59条。只用于“没有例外且补线未出现就能补出59条”的推论。本轮读完整定理链和范围，不重跑1718谱排除。该依赖独立于58存在性研究，不循环。
* 原59单元 `work/pillar-route.md`：六元负团的投影和模三耦合思想作为来源；本轮将N=58的所有常数重新推导，没有照抄N=59的不等式。
* 本单元 `route-review-2026-09-12/{construction,exact}.py`：已知57线阳性种子。来源是Munemasa–Szöllősi–Yoshino的2026构造；不假设它覆盖一般58。
* Igor Balla, *Equiangular lines via matrix projection*, arXiv:2110.15842，Advances in Mathematics 482 (2025), 110620。使用的是对称算子Frobenius投影的通用方法背景，不调用不满足维数或线数前提的专用推论。https://arxiv.org/abs/2110.15842
* Kiyoto Yoshino, *The Lemmens–Seidel conjecture for base size 5*, arXiv:2209.08308v2 (2026-07-02)，Introduction、Section 3、Lemma 6.1。无一负号例外可添加第六点是既有观察；柱分量核的模三性质也有文献先例。本文重证消费的公式，不声称通用柱理论或补线观察的新优先权。https://arxiv.org/html/2209.08308

没有把高维Lemmens–Seidel全局界直接当作十八维57上界，也没有假设276线补全、预定根格、紧框架或核心不变性。

新证明各节的整性、Frobenius投影和Perron论证由书面推导承担。程序核验有限集合和恒等式，不等同于Lean形式化。七点精确伪数据仅是指定30矩阵及七面条件的能力边界；其他浮点试验不承担排除。
