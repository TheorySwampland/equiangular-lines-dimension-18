# 原始奇根本征向量的支撑

在 [137 个奇根谱的完整平方类筛选](spectral_rank_one_odd.md) 之后，本批进一步排除源编号 **92、298、330**。证明使用简单奇整数特征值的原始整数本征向量；它与此前的整数秩一平方类条件分开保存，没有修改原筛选结果。

[程序](spectral_rank_one_odd_parity.py) 完整检查前一批 411 个有理可行分支，排除其中 59 个；上述三个谱各自仅有的可行分支全部被排除。结果保存在 [谱与分支证据](spectral_rank_one_odd_parity.json)，计算约 0.03 CPU 秒，没有求解新的线性规划。

## 原始整数向量

令 \(\lambda\) 为 59 阶 Seidel 矩阵 \(S\) 的简单奇整数特征值，\(m\) 为其特征多项式的首一平方自由部分。定义 \(P_\lambda(x)=m(x)/(x-\lambda)\) 和 \(R=\operatorname{sgn}(m'(\lambda))P_\lambda(S)\)。整数矩阵 \(S-\lambda I\) 的一维核有一个原始整数生成向量 \(u\)，即 \(\gcd_i u_i=1\)。写这个整数半正定秩一矩阵为

\[
R=c\,uu^T,\qquad C=\operatorname{tr}R=|m'(\lambda)|,
\qquad D_i=R_{ii}=c\,u_i^2.
\]

这里 \(c\) 是正整数：由原始性，存在 \(z\in\mathbb Z^{59}\) 使 \(z^Tu=1\)，因而 \(c=z^TRz\in\mathbb Z\)。同样，\(\gcd_i u_i^2=1\)，所以

\[
c=\gcd_i D_i,\qquad
v_2(c)=\min_{D_i>0}v_2(D_i).
\]

由于 \(\overline S=I+J\)，而 \(\lambda\) 为奇数，本征方程模二给出 \(Ju=0\)，即 \(\sum_i u_i\) 为偶数。原始性使 \(u\bmod2\ne0\)，故其奇数坐标支撑是非空偶数集。特别地

\[
\|u\|^2\equiv\sum_i u_i\equiv0\pmod2.
\]

结合 \(C=c\|u\|^2\) 得到严格必要条件

\[
\boxed{v_2(C)\ge v_2(c)+1
=1+\min_{D_i>0}v_2(D_i).}
\]

这里必须使用原始向量，不能随意取平方类开根后的向量并直接读取其奇偶支撑。

## 分支排除

若某个联合平方类分支允许的所有正对角值都满足

\[
v_2(D_i)\ge v_2(C),
\]

那么任何实际配置的正对角最小赋值也满足这个不等式，与上面的严格必要条件矛盾。零对角不能算作较低赋值的候选；如果所有实际对角都为零，则已与 \(\operatorname{tr}R=C>0\) 矛盾。

程序因此只需检查：对每个有理可行分支，是否在某个简单奇根处完全缺少 \(0<D_i\) 且 \(v_2(D_i)<v_2(C)\) 的允许类型。它记录所有根的这类索引列表；列表为空就是该分支的短证书。某个谱在前一批已排除的分支继续沿用原 Farkas 证书，只有其所有剩余分支都被这条新条件排除时，才宣布新增谱排除。

## 三个新谱

三个谱在前一批中各仅有一个有理可行分支。下表的分支索引从零开始，正对角值取自该分支允许的所有删除类型。

| 源编号 | 分支索引 | 使用的奇根 | \(C\) | \(v_2(C)\) | 允许的正对角值 |
| ---: | ---: | ---: | ---: | ---: | --- |
| 92 | 2 | 9 | 5376 | 8 | \(256\) |
| 298 | 8 | 17 | 92928 | 8 | \(256,1024,2304,4096\) |
| 330 | 0 | 17 | 14784 | 6 | \(64,256,576,1024\) |

每行的全部正对角值都被 \(2^{v_2(C)}\) 整除，因此该分支不可能来自真实矩阵。

411 个分支共排除 59 个，留下 352 个仍通过本次支撑存在性检验的分支。奇根批次的 126 个原存留谱缩为 123 个。结合前两批，固定基线中全部 170 个含简单整数根的谱累计有 **31 个**不同的严格排除；该计数不包含普通删除配置已经排除的谱。

保留的分支只说明目前允许列表中有潜在的较低赋值类型，不说明存在相容的整数计数、本征向量符号或 Seidel 矩阵。

## 独立核验

[独立审计程序](spectral_rank_one_odd_parity_audit.py) 不调用作者的支撑判定函数，也不求解线性规划。它从冻结删除项重新计算全部 168 个奇整数根处的 109297 个对角值，从整数投影多项式重建 \(C\)，核对所有记录指纹，再逐字段比较 411 个分支的全部根支撑列表与排除标记。[审计结果](spectral_rank_one_odd_parity_audit.json) 同时绑定前一批结果、前一批审计和本批结果的 SHA-256。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_rank_one_odd_parity.py
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_rank_one_odd_parity_audit.py
```
