# 同根模四条件

对任何 59 阶 Seidel 候选，必要条件可加强为

\[
\boxed{F(t)\equiv(1+2t)h(t)^2\pmod4.}
\]

这里 \(h\) 是 \(\sqrt{F\bmod2}\) 的唯一零一系数代表。无需 Euler 图假设。对不变的完整 1718 谱源，此条件排除 504 个，留下 1214 个；结果和每个排除的单系数证书保存于 [spectral_higher_congruence.json](spectral_higher_congruence.json)。

## 推导

沿用 [原模四证明](spectral_mod4.md)，令 \(B=(t+6)I+A\)、\(p=\det B\)、\(r=\mathbf1^T\operatorname{adj}(B)\mathbf1\)，以及 \(Q=2p-r\)。原证明已经给出

\[
p\equiv tG^2\pmod2,\qquad r\equiv-H^2\pmod4.
\]

第二式的负号来自 58 阶偶对角对称矩阵的 Pfaffian 平方同余。还应同时使用伴随矩阵的对称性：

\[
r\equiv\operatorname{tr}\operatorname{adj}(B)=p'\equiv G^2\pmod2.
\]

所以 \(H^2\equiv G^2\pmod2\)，而 \(\mathbb F_2[t]\) 中平方映射单射，给出 \(H\equiv G\pmod2\)。若两个整数多项式模二相同，其平方模四相同。因此

\[
Q\equiv H^2+2tG^2\equiv(1+2t)H^2\pmod4.
\]

谱归约给 \(Q=t(t+8)^{41}F\equiv t^{42}F\pmod4\)。模二首先强制 \(\overline H\) 被 \(t^{21}\) 整除。取其零一代表 \(H_0=t^{21}h\)，不会改变平方模四；随后在 \(t^{42}F\equiv t^{42}(1+2t)h^2\) 中逐系数取消单项式，得到结论。这个取消不要求模四系数环为域。

## 完整模式与筛选

令 \(h=\sum_{i=0}^8h_it^i\)，则固定前三项只要求 \(h_8=1\)，其余八个比特自由，恰有 256 个完整模四模式。已有两个 Euler 比特自动成立。具体地，记 \(a_j\) 为 \(F\) 的第 \(j\) 个降幂系数，并在下式取模四代表 \(a_3\in\{0,1,2,3\}\)，则

\[
a_3\equiv h_7+2h_6\pmod4,\quad
\frac{a_4}{2}\equiv h_5+h_7h_6+h_6\pmod2,\quad
a_5\equiv h_6\pmod2,\quad a_7\equiv h_5\pmod2.
\]

因此 \(\lfloor a_3/2\rfloor=h_6\)，而 \(\mathbf1_{a_3=2}=h_6(1-h_7)\)，直接给出原来的 \(a_5\equiv\lfloor a_3/2\rfloor\) 及 \(a_7\equiv a_4/2+\mathbf1_{a_3=2}\pmod2\)。256 个模式不需要再除以四。

[spectral_higher_congruence.py](spectral_higher_congruence.py) 逐系数检查这个条件，并另以 \((1-2t)F\equiv h^2\pmod4\) 交叉检查，包括最高的十八次项。源的 SHA-256 和删除快照的 SHA-256 都保存在输出中。记录的删除快照已完成 594 谱；它们与新排除的 504 谱交集为空，故这 504 项全部是新增排除。原 1718 谱文件及删除记录没有修改。

新条件的证明及 1214/504 筛选均经独立复核。有限检查还覆盖所有 1、3、5 阶图；一般奇数阶使用符号 \((-1)^{(n+1)/2}\)，这些检查仅补充通用证明。

保留 1214 个谱不表示存在相应的 Seidel 矩阵。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_higher_congruence.py --self-check
```
