# 36 条循环 Latin 核心的扩展几何

本文解决一个有明确范围的子问题：任何包含 `lower_certificate.json` 中前 36 条循环 Latin 核心的 \(\mathbb R^{18}\) 等角线集合，最多有 **57 条**。已有 57 条构造达到这个上界。结论不能推广到未必包含该核心的一般等角线集合。

## 核心与投影

把直线代表向量归一化为平方范数 5、异向量内积为 \(\pm1\)。前 36 个向量 \(u_i\) 的 Gram 矩阵 \(G\) 满足

\[
\operatorname{rank}G=15,\qquad G^2=12G.
\]

所以它们在 15 维张成空间 \(U\) 上构成紧框架，框架算子为 \(12I_U\)。对任何新向量 \(x=p+r\)，其中 \(p\in U\)、\(r\perp U\)，有

\[
12\|p\|^2=\sum_{i=1}^{36}\langle u_i,x\rangle^2=36,
\qquad \|r\|^2=2,
\qquad r\in\mathbb R^3.
\]

`extension_check.py` 通过 15 维基底上的 \(2^{14}\) 种符号穷尽，给出 84 个无向投影，完整结果是 `extension_36.json`。所有代表统一取 \(\langle u_1,p\rangle=1\)。若其 36 维符号向量分别为 \(s,t\)，则

\[
\langle p_s,p_t\rangle=\frac{s^Tt}{12}.
\]

直接整数检查表明所有 \(s^Tt\) 都被 4 整除。因此投影内积属于 \(\frac13\mathbb Z\)。84 个投影中，30 个由三个 \(A_5\) 分量各贡献 10 个单分量投影；其余 54 个在三分量上的平方范数分别为 \((8/9,11/9,8/9)\) 的三个排列，每种排列 18 个。

## 标准投影的解析上界

如果只使用这 30 个单分量投影，至多补 21 条，故最多得到 57 条。这个结论允许任意三维残量，没有预设原构造中的残量方向。

每个分量的 10 个投影可用 \(K_5\) 的边 \(e\) 编号并定向，使不同投影满足

\[
\langle p_e,p_f\rangle=
\begin{cases}
1,&e,f\text{ 相交},\\
-1,&e,f\text{ 不相交}.
\end{cases}
\]

例如把 \(A_5\) 中 20 个三元子集投影统一选择为包含第六个坐标的子集，再用其余两个坐标标记 \(K_5\) 的边，即得到这个公式。

同分量内，等角条件迫使残量方向两两相同或正交。固定一个无向残量方向，把相应残量写成 \(\pm r\)。各符号类的投影边必须是匹配，故各至多两条，每方向至多四条。达到四条时，四条边必为一个正负交替的 \(C_4\)。不同残量方向不能共享投影。\(K_5\) 中不存在两个边不交的 \(C_4\)：一个 \(C_4\) 的补图是两个共顶点的三角形。因此使用两个残量方向时，该分量至多贡献七条。

若至少两个分量非空，则任何分量都不能使用三个正交残量方向。否则另一个分量的单位残量与该正交基各方向内积的绝对值均为 \(1/2\)，从而给出

\[
1=\|v\|^2=3/4,
\]

矛盾。因此两个非空分量合计至多 14 条，三个非空分量合计至多 21 条。

仅一个分量非空时，没有重复投影便至多十条。重复投影只能给出 \(p+r,p-r\)，并独占该残量方向；分别出现一个、两个、三个重复投影时，总数至多 \(2+7=9\)、\(4+4=8\)、\(6\)。所以按非空分量个数 1、2、3，准确上界分别为 10、14、21。

这些上界都能达到。在单分量中，将以下三个边集分别赋给三个正交残量方向，并按所列顺序交替取正负号，即给出十条：

\[
(12,23,34,14),\qquad(13,35,25),\qquad(24,45,15).
\]

前两个边集给出两方向七条。要让三个分量各取七条，取以下单位残量方向对，并把实际残量放大 \(\sqrt2\)：

\[
A=\{e_1,e_2\},\quad
B=\{(1/2,1/2,\pm1/\sqrt2)\},\quad
C=\{(1/2,-1/2,\pm1/\sqrt2)\}.
\]

每对内部正交，跨对内积的绝对值为 \(1/2\)。

## 任意投影的有限化

令 \(v=\sqrt3r\)。任意扩展集合的这些向量满足

\[
\|v\|^2=6,\qquad
\langle v,w\rangle=\pm3-3\langle p,q\rangle\in\mathbb Z.
\]

因此它们生成一个秩不超过 3 的偶整格。下面的有限化只用这个必要条件，不依赖格分类定理。

选择三个线性无关的平方范数 6 向量作为锚。如果真实残量秩小于 3，就在 \(\mathbb R^3\) 内补上与其正交的平方范数 6 的虚拟锚；虚拟锚仅用于坐标，无需对应扩展直线。锚 Gram 矩阵形如

