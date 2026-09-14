# 最小四例外分支关闭：来源与依赖

读取远端main：`99b473c1166e21dc3f2292099b4fc9b4735377bb`。先完整读取ENTRY、README、STATUS。README与STATUS的Git blob分别为 `204ee28a7558720af104738b524eedac4166bdd2`、`b4176651478ea9c6f765138d712b37ad19b696d0`。

唯一额外的分支排除依赖是同单元 `work/exception-pair-2026-09-12/proof.md`，blob `3f84179fe639dc250b0d63a361816df00db8f4af`。适用条件为58条、维数≤18、角余弦1/5、所选负五元核心达到全局最小例外数四；结论排除(2,1,1)。本次阅读了其概率含义、完整签名域、严格有理误差补偿和作用域，但未重跑其完整SDP证书。新定理对这项依赖作了明确标注。

新算术骨架来自此前会话的 `equiangular58-marked-core.zip` 中geometry.py、search.py、audit.py，SHA256记于新目录provenance.json。为避免依赖未提交附件，新目录直接保存本次实际使用的算术源码。新例外柱删点／删边、带符号锚自同构、九点根全覆盖和独立审计均新增。

原九点／K13容量和远端K15模板都不是新定理的数学输入。新证明从必有的九点锚出发，不假设这些更大模板被普遍强迫。

真实57控制复用同单元route-review的construction.py、completion.py、exact.py，保持原字节。它只检验真实Gram及终局算术，绝不施加最小四假设。完整谱表464205及远端215590余ID本轮未重算，旧96971附件未合并；其他既有理论与原59保持明确继承。
