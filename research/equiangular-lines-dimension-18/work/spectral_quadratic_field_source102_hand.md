# Source 102 的完整计数与小支持投影手算

## 结论与范围

对 `source_id = 102`，冻结的 ordinary deletion、奇整数 rank-one、primitive parity、projection support 与 quadratic-field frame 审计链最终只留下一个完整的 12-type 叶。本札记在该叶上给出两个手算矛盾：完整的八行计数系统没有整数点；即使不用第八行的二次域 norm 条件，前七行和简单特征值 \(9\) 的投影也强制一个仅支持在七个坐标上的 \(9\)-特征向量，这与 Seidel 行方程矛盾。

因此，本札记结合下述冻结覆盖证书排除 source 102。新增手算本身适用于明确列出的整个 12-type 叶，不把某个有理见证的非零 type 当作完整域，也不把此前审计过的 82 个不相容叶重新声称为本札记的手工枚举。这是单个候选谱的排除，不是全部 \(59\) 条等角线问题的结论。

本次只读既有 JSON 的原始字段并核对文件散列，未执行新的数学程序、线性规划、整数搜索、因式分解或二次域判定。以下多项式代入、行消元和投影推导均为手算。

## 候选谱与归一化

假设存在 \(59\) 阶实 Seidel 矩阵 \(S\)，即 \(S^T=S\)、\(S_{ii}=0\)、\(S_{ij}\in\{\pm1\}\)（\(i\ne j\)），其特征多项式为

\[
\chi_S(x)=(x+5)^{41}(x-11)^{13}(x-9)(x-13)(x-17)(x^2-23x+122).
\]

冻结 source 102 的 `F_coefficient` 为

\[
(2,-7,-4,22,2,-15,0,0,0,0,0,0,0,0,0,0,0,0),
\]

ordinary record 的 spectrum key 为 `73b318c99fbf344bdc127e9e1f7d9b86ceea512ae06bd8a1e20f1e2d9380add1`。其 `complete = true`，完整删除类型数为 \(1039\)。型编号始终指该 ordinary record 中 `deck` 的零起始编号。

令 \(t=(x-11)/2\)。归一化的平方自由多项式为

\[
\begin{aligned}
f(t)&=(t+8)t(t+1)(t-1)(t-3)(t^2-t/2-5/2)\\
&=t^7+\frac92t^6-30t^5-5t^4+89t^3+\frac12t^2-60t.
\end{aligned}
\]

归一化特征多项式为 \((t+8)^{40}t^{12}f(t)\)。由主子式删除恒等式，实际的 \(59\) 个删除多项式去掉公共因子后的六次多项式 \(h_i(t)\) 满足

\[
\sum_{i=1}^{59}h_i(t)
=f'(t)+40\frac{f(t)}{t+8}+12\frac{f(t)}t
=59t^6-59t^5-590t^4+360t^3+1375t^2-293t-780.
\]

这就是完整普通行目标 \((59,-59,-590,360,1375,-293,-780)^T\)，其中前三行保留在下面的表内。

## 冻结来源链

下表描述 source 102 的实际完整分支链。已存在的审计结论作为本札记的上游前提；本次不重跑其枚举。

|阶段|完整来源中的 source 102 状态|
|---|---|
|ordinary deletion|完整 \(1039\) 型；有理松弛可行|
|`spectral_rank_one_odd.json`|简单整数根为 \(9,13,17\)；\(109\) 个 joint class 中 \(102\) 个已有 Farkas 排除，保留 \(0,11,38,46,47,57,65\)|
|`spectral_rank_one_odd_parity.json`|排除 \(11,38,47,57\)，留下 \(0,46,65\)|
|`spectral_projection_support.json`|case \(3\) 即旧 joint \(65\) 在根 \(13\) 处强制支持 \(12\)，与该根至少需 \(14\) 个支持坐标矛盾；case \(1,2\) 即旧 joint \(0,46\) 留下|
|extension-tail quadratic profile/frame|完整继承两个分支：branch \(0\) 有 \(46\) 个叶，全部已排除；branch \(1\) 有 \(37\) 个叶，其中 \(36\) 个已排除；没有省略的全零叶|
|本札记的完整域|唯一留下的叶为 branch \(1\)、support case \(2\)、family `rank_one`、source file `spectral_rank_one_odd.json`、projection joint \(46\)、joint leaf \(0\)、field class \([0]\)，完整允许域为下列 \(12\) 型|

