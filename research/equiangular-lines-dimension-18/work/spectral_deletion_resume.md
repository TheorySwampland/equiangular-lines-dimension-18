# 删除谱的可恢复扩展

## 当前输入与范围

默认来源 [spectral_general_enum.json](spectral_general_enum.json) 已完整枚举强化必要条件下的 1718 个互异谱多项式，`complete=true` 且没有剩余枚举前沿。源文件 SHA-256 为：

~~~text
6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e
~~~

主枚举的数学范围与完整性说明见 [spectral-general-enumeration.md](spectral-general-enumeration.md)。这些条件对 59 阶候选 Seidel 谱是必要的，1718 个多项式并不自动对应矩阵。

检查点格式 3 分开来源覆盖、同余筛选与删除列表完整性：

* `source_full_spectrum_coverage=true`：输入的必要谱枚举已完成。
* `deletion_complete=false`：原始 1718 项尚未全部拥有完整删除列表；同余跳过不会把该字段设为真。
* `congruence_excluded_unique_count=504`：逐项检查必要条件 $F(t)\equiv(1+2t)h(t)^2\pmod4$ 后，无需删除枚举即可排除的谱。
* `admissible_unique_count=1214`、`admissible_full_spectrum_coverage=true`：通过同余条件的范围仍包含所有可能实现的 Seidel 谱。
* `admissible_deletion_complete=false`、`remaining_to_enumerate=4`：上述 1214 项中尚有 4 项没有完整删除列表。

当前已完成 1210 项，其中 568 项有严格删除配置排除证书，642 项通过有理配置条件。`unprocessed_source_id` 仍列出全部 508 项无删除记录的谱；`admissible_pending_source_id` 只列出需要继续枚举的 4 项。每个候选分别保存 `complete`、`congruence_admissible` 和 `pending_enumeration`，最后一个字段恰为前者为假且同余通过。

504 项同余排除均没有删除记录，与 568 项普通删除排除不交。因此本驱动合计严格排除 1072 项，剩余 646 项由 642 项有理配置存留与 4 项未枚举组成。其它结构路线的排除不混入这些普通删除配置计数。不能把输入完整性解释成删除筛选完整性，也不能把有理配置存留解释成矩阵存在。

此前从旧输入迁移到完整输入时，只执行 `--initialize-only`，得到 491 项完整记录；随后在提交 `1fb5dac` 冻结的状态上执行一次单写者 300 秒扩展，新增完成 103 项、排除 52 项，没有重新枚举原 491 项。格式 3 与快速配置接入阶段只初始化，得到提交 `48b3d9c` 冻结的 594 项状态。首个加速片段又完成 331 项、排除 154 项，形成提交 `5095b33` 冻结的 925 项状态。第二个加速片段完成 199 项、排除 144 项，形成提交 `6402e37` 冻结的 1124 项状态。本轮从该状态只执行一次单线程、单写入者 300 秒扩展，新增完整记录 86 项、普通删除排除 75 项；原始 1718 项来源及原有 1124 份记录的字节和来源元数据全部保持不变。

## 同余筛选与枚举引擎

同根模四条件及证明见 [spectral_higher_congruence.md](spectral_higher_congruence.md)。驱动对完整源的每个系数向量调用已独立审查的 `spectral_higher_congruence.obstruction`，并与冻结的 [逐谱证据](spectral_higher_congruence.json) 比较全部 504 个失败证书及 1214 项通过清单；不是按旧位置列表直接删去候选。每个失败项仍保留在完整检查点中，附其单系数矛盾证书，且不会创建虚假的删除记录。

默认 `--engine interval` 使用 [认证区间枚举器](spectral_deletion_interval.py)。区间只能加速已认证的整数界；未决边界仍回退到精确代数数计算，完整列表、顺序和节点数与原方法一致。配置求解默认使用 `--configuration verified`：数值求解器仅提出候选，随后以原始全部系数精确重建和验收，失败时回退原精确算法。证明和独立审查见 [快速配置原型](spectral_configuration_fast.md)；驱动最后仍通过原有 `validate_record` 的全系数精确核验才保存。

