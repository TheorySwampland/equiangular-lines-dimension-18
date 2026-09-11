# 重数八与范数二：精确回放

主结论及全部分支见 [proof.md](proof.md)。这是对P=t⁸R、|R(0)|=2的统一排除；不是一般58条不存在性证明。一般ADE分类和N₁/₃(10)=28为明确的外部定理依赖。

默认回放只使用Python标准库，不调用优化器、不访问网络：

```sh
OPENBLAS_NUM_THREADS=1 uv run --no-project python replay.py
```

含独立SymPy审计：

```sh
uv run --extra audit python replay.py --audit
```

含前一阶段全域因子生成及其回放：

```sh
uv run --no-project python replay.py --with-prior
```

最后一条需要先前目录的NumPy、SymPy及C++编译器；依赖安装可按该阶段README完成。它不会运行GitHub Actions。默认回放直接重建整个369项高因子组合域，旧因子库的完整性依赖上一阶段，哈希锁定在prime-cofactor/frontier_update.py中。

`verify.py`重建61组有序类型对、有限模四枢轴实例、两个符号的所有边界和秩八ADE模二表。`controls.py`保留真实小Seidel矩阵、完整混合子式对照、一个不能扩展为原线系的投影模型及28条角度1/3构型；后者是达到下界的对照，不是经典上界的证明。

`low_domain.py`从头生成本轮所需1745个低次因子，完整计数1974项子域。`audit.py`独立生成类型对、按另一种图编码求模二秩，并对所有因子作精确因式分解、实根计数和另一种生成函数计数。`legacy-list-audit.json`仅记录与历史附件列表的交叉比对，不作为回放输入。

`frontier.py`重建369项、合并全部此前明确规则，再加入本轮32项排除。生成的`frontier-update.json`保留全部状态及两个剩余完整多项式。低次结果保存于`low-domain-summary.json`；详细配对表由`pair-table.json`生成。仓库verification.json是本次运行摘要，重新执行会更新计时。

一般几何论证仍由proof.md承担；代码不是Lean形式化，未将有限对照通过解释为所有58线均不存在。
