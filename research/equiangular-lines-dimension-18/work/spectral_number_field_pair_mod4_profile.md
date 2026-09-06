# 数域配对模四条件的小型核查

本核查把已证明的 Euler 模四配对必要条件应用于冻结的 **19 个父谱、20 个保留分支、226 个类型条目和全部 1938 个无序配对**。作者运行与独立审计均完成；1938 对全部通过，**新增禁止配对为 0，同型重数上限为 1 的新增限制为 0，没有新增父谱排除声明**。

## 范围

输入是 [整数阶与模二配对结果](spectral_number_field_pair_order_profile.json) 及其 [独立审计](spectral_number_field_pair_order_audit.json)。本次沿用它们冻结时的完整范围，未按后来其他路线的排除结果重新选取父谱。父谱编号依次为

```text
41, 60, 126, 111, 181, 103, 168, 69, 82, 94,
237, 174, 1519, 447, 660, 230, 258, 256, 510
```

226 是各保留分支内允许类型数之和。1938 对包括 1712 个异型对和 226 个同型对，覆盖每个分支允许类型的完整无序配对集合。这里的同型对表示两个不同矩阵坐标具有相同删除类型，仍是非对角配对。

每个配对直接复用下层结果保存的原特征值变量中的根

\[
\alpha_{ij}^2=h_i(\theta)h_j(\theta),
\qquad q(\theta)=0.
\]

这里 $\chi$ 和 $\chi_i$ 分别为父谱与单点删除的特征多项式，$R=\chi/m$、$h_i=\chi_i/R$，而 $q$ 是在 $\chi$ 中重数为 1 的首一不可约因子。

下层独立审计已经验证这些根的平方恒等式、整数阶归属和模二条件。本次逐项保持保存的有理幂基系数不变，不重新构造比值根、不改变变量或缩放根。当前 1938 个保存根的系数分母均为 1，零根数为 0。

## 数学条件

[冻结的模四理论](spectral_number_field_pair_mod4.md) 给出本次唯一使用的新条件。设 $m(x)=\sum_{k=0}^e a_kx^k$ 为最小多项式，定义

\[
B(x,S)=\sum_{j=0}^{e-1}b_j(x)S^j,
\qquad b_j(x)=\sum_{k=j+1}^e a_kx^{k-1-j},
\]

以及

\[
A(x)=\sum_{j\text{ 为奇数}}b_j(x),
\qquad
D(x)=\sum_{\substack{j\ge2\\j\text{ 为偶数}}}b_j(x)
+2\sum_{\substack{j\ge3\\j\text{ 为奇数}}}b_j(x).
\]

对 59 阶 Seidel 矩阵的 Euler 代表，非对角条目满足 $B_{ij}\equiv D+S_{ij}A\pmod4$。因此对每个保存根分别枚举

\[
(\varepsilon,s)\in\{1,-1\}^2,
\qquad
\varepsilon\alpha_{ij}\equiv D(\theta)+sA(\theta)
\pmod{4\mathbb Z[\theta]}.
\]

存在至少一个匹配才通过。等价地，保存根的剩余类必须属于 $\{D+A,D-A,-D+A,-D-A\}(\theta)$；四个类允许重复。

计算使用完整商环 $(\mathbb Z/4\mathbb Z)[x]/(q)$ 的标准幂基余数，保留 $q$ 的完整首一系数，没有约去重根或幂零元，也没有在模四环中除以非单位。该条件逐对允许两个根符号及两个 Seidel 条目符号，没有检验这些选择能否全局同时实现。若同型配对失败，只能给出该类型重数至多为 1，不能直接删除该类型。

冻结理论中“配对条件的实际收益仍未在本轮计算”描述的是该理论文档完成时的状态。本文记录随后对上述固定小范围的实际核查，原理论文档保持冻结。其中最小多项式的全局评价条件及对角模四条件已有冗余性证明；本次没有把它们另算作新增筛选。

## 实现与独立审计

[作者脚本](spectral_number_field_pair_mod4_profile.py) 按系数尾构造 $b_j$，先求 $A,D$ 的整数多项式，再除以完整首一 $q$ 并减模四。[作者结果](spectral_number_field_pair_mod4_profile.json) 保存每个父谱的 $A,D$、目标剩余类以及每个配对的四种符号匹配结果。