`--configuration exact` 保留原 `phase_one`；直接调用区间模块时，其新增可选参数 `configuration_solver` 也默认绑定原 `phase_one`，故原型基准的默认行为保持不变。`--engine aa` 始终使用原枚举器和原精确配置求解，记录的有效配置引擎为 `exact`。

`--engine verify` 顺序执行区间及原 AA 方法，两者都必须完整，除配置证据外的整个结果必须相等。两份配置分别通过驱动独立的 `Fraction` 全坐标等式或全列不等式核验，且数学状态必须一致；允许不同合法有理见证、分离证书和方法说明。两次计算共享同一限时，复验中断不会把只完成一侧的结果记为完成。仅新记录在 `origin.enumeration_engine` 与 `origin.configuration_engine` 保存实际引擎，旧记录不补写元数据。

接入前，从上一轮新增的 97 个 $e=8$ 完整谱中选择列表最大的三项，按冻结记录进行完整比较：

| 来源编号 | 列表大小 | 原 AA 秒数 | 认证区间秒数 |
| ---: | ---: | ---: | ---: |
| 244 | 2872 | 9.376 | 4.759 |
| 493 | 1677 | 5.791 | 1.530 |
| 492 | 1659 | 7.619 | 2.586 |

合计由 22.785 秒降为 8.875 秒，约 2.57 倍。包括 Sage 导入和预热的总限时比较耗时 36.066 秒，低于 60 秒；逐项比较包括完整列表及顺序、节点计数、目标向量和整个配置证据。原方法、区间方法及冻结记录全部一致，受保护输入和实现哈希均复验未变。脚本及逐项报告见 [spectral_deletion_interval_e8.py](spectral_deletion_interval_e8.py) 与 [spectral_deletion_interval_e8.json](spectral_deletion_interval_e8.json)。

配置回调接入后，另对编号 244 执行一次完整生产 `verify/verified` 调用。区间加快速配置耗时 1.295 秒，原 AA 加精确配置耗时 9.466 秒；整个测试含导入、完整比较和证据核验共 14.924 秒。2872 项列表及顺序、节点数、目标和所有非配置字段均匹配冻结记录，两份不同的有理见证分别通过驱动独立的 `Fraction` 验证；两份完整结果及生产返回值也全部通过 `validate_record`。快速路径为 `primal`，没有增加新谱或改写旧记录。测试锁定并复验了来源、归档、四份快速原型文件、被测实现及全部 594 条记录的哈希，脚本和完整结果见 [spectral_deletion_configuration_integration.py](spectral_deletion_configuration_integration.py) 与 [spectral_deletion_configuration_integration.json](spectral_deletion_configuration_integration.json)。

## 系数身份与迁移

迁移以降幂排列的完整 18 项 $F$ 系数作为数学身份，不依赖来源文件中的位置或 `factor` 展示字符串。具体键为：

~~~python
hashlib.sha256(json.dumps(F_coefficient, separators=(",", ":")).encode()).hexdigest()
~~~

旧 1698 项全部包含于新输入，新增 20 项；迁移时已有的 490 个完整记录全部按系数键唯一映射，记录原有来源指纹及原始编号保持不变。当前新旧索引恰好相同，但实现不依赖这一偶然。$F$ 中根 0 的重数加一才是 Seidel 特征值 11 的重数。

最初 235 项来自 [spectral_general_deletion_result.json](spectral_general_deletion_result.json)，来源指纹为：

~~~text
296bdcbe9678699d2599064d289c87aee9eb9909a013649af825ff5c3f72fff8
~~~

随后新增的 255 项仍保留其真实来源 [strong-1620.json](spectral_checkpoint/strong-1620.json) 及指纹，不改写为新的完整源：

~~~text
f699044ff326fb370880176844fad4f790327dd7cc4cc39efd34388a417378c1
~~~

## 普通端点证书的导入

已提交的 [local_graph_endpoint_deletion.json](local_graph_endpoint_deletion.json) 包含三个完整删除列表，文件指纹为：

