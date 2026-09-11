# 58 三维整数框架证明的来源与范围

日期：2026-09-11。远端读取基线：`f4a495c0590db436a030cb9417c9881ec4e6e8d0`，分支 main。

直接入口为同单元 `work/cycle-extension-2026-09-11/proof-axis.md` 的固定父谱、四型投影表与整数投影构造。本轮重新手推其四型入口，并用独立的直接不等式程序复算；不依赖该文件后半部的正交轴分类。前一轮 `verify_foundation.py` 也在独立临时目录完整回放；新程序没有导入它。

24 个整数谱存留的基线来自对话中实际交付的 `equiangular-lines-58-integer-structure-materials.zip`。本轮重新运行其中默认精确 `replay.py`，覆盖其28项整数谱基线、全部删除盒、平方类与既有几何有限表。该组仍有载荷未进入远端，其新回放记录及哈希见本轮 `prior-stage-audit.json`；新 ID20 定理不读取这些载荷。

本轮先检索了 Dörfler–Bullo 的 Kron reduction 框架，考虑用 Schur 补压缩多圈边界。实际闭合转而来自整数紧框架的格判别式与奇偶性，没有启动更大的多圈标签枚举。Kron reduction 不是本证明的数学依赖。

相关原始文献的摘要与书目已读取：

* F. Dörfler, F. Bullo, *Kron Reduction of Graphs with Applications to Electrical Networks*, arXiv:1102.2950；IEEE TCAS-I 60 (2013), 150–163。https://arxiv.org/abs/1102.2950
* A. Böttcher, L. Fukshansky, *Lattices and quadratic forms from tight frames in Euclidean spaces*, arXiv:1704.07735。https://arxiv.org/abs/1704.07735
* L. Fukshansky, D. Needell, J. Park, Y. Xin, *Lattices From Tight Frames and Vertex Transitive Graphs*, Electronic Journal of Combinatorics 26(3) (2019), P3.49；arXiv:1902.02862。https://www.combinatorics.org/ojs/index.php/eljc/article/view/v26i3p49

文献支持这些方法之间的既有联系。本轮没有假称全文重跑、复制作者程序或确认新颖性。具体判别式整除公式与秩三奇偶引理均在 `proof.md` 中自足证明。
