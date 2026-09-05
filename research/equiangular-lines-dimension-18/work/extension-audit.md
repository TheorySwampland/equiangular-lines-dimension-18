# 精确扩展检验

## 结论范围

本记录使用独立实现的 [`extension_check.py`](extension_check.py) 复核 [`lower_certificate.json`](lower_certificate.json) 中的一个 57 线构造，并穷尽其基底内积符号。计算证明该样本在原 18 维空间中不能添加第 58 条同角度直线。它不排除不包含该样本的 58 或 59 线系统。

57 线样本的前 36 条是循环 Latin 方阵给出的核心。对这个较小核心的计算得到全部 84 个无向扩展投影；这把包含该核心的 59 线问题化为三维残量配置问题。该归约本身还不是不存在性证明。

## 判据

采用长度平方为 5 的线代表向量，Gram 矩阵记为 \(G\)。选取一组基底索引 \(B\)，令 \(K=G[B,B]\)。任一新向量 \(x\) 必须满足

\[
s=(\langle v_b,x\rangle)_{b\in B}\in\{\pm1\}^{|B|}.
\]

其在旧向量张成空间上的投影唯一，等于

\[
p=\sum_{b\in B}(K^{-1}s)_b v_b,
\qquad \|p\|^2=s^{\mathsf T}K^{-1}s.
\]

它与全部旧向量兼容当且仅当

\[
G[:,B]K^{-1}s\in\{\pm1\}^{n}.
\]

原空间内扩展还要求 \(\|p\|^2=5\)。在允许多一个正交方向时，单条线扩展当且仅当 \(\|p\|^2\leq5\)：可补上长度平方为 \(5-\|p\|^2\) 的正交分量。若要同时添多条线，还必须验证这些新增分量的相互内积，不能从逐条可行性推出同时可行性。

将 \(x\) 换成 \(-x\) 不改变直线，因此固定 \(s_1=1\) 后穷尽 \(2^{|B|-1}\) 个剖面即可。输出中每个剖面代表一对相反的投影；在更高维中，一个投影的不同正交分量仍可能产生不同直线。

## 实现与独立性

程序直接读取整数 Gram 矩阵，不调用构造程序的矩阵或枚举函数。对称有理消元要求每个选取的主元为正，最后的 Schur 余块为零，从而同时证明半正定性和秩。随后独立核验

\[
G=G[:,B]K^{-1}G[B,:].
\]

把 \(K^{-1}\) 乘以其所有分母的最小公倍数后，符号枚举只做整数运算；使用 Gray 顺序每次翻转一个符号。检查每个剖面的所有内积，而不采用浮点阈值或随机抽样。

## 57 线样本

[`extension_57.json`](extension_57.json) 给出完整可行投影与基底逆矩阵。

| 检查项 | 精确结果 |
| --- | --- |
| Gram 阶数 | 57 |
| 正主元数／秩 | 18 |
| 固定首符号后的剖面数 | 131072 |
| 与全部 57 条线兼容的剖面数 | 18 |
| 这些投影的长度平方 | 全部为 4 |
| 长度平方为 5 的投影数 | 0 |

这与构造代理另行实现的 `lower_verify.py` 的输出一致。18 个无向投影对应 36 个有向投影；它们说明样本有更高维的单线扩展，并不改变其在 18 维中的极大性。

## 36 线核心

[`extension_36.json`](extension_36.json) 给出全部 84 个无向可行投影。核心的 Gram 矩阵 \(G_0\) 满足

\[
G_0^2=12G_0,\qquad \operatorname{rank}G_0=15.
\]

因此，对任何相容符号向量 \(s\in\{\pm1\}^{36}\)，投影都满足

\[
p_s=\frac1{12}\sum_i s_i v_i,
\qquad \|p_s\|^2=\frac{36}{12}=3,
\qquad \langle p_s,p_t\rangle=\frac{s^{\mathsf T}t}{12}.
\]

直接穷尽 \(2^{14}=16384\) 个基底符号剖面，得到恰好 84 个相容剖面，全部长度平方为 3。任一 18 维扩展向量可写作 \(p_s+y\)，其中 \(y\) 位于三维正交补且 \(\|y\|^2=2\)。不同扩展向量须满足

\[
\langle y_s,y_t\rangle\in\{1,-1\}-\langle p_s,p_t\rangle.
\]

本核心的投影内积均属于 \(\frac13\mathbb Z\)。于是残量乘以 \(\sqrt3\) 后生成秩不超过 3 的偶整数格，每个生成向量长度平方为 6。这提供了后续有限枚举的入口。

## 复现

从仓库根目录运行：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/extension_check.py research/equiangular-lines-dimension-18/work/lower_certificate.json --output research/equiangular-lines-dimension-18/work/extension_57.json
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/extension_check.py research/equiangular-lines-dimension-18/work/lower_certificate.json --prefix 36 --output research/equiangular-lines-dimension-18/work/extension_36.json
```

程序只使用 Python 标准库。缓存目录设置用于避免向工作区外的默认 `uv` 缓存写入；它不是数学计算的输入。