~~~text
da7e867348e9a45f9d2c3d985ef0acb16b0f79639dccc985fc33ff247276b75b
~~~

这里必须区分普通父谱的 `configuration` 与指定五个核心删除后才适用的 `remaining_54_configuration`。驱动只选普通 `configuration.status == "infeasible"` 的记录，并逐坐标验证它的普通 59 项导数目标。

* 编号 197 的普通 14 项列表已经包含在旧 490 项中，直接去重，不覆盖原记录。
* 编号 705 的普通 44 项列表在迁移前尚未导入。其证书为 $(-70,0,0,7,4,1,-2,-20)$，对所有 44 个删除向量的内积非负，对普通导数目标的内积为 $-33$，因此给出无条件的谱排除。
* 编号 7，即 C7 对应谱，其普通配置仍为有理可行。其余 54 项配置的负证书依赖指定核心，不能作为全局谱排除；原有普通有理见证保持不变。

新导入的 705 记录只包含普通删除列表、目标、配置证据及来源字段，不带入任何指定核心或剩余 54 项条件数据。其系数键为：

~~~text
691a218811f16f27009f69eb80df54ce3603fdadfeab0d5d0baf4d77bd3b6959
~~~

因此，完整源初始化阶段加载旧 490 项、导入 1 项，得到 491 个完整记录；这一迁移本身没有进行新的数学枚举。

## 当前检查状态

| 不同特征值数 | 完整源候选 | 删除完成 | 删除排除 | 有理配置存留 | 同余排除 | 仍需枚举 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 1 | 1 | 1 | 0 | 0 | 0 |
| 5 | 28 | 28 | 9 | 19 | 0 | 0 |
| 6 | 103 | 103 | 33 | 70 | 0 | 0 |
| 7 | 308 | 308 | 90 | 218 | 0 | 0 |
| 8 | 485 | 351 | 145 | 206 | 134 | 0 |
| 9 | 561 | 330 | 213 | 117 | 231 | 0 |
| 10 | 217 | 86 | 74 | 12 | 131 | 0 |
| 11 | 15 | 3 | 3 | 0 | 8 | 4 |
| 合计 | 1718 | 1210 | 568 | 642 | 504 | 4 |

完整源新增 20 个谱中的 1 个不同特征值数为 6 的谱和 5 个不同特征值数为 7 的谱，已在原 AA 片段中全部排除。目前不同特征值数不超过 10 且通过同余条件的全部 1207 项都已完成删除检查；其中 565 项普通删除排除，642 项有理配置存留。另有 134 个 $e=8$ 谱、231 个 $e=9$ 谱和 131 个 $e=10$ 谱被同余条件排除，无需生成删除列表。

当前共保存 780767 个删除多项式。上轮未完成的编号 711 已完成，普通配置不可行。本轮截止于编号 1651，后者标记 `retry_from_start`，系数键为：

~~~text
5986c1cd7cc8f140f64e39528d5ce1365630c812441b1cbf9a4e5e2b1dcd5f9f
~~~

仍需枚举的编号为 1651、1653、1700、1706，均属于 $e=11$。编号 1651 没有完整记录，也没有从其部分搜索得出排除。下一轮同源续算将从该项重新开始。重算标记作为独立状态集合继承，不会因为只初始化而丢失。

## 当前片段的耗时

本轮从提交 `6402e37` 的已审计 1124 项状态出发，于 2026-09-06 00:43:16 UTC 启动唯一一次 `interval/verified` 扩展，墙钟约 300.0004 秒，进程正常退出。数学调用耗时为每条新完整记录的 `enumeration_seconds`，包含完整列表生成及配置求解，不包括随后的驱动验收和落盘。

| 不同特征值数 | 新完成 | 新普通排除 | 新有理存留 | 新删除多项式 | 数学调用合计 | 中位调用 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 83 | 72 | 11 | 56344 | 270.303 秒 | 3.084 秒 |
| 11 | 3 | 3 | 0 | 669 | 17.572 秒 | 2.628 秒 |
| 合计 | 86 | 75 | 11 | 57013 | 287.875 秒 | 3.080 秒 |