[独立审计脚本](spectral_number_field_pair_mod4_profile_audit.py) 没有导入作者或旧审计程序。它从 $m$ 的每个单项式展开 $x^{k-1-j}S^j$，独立收集 $A,D$，再用 Horner 逐次乘 $x$ 的方式计算完整商环余数。审计逐项比较全部保存根、配对身份、符号匹配列表及分支和父谱记录，并核对完整覆盖与全局计数。[审计结果](spectral_number_field_pair_mod4_profile_audit.json) 同时绑定作者和下层工件的哈希，并重新核对下层 44 个输入文件的哈希；旧平方根证书的数学验证依赖被冻结的下层独立审计。

两份结果均记录完整完成，新增模四禁止的异型对、全部配对和同型容量限制均为 0。没有执行新的平方根判定、线性规划、图搜索、最大团搜索或整数计数搜索；`parent_exclusions_decided` 为 `false`，`new_parent_exclusions_claimed` 为空。本结果没有声称通过配对条件的父谱可实现。

## 实测耗时

下表单位均为秒。进程 CPU 使用 `RUSAGE_SELF` 的用户时间加系统时间，从 Python 进程创建起累计，包含导入。写后值是已观测的检查点，不包含其后剩余输出和退出的全部 CPU。外部 `/usr/bin/time -p` 包住完整 `uv` 命令，包含启动与退出，其显示精度为 0.01 秒。

| 运行 | Python CPU，写结果前 | Python CPU，写结果后检查点 | 外部 real | 外部 user | 外部 sys |
| --- | ---: | ---: | ---: | ---: | ---: |
| 作者成功运行 | 0.031791 | 0.037245 | 0.05 | 0.03 | 0.00 |
| 审计启动器失败 | 未启动 Python | 未启动 Python | 0.01 | 0.00 | 0.00 |
| 独立审计成功运行 | 0.052617 | 0.053508 | 0.11 | 0.07 | 0.02 |

作者与审计各配置了 1.5 秒 CPU 上限，合计上限为 3 秒；该配置不是实测用量。两个成功命令的外部 `user + sys` 显示值合计为 0.12 秒；失败启动器的对应显示值均为 0.00，不能据此声称其实际耗时严格为零。上表的进程检查点与外部计时分别报告，没有把任意预留量计入实测值。

首次审计启动因默认 uv 缓存中的 `/Users/Reiko/.cache/uv/sdists-v9/.git` 被文件系统沙箱拒绝而失败，Python 尚未启动，没有执行数学核查或生成审计结果。随后把 `UV_CACHE_DIR` 指向 `/private/tmp` 并使用 `uv run --offline --no-project`，才完成唯一一次实际 Python 审计运行。作者没有重跑。

现有外部计时日志已按原始字节归档为 [作者计时](spectral_number_field_pair_mod4_profile_time.txt)、[成功审计计时](spectral_number_field_pair_mod4_profile_audit_time.txt) 和 [失败启动器诊断及计时](spectral_number_field_pair_mod4_profile_startup_failure_time.txt)。写前 CPU 也保存于相应结果 JSON；写后检查点来自本次已读取的原始标准输出日志，其临时路径分别为 `/private/tmp/spectral-pair-mod4-profile-stdout.txt` 和 `/private/tmp/spectral-pair-mod4-profile-audit-success-stdout.txt`。

## 冻结绑定

| 工件 | SHA-256 |
| --- | --- |
| `spectral_number_field_pair_mod4.md` | `206afb2bb50fc6a51f851daf03f2b66b356329daf1b1256e7883614f66e7e2df` |
| `spectral_number_field_pair_mod4_profile.py` | `61fdfb813220c833921a9fb3f9cf65fe5fb8e744b975e3cafda84bf5b4312ff3` |
| `spectral_number_field_pair_mod4_profile.json` | `45d72b2d1cc901a4946d657480877340afee586206cd2ef54572b6a88212fad1` |
| `spectral_number_field_pair_mod4_profile_audit.py` | `74f9df4fc01ad93b09f1be715c58f19e61fb359d7e0b885c869ba35ed44c3f53` |
| `spectral_number_field_pair_mod4_profile_audit.json` | `33b6f74340fde45e5ad39535ab2ac621f7b2c7bba21a1e8f3a894b10bb27495d` |

本文归档只增加本文及上述三个计时文件，没有重跑计算或修改任何既有工件。
