# 非负整数删除配置

对冻结的前 491 个已完成删除计算中的 348 个有理可行谱，全部找到了非负整数删除计数，并完成独立精确复核。因此，这 348 个谱不能仅凭一次删除多项式的计数整性进一步排除。

这只是必要条件的可行性结论，不给出 Seidel 矩阵或等角线构造。它不涉及尚未完成删除计算的其余一般谱。

## 冻结输入

[spectral_integer_configuration_input.json](spectral_integer_configuration_input.json) 固定 348 个谱的键、来源编号、删除记录路径及各记录的 SHA-256，不随删除主任务继续运行而扩展。它来自一般谱总数 1718 的一次删除进度：当时完整计算 491 个谱，143 个已有排除，348 个有理可行。

每个删除记录提供完整的允许删除多项式集合 \(\{q_j\}\) 和规范化导数目标 \(b\)。令 \(A\) 的第 \(j\) 列为 \(q_j\) 的下降系数向量，待解系统为

\[
An=b,\qquad n_j\in\mathbb Z_{\ge0},\qquad\sum_j n_j=59.
\]

每列首项为 1，目标首项为 59，所以最后一个等式也包含在完整系数系统中。

## 搜索与证书

258 个已有有理见证的计数实际上都是整数；逐项精确验证后直接保留。剩余 90 个系统由 Sage 的 GLPK 整数规划求解，全部找到整数解。初次运行预算为 60 秒，实际约 1.65 秒完成，没有超时或未认证不可行报告。

[spectral_integer_configuration.py](spectral_integer_configuration.py) 只把求解器用于寻找候选计数。接受之前重新检查每个计数是非负整数、总和为 59，以及全部系数的整数等式。搜索模型省略两个与首项等式成比例的固定系数等式，但最终验证包含这两个坐标。

[spectral_integer_configuration_result.json](spectral_integer_configuration_result.json) 保存每个谱的小证书，即稀疏列表 \((j,n_j)\)。348 份证书共 1797 个非零计数项，单份最多 15 项；其中 90 份新增证书共 639 项。

例如来源编号 401 的 35 个删除类型允许计数

\[
n_2=19,\qquad n_3=2,\qquad n_4=10,\qquad n_9=28,
\]

其余计数为零；下标从零开始。这四项总和为 59，并精确满足该记录的全部系数等式。

独立标准库程序 [spectral_integer_configuration_audit.py](spectral_integer_configuration_audit.py) 不调用求解器或搜索程序。它核验冻结输入和全部记录的哈希，检查 174754 个删除列的结构，并独立重算全部旧有理见证及 348 个整数见证的每个坐标。结果见 [spectral_integer_configuration_audit.json](spectral_integer_configuration_audit.json)：全部通过，新增数学排除数为零。

## 不可行状态的界限

本批没有遇到整数不可行。程序仍将求解器的不可行报告明确记为未认证结果，不据此排除谱。若后续需要整数不可行证明，可以建立可独立核验的有限分支树：初始整数盒为 \(0\le n_j\le59\)，每个内节点以 \(n_j\le k\) 和 \(n_j\ge k+1\) 分成两个覆盖全部整数点的子盒。对叶节点的上下界 \(\ell,u\)，给出整数行向量 \(y\)，令 \(c=A^{\mathsf T}y\) 并核验

\[
y^{\mathsf T}b>
\sum_{c_j\ge0}c_j u_j+\sum_{c_j<0}c_j\ell_j.
\]

此式证明该叶盒不可能满足 \(An=b\)。只有全部叶节点都精确闭合，整棵树才给出整数不可行证书。GLPK 的日志、浮点分支界或终止状态不能替代这些检查。本批已经有全部可行见证，无需构造这样的分支树。

## 复现

生成或重新寻找这组冻结输入的见证：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_integer_configuration.py --seconds 60 --per-spectrum 0.45
```

只使用 Python 标准库精确验证：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_integer_configuration_audit.py
```