extension-tail 独立审计逐叶绑定了 \(83=46+37\) 个叶的继承身份、完整允许域及状态，source 102 的 `profile_audit` 与 `frame_audit` 均为 `pass`，`verified_joint_leaf_count = 83`。其父级 retained union 在本例恰好等于唯一 retained leaf，但下面的推导使用的是该叶的 `allowed_deletion_index` 和 `full_column_by_allowed_index`，不依赖这一巧合。

关键文件的 SHA-256 如下；链接均相对于本札记。

|文件|SHA-256|
|---|---|
|[ordinary record](spectral_deletion_resume_record/73b318c99fbf344bdc127e9e1f7d9b86ceea512ae06bd8a1e20f1e2d9380add1.json)|`3c71e32a95f340fb1f4aa8d1841d0805a2c0deeb42131849eb7b4674da4c35bf`|
|[factor profile](spectral_resultant_squareclass_profile.json)|`23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff`|
|[odd rank-one](spectral_rank_one_odd.json)|`669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e`|
|[odd rank-one audit](spectral_rank_one_odd_audit.json)|`3c956ae78b189783dba84ca8109ce67d5e0f3718d0e7308eeaf5f606faa8080a`|
|[primitive parity](spectral_rank_one_odd_parity.json)|`338b4f85e3619ab4c1efb0644b0a5e628501a737e001e61983434c79ea2010d6`|
|[primitive parity audit](spectral_rank_one_odd_parity_audit.json)|`b0a40fc2f71f11e523fd8086cbc8fdfc8c061a92afbfd6f96a2059df53f585e9`|
|[projection support](spectral_projection_support.json)|`a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64`|
|[projection support audit](spectral_projection_support_audit.json)|`030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b`|
|[extension-tail profile](spectral_quadratic_field_extension_tail_profile.json)|`0b6159ecfe0696bb5b66e5d91fa853aec23e9089d8bd661253c8bbd0fd1038ff`|
|[extension-tail frame](spectral_quadratic_field_extension_tail_frame.json)|`308dc41a92a939a7f52d06856de14e290322e6721235964fd1df24a4f447482f`|
|[extension-tail audit](spectral_quadratic_field_extension_tail_audit.json)|`2cb140ac225b4c053e31750eb0cbc367a5f03dff7fcf03aeebf06bddbe612380`|

## 完整计数系统

令

\[
D=(0,11,78,107,125,322,389,411,467,726,845,984).
\]

对每个 \(j\in D\)，写

\[
h_j(t)=t^6-t^5-10t^4+a_jt^3+b_jt^2+c_jt+d_j.
\]

完整列由下表给出；每行的前七个数是普通多项式系数，第八个数是冻结的正尺度 \(5\) 乘以二次域 norm 行。最后一列是本札记手工代入所得，暂不用于定义计数系统。

|type \(j\)|\(t^6\)|\(t^5\)|\(t^4\)|\(a_j\)|\(b_j\)|\(c_j\)|\(d_j\)|\(\nu_j\)|\(h_j(-1)\)|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|0|1|-1|-10|5|22|0|-9|5|0|
|11|1|-1|-10|5|25|-4|-16|-1|0|
|78|1|-1|-10|6|25|-5|-16|-2|0|
|107|1|-1|-10|7|17|-2|-4|-18|0|
|125|1|-1|-10|7|18|-6|-1|-1|8|
|322|1|-1|-10|8|17|-11|-4|8|8|
|389|1|-1|-10|8|18|-7|-1|-2|8|
|411|1|-1|-10|8|19|-7|-10|20|0|
|467|1|-1|-10|9|13|-8|-4|43|0|
|726|1|-1|-10|10|14|-13|-1|-23|8|
|845|1|-1|-10|10|19|-13|-6|-2|8|
|984|1|-1|-10|12|13|-15|0|20|8|
|目标|59|-59|-590|360|1375|-293|-780|0|56|