$e=10$ 最长完整调用为编号 1409，耗时 6.747 秒；$e=11$ 最长完整调用为编号 1649，耗时 12.479 秒。新增列表最大长度为 2146，对应 $e=10$ 编号 774。墙钟与完整调用之和相差约 12.126 秒，包含证据验收、原子写入及截止时未完成的调用，不能全部解释为 I/O。

全部 86 条新记录采用 `interval/verified`，其中 `dual` 快速路径 75 条、`primal` 快速路径 11 条，没有精确回退；每份证据仍在全部原始系数上精确核验。剩余适用谱仅为上述 $e=11$ 的 4 项，因此两种删除完成标志仍为假。本次授权只运行这一段，求解器实现保持不变。

## 第二个加速片段的耗时

第二个加速片段从提交 `5095b33` 的已审计 925 项状态出发，于 2026-09-06 00:20:59 UTC 启动，墙钟约 300.0005 秒，进程正常退出。完整数学调用的口径与上表相同。

| 不同特征值数 | 新完成 | 新普通排除 | 新有理存留 | 新删除多项式 | 数学调用合计 | 中位调用 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 9 | 196 | 142 | 54 | 177449 | 290.545 秒 | 1.474 秒 |
| 10 | 3 | 2 | 1 | 651 | 3.994 秒 | 1.628 秒 |
| 合计 | 199 | 144 | 55 | 178100 | 294.540 秒 | 1.476 秒 |

$e=9$ 最长完整调用为编号 1022，耗时 2.998 秒；$e=10$ 最长完整调用为编号 710，耗时 1.725 秒。新增列表最大长度为 2715，对应 $e=9$ 编号 1521；$e=10$ 最大长度为 271，对应编号 710。墙钟与完整调用之和相差约 5.461 秒，包含证据验收、原子写入及截止时未完成的调用，不能全部解释为 I/O。

该片段的全部 199 条新记录采用 `interval/verified`，其中 `dual` 快速路径 144 条、`primal` 快速路径 55 条，没有精确回退；每份证据仍在全部原始系数上精确核验。片段结束时剩余适用谱为 $e=10$ 的 83 项和 $e=11$ 的 7 项，随后冻结为本轮扩展前的 1124 项基线。

## 首个加速片段的耗时

首个加速片段从提交 `48b3d9c` 的 594 项状态出发，于 2026-09-06 00:00:04 UTC 启动，墙钟约 300.0004 秒，进程正常退出。完整数学调用的口径与上表相同。

| 不同特征值数 | 新完成 | 新普通排除 | 新有理存留 | 新删除多项式 | 数学调用合计 | 中位调用 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 197 | 83 | 114 | 182073 | 98.922 秒 | 0.528 秒 |
| 9 | 134 | 71 | 63 | 119880 | 193.225 秒 | 1.405 秒 |
| 合计 | 331 | 154 | 177 | 301953 | 292.147 秒 | 0.626 秒 |

$e=8$ 的最长完整调用为编号 500，耗时 1.217 秒；$e=9$ 的最长完整调用为编号 870，耗时 3.795 秒。新增列表的最大长度为 3509，对应 $e=9$ 编号 432；$e=8$ 最大长度为 2870，对应编号 584。墙钟与完整调用之和相差约 7.854 秒，其中包含证据验收、原子写入及截止时未完成的调用，不能把该差值全部解释为 I/O。

该片段的 331 条新记录都采用 `interval/verified`。其中 177 条通过 `primal` 快速路径，154 条通过 `dual` 快速路径，没有使用精确回退；每份证据由驱动及独立审计在全部原始系数上精确核验。片段结束时剩余 $e=9$ 的 196 项、$e=10$ 的 86 项和 $e=11$ 的 7 项，随后冻结为第二个加速片段前的 925 项基线。

## 原 AA 片段的耗时

原 AA 片段于 2026-09-05 23:14:45 UTC 开始，扩展墙钟约 300.0008 秒。新增 103 个完整列表含 55822 个删除多项式；52 项被排除，51 项通过有理配置条件。

