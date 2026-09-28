# 路线复审来源与读取范围

日期：2026-09-12。研究基线14bda2c359ceefeea16c7dd36f425f9e1db32da8。Owner要求开放视野、比较真正不同路线；文献检索沿用已经明确批准的权限。来源都是研究原始资料，不以第三方摘要承担定理。

* Munemasa, Szöllősi, Yoshino, *Sets of equiangular lines in dimension 18 constructed from A5³⊕A1⁴*, arXiv:2606.10421v1，2026-06-09。https://arxiv.org/html/2606.10421v1 。读取构造公式、C1代表、Theorems6.1/7.5/8.1及极大性证明。重点区别原十八维极大和增加维数后的可扩展。新代码独立实现一个已知种子，默认重新核验而不信任来源的构造声明。
* Y.-C. R. Lin, W.-H. Yu, *Saturated configuration and new large construction of equiangular lines*, arXiv:1801.04502。https://arxiv.org/abs/1801.04502 。核对饱和性/有限相容图算法背景；没有复制来源的计算证书或宣称复现全部分类。
* X. Fang, L. You, Y. Huang, *Maximal graphs with a prescribed complete bipartite graph as a star complement*, AIMS Mathematics6 (2021), DOI10.3934/math.2021419。https://www.aimspress.com/article/doi/10.3934/math.2021419 。读取star-complement的重构恒等式及其Schur补前提；本篇另自足证明Gram完成式，不假定一般候选图已具有某个特定star complement。
* A. Neumaier, J. J. Seidel, *Discrete hyperbolic geometry*, Combinatorica3 (1983), DOI10.1007/BF02579296。查阅作者机构书目和摘要，了解Lorentz根系统/等角线背景；未读取或调用未取得的全文定理。Lorentz代数式在本篇直接验证，没有建立反射群有限体积等分类前提。
* M. Cao, J. H. Koolen, Y.-C. R. Lin, W.-H. Yu, *The Lemmens–Seidel conjecture and forbidden subgraphs*, JCTA (2022), DOI10.1016/j.jcta.2021.105538，预印本arXiv:2003.07511v1。读取谱半径二的Smith图背景；PDF第7、8页截图核对图表。预印本Corollary3.11与出版版Corollary3.12编号不同。曾生成18个最小禁图作探索，最终三模板入口由初等证明替代，不依赖这个分类。
* Yoshino, *The Lemmens–Seidel conjecture for base size5*, arXiv:2209.08308v2。读取同维57线的非276嵌入边界，不无条件假设Leech补全。

仓库只读来源：本单元最新STATUS；原59单元work/pillar-route.md中的负团和柱机制；另一只读单元equiangular-lines-dimension-18-gpt-5.6/work/verify_57_construction.py，blob c07639c506e90c9673df336fb2b1b870eaa28862。没有修改这些文件。

2026-09-28 归档补注：上段保留提交 `3b24f1236256812912dd79ef28d16c1db21e844a` 中的历史读取记录。被引用文件现位于[归档源码](../../../archive/equiangular-lines-dimension-18-gpt-5.6/work/verify_57_construction.py)，blob 不变。本单元的路线复审回放使用自身的 [construction.py](../work/route-review-2026-09-12/construction.py)；本次将 `route-review-2026-09-12/` 单独复制到临时目录，执行 `uv run --no-project python replay.py` 通过，确认该回放不需要对照实验目录。此处的历史来源引用不表示运行时导入该文件。

新结果不声称一般负团、Schur补、饱和性、最大团、Lorentz表述是新发明。贡献是面向当前58任务的自足入口重组、具体条件核心上界、独立验证及路线边界辨识；文献首次性未作穷尽检索。
