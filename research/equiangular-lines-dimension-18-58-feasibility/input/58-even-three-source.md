# 偶重数范数三研究与补入附件的来源

日期：2026-09-11。读取基线 `1c2068d25bf75acd78ea56a6a2c88f3abb1f6c81`，其根目录对象为 `9f2bedb1c294587b68d7d4ea29e513c6c956823a`。先完整读取本单元ENTRY与STATUS，以及small-norm证明，不将对话摘要代替原材料。

本次将此前实际交付的 `equiangular-lines-58-prime-cofactor-materials.zip` 中prime工作目录补入；默认和含旧因子重建的回放均重新执行。其一般范数二/三和高次总次数十定理是旧成果，最新even-three定理才是本轮新增。所有旧数学源文件保持原字节；生成的计时结果更新不影响证明身份。

远端small-norm更强的单位条件与奇数重数范数三条件保留；E7投影子模型仅通过其明示的必要条件，本轮另核对其不满足更强的混合子式条件。

标准背景来源：

* Igor Balla, Equiangular lines via matrix projection, arXiv:2110.15842，https://arxiv.org/abs/2110.15842 。本次仅以其Frobenius投影思想为既有来源；所用矩阵逆和能量不等式在单元证明中重述，没有使用大线数推论。
* SageMath官方 type_E 根系文档，https://doc.sagemath.org/html/en/reference/combinat/sage/combinat/root_system/type_E.html 。文档说明环境坐标采用Bourbaki板V–VII；本次未运行Sage，而以独立标准库Cartan反射、环境坐标以及SymPy审计核对数据。
* SageMath官方微小表示字母晶体说明，https://doc.sagemath.org/html/en/reference/combinat/sage/combinat/crystals/letters.html 。仅作为标准E7结构的背景核对，不将27个高度一根混同为56维微小表示的维数。

本次新证明不依赖尚未整体导入的Jacobi/pair-energy大档案，也不调用旧59逐谱枚举。发布前按源码Git blob哈希比对远端目录对象，计算不在GitHub进行。