| 不同特征值数 | 新完成 | 新排除 | 新删除多项式 | 完整数学调用耗时 |
| ---: | ---: | ---: | ---: | ---: |
| 6 | 1 | 1 | 26 | 0.250 秒 |
| 7 | 5 | 5 | 218 | 0.715 秒 |
| 8 | 97 | 46 | 55578 | 292.296 秒 |
| 合计 | 103 | 52 | 55822 | 293.260 秒 |

这里的数学调用耗时来自每条新记录的 `enumeration_seconds`，包含完整交错枚举及精确有理配置求解，不包含后续写入或截止时尚未完成的调用。$e=8$ 的 97 个完整调用中位耗时约 2.715 秒，最大约 9.570 秒；最大完整列表含 2872 项，对应编号 244。

当时计算时间集中于 $e=8$：其删除商次数为 7，固定前三个系数后仍有五个自由整数系数。该组有 331 项无完整记录，$e=9,10,11$ 的 793 项尚未开始删除枚举；应用新同余条件后，分别只需继续枚举 197 项和 423 项。旧统计没有细分交错枚举与配置求解各自的耗时，因而定位的是谱组瓶颈。

## 持久化与恢复

[spectral_deletion_resume.py](spectral_deletion_resume.py) 为每个已完成父谱保存一个 [spectral_deletion_resume_record](spectral_deletion_resume_record) 目录下的 JSON 文件，文件名为完整系数键。记录含定义 $F$、全部删除多项式、导数目标、精确整数 Farkas 证书或有理配置见证、不同特征值数、11 重数和来源说明。

[spectral_deletion_resume.json](spectral_deletion_resume.json) 是当前检查点，保存完整源指纹、各类迁移、全部完成与未处理状态、重算标记及记录路径。记录文件与检查点均先写临时文件、刷盘，再原子替换；进程锁阻止两个写入者同时扩展。

每轮非初始化扩展开始前，驱动把当时的检查点及与之匹配的审计逐字归档，并通过 `prior_run_checkpoint` 引用。检查点格式改变时，即使只初始化也归档原始字节，并另用 `schema_migration_checkpoint` 引用本次格式迁移基线。若同一来源和完成数量对应不同检查点，归档文件名追加检查点指纹；若同一检查点被重新审计而审计字节改变，审计归档另加审计指纹后缀，既有归档均不覆盖。

恢复时，驱动按输入系数键扫描对应记录文件，重新核对规范化、强制因子、导数目标、前两阶矩、列表整性与唯一性，并逐坐标验证配置证据，再跳过完整项。恢复不依赖检查点已经记下最后一次写入；孤立的 `.tmp` 文件也不作为结果读取。

中断父谱的部分列表不保存为完整结果，也不产生排除。完成顺序按不同特征值数递增，再按当前输入中的位置排序。限时扩展的计时包括逐项数学计算、新证据核验和写入；初始化来源读取、旧证据核验和导入在扩展计时前进行。

## 历史检查点

2026-09-05 22:33:14 UTC 开始的旧输入扩展耗时约 300.0006 秒，复用原 235 项，新增完成 255 项、排除 68 项；当时在 1698 项输入中累计完成 490 项，即 142 项排除、348 项有理配置存留、1208 项未处理。

切换来源前，旧检查点和独立审计已逐字归档，当前 `source_history` 引用其来源及指纹：

* [1698 项源下的 490 项检查点](spectral_deletion_resume_checkpoint/source-f699044ff326-490.json)，SHA-256 为 `7c4361fb1fbf2396fb89ae8bd23e03eb4dfd8c6227aa69076d1a0078cb8f4ae0`。
* [旧 490 项独立审计](spectral_deletion_resume_checkpoint/source-f699044ff326-490-audit.json)，SHA-256 为 `50d65505e64a4985e9d28b688881d409c2747b0f05ae5cea51aa0e560b3bb7e8`。

旧 1698 项源文件及全部 490 个记录保持不变。历史审计保存了每个记录的字节指纹，支持独立检查迁移没有篡改旧证据。

