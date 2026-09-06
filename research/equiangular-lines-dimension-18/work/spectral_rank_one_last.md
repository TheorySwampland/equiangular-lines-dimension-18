# 最后五谱的秩一筛选

本批完整处理五个固定候选谱，新增排除 **1408**，保留 **769、776、1409、1411**。保留仅表示必要计数条件尚未排除，不证明整数计数或 Seidel 矩阵存在。

## 范围

编号来自完整的 1718 谱源 [spectral_general_enum.json](spectral_general_enum.json)。本批先将最终普通删除生产 manifest 与审计按原字节冻结为 [spectral_rank_one_last_manifest.json](spectral_rank_one_last_manifest.json) 和 [spectral_rank_one_last_source_audit.json](spectral_rank_one_last_source_audit.json)，对应 1214 个已完成适用谱、642 个普通有理存留谱。相对于先前 1124/631 快照，新增 11 个普通有理存留谱；本批只筛其中以下五个有简单整数特征值的谱，并核验它们与此前 39 项及另 75 项处理范围互斥。

| 源编号 | 简单整数特征值 | 删除类型数 | 本批结论 |
| --- | --- | --- | --- |
| 769 | 9 | 694 | 保留 |
| 776 | 9 | 898 | 保留 |
| 1408 | 13 | 1591 | 排除 |
| 1409 | 13 | 1582 | 保留 |
| 1411 | 13 | 942 | 保留 |

另六项 721、1305、1327、1658、1664、1670 未筛查；本批也不重新核验它们的根分类。

## 方法

执行入口 [spectral_rank_one_last.py](spectral_rank_one_last.py) 沿用 [spectral_rank_one_general.py](spectral_rank_one_general.py) 的秩一平方类分支及精确有理配置检验，并调用 [spectral_rank_one_extension.py](spectral_rank_one_extension.py) 的原始奇特征向量支撑检验。独立验证沿用 [spectral_rank_one_extension_audit.py](spectral_rank_one_extension_audit.py) 的标准库实现：从原谱重建最小多项式、导数目标及全部删除对角值，核验分支穷尽性，再逐列核验 Farkas 证书或完整有理见证，最后核验奇支撑条件。只有整个父谱的所有分支完成验证后，才记录其结论。

## 1408 的短证书

设假想 Seidel 矩阵为 \(S\)，最小多项式为 \(m\)，并令 \(q(t)=m(t)/(t-13)\)。正半定整数秩一矩阵 \(P=\operatorname{sgn}(q(13))q(S)\) 的迹为 \(C=9216\)，故 \(v_2(C)=10\)。独立审计确认全部可能平方类只有 \(\delta=1,2,6\)，每支均包含兼容的零对角删除类型。

* \(\delta=2\) 的 1538 个允许删除类型由 Farkas 向量 \((-49,0,0,16,19,21,22,23,23,49)\) 排除，目标内积为 \(-7\)。
* \(\delta=6\) 的 1214 个允许删除类型由 Farkas 向量 \((-709,0,0,232,277,307,322,337,337,709)\) 排除，目标内积为 \(-267\)。
* \(\delta=1\) 存在有理计数见证，但其完整 1265 个允许删除类型中，每个正对角值均满足 \(v_2(P_{ii})\geq10\)。

最后一支也不可能实现。取特征值 13 的原始整数特征向量 \(u\)，则 \(P=a uu^T\)，其中 \(a\) 为正整数；整数性由 \(u\) 的坐标互素及 Bézout 等式得到。因为 \(S\equiv J+I\pmod2\)，关系 \(Su=13u\) 推出 \(Ju\equiv0\pmod2\)，故 \(\sum_i u_i\) 为偶数，进而 \(\lVert u\rVert^2\) 为偶数。原始性又保证某个 \(u_i\) 为奇数，因此必有

\[
\min_{P_{ii}>0}v_2(P_{ii})=v_2(a)<v_2\!\left(a\lVert u\rVert^2\right)=v_2(C)=10.
\]

这与该分支完整允许列表的对角赋值矛盾，故 1408 的三支全部闭合。1409 虽也有一支被奇支撑条件封闭，仍有另一支存留，因此保留其父谱。

## 记录

[spectral_rank_one_last.json](spectral_rank_one_last.json) 保存完整结果与证书；[spectral_rank_one_last_audit.json](spectral_rank_one_last_audit.json) 保存真正的独立精确审计；[spectral_rank_one_last_freeze.json](spectral_rank_one_last_freeze.json) 固定六个执行及证据文件的清单与指纹。`scope_complete=true`：5707 个对角值、15 个分支全部核验，其中 5 份 Farkas 证书检查了 4754 个允许列，10 个分支有有理见证，奇支撑条件再封闭其中 2 支，最终留下 8 支。另有独立子智能体静态复核通过。

记录的累计 CPU 时间为 **13.4726 秒**，包含准备、筛查、独立精确验证及此前快照检查，低于 30 秒限额。本入口在六文件冻结后追加，没有修改原证据或重跑计算；59 条等角线的存在性尚未由本批解决。
