# 结式与投影支撑的冻结谱排除联合

## 结果

本记录固定 **B18** 的完整 1718 谱源。继承 B17 的 **1141** 项排除，对四组已冻结的完整父谱证据去重后，新增 **262** 项，共排除 **1403** 谱，剩余 **315 = 223 含简单整数根 + 92 无简单整数根** 谱。全部存留谱仍有普通有理删除见证；普通删除待办为 0。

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

完整逐谱系数键、状态和全部新增排除证据见 [`spectral_exclusion_summary_resultant.json`](spectral_exclusion_summary_resultant.json)。历史四批共二十四份 summary 文件保持原字节；本批也不纳入后续的格、数域或扩展筛选。

## 去重

各方法的原始排除集合全部保留。下表按 source 9 短证、source 7 短证、结式筛选、通用支撑筛选的顺序给每个新谱分配唯一计数方法。

| 新证据 | 原始排除数 | 去重后归属数 |
| --- | ---: | ---: |
| `pair_projection` | 1 | 1 |
| `pair_next` | 1 | 1 |
| `resultant_squareclass` | 236 | 236 |
| `projection_support` | 28 | 24 |

| 两组证据 | 重复源编号 |
| --- | --- |
| `pair_projection & pair_next` | 无 |
| `pair_projection & resultant_squareclass` | 无 |
| `pair_projection & projection_support` | 9 |
| `pair_next & resultant_squareclass` | 无 |
| `pair_next & projection_support` | 7 |
| `resultant_squareclass & projection_support` | 497, 1474 |

原始证据合计 266 次，重复计数为 4 次，故新增并集为 262 谱。支撑筛选自身的“新增”列表只预先去掉已知 source 9；本联合使用其完整原始排除集合，并额外对 source 7 和结式证据去重。删除类型、联合分支以及同一谱的多份证明都不分别计为父谱。

## 完整父谱证据

[source 9 的投影证明](spectral_pair_projection.md) 先继承全部十二个删型的双删相容性及其唯一整数计数，再以 30 点主块的平方迹 \(870<905\) 排除整个父谱。其辅助秩三缩放不承担排除。两层记录用普通路径、哈希、完整系数和删型顺序接回原源；旧 pair 四文件和新 projection 四文件共同固定。其独立审查采用 Markdown，JSON 没有 `audit_complete` 字段，汇总不虚构这一字段。

[source 7 的直接支撑证明](spectral_pair_next.md) 使用全部十六个普通删型的常数项，迫使秩五的 11 特征空间恰支撑在二十个坐标上，再由 \(380<655\) 得到矛盾。该完整父谱排除不依赖辅助双删表或某一个整数配置；其独立 Markdown 审查也与数据一起固定。

[结式平方类筛选](spectral_resultant_squareclass_screen.md) 的选定范围严格等于已独审因子分类中的 **258** 个仅有三次及以上简单因子的谱。已完成并独审 **258** 个父谱，待处理 0 个，`assessment_complete=true`；检查 271 个简单因子、1867 个联合分支，并独立验证 1843 份 Farkas 证书和 24 份有理见证。省略的 260 个全零笛卡尔分支由多项式目标余式覆盖；没有把数域范数当成可加量。只有逐父 checkpoint 的全部范围和精确哈希均获独审覆盖，才允许计入排除。

[通用投影支撑筛选](spectral_projection_support.md) 在 B17 的 577 个存留谱上使用普通完整 deck 和既有完整投影分支。生产记录完成 577 个，独立审计实际覆盖 577 个；本次纳入的每个支撑排除父谱均在该独审范围内。仅某个投影分支失败不能排除父谱。联合后的无简单整数根存留进一步分为 22 个仅有高次简单因子的谱，以及 70 个含简单二次因子的谱。

## 来源与重放

所有源编号均为固定 1718 多项式列表的一基位置；谱键是完整原始降幂系数的紧凑 JSON 字节 SHA-256。新输入快照继承 B17 已嵌入的普通生产字节并固定全部外部证据；默认重放使用该快照，不跟随未来生产文件。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_exclusion_summary_resultant.py
```

| 顶层输入 | SHA-256 |
| --- | --- |
| `spectral_general_enum.json` | `6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e` |
| `spectral_exclusion_summary_projection.json` | `7a69fcd670ab30fc462ddb01300700f05d92fa6e03fde3c41bc9bb6bb6b2d36a` |
| `spectral_exclusion_summary_projection_audit.json` | `b26ce412f220e5fe7f8ac180e34f47f3de93c853e10937d93a08480d74396adc` |
| `spectral_exclusion_summary_projection_input.json` | `c61f0fe0e3527e59a9cbbf4e70f3681a043461f20351025680118a2844e1ac41` |
| `spectral_pair_projection.json` | `090a8274bb72d48a8039b624c16d91e7c0e00db03d38aee5f1e0c4431690ac6f` |
| `spectral_pair_next.json` | `92038eeafb6afcf9177da71589ce8db480c4f3a886a48876aacee04d60076e50` |
| `spectral_resultant_squareclass_profile.json` | `23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff` |
| `spectral_resultant_squareclass_profile_audit.json` | `6849ac7fd8edaa4ef09ebc785a50592ce1e0fbf09714ca74f8cd53961c8711d9` |
| `spectral_resultant_squareclass_screen.json` | `f4038c6669839be0f928b5cf509ec0cb2cd5eec6ff595d1ffa0f6825488f1219` |
| `spectral_resultant_squareclass_screen_audit.json` | `6ad0ee29fe8053ea5b9c2065ed186eb18dd3262bd306115944217889cde820be` |
| `spectral_projection_support.json` | `a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64` |
| `spectral_projection_support_audit.json` | `030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b` |

## 语义

普通删除保持 `admissible_deletion_complete=true`、`deletion_complete=false`：1214 个同余适用谱已经完成，504 个同余排除谱没有删除 deck。旧 642 个普通有理谱的 289/353 简单整数根分类原样继承，不重新分类。`summary_complete` 只表示本次固定证据的联合已经完整核对，不扩大任何部分筛选的范围。

**矩阵存在性仍未解决。** 保留的有理计数、支撑大小或特征投影分支都不能替代整数计数、共同符号及 Seidel 矩阵实现。本汇总只作来源、身份、完整范围与集合运算检查，没有运行 LP、旧数学求解或新的根分类。
