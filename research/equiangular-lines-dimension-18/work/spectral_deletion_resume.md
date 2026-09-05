# 删除谱的可恢复扩展

## 当前输入与范围

默认来源 [spectral_general_enum.json](spectral_general_enum.json) 已完整枚举强化必要条件下的 1718 个互异谱多项式，`complete=true` 且没有剩余枚举前沿。源文件 SHA-256 为：

~~~text
6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e
~~~

主枚举的数学范围与完整性说明见 [spectral-general-enumeration.md](spectral-general-enumeration.md)。这些条件对 59 阶候选 Seidel 谱是必要的，1718 个多项式并不自动对应矩阵。

检查点格式 2 明确分开两个状态：

* `source_full_spectrum_coverage=true`：输入的必要谱枚举已完成。
* `deletion_complete=false`：1718 个输入谱的删除检查尚未全部完成。

当前已完成 594 项，其中 195 项有严格删除配置排除证书，399 项通过有理配置条件；另有 1124 项未处理。故完整必要谱列表中还有 1523 项未被本删除筛选排除。不能把输入完整性解释成删除筛选完整性，也不能把有理配置存留解释成矩阵存在。

此前从旧输入迁移到完整输入时，只执行 `--initialize-only`，得到 491 项完整记录。本轮在提交 `1fb5dac` 冻结的状态上，再执行一次单写者 300 秒扩展，新增完成 103 项、排除 52 项，没有重新枚举原 491 项。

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
* 编号 705 的普通 44 项列表尚未导入。其证书为 $(-70,0,0,7,4,1,-2,-20)$，对所有 44 个删除向量的内积非负，对普通导数目标的内积为 $-33$，因此给出无条件的谱排除。
* 编号 7，即 C7 对应谱，其普通配置仍为有理可行。其余 54 项配置的负证书依赖指定核心，不能作为全局谱排除；原有普通有理见证保持不变。

新导入的 705 记录只包含普通删除列表、目标、配置证据及来源字段，不带入任何指定核心或剩余 54 项条件数据。其系数键为：

~~~text
691a218811f16f27009f69eb80df54ce3603fdadfeab0d5d0baf4d77bd3b6959
~~~

因此，完整源初始化阶段加载旧 490 项、导入 1 项，得到 491 个完整记录；这一迁移本身没有进行新的数学枚举。

## 当前检查状态

| 不同特征值数 | 完整源中的候选数 | 删除检查完成 | 严格排除 | 有理配置存留 | 未处理 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 1 | 1 | 1 | 0 | 0 |
| 5 | 28 | 28 | 9 | 19 | 0 |
| 6 | 103 | 103 | 33 | 70 | 0 |
| 7 | 308 | 308 | 90 | 218 | 0 |
| 8 | 485 | 154 | 62 | 92 | 331 |
| 9 | 561 | 0 | 0 | 0 | 561 |
| 10 | 217 | 0 | 0 | 0 | 217 |
| 11 | 15 | 0 | 0 | 0 | 15 |
| 合计 | 1718 | 594 | 195 | 399 | 1124 |

完整源新增 20 个谱中的 1 个不同特征值数为 6 的谱和 5 个不同特征值数为 7 的谱，本轮全部排除。因此，目前完整 1718 项输入中不同特征值数不超过 7 的全部 440 项均已完成删除检查；其中 133 项排除，307 项有理配置存留。

当前共保存 243701 个删除多项式。上轮未完成的编号 243 已完成，本轮截止于编号 500，后者标记 `retry_from_start`，系数键为：

~~~text
e4e949fd3b0ad292983656b7bcd91398b465d7be8fb2d0442f6d6a05c7ab7b34
~~~

编号 500 没有完整记录，也没有从其部分搜索得出排除。下一轮同源续算将从该项重新开始。重算标记作为独立状态集合继承，不会因为只初始化而丢失。

## 本轮耗时与瓶颈

本轮于 2026-09-05 23:14:45 UTC 开始，扩展墙钟约 300.0008 秒。新增 103 个完整列表含 55822 个删除多项式；52 项被排除，51 项通过有理配置条件。

| 不同特征值数 | 新完成 | 新排除 | 新删除多项式 | 完整数学调用耗时 |
| ---: | ---: | ---: | ---: | ---: |
| 6 | 1 | 1 | 26 | 0.250 秒 |
| 7 | 5 | 5 | 218 | 0.715 秒 |
| 8 | 97 | 46 | 55578 | 292.296 秒 |
| 合计 | 103 | 52 | 55822 | 293.260 秒 |

这里的数学调用耗时来自每条新记录的 `enumeration_seconds`，包含完整交错枚举及精确有理配置求解，不包含后续写入或截止时尚未完成的调用。$e=8$ 的 97 个完整调用中位耗时约 2.715 秒，最大约 9.570 秒；最大完整列表含 2872 项，对应编号 244。

当前计算时间集中于 $e=8$：其删除商次数为 7，固定前三个系数后仍有五个自由整数系数。该组尚余 331 项，$e=9,10,11$ 的 793 项尚未开始处理。本轮没有细分交错枚举与配置求解各自的耗时，因而这些统计定位的是谱组瓶颈，尚不能单独归因于其中某个算法阶段。

## 持久化与恢复