原 AA 片段扩展前把提交 `1fb5dac` 中的 491 项状态归档，保留以下固定历史锚点：

* [491 项扩展前检查点](spectral_deletion_resume_checkpoint/source-6dbe5caf043b-491.json)，SHA-256 为 `dab08fabf65f3e706766e78e095647094a726fe6929c5ecd58f74d97d8f7b6de`。
* [491 项扩展前审计](spectral_deletion_resume_checkpoint/source-6dbe5caf043b-491-audit.json)，SHA-256 为 `abd0efc1d5812316ae8ad1b09ed5e3a19994d2b5b89f4ef8eeabb7a7e11015f5`。

扩展后全部旧 491 份记录的字节指纹仍与这一冻结审计一致。

格式 3 迁移前的 594 项状态也已逐字归档，`schema_migration_checkpoint` 固定引用：

* [594 项格式 2 检查点](spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594-format2.json)，SHA-256 为 `4c7519b9acc19d7ae83e804b5945745629a8e7225a4b5d14d36671fb221141c3`。
* [594 项格式 2 审计](spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594-format2-audit.json)，SHA-256 为 `c754a6eca743517a3d9eb8fd63e4e908971f9ea064897caa6ff6c95e3bd7f79d`。

首个加速片段在启动写入进程前，自动逐字归档提交 `48b3d9c` 中的 594 项格式 3 状态：

* [594 项格式 3 扩展前检查点](spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594.json)，SHA-256 为 `7bf1918d53c7860ef5cfe9a6e1347caf1b7b155cbb2948201b54516ec7bbfae6`。
* [594 项格式 3 扩展前审计](spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594-audit.json)，SHA-256 为 `d2c1fd8b65a3558c7482d0e37238310c27b75d698937c7fc0f9063d1dc496daf`。

该档已包含同余分账和 `interval/verified` 配置选择，与用于格式迁移的 594 项格式 2 历史档分别保留。

第二个加速片段在启动唯一写入进程前，自动逐字归档提交 `5095b33` 中的 925 项状态：

* [925 项扩展前检查点](spectral_deletion_resume_checkpoint/source-6dbe5caf043b-925.json)，SHA-256 为 `0cbd175019773a65614bac5713e6b33b4a2364de25f8b2877b6155d100a5f440`。
* [925 项扩展前审计](spectral_deletion_resume_checkpoint/source-6dbe5caf043b-925-audit.json)，SHA-256 为 `406459b79f84b0ffe4d88e0ea86e85eac0881d39e566dd2601df4d603a222c67`。

本轮在启动唯一写入进程前，持有排他锁逐字归档提交 `6402e37` 中的 1124 项状态，并由驱动复核。当前 `prior_run_checkpoint` 引用以下文件，对象同样明确保存 `format_version=3`：

* [1124 项扩展前检查点](spectral_deletion_resume_checkpoint/source-6dbe5caf043b-1124.json)，SHA-256 为 `fcf968daf8f76d3ed58d91ebeba0ce1a1a561c146557f7ed39fdbf3a7e7c49a9`。
* [1124 项扩展前审计](spectral_deletion_resume_checkpoint/source-6dbe5caf043b-1124-audit.json)，SHA-256 为 `36a7f4f2749f9a6d8e8c18dbc6c42d368135a6596e50f5756d002f146cf235fe`。

全部原有 1124 份记录的字节指纹均通过本轮独立核验。

## 独立审计

[spectral_deletion_resume_audit.py](spectral_deletion_resume_audit.py) 在写入者退出后取得共享锁，独立核对完整来源、旧来源、种子、端点数据、历史归档、检查点及全部记录。各记录按其真实历史来源的 $F$ 系数匹配，不假设历史编号等于新编号。

审计重新计算父多项式、强制因子、平方自由部分、初始矩和导数目标，并逐坐标验证全部普通证书和有理见证；对端点导入显式拒绝指定核心条件字段。源谱覆盖与删除检查完成的状态分别核对。

