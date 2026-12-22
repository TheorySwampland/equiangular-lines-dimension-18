# 十八维58条：共同谱实现与几何终局

核心目标是实际58线构造或一般不存在性。**58 active；59证明优化pending。** [研究入口](ENTRY.md) · [准确状态](STATUS.md)。

## 当前试验

[有限剩余域与混合算子](output/58-joint-realization.md)：固定前序完整低特征值数层中的240项存留父谱，重新生成全部删除类型和范数支持。良素数线性根条件排除51项，高次剩余域没有追加父谱排除；同一行类型共享的多项式算子Bessel矩阵另排除38项。合计89项包含前序小试验3项，净新增86仅相对于该试验。151项存留，其中95项有本连续模型的精确PSD见证，不是实际矩阵。

新短终局为父谱 `t^3(t-1)^5(t+1)^4(t^2-2)^3` 主动构造秩九半正定整数Gram，完整六种删除类型的非负人数必违反能量界。[最小回放](work/joint-realization-2026-09-15/README.md)无需优化器，完整240项回放不依赖旧附件删除表。

## 保留的全局与几何结果

[完整基础谱](work/exception-cover-2026-09-14/README.md)仍为464205项、没有生成OPEN前缀。[已入库投影筛选及周期终局](output/58-spectral-sieve.md)的215590项与本次来源账本尚未完全合并，不相减或互相替换。

[最小四例外整体排除](output/58-singleton-closure.md)、[六个模板下降](output/58-core-descent.md)、[框架下界与秩终局](output/58-frame-floor.md)、[C12完整禁型](output/58-c12-closure.md)全部保留。六模板作用到同柱三例外覆盖后的247272个OPEN代表是远端已归档口径；后续低秩附件的47个新增排除未因本轮谱实验自动入库。其他最小二／三例外、无C12六元系统和一般基覆盖继续OPEN。

[整数矩可行边界](output/58-integer-moment-kernel.md)、[最小双柱排除](output/58-exception-pair.md)、[核心交换](output/58-core-exchange.md)、[负五元强迫](output/58-five-clique.md)、[十五线条件禁型](output/58-quota-basis.md)及旧谱／格证明的作用域保持。旧伪数据不是构造，局部模板成功不代理全局覆盖。

本轮原有文件仅更新README和STATUS；原59、ENTRY、AGENTS、全部旧数学源码不修改。计算本地执行，无Actions、独立子智能体或Lean形式化。完整历史说明保留在 [b6a6ac9版README](https://github.com/TheorySwampland/equiangular-lines-dimension-18/blob/b6a6ac9876d9878b8aad7663f65010ca17e209c9/research/equiangular-lines-dimension-18-58-feasibility/README.md) 与 [历史STATUS](https://github.com/TheorySwampland/equiangular-lines-dimension-18/blob/b6a6ac9876d9878b8aad7663f65010ca17e209c9/research/equiangular-lines-dimension-18-58-feasibility/STATUS.md)。
