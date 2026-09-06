# 支撑、数域扩展与投影帧的冻结谱排除联合

## 结果

本记录固定 **B20** 的完整 1718 谱源，继承 B19 的 **1605** 项排除。三组完整且独立审计的父谱证据去重后新增 **35** 项，共排除 **1640** 谱，剩余 **78 = 59 含简单整数根 + 19 无简单整数根** 谱。全部存留谱仍有普通有理删除见证；普通删除待办为 0。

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
| `resultant_extension_support` | 12 |
| `number_field_squareclass_extension` | 9 |
| `number_field_projection_frame` | 14 |

完整逐谱原始系数键、状态、全部本批证据及历史状态见 [spectral_exclusion_summary_frame.json](spectral_exclusion_summary_frame.json)。历史六批共三十六份 summary 文件保持原字节，原 642 个普通有理谱的 289/353 简单整数根分类沿已审来源继承，没有重新分解或分类。

## 去重

| 本批证据 | 原始排除数 | 本批唯一新增归属数 |
| --- | ---: | ---: |
| `resultant_extension_support` | 12 | 12 |
| `number_field_squareclass_extension` | 13 | 9 |
| `number_field_projection_frame` | 17 | 14 |

支撑与数域扩展的原始排除集合重叠于 **432、463、589、924**，投影帧的原始排除与这两组不交。投影帧同时重新排除 **82、447、510**，三者已经属于 B19 支撑排除，不能再次计入新增谱。因此原始 **42** 次证据，先扣本批重复 **4** 次得到 **38** 个不同父谱，再扣历史已排除 **3** 谱，得到 **35** 个新父谱。原始证据集合及全部逐谱重复证明仍保留。

唯一计数的优先顺序为混合结式支撑、数域平方类扩展、数域投影帧；归属分别为 **12、9、14**。分支数、删除类型数与同一谱的多份证明均不作为父谱数。

## 完整父谱证据

[混合结式支撑](spectral_resultant_extension_support.md) 对 B19 的 50 个混合结式存留父谱及其全部 **63** 个原可行联合分支完成独审。核对原始联合索引、紧凑继承索引、原支撑 case、投影来源文件与哈希，以及每个完整有序删除列表；**243** 项支撑检验排除 20 个分支和 12 个完整父谱，保留 **43** 个分支。没有用分支并集代替单个分支的域。

[数域平方类扩展](spectral_number_field_squareclass_extension.md) 独立处理相同 50 父谱的全部 **63** 个原可行范数叶，细分为 **202** 个完整类分支。独审验证 **158** 份 Farkas 证书与 **44** 份有理见证，并验证完整的旧投影来源、支撑 case 映射及原删除列身份。所有父谱均完成，排除 13 父；其中 4 父已被本批支撑证据排除。此处继承数学审计，不重新计算平方类或 LP。

[数域投影帧](spectral_number_field_projection_frame.md) 对旧数域筛选存留的 19 父、全部 **20** 个完整数域可行分支应用必要条件。其独立[理论审计](spectral_number_field_projection_frame_theory_audit.md) 证明，在真实简单不可约谱因子的一种数域平方类内，计数必须满足加权迹形式的完整帧恒等式；参考类型无须实际出现，坐标符号在数域中为有理正负号并在所有共轭下固定。[数值审计](spectral_number_field_projection_frame_audit.json) 验证 **17** 份 Farkas 证书与 **3** 份有理见证，原始排除 17 父。扣除 B19 已排除的三父，新增 14 父；这一路仅 source 69、256 保留。

投影帧生产 JSON 的 `independent_audit_complete=false` 是写出时尚待独审的历史标记；本汇总以随后冻结的独立审计 JSON 中 `audit_complete=true` 为完成依据，同时固定理论证明。数值审计的 `retained_union_deletion_index` 与 226 类型统计描述继承的旧允许域；本汇总另外按新可行分支计算新存留域，两者不混用。

三个来源均没有待处理父谱。只有覆盖一个父谱的全部实际旧可行分支及全部所需细分类，才计入完整父谱排除。条件 K3、整数谱 8 几何以及没有新完整父谱排除的其他统计不增加本批总数。

## 来源与重放

所有源编号均为固定 1718 多项式列表的一基位置；谱键是完整原始降幂系数的紧凑 JSON 字节 SHA-256。新快照继承冻结的普通生产字节，并固定三十六份旧 summary、全部上游输入及本批最终证明与审计文件。默认重放使用固定快照；后续研究属于新批次。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_exclusion_summary_frame.py
```

| 顶层输入 | SHA-256 |
| --- | --- |
| `spectral_general_enum.json` | `6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e` |
| `spectral_exclusion_summary_extension.json` | `3fea1de4f6ad18522d7e096e09a0732d6c58b620a718c34edd187725e92da61c` |
| `spectral_exclusion_summary_extension_audit.json` | `8e32caaf8d83abe33e8ccc6924c2d9eb4e4e03eeb09f7edad66b4544968c050b` |
| `spectral_exclusion_summary_extension_input.json` | `250c249bd4b6896dc7aa1a8b488718a11f450fa5d005a5592cf97691d031a967` |
| `spectral_resultant_extension_support.json` | `a3e1cf3d613dd63d328fd4d903ab7d68b36edaf3df898b9a158e27c4ecb078d3` |
| `spectral_resultant_extension_support_audit.json` | `f84171ee71789f8cc40f6be776d5bb976aa700d476175d2950f196394cec8987` |
| `spectral_number_field_squareclass_extension.json` | `90bbe2ae55b8857d9165b9a106ff7591ccaf7ce2522876e1bc2e472ab1a0aca8` |
| `spectral_number_field_squareclass_extension_audit.json` | `ebc340e01316762da2a065ada7d831d737c31ec34927139f2d1066c2e2443ae5` |
| `spectral_number_field_projection_frame.json` | `fde2b4a773f4af64beb61f9f6a1638db74a005ece88416449ca23e91441f1bff` |
| `spectral_number_field_projection_frame_audit.json` | `3aa5acfb600da8d740b5bf37764c9242260edeb30f564a4ab08cde7e16755e63` |

## 语义

普通删除保持 `admissible_deletion_complete=true`、`deletion_complete=false`：1214 个同余适用谱完成，504 个同余排除谱没有删除 deck。无简单整数根的 19 个存留分为 2 个仅有高次简单因子的谱，以及 17 个含简单二次因子的谱。`summary_complete` 仅表示本次固定证据联合及范围核对已经完成。

**矩阵存在性仍未解决。** 有理删除计数、支撑条件或完整投影帧的存留都不能替代整数计数、共同符号及 Seidel 矩阵实现。本汇总只核对来源、身份、完整审计覆盖与集合，不运行数学求解或旧证书复验。
