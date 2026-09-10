# 十四点核心继续研究：输入与来源

日期：2026-09-11。读取远端 main 的实际基线为 `9dc912adff7c3a8fe365c295a93c00f40662a21a`；该版本明确58 active、59优化 pending，本轮遵循这个状态。

上一轮交付附件 `equiangular-lines-58-integer-structure-materials.zip` 的 SHA-256 为 `289ea11c5752a5269f62456db46029152298bd8cef9c556ead3bcd9942b90615`。本轮实际解压并完整回放，确认24个整数父谱存留。该附件在读取基线尚未进入远端；本轮没有把它说成已导入的远端文件。

本轮选定的谱以数学身份 `(-5)^40,7^3,9,11^6,13^8` 固定（此前编号ID20）。其四个删除类型、全部参数方程及十四点核心均由 `verify_foundation.py` 独立重建；新证明默认回放不依赖上述附件，也不依赖原59的1718项谱表或最终不存在性定理。

参考旧工具机制：原研究单元 `work/spectral_mod4.md` 与 `work/spectral_higher_congruence.md` 的奇阶同根模四公式。新 `proof-axis.md` 的附录重新给出57阶的负号及行列式证明；没有照搬59阶的符号。

本轮检索了 Balla–Bucić 的 `Equiangular lines via improved eigenvalue multiplicity`（arXiv:2409.16219）及相关特征值重数文献摘要，未将其大维数结论用作十八维排除，未从摘要中读取或宣称一个适用于本题的数值界。本轮新证明来自明确列出的矩阵恒等式、低秩根结构与有限精确计算，不作未经完整文献查重的优先权声明。

执行环境内完成全部计算；未使用GitHub Actions。当前可用写接口已恢复，普通git连接因DNS失败不可用，提交使用Git数据接口沿main的单父、非强制更新；历史59文件不变。