具体地，令 \(C_j=(1,-1,-10,a_j,b_j,c_j,d_j,\nu_j)^T\)，则完整方程是

\[
\sum_{j\in D}n_jC_j=(59,-59,-590,360,1375,-293,-780,0)^T,
\qquad n_j\in\mathbb Z_{\geq0}.
\]

第八行的来源也可从冻结的二次域代表直接检查。设 \(\theta^2-23\theta+122=0\)，同一 \(D\) 顺序下的 \(\beta_j\) 为

\[
\left(1,\frac{-17+2\theta}{5},\frac{-11+\theta}{5},\frac{-33+3\theta}{5},\frac{-17+2\theta}{5},\frac{-23+3\theta}{5},\frac{-11+\theta}{5},\frac{-1+\theta}{5},\frac{-7+2\theta}{5},\frac{-39+4\theta}{5},\frac{-11+\theta}{5},\frac{-1+\theta}{5}\right).
\]

对 \(\beta=a+b\theta\)，norm 为 \(a^2+23ab+122b^2\)，所以 \(\nu_j=5N(\beta_j)\)。冻结 frame 必要条件是 \(\sum_jn_jN(\beta_j)=0\)。例如 \(5N((-17+2\theta)/5)=-1\)，且 \(5N((-7+2\theta)/5)=43\)，与表一致。

## 完整仿射族与整数矛盾

取六个自由有理参数

\[
(p,r,\tau,u,v,k)=(n_{125},n_{389},n_{467},n_{726},n_{845},n_{984}).
\]

上述完整八行方程的全部有理解恰为

\[
\begin{aligned}
n_0&=7-p-r+u,\\
n_{11}&=\frac{16+4p+7r+2u+8v+8k}{3}-\tau,\\
n_{78}&=\frac{73}{2}-p-2r+2\tau-u-3v-2k,\\
n_{107}&=2-u,\\
n_{322}&=7-p-r-u-v-k,\\
n_{411}&=\frac{7+4p+4r-12\tau+2u+2v-4k}{6},
\end{aligned}
\]

连同六个参数定义的计数。非负有理松弛是要求这十二个表达式均非负。该描述没有固定某个计数见证的支持。

以下给出消元过程。对前七行应用 \((1,-1,1,-1,1,-1,1)\)，由表得到

\[
n_{125}+n_{322}+n_{389}+n_{726}+n_{845}+n_{984}=7.
\]

因此 \(n_{322}=7-p-r-u-v-k\)，并有 \(n_0+n_{11}+n_{78}+n_{107}+n_{411}+\tau=52\)。临时写 \((y,z,w,s)=(n_{11},n_{78},n_{107},n_{411})\)。消去 \(n_0,n_{322}\) 后，其余独立方程可写成

\[
\begin{aligned}
z+2w+3s&=A,\\
3y+3z-5w-3s&=B,\\
4y+5z+2w+7s&=C,\\
6y+7z+23w-15s&=D_0,
\end{aligned}
\]

其中

\[
\begin{aligned}
A&=44+p-4\tau-2u-2v-4k,\\
B&=112-p-r+9\tau+3u-2v+4k,\\
C&=216+5p+4r-8\tau-2u-2v-4k,\\
D_0&=316-9p-10r+38\tau-31u-10v+12k.
\end{aligned}
\]

未再列出的常数系数行由上述方程及已取出的支持恒等式推出。令

\[
E=\frac{C-5A}{4}=-1+r+3\tau+2u+2v+4k.
\]

先有 \(y=E+2w+2s\)，再有

\[
\begin{aligned}
5w+6s&=17+4p+4r-12\tau-3u+2v-4k,\\
21w-24s&=14-16p-16r+48\tau-29u-8v+16k.
\end{aligned}
\]

四倍第一式加第二式给出 \(41w=82-41u\)，故 \(w=2-u\)。回代即得上面的全部参数式；反向代回四个独立方程及两条消去式成立，故参数式没有丢失或增添有理解。

若所有计数为整数，六个自由参数也是整数，然而

