# 整数谱的父矩阵同余筛选

[`upper-audit.md`](upper-audit.md) 完整列出 59 阶候选的 28 个整数谱，并用 58 阶删除配置排除其中八个。本记录把 [`sixty-deck.md`](sixty-deck.md) 自足推导的奇阶 Euler 同余直接用于这些 59 阶父矩阵，进一步缩小这一受限子类。

令

\[
P(z)=2^{-58}\chi_S(2z-1)=2z^{59}+p_1z^{58}+\cdots+p_{59}.
\]

任何 59 阶 Seidel 矩阵都必须满足

\[
p_5\equiv\left\lfloor\frac{p_3}{2}\right\rfloor\pmod2,
\qquad
p_7\equiv\frac{p_4}{2}+\mathbf1_{p_3\equiv2\pmod4}\pmod2.
\]

其中 \(p_4\) 必为偶数。这些约束的推导只用将奇阶 Seidel 矩阵切换到偶度图，以及二匹配、三匹配、三角形和三边路径的奇偶计数。研究负责人独立重建了关键恒等式：若偶度图有 \(m\) 条边、\(T\) 个三角形及 \(M_j\) 个 \(j\) 匹配，则

\[
M_2\equiv\frac{m(m+1)}2\pmod2,
\qquad M_3\equiv mM_2+m+T\pmod2.
\]

第二式可由给二匹配添边计数得到：\(3M_3\) 等于各二匹配可添边数之和；模二剩余的跨边项正好计数三边路径，其奇偶为

\[
\sum_{uv\in E}\big((d_u-1)(d_v-1)-|N(u)\cap N(v)|\big)
\equiv m+3T\equiv m+T.
\]

完整系数换算与另一路证明保存在 `sixty-deck.md`。

## 精确结果

[`integer_spectrum_filter.py`](integer_spectrum_filter.py) 从每个完整谱直接乘出 \(P(z)\)，使用有理数消除唯一的半整数根，再逐项检查两个同余。它同时重新验证已有八个删除 Farkas 证书的所有内积方向。

* 父矩阵同余排除编号 \(2,5,7,9,11,13,15,20,22,23,25\)，共 11 个。
* 删除配置排除编号 \(4,9,10,15,16,19,20,21\)，共 8 个。
* 两者合计排除 16 个，剩余编号为 \(1,3,6,8,12,14,17,18,24,26,27,28\)，共 **12 个**。

这些编号沿用 `upper_integer_spectrum.json`，完整谱及残数保存在 [`integer_spectrum_filter.json`](integer_spectrum_filter.json)。另一条独立的模四范数条件对这 28 个父谱给出完全相同的 11 个同余排除，作为交叉检查。

这里的 12 个剩余谱仍只有必要条件，尚不代表有对应 Seidel 矩阵；这个整数子类的筛选也不覆盖非整数特征值候选。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/integer_spectrum_filter.py
```
