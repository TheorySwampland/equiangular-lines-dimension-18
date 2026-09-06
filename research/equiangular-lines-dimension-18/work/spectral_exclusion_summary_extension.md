# 数域与混合结式扩展的冻结谱排除联合

## 结果

本记录固定 **B19** 的完整 1718 谱源。继承 B18 的 **1403** 项排除，对三组已冻结并独立审计的完整父谱证据取并集，新增 **202** 项，共排除 **1605** 谱，剩余 **113 = 74 含简单整数根 + 39 无简单整数根** 谱。全部存留谱仍有普通有理删除见证；普通删除待办为 0。

| 排除方法 | 唯一归属谱数 |
| --- | ---: |
| `ordinary_deletion` | 572 |
| `higher_congruence` | 504 |
| `rank_one_general` | 17 |
| `rank_one_odd` | 11 |
| `rank_one_odd_parity` | 3 |
| `rank_one_extension` | 9 |
| `rank_one_tail` | 8 |
| `rank_one_last` | 1 |
| `two_core_geometry` | 1 |
| `rank_two_projection` | 15 |
| `pair_projection` | 1 |
| `pair_next` | 1 |
| `resultant_squareclass` | 236 |
| `projection_support` | 24 |
| `number_field_squareclass` | 3 |
| `number_field_support` | 3 |
| `resultant_squareclass_extension` | 196 |

完整逐谱系数键、状态和全部新增排除证据见 [`spectral_exclusion_summary_extension.json`](spectral_exclusion_summary_extension.json)。历史五批共三十份 summary 文件保持原字节；本批不纳入后续的数域、支撑或模四扩展。

## 去重

各方法的原始排除集合全部保留。计数优先顺序为数域平方类筛选、其支撑续筛、混合结式扩展。

| 新证据 | 原始排除数 | 去重后归属数 |
| --- | ---: | ---: |
| `number_field_squareclass` | 3 | 3 |
| `number_field_support` | 3 | 3 |
| `resultant_squareclass_extension` | 196 | 196 |

| 两组证据 | 重复源编号 |
| --- | --- |
| `number_field_squareclass & number_field_support` | 无 |
| `number_field_squareclass & resultant_squareclass_extension` | 无 |
| `number_field_support & resultant_squareclass_extension` | 无 |

原始证据合计 202 次，重复计数为 0 次，故新增并集为 202 谱。数域范围为 B18 存留中仅有高次简单因子的 22 谱，支撑续筛只取其中数域筛选后的 19 个存留；混合扩展要求同时有高次与一次或二次简单因子，因此三组新排除集合互不相交。删除类型、联合分支以及同一谱的多份证明都不分别计为父谱。

## 完整父谱证据

[数域平方类筛选](spectral_number_field_squareclass_screen.md) 完成并独审 22/22 个选定父谱，待办 0 个。其 24 个旧有理可行结式分支细分为 64 个数域分支，独立核验 44 份 Farkas 证书和 20 份有理见证，排除 source 266、324、1191。旧普通删型路径、哈希、旧结式联合编号和完整有序允许列表逐层绑定；不能把旧分支的并集当成单一分支。

[数域支撑续筛](spectral_number_field_support.md) 完成并独审 19/19 个父谱、全部 20 个旧数域有理分支，待办 0 个。按旧结式编号、数域类编号及完整有序允许列表三者核对每条分支，再继承普通 deck 上的投影因子施加支撑必要条件，排除 source 82、447、510；余下 17 个分支属于必要条件存留，不是矩阵构造。

[混合结式扩展](spectral_resultant_squareclass_extension.md) 的范围从已独审因子分类及 B18 的 315 个存留推导，完成并独审 246/246 个父谱，待办 0 个。涉及 247 个高次简单因子；旧投影共 597 条分支，其中 163 条沿用已独审支撑排除，其余 434 条各自继承原始删型顺序与普通记录身份。新 2616 个联合分支含 2553 份 Farkas 证书和 63 份有理见证。

另有 713 个省略的全零目标笛卡尔分支，以及 1 个省略前缀，由独立审计中的非零目标余式矛盾分别覆盖；这两个计数含义不同，不混为 Farkas 证书。只有完整覆盖一个父谱的全部旧有效分支及新类选择，才计入新父谱排除。新 LP 没有使用旧分支并集代替各分支，也没有加入旧支撑矩区间。

无简单整数根的 39 个存留进一步分为 16 个仅有高次简单因子的谱，以及 23 个含简单二次因子的谱。条件 K3、整数谱 8 几何、未产生新父谱排除的整数结式格或阶与奇偶分类均不增加本次全局排除数。

## 来源与重放

所有源编号均为固定 1718 多项式列表的一基位置；谱键是完整原始降幂系数的紧凑 JSON 字节 SHA-256。新输入快照继承 B18 已嵌入的普通生产字节并固定全部外部证据；默认重放使用该快照，不跟随未来生产文件。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_exclusion_summary_extension.py
```

| 顶层输入 | SHA-256 |
| --- | --- |
| `spectral_general_enum.json` | `6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e` |
| `spectral_exclusion_summary_resultant.json` | `63ba00c515e9c62c456fd42386526068c4535191779dc56d8f60ef6a0bf3a99b` |
| `spectral_exclusion_summary_resultant_audit.json` | `f837ae50253d969ed52abe2d8e65f284c8c699e4506b9d341047e689cfc81806` |
| `spectral_exclusion_summary_resultant_input.json` | `f9e6c044fc57684415dbae47e034d32493408e557f7c38a9bfc418985ed164da` |
| `spectral_number_field_squareclass_screen.json` | `d48d591fb9504d5559689b48e733624f40d2d3be566bd6a2c1f45d2f2cdb2ce3` |
| `spectral_number_field_squareclass_screen_audit.json` | `6a75309beffd73b095daadc218515843e01a31f635f44cfccc838acc9220a311` |
| `spectral_number_field_squareclass_screen_profile.json` | `ca3fb58fa43964bf0ffdf4961017ac5c6cacfe70a21f46c032b1278c1355d266` |
| `spectral_number_field_support.json` | `9693b701727b034f61922976763d29bb57a979ef5d57b53e3dd9f247b75c91da` |
| `spectral_number_field_support_audit.json` | `a65cbbe58861b7998e6babc27233c3838f7fc6302a6a9e353dcf80200cec1ff4` |
| `spectral_resultant_squareclass_extension.json` | `0d7ca710ef8cc5150489b155c85795807e829ca8fb3f88c5d75355635122d1b2` |
| `spectral_resultant_squareclass_extension_audit.json` | `064bbd387e682681aff9e00beff25394d61fc970b35eb1bc4ec73bed475f1ec7` |

## 语义

普通删除保持 `admissible_deletion_complete=true`、`deletion_complete=false`：1214 个同余适用谱已经完成，504 个同余排除谱没有删除 deck。旧 642 个普通有理谱的 289/353 简单整数根分类原样继承，不重新分类。`summary_complete` 只表示本次固定证据的联合已经完整核对，不扩大任何部分筛选的范围。

**矩阵存在性仍未解决。** 保留的有理计数、支撑大小或特征投影分支都不能替代整数计数、共同符号及 Seidel 矩阵实现。本汇总只作来源、身份、完整范围与集合运算检查，没有运行 LP、旧数学求解或新的根分类。
