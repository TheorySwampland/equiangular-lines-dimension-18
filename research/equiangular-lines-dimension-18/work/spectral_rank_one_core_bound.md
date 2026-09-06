# ID 24 的一个联合分支排除

**整数父谱 ID 24（一般父谱 ID 55）的联合平方类分支 1，即 \((1,1,2)\)，不可能实现。** 该分支此前唯一保留的权重计数为 \(3^{11},5^{41},7^4,15^3\)。局部负二次型与谱迹界分别给出独立证明；完整的 52 个核心模式计数均被两种方式排除。

结论只涉及该联合分支。ID 24 的联合分支 0、2 没有在此排除，不能据此排除整个父谱，也没有解决 59 条等角线的存在问题。

## 输入与容量

[此前的精确计数](spectral_rank_one_graph_general.json) 及其[投影证明](spectral_rank_one_graph_general_projection.md) 将该分支的权重计数确定为

$$
3^{11},\qquad5^{41},\qquad7^4,\qquad15^3.
$$

切换后全局 59 点图的 Seidel 矩阵为 \(S=J-I-2A\)，正权重向量为 \(z\)，且

$$
Sz=14z,\qquad z^{\mathsf T}z=1995,\qquad
H=S+5I-\frac1{105}zz^{\mathsf T}\succeq0.
$$

[三点核心证明](spectral_rank_one_graph_general_core.md) 已证明三个权重 15 的顶点两两不相邻，核心 Gram 矩阵及逆为

$$
G=4I_3-\frac87J_3,\qquad G^{-1}=\frac14I_3+\frac12J_3.
$$

用 \(e\in\{0,1\}^3\) 表示核心外顶点的具体核心邻接模式，记 \(\ell=|e|\)。投影掉核心后，其范数平方 \(\sigma(a,\ell)\) 的全部非负情形为

| 权重 \(a\) | \(\ell=0\) | \(\ell=1\) | \(\ell=2\) |
|---|---:|---:|---:|
| \(3\) | \(16/5\) | \(21/5\) | \(6/5\) |
| \(5\) | \(13/3\) | \(10/3\) | 不允许 |
| \(7\) | \(68/15\) | \(23/15\) | 不允许 |

三个权重的 \(\ell=3\) 情形均不允许。同一具体 \((a,e)\) 类内，两个不同向量的内积是 \(\sigma-4\) 或 \(\sigma-6\)，所以其 \(n\) 个向量之和满足

$$
0\leq\left\|\sum_{i=1}^n p_i\right\|^2
\leq4n+(\sigma-4)n^2.
$$

当 \(\sigma<4\) 时，这给出 \(n\leq\lfloor4/(4-\sigma)\rfloor\)。因此权重 3 的空模式至多 5 个，每个双核心模式至多 1 个；权重 5 的每个单核心模式至多 6 个；权重 7 的每个单核心模式至多 1 个。权重 5 的空模式至少有 23 个。

## 局部证明

完整推导见[独立局部证明](spectral_rank_one_core_bound_local.md)。固定一个核心，若它邻接三个权重 5 顶点及一个权重 7 顶点，则四者都只有这一个核心邻点。记投影后的向量为 \(p_1,p_2,p_3,v\)。有

$$
\|p_i\|^2=\frac{10}{3},\qquad
\|v\|^2=\frac{23}{15},\qquad
\langle p_i,p_j\rangle\leq-\frac23,\qquad
\langle p_i,v\rangle\leq-\frac43.
$$

于是

$$
\|p_1+p_2+p_3+2v\|^2
\leq6-16+\frac{92}{15}
=-\frac{58}{15}<0,
$$

矛盾。证书系数 \((1,1,1,2)\) 全为正，图边只会进一步降低该二次型。因此有权重 7 邻点的核心至多有两个权重 5 邻点。

设一个核心在权重 \(3,5,7\) 中的邻点数为 \(x,y,w\)。总权重为 311，其行等式为

$$
3x+5y+7w=\frac{311-15\cdot15}{2}=43,
\qquad 0\leq x\leq11,\quad0\leq y\leq6,\quad w\in\{0,1\}.
$$

若 \(w=1\)，局部证书给出 \(y\leq2\)，而行等式模 3 给出 \(y\equiv0\pmod3\)，故 \(y=0,x=12\)，矛盾。所以每个核心均有 \(w=0\)，其 \((x,y)\) 只能为 \((11,2)\) 或 \((6,5)\)。

