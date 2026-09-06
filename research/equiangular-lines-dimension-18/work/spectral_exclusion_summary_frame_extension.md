# 混合数域投影帧扩展的冻结谱排除联合

## 结果

本记录固定 **B21** 的完整 1718 谱源，继承 B20 的 **1640** 项排除。新增一组完整且独立审计的父谱证据，去重后新增 **24** 项，共排除 **1664** 谱，剩余 **54 = 40 含简单整数根 + 14 无简单整数根** 谱。全部存留谱仍有普通有理删除见证；普通删除待办为 0。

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
| `number_field_projection_frame_extension` | 24 |

完整逐谱系数键、当前状态、本批全部证据及历史状态见 [spectral_exclusion_summary_frame_extension.json](spectral_exclusion_summary_frame_extension.json)。历史七批共四十二份 summary 文件保持原字节；普通有理谱的 289/353 简单整数根分类沿已审来源继承，没有重算。

## 去重

[混合数域投影帧扩展](spectral_number_field_projection_frame_extension.md) 的固定范围是旧数域扩展的 **37** 个存留父谱，共 **44** 个完整可行数域叶。原始排除 **30** 父、保留 **7** 父。

其原始排除中，**89、200、211、295、471、625** 六父已经被 B20 支撑证据排除，因此本批新增为 **30−6=24**。37 个选定父谱中另有 **93、408** 已在 B20 被排除但通过本次帧条件；这两者也不能回到全局存留。选定范围的历史重叠八父与原始排除的历史重叠六父分别记录，全部原始证明保留。

本路七个存留为 source 93、120、146、164、235、280、408。扣除已经全局排除的 93、408，仅其中五个属于当前全局存留；其余全局存留来自本次范围之外。新方法唯一归属 24 父，与全部继承方法两两不交。

## 完整父谱证据

生产及独审完整覆盖 **37** 父、**44** 个旧可行数域叶，输入删除类型的逐父并集为 **631**，按叶带重为 **710**。所有备选叶保持独立；从旧范数联合索引，经紧凑继承索引及支撑 case，核对原投影来源文件、SHA-256 和来源内联合编号，再核对完整有序删除列表。

[理论与结构审计](spectral_number_field_projection_frame_extension_theory_audit.md) 继承并核对完整投影帧必要性：使用整个最小多项式及真实一次的不可约谱因子，同一数域平方类内的坐标符号在所有嵌入下固定；参考类型无须出现。[独立数值审计](spectral_number_field_projection_frame_extension_audit.md) 验证 **666** 个非参考根证书、**361** 个完整帧行、**36** 份 Farkas 证书及 **8** 份有理见证，其中 **2** 份含非整数计数。

全部父谱与叶均完成，无失败或待办；只有一父的全部旧可行叶均矛盾才计为父谱排除。新保留域明确记录为逐父并集 **81**、按叶带重 **86**，与输入域分开。source 146 保留两个叶，其余本路存留父各一叶。

生产 JSON 的 `independent_audit_complete=false` 保留写出时的状态；本汇总以随后冻结的独立审计 `audit_complete=true`、完整输入范围标记及逐父审计完成标记为依据。所有十一份最终生产、审计、证明和计时日志均固定哈希。此处继承已审数学，不重新计算根、迹形式、LP 或证书。

## 来源与重放

源编号为固定 1718 多项式列表的一基位置；谱键为完整原始降幂系数紧凑 JSON 字节的 SHA-256。输入快照继承 B20 的 2057 项已固定输入与普通生产嵌入字节，并绑定四十二份历史 summary 及本批十一份最终证据。默认重放读取冻结快照，不跟随后续生产状态。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_exclusion_summary_frame_extension.py
```

| 顶层输入 | SHA-256 |
| --- | --- |
| `spectral_general_enum.json` | `6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e` |
| `spectral_exclusion_summary_frame.json` | `ac1d20ec8784e6220cad33cc4db35dd74a6650c7c4020592eba8d86ded88906a` |
| `spectral_exclusion_summary_frame_audit.json` | `ec6252bade9421c70bbcd4f48d2938f74b46f93fb795134e103b2fddbdec18e8` |
| `spectral_exclusion_summary_frame_input.json` | `f72c6dac2e9ed314c8c349ff71a55e33cadf5771532f310deced9a276d524d31` |
| `spectral_number_field_squareclass_extension.json` | `90bbe2ae55b8857d9165b9a106ff7591ccaf7ce2522876e1bc2e472ab1a0aca8` |
| `spectral_number_field_squareclass_extension_audit.json` | `ebc340e01316762da2a065ada7d831d737c31ec34927139f2d1066c2e2443ae5` |
| `spectral_number_field_projection_frame_extension.json` | `0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7` |
| `spectral_number_field_projection_frame_extension_audit.json` | `e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802` |

## 语义

普通删除保持 `admissible_deletion_complete=true`、`deletion_complete=false`：1214 个同余适用谱完成，504 个同余排除谱没有删除 deck。无简单整数根的 14 个存留中，2 个仅有高次简单因子，12 个含简单二次因子。

条件 K3 几何和 source 69 的单条行分支排除没有关闭完整父谱，不增加本批全局排除数。`summary_complete` 只表示本次固定证据的完整联合及范围核对。

**矩阵存在性仍未解决。** 有理计数、支撑大小或投影帧的存留都不能替代整数重数、共同符号和 Seidel 矩阵实现。本汇总仅核对来源、身份、审计覆盖与集合。
