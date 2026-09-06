# 下一份冻结谱排除联合清单

## 结果

同一份完整的 **1718** 谱源中，六项无条件全谱必要条件筛选联合排除 **1112** 谱，尚有 **606 = 602 普通有理可行 + 4 待普通删除枚举**。六组排除两两不交。

| 排除方法 | 谱数 |
| --- | ---: |
| `ordinary_deletion` | 568 |
| `higher_congruence` | 504 |
| `rank_one_general` | 17 |
| `rank_one_odd` | 11 |
| `rank_one_odd_parity` | 3 |
| `rank_one_extension` | 9 |

本次普通删除批次为 **1210 = 568 排除 + 642 有理可行**。旧 1124 项完整记录逐字节保持。旧 rank-one 的 **31** 项沿用已冻结联合清单及其独立审计，本次扩展增加 **9 = 8 平方类 + 1 原始奇根奇偶** 项，合计 **40** 项；这 40 谱全部属于普通有理可行部分。

全部 1718 谱的编号、原始降幂系数、系数 SHA-256 键、排除方法、`remain`、普通删除状态及扩展状态见 [`spectral_exclusion_summary_next.json`](spectral_exclusion_summary_next.json)。旧六个 `spectral_exclusion_summary*` 文件保持原字节，本次使用独立的新文件。

## 扩展的完成边界

扩展批次的 `assessment_complete` 明确保留 **false**。其 55 个选定父谱中，只有 **39** 个拥有独立审计确认完整的逐父证据；其中排除 9 个、保留 30 个。另 **16** 个未处理父谱，包括已丢弃中断计算的编号 **593**，不计入排除。另有 **59** 个延后处理谱，不属于本次 55 个选定父谱，单独记录为 `deferred`。

生产扩展的候选行本身没有 `complete` 字段；程序使用匹配的新扩展审计中逐父的完整标志和完全一致的 39 项覆盖清单，不把旧 `_source_audit.json` 基线审计误作新扩展证明。普通删除已完成而 rank-one 扩展未处理的谱，仍可标记为 `ordinary-feasible`，其 `rank_one_extension_status=unprocessed` 另行保留。

## 来源与重放

源编号是一基多项式位置；谱键是原始降幂系数的紧凑 JSON 字节 SHA-256。程序逐项核对新生产与审计、所有完整记录、原冻结联合清单与审计、扩展及其真正新审计之间的编号、系数键、哈希和完成语义，不重新运行 LP、删除枚举或数学证书核验。

[`spectral_exclusion_summary_next_input.json`](spectral_exclusion_summary_next_input.json) 内嵌本次最终生产 manifest 与 audit 的原始 UTF-8 字节，并固定其余证据文件名和哈希。默认重放优先读此新快照，后续生产更新不会改变本次结果：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_exclusion_summary_next.py
```

| 顶层输入 | SHA-256 |
| --- | --- |
| `spectral_general_enum.json` | `6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e` |
| `spectral_deletion_resume.json` | `8476149f65f6ff928659a7178064906c2bf96b85a13e9b929b44f786c3326a24` |
| `spectral_deletion_resume_audit.json` | `7c5fd93ccc0bd81ab45ba9705a6ed4b219a02a22bfc18f1c31783f86ed4bbf85` |
| `spectral_higher_congruence.json` | `2fd588eea68696d58f75e7572e0cc42383a8226e019433535bc78d88c2fee6cb` |
| `spectral_exclusion_summary.json` | `0514ff45b33deb99dac6ddc8cdcc825aef9edf223a4441d81900bbc8953a1d0a` |
| `spectral_exclusion_summary_audit.json` | `25291e0051ab121b56e50d99c967ed13e9c0fc279902a426c6a98b06d69210ab` |
| `spectral_exclusion_summary_input.json` | `543b3ab601575a403ef0baad2371da1f672e371d72fa5861ad2669264579125c` |
| `spectral_rank_one_extension.json` | `76234afc24ca2964319626a9c9321ebf59a5d2fce1a7a16776b8a75f187ea62f` |
| `spectral_rank_one_extension_audit.json` | `47863b1584b45c14b706a74891dffd49fde18789c0868b7db78b77070bdb660d` |

## 语义

本次 `summary_complete=true` 与源 `source_enumeration_complete=true` 均不表示矩阵存在性已解决。普通删除 `deletion_complete=false`、`admissible_deletion_complete=false` 分别对应全源和同余适用子集，扩展 `assessment_complete=false` 则对应另外的选定父谱集合。

**矩阵存在性仍未解决。** `ordinary-feasible` 只表示有理删除计数见证，未保证整数计数、符号兼容或 Seidel 矩阵实现。一般图搜索、条件 \(q=46\) 图排除及 C4 或局部三维结构排除均未计入本次全谱排除。
