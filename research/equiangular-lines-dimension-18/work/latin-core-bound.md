# 含六阶 Latin 核心的 57 上界

## 定理与范围

令 \(a_i=\mathbf1/6-e_i\in\mathbb R^6\)。对任意六阶 Latin 方阵 \(L\)，考虑以下 36 条直线：

\[
\mathcal C_L=\left\{\mathbb R\sqrt2(a_i,a_j,a_{L_{ij}}):0\leq i,j<6\right\}.
\]

任何包含 \(\mathcal C_L\) 的 \(\mathbb R^{18}\) 等角线集合都至多有 **57 条**。这个上界可达到：每个 Latin 核心均可按 [`lower-audit.md`](lower-audit.md) 的三个 Pasch 分量添加 21 条线。

这是对所有六阶 Latin 核心的扩展上界，而非仅对一份 57 线样本的极大性检查。它仍然是主问题的部分进展：目前没有证明任意 59 线候选必含某个 \(\mathcal C_L\)。

## 完整有限归约

两个同属 paratopy 类的 Latin 方，通过行、列、符号置换及三个角色的互换相联系。这些操作对应三个 \(A_5\) 分量内的坐标置换及分量置换，故其核心正交等价。

[`latin-classification.md`](latin-classification.md) 用两套独立程序完整枚举 9408 个约化六阶 Latin 方，并验证其恰有 12 个 paratopy 类。因此只须检查 [`latin_classification_representative.json`](latin_classification_representative.json) 中的 12 个代表。

对每个代表，核心 Gram 矩阵可直接由三元组得到：

\[
(G_L)_{(i,j),(k,\ell)}
=2\bigl(\delta_{ik}+\delta_{j\ell}+\delta_{L_{ij},L_{k\ell}}\bigr)-1.
\]

[`latin_projection.py`](latin_projection.py) 对每个代表独立验证 \(G_L^2=12G_L\)、半正定性及秩 15，并调用精确基底符号枚举器穷尽全部 \(2^{14}\) 个无向剖面。每个相容投影的长度平方均为 3；在 18 维中，新线的正交残量因此属于三维空间且长度平方为 2。

| Latin 类编号 | 无向投影数 | 标准单分量投影数 | 后续处理 |
| --- | ---: | ---: | --- |
| 0、1 | 84 | 30 | 与循环核心的全部投影系统精确等距 |
| 2–11 | 30 | 30 | 三个正交标准 \(A_5\) 投影组 |

完整基底、逆矩阵、符号和计数保存在 [`latin_projection.json`](latin_projection.json)。标准投影通过枚举一个分量中全部三元子集来直接生成，并逐项确认为完整列表的子集；数量同为 30 时即证明两者相等。

## 标准分支

每个标准 \(A_5\) 组有 10 个无向投影，按 \(K_5\) 的边编号，长度平方为 3；不同边的投影内积在相交时为 1、不交时为 \(-1\)。三组相互正交。

[`core-geometry.md`](core-geometry.md) 给出了允许任意三维残量的解析证明：若至少两个组非空，每组残量至多使用两条正交方向，每组至多贡献七条新线；所以总数至多为 21。若仅一个组非空，则上界更小。这一论证没有把残量预先限制为原 57 线构造中的有限方向。

因此类 2–11 的任何 18 维扩展都满足总数至多 \(36+21=57\)。

## 两个额外投影分支

类 0、1 虽是不同 Latin paratopy 类，但它们的全部 84 个无向投影系统都与循环核心的投影系统等距，允许逐条换向。

[`latin_projection_isometry.json`](latin_projection_isometry.json) 对每一类给出 84 元置换 \(\pi\) 及符号 \(\varepsilon_i\)，并精确核验全部 \(84^2=7056\) 个恒等式

\[
\langle p_i,p_j\rangle
=\varepsilon_i\varepsilon_j
\langle q_{\pi(i)},q_{\pi(j)}\rangle.
\]

这不是仅比较谱或内积直方图。Gram 相等保证投影张成空间之间存在正交等距；在扩展图中同时换向对应残量即可。因此两个类的扩展问题都归约到循环核心。

[`core-geometry.md`](core-geometry.md) 对循环核心完成如下计算证明。缩放残量 \(v=\sqrt3r\) 后，两两内积为整数且长度平方为 6。三维锚 Gram 的有限枚举及整数壳的完整覆盖，把全部可能性归约为小壳与四个有限图。小壳至多支持 20 条新线；四个有限图均至多支持 21 条。覆盖、图构造和最后团上界分别有独立复核。

在该图证明的全整数投影分支中，用到了 84 个投影内积相容图的结构

\[
K_{12}\vee(4K_{18}).
\]

[`latin_projection_geometry.py`](latin_projection_geometry.py) 对四个可能的 30 点系统逐一给出三个正交 \(K_5\) 边投影组的显式换向与置换证书，保存在 [`latin_projection_geometry.json`](latin_projection_geometry.json)。同一检查覆盖类 0、1 及其余十类。

类 0、1 因而也至多支持 21 条新线，完成全部 12 类的证明。

## 复现

先依照 `latin-classification.md` 与 `extension-audit.md` 生成分类代表及循环核心投影，再运行：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/latin_projection.py
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/latin_projection_geometry.py
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/latin_projection_isometry.py
```

以上三项都只使用 Python 标准库。循环核心的残量覆盖及团上界按 `core-geometry.md` 复现。证据链中的穷尽性来自完整分类、完整符号枚举和完整残量覆盖，不能用随机 Latin 方或随机扩展搜索替代。

## 下一步的实质缺口

欲利用本定理解决主问题，必须证明任意 59 线候选包含一个完整六阶 Latin 核心，或独立排除不含这种核心的所有候选。现有谱矩、负团柱数和仿射格无范数 1 向量等条件尚不能推出这一结构。