原 AA 片段扩展后的独立静态审计耗时约 0.946 秒，全部通过：1718 项来源、594 个完整记录中的 195 份排除证书和 399 份有理见证、1124 项未处理清单及编号 500 的重算状态均一致。历史归档指纹和旧 491 份记录的字节指纹全部保持不变，C7 的普通有理可行状态未被条件性结果覆盖。

格式 3 审计另固定上述 594 项迁移基线，并逐字节验证所有旧记录。它通过独立 Sage 多项式乘法检查 $(1-2t)F-h^2$ 的全部 19 个系数，不导入生产同余函数；同时重建 504 项同余排除、1214 项适用谱及每轮剩余待枚举状态。旧 490、491 项锚点保持固定，后续 `prior_run_checkpoint` 则按归档及匹配审计的哈希链核验，不再要求每轮手改 491 项基线。

本次只初始化的格式迁移于 2026-09-05 23:44:37 UTC 首次生成新状态，新增完成数为零。迁移后的独立审计耗时约 1.094 秒，全部通过；594 份旧记录逐字节不变，同余分类、两个完整性标志、1124 项无记录清单、620 项适用待枚举清单及编号 500 的重试状态均一致。驱动集成与中断收尾修复也经过独立代码审查。

快速配置接入经过两路增量代码审查后，于 2026-09-05 23:55:35 UTC 再执行一次只初始化，显式记录 `enumeration_engine=interval` 和 `configuration_engine=verified`；新增完成数仍为零。随后独立静态审计约 1.095 秒，全部通过。旧 594 条记录和原始 1718 项来源继续保持原字节。

首个加速片段退出后，独立静态审计耗时约 1.668 秒，全部通过。它核验了 925 份完整记录中的 349 份普通排除证书和 576 份有理见证、全部 331 份新记录的 `interval/verified` 来源，以及所有原有 594 份记录的字节指纹。当时与历史归档、504 项同余排除、289 项适用待枚举和唯一重试编号 964 均一致。

第二个加速片段从 925 项继续扩展后的独立静态审计耗时约 2.122 秒，全部通过。它核验了全部 1124 份完整记录中的 493 份普通排除证书和 631 份有理见证、全部 199 份新记录的配置来源，以及原有 925 份记录的字节指纹。自动 925 项归档、旧 594/491/490 项锚点、504 项同余排除、90 项适用待枚举及唯一重试编号 711 均一致。

本轮从 1124 项继续扩展后的独立静态审计耗时约 2.395 秒，全部通过。它核验了全部 1210 份完整记录中的 568 份普通排除证书和 642 份有理见证、全部 86 份新记录的配置来源，以及原有 1124 份记录的字节指纹。1124 项归档、旧 925/594/491/490 项锚点、504 项同余排除、4 项适用待枚举及唯一重试编号 1651 均一致；两种删除完成标志均保持为假。另一路只读统计独立重算了本轮新增数量、按 $e$ 的调用耗时、列表总项数和快速路径计数。

每轮扩展之前应先保存与当前检查点匹配的静态审计。审计器要求 `prior_run_checkpoint` 同时绑定检查点与匹配审计，以支持“上一轮已有记录逐字节保留”的结论；连续扩展而不审计中间状态不会满足这一归档核验。

审计不重新枚举删除列表、不重新求解线性规划。列表穷尽性仍依赖已经审查的通用交错生成器。最新审计结果及每条记录指纹见 [spectral_deletion_resume_audit.json](spectral_deletion_resume_audit.json)。

## 复现

只迁移来源并恢复检查点：

~~~sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage SAGE_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_deletion_resume.py --initialize-only --engine interval --configuration verified
~~~

执行一次最多 300 秒的扩展；重复命令会跳过全部完整记录及同余排除项。本轮只执行了以下命令一次：

~~~sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage-interval-driver PYTHONDONTWRITEBYTECODE=1 SAGE_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_deletion_resume.py --seconds 300 --engine interval --configuration verified
~~~

写入进程退出后执行独立静态审计：

~~~sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage SAGE_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_deletion_resume_audit.py --seconds 30
~~~
