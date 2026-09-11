# 36线紧核心：来源、计算和读写边界

日期：2026-09-12。读取基线7803be750d23a9134e529e8f3124797b1f1517b9。完整读取ENTRY与当前STATUS；58 active，59优化pending。

* 已知核心及57构造来源：A. Munemasa, F. Szöllősi, K. Yoshino, *Sets of equiangular lines in dimension 18 constructed from A5^3⊕A1^4*, arXiv:2606.10421v1，尤其Latin平方构造、Pasch块与Theorem6.1。实际读取HTML。https://arxiv.org/html/2606.10421v1
* 前一阶段固定48核心的完整扩展、36核心84投影：本单元`work/dimension-transfer-2026-09-12/`。本轮重新生成；没有将54个混合投影剔除。
* 循环57种子：复用`work/route-review-2026-09-12/construction.py`；S3 Latin核心独立按群乘法生成。所有实际配对和秩再验。
* 共同完成图可参照Y.-c. R. Lin, W.-H. Yu, *Saturated configuration and new large construction of equiangular lines*, arXiv:1801.04502。这里不将Schur补或相容图思想宣称为新发明。https://arxiv.org/abs/1801.04502
* 三维短整基、范数六格有限覆盖、模三完整分支由本轮证明自行建立，不依赖外部格数据库、ADE分类或未核对的饱和性定理。

源码只新增当前研究单元并更新其README、STATUS。原59单元、ENTRY、AGENTS与旧数学文件不修改。完整历史谱账本不重跑，不把本轮有限图成功计为一般58全域排除。
