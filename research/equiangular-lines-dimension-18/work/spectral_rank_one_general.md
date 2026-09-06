# 含简单整数根的一般谱筛选

本批对永久冻结的 399 个普通删除配置存留谱中，**全部 33 个含简单偶整数根的谱**完成秩一平方类筛选。结果为排除 17 个、保留 16 个；扣除 [整数谱批次](spectral_rank_one.md) 已排除的编号 \(18,59,113\)，新增排除 **14 个含非整数特征值的谱**：

\[
47,212,317,341,401,419,485,605,615,654,668,1354,1605,1618.
\]

以上均为原始完整 1718 谱源的编号。33 个谱含 12 个全整数谱及 21 个非全整数谱；后者中新增排除 14 个、保留 7 个。其余 137 个仅含简单奇整数根的适用谱未在本批检查，不把本批结果外推到这部分。

[程序](spectral_rank_one_general.py) 与 [结果](spectral_rank_one_general.json) 均为独立新文件，没有改动前一批的五份证据、原始 1718 谱源或生产删除记录。完整计算使用约 0.3 CPU 秒，低于 58 CPU 秒的单进程限额。

## 非整数根不妨碍整数投影

设 \(S\) 为整数对称矩阵，特征多项式为 \(\chi\)，平方自由部分为 \(m\)。因为 \(\chi\) 首一且属于 \(\mathbb Z[x]\)，由首一不可约因子分解可知 \(m\in\mathbb Z[x]\)。其他特征值不需要是整数。

对任何简单整数特征值 \(\lambda\)，

\[
P_\lambda=\frac{m}{x-\lambda}\in\mathbb Z[x],\qquad
P_\lambda(S)=m'(\lambda)E_\lambda.
\]

故 \(R_\lambda=\operatorname{sgn}(m'(\lambda))P_\lambda(S)\) 仍是整数半正定秩一矩阵，迹为 \(C_\lambda=|m'(\lambda)|\)。如果删除多项式是 \(\chi_i=(\chi/m)h_i\)，其对角元仍为

\[
D_{i,\lambda}=\operatorname{sgn}(m'(\lambda))h_i(\lambda).
\]

全部正对角元必须属于共同平方类 \(\delta_\lambda\)，且 \(\delta_\lambda\mid C_\lambda\)。零对角元仍在每个平方类中保留。这与前一批的论证完全相同，仅移除了对其他特征值为整数的限制。

## 规范化与模二检查

保存的完整父多项式采用变量 \(t=(x-11)/2\)：

\[
p(t)=\frac{(t+8)^{41}tF(t)}2.
\]

令 \(g\) 为 \(p\) 的首一平方自由部分、\(e=\deg g\)，则原变量的平方自由多项式是

\[
m(x)=2^e g\!\left(\frac{x-11}{2}\right).
\]

程序重新计算这个 \(m\)，逐系数确认其首一及整性，再确认每个 \(P_\lambda=m/(x-\lambda)\) 为整数多项式。保存的删除项 \(q_i\) 首一、次数为 \(e-1\)，所以

\[
D_{i,\lambda}=
\operatorname{sgn}(m'(\lambda))\,2^{e-1}
q_i\!\left(\frac{\lambda-11}{2}\right).
\]

简单根通过父多项式中的真实重数一判定，没有把平方自由部分中的每个根都误认为简单根。

由于 59 阶 Seidel 矩阵满足 \(\overline S=I+J\)，对任意整数多项式 \(P\) 有

\[
P(\overline S)=P(1)I+(P(0)+P(1))J\quad\text{于 }\mathbb F_2.
\]

本程序逐个保存 \((P_\lambda(0),P_\lambda(1))\bmod2\)，全部 33 个偶根都精确得到 \((1,0)\)，故 \(P_\lambda(S)\equiv J\pmod2\)。因此实际对角元为正奇数，仍可使用

\[
\frac{C_\lambda}{\delta_\lambda}\ge59,
\qquad \frac{C_\lambda}{\delta_\lambda}\equiv3\pmod8.
\]

这个偶根现象也有一般证明。59 阶 Seidel 的特征多项式模二为 \(x(x+1)^{58}\)。因此任何偶整数根都只能是简单根。将它对应的因子约去后，剩余首一整数因子模二都只能是 \((x+1)\) 的幂；特别地 \(\overline P_\lambda=(x+1)^{e-1}\)。因为 \(-5\) 也是特征值，\(e\ge2\)，所以得到上述 \((1,0)\) 值。此证明没有假设其他根为整数。

## 完整分支与证书

同时使用每个谱的所有简单整数根，包括它的简单奇整数根。程序枚举联合平方类，保留零对角通配项，再检验该分支允许的全部删除类型是否能满足 \(\sum_i n_iq_i=T\)、\(n_i\ge0\)。只有全部联合分支均矛盾时才排除父谱。

33 个谱共读取 9602 个删除多项式，重建 48 个简单整数根处的 16086 个对角值。所有谱共生成 92 个需检验的联合分支，其中 67 个有精确整数 Farkas 向量，25 个有全系数精确有理见证。若某谱在算术条件处已没有任何分支，则不伪造线性规划证书。

14 个新增排除的分支规模如下：

| 源编号 | 简单整数根 | 不同根数 \(e\) | 删除类型数 | 联合分支数 |
| ---: | --- | ---: | ---: | ---: |
| 47 | 10, 9 | 7 | 133 | 0 |
| 212 | 14, 9 | 8 | 1946 | 3 |
| 317 | 10, 15 | 6 | 206 | 4 |
| 341 | 14 | 7 | 28 | 1 |
| 401 | 10 | 6 | 35 | 1 |
| 419 | 6 | 6 | 90 | 2 |
| 485 | 10 | 8 | 685 | 0 |
| 605 | 10 | 7 | 626 | 1 |
| 615 | 14 | 7 | 606 | 1 |
| 654 | 10, 15 | 7 | 1346 | 4 |
| 668 | 14 | 7 | 262 | 0 |
| 1354 | 10 | 7 | 52 | 1 |
| 1605 | 14 | 6 | 29 | 1 |
| 1618 | 10 | 6 | 34 | 1 |

其中三个零分支谱有很短的直接矛盾。编号 47、485 的偶根都是 10，\(C=765\)，删除列表里唯一出现且整除 \(C\) 的平方类为 \(\delta=15\)，迫使 59 个非零奇整数的平方和等于 \(765/15=51<59\)。编号 668 的偶根为 14，\(C=2679\)，唯一这样的平方类为 \(141\)，给出平方和 \(2679/141=19<59\)。其他新增排除在 JSON 中逐分支保存精确允许列表与分离向量。

21 个非全整数谱中，保留的七项为

\[
45,56,64,79,548,673,676.
\]

保留仅表示仍有必要的有理计数配置，不意味着有任何对应 Seidel 矩阵或可实现的删除类型。

## 冻结输入与独立审计

输入严格固定为 [594 项永久检查点](spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594.json) 及其 [匹配审计](spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594-audit.json)。每个消费的记录都与这份旧审计保存的 SHA-256 核对，随后把相同指纹写入新结果。生产写入者可以继续增加其他记录，不会改变本批的证据范围。

[独立审计程序](spectral_rank_one_general_audit.py) 与 [审计结果](spectral_rank_one_general_audit.json) 重新核对 399 到 33 的完整选择、整数投影多项式、对角与平方类、每个联合分支、全部分离证书和有理见证，不重新求解线性规划。新排除清单与此前三项明确去重。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_rank_one_general.py
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_rank_one_general_audit.py
```
