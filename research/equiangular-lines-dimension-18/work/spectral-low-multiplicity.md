# 三个低重数谱的排除

## 结论与范围

以下三个 59 阶 Seidel 候选谱全部不可能：

\[
\begin{aligned}
p_A(x)&=(x+5)^{41}(x-9)^4(x-11)^3(x-13)^9(x^2-19x+86),\\
p_B(x)&=(x+5)^{41}(x-9)^4(x-10)(x-11)^3(x-13)^6(x^2-24x+139)^2,\\
p_C(x)&=(x+5)^{41}(x-9)^2(x-10)(x-11)^3(x-13)^8(x^2-20x+95)^2.
\end{aligned}
\]

本记录直接证明这三个具体谱的排除，不单独宣称它们覆盖所有低重数谱。结合 [spectral-enumeration-audit.md](spectral-enumeration-audit.md) 对低零根重数分块的完整覆盖，以及已经排除的整数谱编号 21，得到全局必要条件：

\[
\boxed{\text{任何 59 条等角线候选的 Seidel 特征值 11 重数至少为 4。}}
\]

该结论是必要条件，并未证明 59 条线不存在。

## 精确归约

写 $t=(x-11)/2$，令 $P(t)=2^{-59}p(2t+11)$。三个 $P$ 均首一、次数为 59，满足

\[
P(t)=t^{59}+\frac{649}{2}t^{58}+51330t^{57}+\cdots.
\]

这等价于 $\operatorname{tr}S=0$、$\operatorname{tr}S^2=59\cdot58=3422$。三者特征值 11 的重数均恰为 3。

令 $f=\operatorname{rad}(P)$，$R=P/f$。三个强制因子分别为

\[
\begin{aligned}
R_A&=(t+8)^{40}(t+1)^3t^2(t-1)^8,\\
R_B&=(t+8)^{40}(t+1)^3t^2(t-1)^5(t^2-t-1),\\
R_C&=(t+8)^{40}(t+1)t^2(t-1)^7(t^2+t-1).
\end{aligned}
\]

它们均为首一整系数多项式。任一删除一个坐标所得的 58 阶 Seidel 矩阵的规范化特征多项式都形如 $Rh$。偶数阶 type 2 可除性使该规范化多项式首一整系数；除以 $R$ 后，$h$ 也必须首一整系数。

在矩阵 $(S-11I)/2$ 中，每个坐标的一阶矩为 $-11/2$，二阶矩为 $179/4$。结合 $h$ 与 $f$ 的交错，得到 $h$ 的固定前三个系数：

| 谱 | $\deg h$ | 固定前三个系数 |
| --- | ---: | --- |
| A | 5 | $(1,4,3)$ |
| B | 6 | $(1,2,-3)$ |
| C | 6 | $(1,4,3)$ |

[spectral_low_multiplicity_check.py](spectral_low_multiplicity_check.py) 复用已经审计的 59→58 精确导数交错枚举。全部运算使用 Sage 的精确实代数数；无浮点截断，单核共约 0.28 秒，完整输出为 [spectral_low_multiplicity_result.json](spectral_low_multiplicity_result.json)。

## 完整删除列表与共同证书

以下系数向量均按从首项到常数项排列；这是三个谱的完整必要删除列表：

| 谱 | $h$ 的系数向量 |
| --- | --- |
| A | $(1,4,3,-3,-3,0)$ |
| A | $(1,4,3,-2,-2,0)$ |
| A | $(1,4,3,-2,-1,0)$ |
| A | $(1,4,3,-1,-1,0)$ |
| B | $(1,2,-3,-5,0,1,0)$ |
| C | $(1,4,3,-3,-4,-1,0)$ |
| C | $(1,4,3,-3,-3,0,0)$ |
| C | $(1,4,3,-3,-2,1,0)$ |
| C | $(1,4,3,-2,-2,0,0)$ |

Jacobi 微分恒等式要求 59 个删除项满足

\[
\sum_{i=1}^{59}h_i(t)=\frac{P'(t)}{R(t)}.
\]

三个右端的系数向量分别为

\[
\begin{aligned}
T_A&=(59,236,177,-114,-46,12),\\
T_B&=(59,118,-177,-251,11,66,12),\\
T_C&=(59,236,177,-145,-133,10,12).
\end{aligned}
\]

每一个合法 $h$ 的常数项都为零，但右端常数项都为 12。因此三个恒等式均不可能成立。统一的整数 Farkas 证书就是 $(0,\ldots,0,-1)$：在全部删除候选上的内积为零，在目标上的内积为 $-12$。

这也有直接的谱投影解释。三个父谱的 11 重数都为 3，$R$ 已含 $t^2$；由于每一个 $h$ 仍被 $t$ 整除，全部 59 次删除都保持至少三重的 11。于是 11 特征投影的全部对角元都必须为零，与其迹为 3 矛盾。

生成器还保留自动 Phase-I 给出的其他整数证书，负余量分别为 $-47,-238,-14$；它们与上述共同常数项证书证明同一排除。

## 独立复核

[spectral_low_multiplicity_audit.py](spectral_low_multiplicity_audit.py) 从独立手写的规范化因子重新构造三个父多项式，不导入本次生成器。它用至多三点支撑的非负谱测度求系数盒，再只在原始谱根处检查交错，重新枚举全部整数系数。

另一套完整列表与上表逐项相同；三个盒的体积为 12、54、27，审计约 0.37 秒。所有父矩、强制因子、导数目标和整数证书内积也均经精确复算。结果见 [spectral_low_multiplicity_audit.json](spectral_low_multiplicity_audit.json)。

## 从三个谱到全局重数界

全局分块使用 $F$ 的零根重数 $z$，Seidel 特征值 11 的重数为 $z+1$。由 [spectral-enumeration-audit.md](spectral-enumeration-audit.md) 的独立覆盖审查：

* $z=0$ 的唯一候选已经排除。
* $z=1$ 的 14 个分块全部完成，强同余条件下没有存留谱。
* $z=2$ 的 40 个分块全部完成；其最大分块索引为 303，而所审快照的最小未访问分块索引为 326。完整输出恰为本记录的 A、B、C，以及整数谱编号 21。
* 编号 21 为 $(-5)^{41},9^6,11^3,13^8,14$，已由 [spectral-deck-audit.md](spectral-deck-audit.md) 独立排除，删除证书为 $(-1,0,0,1,1)$，负余量 $-13$。

因此 $z\leq2$ 全部不可能，得到 $z\geq3$，即 11 重数至少为 4。该推论依赖上述已经完成并独立审计的 40 个受限分块；全局一般谱枚举仍有其他分块待完成，不应把这个重数界误读为全部谱已经穷尽。

## 复现

在仓库根目录运行：

```sh
UV_CACHE_DIR=/tmp/equiangular-uv-cache DOT_SAGE=/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_low_multiplicity_check.py --seconds 60
UV_CACHE_DIR=/tmp/equiangular-uv-cache DOT_SAGE=/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_low_multiplicity_audit.py --seconds 60
```
