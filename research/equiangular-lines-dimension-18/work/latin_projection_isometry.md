# 异常投影系统的等距

六阶拉丁方分类中的类 0、类 1 各有 84 个无向可行扩展投影。已找到它们分别到循环核心投影系统的显式带符号置换，并精确验证全部内积相等。

## 证书

输入是 [latin_projection.json](latin_projection.json) 中的类 0、类 1，以及 [extension_36.json](extension_36.json) 的循环系统。各输入的可行投影按照文件中的顺序编号为 $0,\ldots,83$，其范数平方均为 3。

设输入中的长度 36 符号向量为 $s_i$。由于拉丁方核心的框架算子为 $12I$，实际投影 $p_i$ 的内积为

\[
(p_i,p_j)=\frac{s_i^{\mathsf T}s_j}{12}.
\]

[latin_projection_isometry.json](latin_projection_isometry.json) 为每个源类保存了 84 元置换 $\pi$ 和 84 个符号 $\varepsilon_i\in\{\pm1\}$，对应字段分别为 **target_projection_index** 和 **orientation**。其约定是源投影到目标投影的映射

\[
p_i\longmapsto\varepsilon_i p^{\mathrm{cyclic}}_{\pi(i)}.
\]

程序确认 $\pi$ 为双射，并对全部 $84^2=7056$ 个有序对验证整数等式

\[
s_i^{\mathsf T}s_j
=\varepsilon_i\varepsilon_j
(s^{\mathrm{cyclic}}_{\pi(i)})^{\mathsf T}
s^{\mathrm{cyclic}}_{\pi(j)}.
\]

两组证书均通过；没有浮点运算或容差。Gram 相同保证线性映射在张成空间中良定义并保持内积，因而是两个投影系统的等距。证书同时记录两份输入文件的 SHA-256，以固定所用索引顺序。

## 搜索方法

[latin_projection_isometry.py](latin_projection_isometry.py) 只使用 Python 标准库。每个源投影的候选域是 168 个带方向目标投影；先按绝对内积频数缩小候选域，再用已分配顶点的精确内积约束传播，优先选择候选最少的源顶点回溯。整体符号反转允许固定一个源顶点的目标方向。每组成功搜索访问 85 个节点，包括最终完成节点。

另一独立审查先检查了两系统的绝对内积频数、三角乘积以及逐顶点和逐点对不变量；它们全部一致。这些不变量只是寻找等距前的必要条件。证书产生后，该审查没有导入搜索程序，直接读取证书与输入，再次验证两份输入哈希、两组置换及全部 14112 项整数 Gram 等式，结果全部通过。

## 残量排除的迁移

源核心以外的线可写为 $p_{i_a}+r_a$，其中 $r_a$ 位于与核心正交的三维空间，且 $\|r_a\|^2=2$。按证书对应，将其变为

\[
p^{\mathrm{cyclic}}_{\pi(i_a)}+\varepsilon_{i_a}r_a.
\]

新集合的任意两条附加线之间的内积，是原内积乘以 $\varepsilon_{i_a}\varepsilon_{i_b}$，故绝对值为 1 的条件保持。每个循环投影本来就是循环核心的可行投影，因此与循环核心之间的绝对内积条件也保持。残量范数、张成维数及附加线数量均保持。

所以，仅依赖可行投影 Gram 和三维残量条件的循环核心排除结果，可以迁移到类 0 和类 1。这一论证不需要类 1 的拉丁方核心与循环核心等距，也不把不含拉丁方 36 线核心的集合纳入排除范围。

## 复现

从仓库根目录运行：

~~~sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/latin_projection_isometry.py
~~~