[spectral_deletion_resume.py](spectral_deletion_resume.py) 为每个已完成父谱保存一个 [spectral_deletion_resume_record](spectral_deletion_resume_record) 目录下的 JSON 文件，文件名为完整系数键。记录含定义 $F$、全部删除多项式、导数目标、精确整数 Farkas 证书或有理配置见证、不同特征值数、11 重数和来源说明。

[spectral_deletion_resume.json](spectral_deletion_resume.json) 是当前检查点，保存完整源指纹、各类迁移、全部完成与未处理状态、重算标记及记录路径。记录文件与检查点均先写临时文件、刷盘，再原子替换；进程锁阻止两个写入者同时扩展。

每轮非初始化扩展开始前，驱动把当时的检查点及与之匹配的审计逐字归档，并通过 `prior_run_checkpoint` 引用。若同一来源和完成数量对应不同检查点，归档文件名追加检查点指纹；若同一检查点被重新审计而审计字节改变，审计归档另加审计指纹后缀，既有归档均不覆盖。

恢复时，驱动按输入系数键扫描对应记录文件，重新核对规范化、强制因子、导数目标、前两阶矩、列表整性与唯一性，并逐坐标验证配置证据，再跳过完整项。恢复不依赖检查点已经记下最后一次写入；孤立的 `.tmp` 文件也不作为结果读取。

中断父谱的部分列表不保存为完整结果，也不产生排除。完成顺序按不同特征值数递增，再按当前输入中的位置排序。限时扩展的计时包括逐项数学计算、新证据核验和写入；初始化来源读取、旧证据核验和导入在扩展计时前进行。

## 历史检查点

2026-09-05 22:33:14 UTC 开始的旧输入扩展耗时约 300.0006 秒，复用原 235 项，新增完成 255 项、排除 68 项；当时在 1698 项输入中累计完成 490 项，即 142 项排除、348 项有理配置存留、1208 项未处理。

切换来源前，旧检查点和独立审计已逐字归档，当前 `source_history` 引用其来源及指纹：

* [1698 项源下的 490 项检查点](spectral_deletion_resume_checkpoint/source-f699044ff326-490.json)，SHA-256 为 `7c4361fb1fbf2396fb89ae8bd23e03eb4dfd8c6227aa69076d1a0078cb8f4ae0`。
* [旧 490 项独立审计](spectral_deletion_resume_checkpoint/source-f699044ff326-490-audit.json)，SHA-256 为 `50d65505e64a4985e9d28b688881d409c2747b0f05ae5cea51aa0e560b3bb7e8`。

旧 1698 项源文件及全部 490 个记录保持不变。历史审计保存了每个记录的字节指纹，支持独立检查迁移没有篡改旧证据。

本轮又把提交 `1fb5dac` 中的 491 项状态归档，`prior_run_checkpoint` 指向：

* [491 项扩展前检查点](spectral_deletion_resume_checkpoint/source-6dbe5caf043b-491.json)，SHA-256 为 `dab08fabf65f3e706766e78e095647094a726fe6929c5ecd58f74d97d8f7b6de`。
* [491 项扩展前审计](spectral_deletion_resume_checkpoint/source-6dbe5caf043b-491-audit.json)，SHA-256 为 `abd0efc1d5812316ae8ad1b09ed5e3a19994d2b5b89f4ef8eeabb7a7e11015f5`。

扩展后全部旧 491 份记录的字节指纹仍与这一冻结审计一致。

## 独立审计

[spectral_deletion_resume_audit.py](spectral_deletion_resume_audit.py) 在写入者退出后取得共享锁，独立核对完整来源、旧来源、种子、端点数据、历史归档、检查点及全部记录。各记录按其真实历史来源的 $F$ 系数匹配，不假设历史编号等于新编号。

审计重新计算父多项式、强制因子、平方自由部分、初始矩和导数目标，并逐坐标验证全部普通证书和有理见证；对端点导入显式拒绝指定核心条件字段。源谱覆盖与删除检查完成的状态分别核对。

本次扩展后的独立静态审计耗时约 0.946 秒，全部通过：1718 项来源、594 个完整记录中的 195 份排除证书和 399 份有理见证、1124 项未处理清单及编号 500 的重算状态均一致。历史归档指纹和旧 491 份记录的字节指纹全部保持不变，C7 的普通有理可行状态未被条件性结果覆盖。

审计器对本轮扩展前的 491 项冻结基线明确固定了指纹。下一批扩展使用新的冻结基线时，需要相应更新这一预扩展指纹；来源验证与逐项数学证据核验本身不依赖完成数量。

审计不重新枚举删除列表、不重新求解线性规划。列表穷尽性仍依赖已经审查的通用交错生成器。最新审计结果及每条记录指纹见 [spectral_deletion_resume_audit.json](spectral_deletion_resume_audit.json)。

## 复现

只迁移来源并恢复检查点：

~~~sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage SAGE_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_deletion_resume.py --initialize-only
~~~

执行一次最多 300 秒的扩展；重复命令会跳过全部完整记录：

~~~sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage SAGE_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_deletion_resume.py --seconds 300
~~~

写入进程退出后执行独立静态审计：

~~~sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/equiangular-sage SAGE_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/spectral_deletion_resume_audit.py --seconds 30
~~~