三个核心至少共有 18 次与权重 3 顶点的关联。但是 11 个权重 3 顶点中，至多三个能够邻接两个核心，因为三个双核心模式各至多一个。因此关联总数至多 \(11+3=14\)，矛盾。该联合分支被排除。

## 谱迹替证

这条证明仅使用类容量与核心行等式，不使用上述四点证书。每个核心的 \((x,y,w)\) 只有四种可能：

| 类型 | \(x\) | \(y\) | \(w\) |
|---|---:|---:|---:|
| A | 11 | 2 | 0 |
| B | 6 | 5 | 0 |
| C | 7 | 3 | 1 |
| D | 2 | 6 | 1 |

令 \(u\) 为邻接两个核心的权重 3 顶点数，\(T_3,T_5,T_7\) 为各权重类与核心的关联总数。容量条件给出

$$
0\leq u\leq3,\qquad T_3\leq11+u\leq14.
$$

对余量表求和，核心外 56 个残余向量的 Gram 迹为

$$
\tau=231+T_3-4u-T_5-3T_7.
$$

\(T_3\leq14\) 只允许以下四种无序核心类型组合：

| 组合 | \(T_3\) | \(T_5\) | \(T_7\) | \(u\) 的必要下界 | \(\tau\) 上界 |
|---|---:|---:|---:|---:|---:|
| DDD | 6 | 18 | 3 | 0 | 210 |
| BDD | 10 | 17 | 2 | 0 | 218 |
| BBD | 14 | 16 | 1 | 3 | 214 |
| CDD | 11 | 15 | 3 | 0 | 218 |

另一方面，[整数父谱记录](upper_integer_spectrum.json) 为

$$
(-5)^{41},\quad7^1,\quad9^2,\quad11^9,\quad13^4,\quad14^1,\quad15^1.
$$

因此 \(H\) 的非零谱为

$$
12^1,\quad14^2,\quad16^9,\quad18^4,\quad20^1,
$$

总迹为 276。写 \(H=X^{\mathsf T}X\)，令 \(P\) 为 17 维 Gram 向量空间中投影到三个核心向量张成空间的正交投影。\(P\) 的秩为 3，谱分解给出

$$
\operatorname{tr}(PXX^{\mathsf T})\leq20+18+18=56.
$$

所以

$$
\tau=\operatorname{tr}((I-P)XX^{\mathsf T})\geq276-56=220.
$$

这与全部计数给出的 \(\tau\leq218\) 矛盾，独立排除同一联合分支。

## 计算记录

[主程序](spectral_rank_one_core_bound.py) 枚举三个有标号核心的 \(4^3\) 个行类型组合，以及三个权重 3 双核心模式的 \(2^3\) 个计数，共 512 种原始情形。这些选择唯一决定全部 15 个非负核心模式的计数。通过非负性与类容量的计数恰有 52 个，枚举中没有预先施加两种排除。

| 残余迹 | 计数数目 |
|---|---:|
| 206 | 6 |
| 210 | 19 |
| 214 | 21 |
| 218 | 6 |

[结果 JSON](spectral_rank_one_core_bound.json) 保存了每个完整计数、残余迹及其与 220 的负差、局部 Schur 行列式负上界，以及四点二次型的有理矩阵上界与系数。主程序唯一一次运行使用 0.130166 CPU 秒，全部运算采用精确分数，没有调用 LP。

[独立审计程序](spectral_rank_one_core_bound_audit.py) 与其[审计结果](spectral_rank_one_core_bound_audit.json) 全部通过。审计不导入主程序：用高斯消元重算核心逆矩阵及全部 24 个潜在模式的余量，从权重 3 的模式计数出发重新求解核心行，独立得到同一组 52 个完整计数，并核验全部迹证书、局部 Schur 证书及四点负二次型。审计使用 0.157335 CPU 秒，连同主运行共 0.287501 CPU 秒，低于本次 60 CPU 秒预算。源文件摘要固定在结果 JSON 中。

复现命令：

~~~sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_rank_one_core_bound.py
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_rank_one_core_bound_audit.py
~~~

所有新增文件使用 spectral_rank_one_core_bound 前缀；旧 general 七文件、旧 graph 九文件及生产枚举记录均未修改。
