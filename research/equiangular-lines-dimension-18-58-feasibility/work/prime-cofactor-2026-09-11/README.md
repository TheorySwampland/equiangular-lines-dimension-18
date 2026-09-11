# 小素数余因子与全局高次界

结论与一般证明见 [proof.md](proof.md)。新定理不假设非零特征值为整数。对于可能的58条配置，所有次数大于四的不可约因子总次数（计入重数）至多十；整个十一阶层与(5,6)层已排除。一般58存在性尚未决定。

## 默认精确回放

```sh
uv run --no-project python replay.py
```

仅用Python标准库，不访问网络，不调用优化器，不读旧59条的谱清单。所需历史输入只有相邻 `../high-factor-frontier-2026-09-11/` 的冻结因子库和前沿表，均先核对SHA-256。默认运行生成根系表、369项完整前沿更新以及验证摘要。

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay.py --with-prior --audit
```

后一命令还重新执行上一阶段的Python/C++完整因子生成及辅助函数证书，并使用SymPy进行独立环境坐标审计。它需要上一阶段已说明的依赖和C++编译器。当前环境已经执行两种模式；运行范围与计时见 [execution-record.json](execution-record.json)。计时不作为其他环境保证。

## 证据与范围

* `verify_prime.py` 重建所有范数计数、模三秩表、根格容量及平方指数边界。
* `root_height.py` 从Cartan反射重建ADE高度一根表，并独立用E8环境坐标检查E7截面；`independent_audit.py` 另从环境根坐标恢复E6/E7/E8的简单根、基本权和高度计数，不导入前一根生成器。
* `controls.py` 在实际整数对称矩阵上核验混合复合子式留数和小素数秩，并保留两个反向控制：小分母不自动等于所需赋值；仅满足有限域低秩和框架条件不等于存在等角线。
* `frontier_update.py` 从完整多项式重建369项，独立改变补部生成顺序，核对旧标志后追加新排除。去重后新增8项，剩55项，全部为两五次层。`frontier-status.json` 记录其余未完成的全局层。

一般ADE分类、微小权的基本性、Cauchy–Binet及投影几何属于书面证明所用的标准理论，不声称有限程序或数值表替代了这些定理的证明。尚未Lean形式化。root-table中的27是E7高度一根数，不是E7微小表示维数。
