# 单位余因子阶段的来源与覆盖

日期：2026-09-11。远端读取基线：`cf487a06a5fc888658a4b77a8a1fab81d9b8eb93`。读取完整ENTRY、STATUS，继续58全局覆盖；59优化pending。

* 继承并重新回放：`work/global-transfer-2026-09-11/`的显式辅助函数、初始规范多项式整性、单删模四形式、实际小阶矩阵控制。一般角度与秩归约仍依赖其证明中列出的原研究和早期材料，没有声称本轮重做全部角度分类。
* 本轮新证明：`work/high-factor-frontier-2026-09-11/proof.md`。单位余因子产生整数物理谱投影、模四范数限制、单位轴引理，以及它们对最高次数和两个高次因子层的作用。
* 本轮完整生成：24组首项参数、130个五次与30个六次不可约因子、369项完整两高次基础层。没有输入旧整数谱清单、删除表或pair-energy附件来获得这些结论。
* 文献背景：Igor Balla, “Equiangular lines via matrix projection”, arXiv:2110.15842v4，https://arxiv.org/html/2110.15842v4 。只用Frobenius投影基本思想，正文自足推导，不用大线数推论。
* 枚举背景：Gary R. W. Greaves and Jeven Syatriadi, “Real-rooted integer polynomial enumeration algorithms and interlacing polynomials via linear programming”, arXiv:2504.09241v1，https://arxiv.org/html/2504.09241 。本轮采用导数树的自足实现，不宣称复现该文全部算法或其性能倍数。

冻结数据、精确代码和覆盖状态全部在新工作目录。默认验证依赖NumPy与SymPy；可选独立枚举另需g++和Boost头文件。所有数值根仅用来提议区间，拒绝与边界取整以精确有理或整数运算负责。一般几何证明尚未Lean形式化。

三个更大的十一阶树中止，部分输出不用于完整性。较早低次档案曾作非证明性的范围观察，但没有进入本轮的因子库、严格计数或验证输入。不存在性仍须覆盖剩余全部层；任何精确58线构造同样可结束任务。