\[
6n_{411}=7+4p+4r-12\tau+2u+2v-4k
\]

的左边为偶数、右边为奇数，矛盾。另一个直接交叉检查是 \(n_{78}=73/2+\text{整数}\)，也不可能为整数。这两个结论都不需要计数的非负性。

冻结文件的有理见证为 \((n_0,n_{11},n_{78},n_{107},n_{322},n_{411})=(7,16/3,73/2,2,7,7/6)\)，其余为零；它只是参数全零时的一点。它证明原有松弛可行，未提供整数点。

## 七坐标投影矛盾

这一段只使用完整域中每个 \(h_j\)、普通删除身份和 Seidel 条件，独立于第八行的 norm 约束与上一节的整数消元。

由定义直接计算

\[
h_j(-1)=-8-a_j+b_j-c_j+d_j\in\{0,8\},
\]

十二个值已全部列于表中。又

\[
f'(-1)=7\cdot(-1)\cdot(-2)\cdot(-4)\cdot(-1)=56.
\]

令 \(P_9\) 为 \(S\) 在简单根 \(9\) 上的正交投影。为明确尺度，设 \(T=(S-11I)/2\)。其删除特征多项式比为 \(\chi_{T\setminus i}(t)/\chi_T(t)=h_i(t)/f(t)\)。在 \(t=-1\) 取留数，即

\[
(P_9)_{ii}=\frac{h_i(-1)}{f'(-1)}\in\left\{0,\frac17\right\}.
\]

同样的尺度可在原始变量核对：\(S\) 的七次最小多项式为 \(m(x)=2^7f((x-11)/2)\)，故

\[
m'(9)=2^6f'(-1)=3584.
\]

原始变量下删除约化多项式在 \(9\) 处取值为 \(2^6h_i(-1)\)，两处 \(2^6\) 正好约去。

因为根 \(9\) 的重数为一，\(\operatorname{tr}P_9=1\)。因此恰有七个实际坐标满足 \((P_9)_{ii}=1/7\)。等价地，前七个计数方程的完整行乘子

\[
\ell=(1,-1,1,-1,1,-1,1,0)
\]

在目标上取值

\[
59+59-590-360+1375+293-780=56,
\]

在十二列上依次取值 \((0,0,0,0,8,8,8,0,0,8,8,8)\)，所以

\[
n_{125}+n_{322}+n_{389}+n_{726}+n_{845}+n_{984}=7.
\]

这里是六个正投影 type 的计数总和为七；七指矩阵中的坐标数，而非 type 标签数。

写 \(P_9=zz^T\)，其中 \(z^Tz=1\) 且 \(Sz=9z\)。其支持 \(U\) 的大小为七，且每个 \(i\in U\) 满足 \(|z_i|=1/\sqrt7\)。于是对任意 \(i\in U\)，

\[
\frac9{\sqrt7}=|(Sz)_i|
=\left|\sum_{j\in U\setminus\{i\}}S_{ij}z_j\right|
\leq\frac6{\sqrt7},
\]

矛盾。也可令 \(a=\sqrt7z\in\{0,\pm1\}^{59}\)：支持行的六个 \(\pm1\) 之和不可能等于 \(9a_i\)。这给出了同一矛盾的整系数表述。

## 复核边界

新增结论的可手工复核核心是完整十二行表、四条独立消元式、\(f'(-1)=56\)、投影留数和最后的六项行界。此前普通删除域完整性、rank-one 与 parity 排除、二次域类划分及 \(82\) 个旧叶证书仍由所列冻结审计承担。本札记不改变任何冻结生产 JSON，也不把程序状态标签单独用作新数学排除的理由。

[独立投影手审](spectral_quadratic_field_source102_hand_audit.md) 覆盖完整谱与删除归一化、十二个投影对角、全部 \(83\) 个叶的冻结身份以及七坐标矛盾。[独立计数手审](spectral_quadratic_field_source102_count_hand_audit.md) 单独覆盖八行系统的完整仿射消元和整数矛盾。前一份投影审查本身已经足以支持本札记对 source 102 的排除；计数审查提供另一个独立的局部矛盾。
