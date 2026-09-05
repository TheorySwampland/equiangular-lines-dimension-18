# 十八维上界的独立重建

## 结论

本单元已独立重建

\[
\boxed{N(18)\leq59}.
\]

证明以版本锁定的输入 arXiv:2206.04267v2 为研究起点，重新生成其全部候选及删除数据，并给出所需奇偶性、谱投影和正则化的自足推导。最后一个谱另有不依赖大图团搜索的初等排除证明。本文给出完整证明链的导航；各计算均有源码、明确穷尽范围和独立复核。

这一结论排除 60 条线，**不排除 59 条线**。结合精确 57 线构造，当前独立证据支持 \(57\leq N(18)\leq59\)。

## 角度与规范化

假设存在 60 条等角线。其单位 Gram 矩阵为 \(I+\alpha S\)，其中 \(S\) 为 Seidel 矩阵。最小特征值的重数至少 42，代数共轭与模二特征多项式迫使 \(1/\alpha\) 为奇整数。相对界排除 \(1/\alpha\ge7\)，而负团的三类正交投影论证排除 \(\alpha=1/3\)。因此 \(\alpha=1/5\)，且 Gram 秩恰为 18。

自足角度证明见 [`independent-spectral.md`](../work/independent-spectral.md)，对 \(n>36\) 的应用及偶数阶整除性见 [`upper-audit.md`](../work/upper-audit.md)。这些推导不需要先假定输入上界成立。

Seidel 特征值 \(-5\) 的重数恰为 42。把剩余 18 个特征值记为 \(\lambda_i\)，令 \(\mu_i=(\lambda_i-11)/2\)，则

\[
\sum_i\mu_i=6,\qquad \sum_i\mu_i^2=12.
\]

偶数阶 Seidel 多项式的二进整除性说明这些根构成首一整系数多项式。若其中有 \(r\) 个非零根，其乘积是非零整数，AM–GM 给出 \(r\le12\)。所以 11 至少有六重，完整候选都写为

\[
\chi_S(x)=(x+5)^{42}(x-11)^6\,2^{12}\phi\!\left(\frac{x-11}{2}\right),
\]

其中 \(\phi(t)=t^{12}-6t^{11}+12t^{10}+\cdots\) 是全实的首一整系数多项式。

## 44 个候选的穷尽性

[`upper_sixty_enum.py`](../work/upper_sixty_enum.py) 逐项枚举 \(\phi\) 的系数。已知前缀确定相应归一化导数；下一系数只是其原函数的常数项。实根性在所有临界点上的交替符号给出下一整数系数的完整上下界。重复临界点也保留重数，因此没有漏掉重根情形。

所有临界根、比较、取整都使用 Sage 的精确实代数域；没有浮点截断。最终恰有 **44** 个多项式，与输入的 39 个表格项及五个例外逐项相等。输出和枚举树层计数见 [`upper_sixty_polynomial.json`](../work/upper_sixty_polynomial.json)。另一程序 [`upper_sixty_audit.py`](../work/upper_sixty_audit.py) 用标准库精确 Sturm 计算复验所有输出的全实性及系数条件。

## 删除数据与 39 个证书

对每个父多项式 \(p\)，任一删去一个坐标所得的多项式必须包含由重数交错强制的因子。约化部分满足全实交错、前两阶迹条件和 59 阶 Seidel 的二进整除条件。

缺失的模 128 类库由本单元的解析同余替代。把任意奇阶 Seidel 矩阵切换到偶度图后，二匹配和三匹配的奇偶计数给出两个额外系数比特；它们也自足解释 59 阶模 128 多项式至多有 2048 类。完整推导见 [`sixty-deck.md`](../work/sixty-deck.md)。

精确导数交错枚举对全部 44 个父谱得到 **435** 个删除多项式条目。独立审核使用另一种方法：枚举至多三点支撑的非负谱测度得到系数盒，再在原始谱根处检查交错。两套完整列表逐项一致。

Jacobi 微分恒等式要求所有 60 个删除多项式之和为 \(p'\)。对 39 个表格谱，静态整数证书在每一个合法删除候选上的内积均非负，但在该导数目标上的内积为负，因此全部不可能。完整列表及证书见 [`sixty_deck_result.json`](../work/sixty_deck_result.json)，独立审核结果为 [`sixty_deck_audit.json`](../work/sixty_deck_audit.json)。

## 四个例外

省略公共部分 \((-5)^{42}\)，四个例外及其最终矛盾为：

| 剩余谱 | 排除机制 |
| --- | --- |
| \(9^3,11^6,13^9\) | 删除类型计数强制一个 32 阶主子矩阵，其平方迹至少 1076，却必须等于 992 |
| \(11^{14},13^3,17\) | 排除一个 59 阶删除类型后，强制 27 阶主子矩阵的平方迹至少 732，却必须等于 702 |
| \(9^2,11^9,13^6,15\) | 某个删除类型必须出现，但其 208 项二次删除 Deck 有不可能性证书 |
| \(11^{10},13^6,(x^2-22x+109)\) | 简单根的一维谱投影与偶整数矩阵元限制删除相容性，最终计数唯一为 \((207/4,6,9/4)\)，不是整数 |

所用的两个二次删除 Deck 分别有 105、208 项，也由两套精确枚举逐项复核。完整推导及可复算证书在 [`upper-exception.md`](../work/upper-exception.md) 和 [`upper_exception.json`](../work/upper_exception.json)。重数提取引理由谱投影对角为零直接证明；最后的奇偶相容性也已自足重建。

## 最后一个谱

对 \(\{(-5)^{42},11^{15},15^3\}\)，定义

\[
B=\frac{(S+5I)(S-11I)}2.
\]

这是秩三、对角元为 2、满足 \(B^2=40B\) 的整数半正定矩阵。其模二非零模式是图度数奇偶的切割。计数迫使其 Gram 向量恰沿三个正交方向各重复 20 次，从而显式构造一个 \(\pm1\) 的 15 特征向量，将 \(S\) 切换为 22 正则图。证明见 [`regularization.md`](../work/regularization.md)。

该图分成三个 20 元块。利用 \(-6\) 特征投影的秩 15 和半正定核，每块必为五个四圈。四圈的正交坐标分解进一步给出三个正交五维空间。跨块内积迫使两族二元素支撑各自覆盖其中五个坐标，同时任意跨族支撑只能相同或不交。这会在五点集上强制一个完美匹配，矛盾。

完整初等证明见 [`regularization-cycle.md`](../work/regularization-cycle.md)，两条独立逐式审查见 [`regularization-audit.md`](../work/regularization-audit.md) 与 [`regularization-support-audit.md`](../work/regularization-support-audit.md)。该排除不依赖 454 顶点图的团搜索；原文图路线仍以独立重建的脚本保留作交叉证据。

至此，完整列出的 44 个谱全部排除，不存在 60 条线。任意更大的系统都包含 60 条子系统，所以 \(N(18)\le59\)。

## 复现入口

先阅读上述文档中的完整推导。在已有证书上，以下独立审核覆盖枚举输出、一次删除、二次删除和四例外：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/upper_sixty_audit.py
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/sixty_deck_audit.py --seconds 60
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/sixty_deck_second_audit.py --seconds 60
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/upper_exception.py
```

要重新生成全部数据，分别运行 `upper_sixty_enum.py`、`sixty_deck_enum.py` 和 `sixty_deck_second.py`；命令、时限和输出范围在对应脚本及说明中列出。任何时限中断都必须保留未完成状态，不能解释为不存在性结论。