\[
H=\begin{pmatrix}6&a&b\\a&6&c\\b&c&6\end{pmatrix},
\quad a,b,c\in\{-5,\ldots,5\},
\quad \det H>0.
\]

换向和排列锚后，只需考虑 \(0\leq a\leq b\leq |c|\leq5\)，并在 \(a=0\) 时取 \(c\geq0\)。`core_geometry_envelope.py` 穷尽得到恰好 67 个这样的矩阵。

对任何残量向量，其与三个锚的配对向量 \(t\) 满足

\[
t\in\{-6,\ldots,6\}^3,
\qquad t^T\operatorname{adj}(H)t=6\det H.
\]

这个有限枚举恰好列出相应对偶格平方范数 6 的壳，按 \(t\sim-t\) 识别无向方向。壳内两向量的内积为

\[
\frac{t^T\operatorname{adj}(H)u}{\det H}.
\]

任何真实残量方向集合必须在“内积为整数”的相容图中成团。完整枚举 67 个图的极大团，得到 84 个整内积壳，其大小分布为

| 无向方向数 | 3 | 4 | 5 | 6 | 9 | 12 |
| --- | --- | --- | --- | --- | --- | --- |
| 极大壳数 | 15 | 21 | 6 | 14 | 14 | 14 |

每个无向残量方向至多容纳四条扩展线。证明是统一残量方向为同一个 \(r\)，同时允许投影换向；此时投影之间内积只能为 \(-1\) 或 \(-3\)。若出现 \(p,-p\)，便不可能存在第三个投影。否则 \(n\) 个投影的 Gram 为 \(4I_n-J_n\)，半正定性给出 \(n\leq4\)。因此方向数至多 5 的 42 个极大壳，至多支持 20 条扩展。

其余 42 个极大壳通过显式有符号置换同构证书约化为四种几何。`core_geometry_graph.py` 对每个同构逐项验证完整 Gram 相等，不以数值特征或内积直方图替代同构检验。四种几何生成以下有限图：

| 图 | 残量方向数 | 顶点数 | 边数 |
| --- | --- | --- | --- |
| `shell_0` | 6 | 1008 | 50400 |
| `shell_1` | 9 | 1512 | 238752 |
| `shell_2` | 12 | 2016 | 321408 |
| `shell_3` | 6 | 1008 | 61488 |

图顶点为 \((p_i,\epsilon v_j)\)，其中投影代表 \(p_i\) 来自 84 个候选，\(\epsilon\in\{\pm1\}\)。不同顶点间连边的充要条件是

\[
3\langle p_i,p_k\rangle+
\epsilon\delta\langle v_j,v_\ell\rangle\in\{-3,3\}.
\]

所以任何包含本 36 核心的扩展集合，要么至多有 20 条新线，要么对应四个图之一的同样大小的团。反过来，每个这样的团也给出合法的至多 18 维扩展。覆盖证书保存在 `core_geometry_graph.json`，图保存在 `core_geometry_graph/`；这些都是可重新生成的整数数据。

## 四个有限图的上界

84 个无向投影的整数内积相容图是

\[
K_{12}\vee(4K_{18}).
\]

因此，在任何一个有限图中，若一个扩展团的所有投影内积都是整数，投影全部位于某个 30 点系统内。`latin_projection_geometry.py` 独立验证四个 30 点系统分别等距于三个互相正交的标准 \(A_5\) 投影组；上文的解析论证便给出至多 21 条扩展。

剩余情形必含一条“投影内积非整数”的图边。`core_geometry_symmetry.sage` 计算 `shell_1` 的自动同构生成元，并逐一验证这些置换保持全部图边。全部 28512 条此类边恰好分为四个完整图边轨道：

| 代表边（DIMACS 从 1 编号） | 轨道大小 | 公共邻域点数 | 公共邻域着色数 |
| --- | --- | --- | --- |
| \((19,40)\) | 1296 | 80 | 18 |
| \((19,75)\) | 1296 | 80 | 18 |
| \((19,112)\) | 5184 | 80 | 19 |
| \((19,133)\) | 20736 | 48 | 19 |

这里轨道遍历作用于完整边集，不假定自动同构保持“投影内积非整数”这一额外属性；计算后再逐项确认四条完整轨道确实都保持该属性，并且恰好覆盖全部 28512 条待处理边。有符号投影并不需要被同构逐项保持：对于排除大团，只需完整图自动同构。

`core_geometry_symmetry_verify.py` 仅用 Python 标准库独立复核 40 个显式置换与四个轨道的覆盖，不需要相信 Sage/bliss 声称的完整自动同构群阶。

对四条代表边分别固定两个端点，在公共邻域中给出至多 19 色的合法着色，就排除了包含该代表边的 22 团。`core_geometry_clique_certificate.json` 保存上述四个完整颜色类列表；`core_geometry_clique_certificate.py` 独立验证各颜色类没有内部边，而且精确覆盖对应公共邻域。结合全整数投影分支，得到 \(\omega(\mathrm{shell}_1)\leq21\)。这一步不依赖分支定界程序的正确性。

