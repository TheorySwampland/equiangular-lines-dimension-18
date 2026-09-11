# 全局覆盖纠偏的来源与依赖

日期：2026-09-11。远端读取并沿用 `05f4387b39a5ec54ef0a42986397a71719569d60`。

Owner 在询问“剩十项是否等于整个58只剩十项”后，批准停止以清空整数子域为默认主线，改为一般候选覆盖与有效方法的跨整数根迁移。本次同步更新 ENTRY、README、STATUS；59优化仍为pending。

## 读取范围

远端 STATUS、ENTRY 及 dyadic-frame 的 baseline.py；本会话提供的早期成本研究归档、Jacobi与pair-energy证明及小验证包。辅助函数的数值发现和全部最终验证均在本地运行，未使用GitHub Actions。旧研究单元只读。

参考原始研究：

* Orloski–Sardari, New Lower Bounds for the Schur-Siegel-Smyth Trace Problem, arXiv:2401.03252v2，https://arxiv.org/html/2401.03252v2 。本轮阅读的 v2 正文列两位作者；另核对的 v3 摘要与元数据列 Orloski–Sardari–Smith，https://arxiv.org/abs/2401.03252v3 。作为辅助函数和迹问题的背景；不把其除有限例外的渐近界未经检查地代入本题。
* Dong–Wu, The absolute trace of totally positive reciprocal algebraic integers, J. Number Theory 170 (2017), 66–74，https://doi.org/10.1016/j.jnt.2016.06.016 。其显式辅助函数与结式的说明用于方法背景；本轮权重和全域证书自行计算。
* Jouve–Rodriguez-Villegas, On the bilinear structure associated to Bezoutians, arXiv:1004.4208，https://arxiv.org/abs/1004.4208 。作为系数域双线性形式背景；本轮所需恒等式自足推导。

当前证明针对共同角1/5核心问题。角度归约沿用原自足证明及早期58迁移论证，不在本次宣称重做角1/3的完整柱分解。

## 依赖和新旧结果

新默认回放完全不读取旧整数谱表或早期成本归档。至多四个不同Seidel特征值层的三个整数排除继承远端已有ID27、12、5证明；本次只重新分类其覆盖并新增唯一非整数情形的排除。ID27的书面几何证明仍是相应推论的依赖。

pair-energy与Jacobi附件中的十项剩余整数谱账目保留，但这些附件阶段的全部证书尚未并入当前读取基线。本轮不把其结果重复计为新发现，也不宣称本次已经同步那些大归档。一般非整数域的总候选数和全部运行成本仍未知。

读入会话归档的SHA-256：

```json
{
  "equiangular-lines-58-cost-materials.zip": "7ad4721919f255cf4ad0fe015084444c7fa6853210513134b15d918bfd52db63",
  "equiangular-lines-58-pair-energy-check.zip": "ec25a0d4a78f45075a7c470d08f458bee34b57fff2c0085ef52d03947dc47985",
  "equiangular-lines-58-pair-energy-materials.zip": "622c80ec5b8147c0f30f9bf79e48b79e5e29aeff6253707c5895da27453eb139"
}
```
