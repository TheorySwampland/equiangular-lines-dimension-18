# 冻结谱排除联合清单

## 结果

对同一份完整的 **1718** 谱源，五项已审计的无条件全谱筛选联合排除 **1028** 谱，尚有 **690** 谱未被这些筛选排除。五组排除两两不交。

| 排除方法 | 谱数 |
| --- | ---: |
| `ordinary_deletion` | 493 |
| `higher_congruence` | 504 |
| `rank_one_general` | 17 |
| `rank_one_odd` | 11 |
| `rank_one_odd_parity` | 3 |

冻结的普通删除批次共有 **1124 = 493 排除 + 631 有理可行**。额外 rank-one 排除共有 **31 = 17 + 11 + 3**，全部来自这 631 个普通有理可行谱；因此未排除部分为 **690 = 600 普通有理可行 + 90 待枚举**。强同余的 504 项与普通删除的 493 项没有重叠。

[`spectral_exclusion_summary.json`](spectral_exclusion_summary.json) 为全部 1718 谱逐项保存源编号、原始降幂系数、系数 SHA-256 键、实际适用的排除方法、`remain`、普通删除状态以及记录指纹。`status` 的三个值为 `excluded`、`ordinary-feasible`、`pending`；已经额外排除的 rank-one 谱仍保留其原来的 `ordinary_deletion_status=ordinary-feasible`，以免丢失基线语义。

## 来源核对

源编号是 `spectral_general_enum.json` 中 `polynomial` 的一基位置。谱键为原始降幂系数列表按 `json.dumps(coefficient,separators=(',',':'))` 编码后所得 SHA-256。源系数键互异，所有生产记录、rank-one 候选与审计逐项映射到这些键；程序拒绝重复编号、来源漂移或状态不一致。

程序核对源的 `complete=true`、所有适用评估和审计的完成标志、每一匹配审计绑定的产物哈希，以及 1124 个完整删除记录的字节哈希、完整标志、系数键、状态和 deck 大小。rank-one 的输入与审计所列输入、产物及记录指纹也逐项匹配。奇根奇偶筛选先绑定冻结的 odd 批次及其审计，再由 odd 批次追溯至 1718 谱源；没有把其 `source_sha256` 错当成总源哈希。

强同余没有单独的 audit JSON；这里使用冻结生产删除审计中已完成的独立同余核对，以及其中绑定的 `congruence_evidence_sha256`。强同余产物的旧 `deletion_snapshot` 仅为当时交叉统计背景，不用它匹配本次 1124 批次。

| 顶层输入 | SHA-256 |
| --- | --- |
| `spectral_general_enum.json` | `6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e` |
| `spectral_deletion_resume.json` | `fcf968daf8f76d3ed58d91ebeba0ce1a1a561c146557f7ed39fdbf3a7e7c49a9` |
| `spectral_deletion_resume_audit.json` | `36a7f4f2749f9a6d8e8c18dbc6c42d368135a6596e50f5756d002f146cf235fe` |
| `spectral_higher_congruence.json` | `2fd588eea68696d58f75e7572e0cc42383a8226e019433535bc78d88c2fee6cb` |
| `spectral_rank_one_general.json` | `81e61946830d3d701c0328512bdc55fa0eae8e313a73f820b21d801e394b2eef` |
| `spectral_rank_one_general_audit.json` | `0784232fbee6a4dad9382ad1fb031a0ec66aa1231573201a2d78fddcf4d7ac22` |
| `spectral_rank_one_odd.json` | `669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e` |
| `spectral_rank_one_odd_audit.json` | `3c956ae78b189783dba84ca8109ce67d5e0f3718d0e7308eeaf5f606faa8080a` |
| `spectral_rank_one_odd_parity.json` | `338b4f85e3619ab4c1efb0644b0a5e628501a737e001e61983434c79ea2010d6` |
| `spectral_rank_one_odd_parity_audit.json` | `b0a40fc2f71f11e523fd8086cbc8fdfc8c061a92afbfd6f96a2059df53f585e9` |

## 重放

[`spectral_exclusion_summary_input.json`](spectral_exclusion_summary_input.json) 永久保存本次 1124 项生产 manifest 和 audit 的**原始 UTF-8 字节内容及哈希**，并逐项列出其他全部输入的固定文件名和哈希。后续生产文件继续变化时，重放仍使用内嵌的本次字节；其他已冻结证据与完整记录必须继续存在并匹配固定哈希。程序不会自动改用更新的生产清单，也不会覆盖已有输入快照。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_exclusion_summary.py
```

只在首次建立这份固定快照时使用 `--freeze-input`；默认重放生成确定性的 JSON 与本文，不运行 LP、删除 deck 枚举或生产模块。所有数学证书的有效性继承已冻结且匹配的审计；这里重新核对其来源、完整性、身份和集合运算，没有重新证明数学排除。

## 语义边界

`summary_complete=true` 只表示本次冻结输入的联合清单完整；源枚举的 `complete=true` 只表示所声明的必要谱源已枚举完整。普通删除的 `deletion_complete` 和 `admissible_deletion_complete` 仍为 **false**，90 谱仍待枚举。

未排除并不证明存在矩阵；`ordinary-feasible` 只表示已有有理删除计数见证，不保证整数计数、符号兼容或 Seidel 矩阵实现。**矩阵存在性仍未解决。** 本清单只纳入上表五项无条件全谱方法，没有把 \(q=46\) 条件图排除或 C4 等局部结构排除计入全谱排除。