对 `shell_0` 和 `shell_2` 完全同样处理。“投影内积非整数”的边分别分为 5 个、8 个完整边轨道，轨道及显式自动同构生成元在 `core_geometry_symmetry_shell_0.json`、`core_geometry_symmetry_shell_2.json`。全部代表边公共邻域的着色证书保存在 `core_geometry_clique_extra_certificate.json`，概况如下：

| 图 | 非整数投影边数 | 轨道数 | 各代表公共邻域着色数 |
| --- | --- | --- | --- |
| `shell_0` | 20736 | 5 | 11, 11, 8, 10, 11 |
| `shell_2` | 207360 | 8 | 12, 13, 13, 13, 12, 10, 10, 10 |

故这两图中，含非整数投影边的团分别至多为 13 点、15 点。它们的全整数投影分支还可进一步缩小：

* `shell_0` 的残量 Gram 中没有 \(\pm3\)。但不同 \(A_5\) 投影组之间投影正交，等角条件要求残量 Gram 元素为 \(\pm3\)。因此只能使用一个投影组，至多十条。
* `shell_2` 的不同残量方向之间没有零内积。每个 \(A_5\) 投影组内的不同残量方向必须正交，因此每个投影组只能使用一个无向残量方向，至多四条；三个组总共至多十二条。

所以两个完整图分别满足 \(\omega(\mathrm{shell}_0)\leq13\)、\(\omega(\mathrm{shell}_2)\leq15\)。

最后，`core_geometry_clique_certificate.json` 还提供 `shell_3` 的完整图 20 色着色，直接给出其团数至多 20。至此四图分别得到静态上界 \(13,21,15,20\)，全部由显式有限枚举、置换覆盖和独立集着色证书给出，不依赖分支定界程序。

综上，四种大残量壳至多支持 21 条扩展，小残量壳至多支持 20 条扩展。因此该 36 核心的最大总扩展数为

\[
36+21=57.
\]

## 核验与缺口

完整有限化已经由独立代理用另一套带换向的 Gram 同构回溯复核。两套程序都得到四类大壳；其方向数、所生成格的行列式、在 42 壳中的重数分别为 \((6,24,6)\)、\((9,12,14)\)、\((12,4,14)\)、\((6,10,8)\)。独立结果记录在 `residual_lattice_enum.json`。

`core_geometry_clique.cpp` 提供额外的独立团搜索旁证，使用贪心着色上界与分支定界。它对图 `shell_0`、`shell_2`、`shell_3` 都完整排除 21 团；其中 `shell_2` 使用 406175 个搜索节点，另外两图更快，结果在 `core_geometry_clique_shell_<i>_target21.json`。`shell_1` 的四个固定边搜索合计仅 36 个节点，也排除 22 团，结果在 `core_geometry_clique_shell_1_representative_target22.json`。

团搜索器另与小图上的独立暴力枚举交叉检验，覆盖全局搜索、固定一个顶点、固定一条边和边列表四种模式，并包含跨 64 位边界的完全图检查；82 个小图上的 872 个阈值检查全部通过，检查在 `core_geometry_clique_test.py`。这些搜索运行日志是计算旁证，不是形式化证明系统中的证明对象。

`shell_1` 的直接 23 团搜索曾在 60 秒时限内未结束；该失败记录保留在 `core_geometry_clique_shell_1.json`，不作为任何上界证据。最终上界采用已经完成的轨道覆盖和静态着色证书。

这个结果排除了包含指定 36 核心的 58 条和 59 条配置；一般 59 条配置是否必含该核心仍是未解决的缺口。

复现有限化：

```sh
UV_CACHE_DIR=/private/tmp/lacia-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/core_geometry_envelope.py
UV_CACHE_DIR=/private/tmp/lacia-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/core_geometry_graph.py
```

编译和运行团检查：

```sh
c++ -O3 -std=c++17 research/equiangular-lines-dimension-18/work/core_geometry_clique.cpp -o /private/tmp/core_geometry_clique
/private/tmp/core_geometry_clique research/equiangular-lines-dimension-18/work/core_geometry_graph/shell_0.dimacs 21 60
/private/tmp/core_geometry_clique research/equiangular-lines-dimension-18/work/core_geometry_graph/shell_2.dimacs 21 60
/private/tmp/core_geometry_clique research/equiangular-lines-dimension-18/work/core_geometry_graph/shell_3.dimacs 21 60
```

自动同构与代表边检查的完整命令见相应脚本的用法说明。图文件可由生成脚本重建，无需信任预先保存的 DIMACS 内容。

仅用标准库复核自动同构轨道和保存的着色证书：

```sh
UV_CACHE_DIR=/private/tmp/lacia-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/core_geometry_symmetry_verify.py
UV_CACHE_DIR=/private/tmp/lacia-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/core_geometry_clique_certificate.py --verify
UV_CACHE_DIR=/private/tmp/lacia-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/core_geometry_clique_extra_certificate.py --verify
```
