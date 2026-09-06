# 投影筛选的冻结谱排除联合

## 结果

本记录固定 **B17** 的完整 1718 谱源。继承 B16 的 **1125** 项排除，新增 **16** 项互不重叠的完整父谱排除后，共排除 **1141** 谱，剩余 **577 = 239 含简单整数根 + 338 无简单整数根** 谱，全部仍有普通有理见证。普通删除待枚举谱为 0。

| 排除方法 | 谱数 |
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

完整逐谱系数键、排除方法、`remain` 和投影筛选状态见 [`spectral_exclusion_summary_projection.json`](spectral_exclusion_summary_projection.json)。历史三批共十八个 summary 文件不改；后续结果不回写本批快照。

## 完整父谱与编号

**整数谱编号 12 与一般谱源编号 689 是同一谱，只计一个新增排除。** 其谱为 \((-5)^{41},7,10,11^{13},15^3\)，源多项式为 `F(t)=(2t+1)(t+2)(t−2)^3t^12`。展开降幂系数后，1718 源中唯一匹配位置为一基编号 689。其全部 19 个删除类型与普通记录一致，旧 rank-one 所保留的三个联合平方类全部覆盖，完整整数配置数分别为 `[1,19,3]`，三类均被几何证明排除。

代码审查只有 Markdown，投影审计 JSON 也没有 `audit_complete` 字段；程序没有虚构这些字段，而是核对三类全部排除、无保留类、完整删除覆盖及八份已冻结的证明和独立审查文件。几何正确性继承这些完整审查，本程序不重证其数学论证。投影证明是在假设整个候选 Seidel 谱成立后导出矛盾，并非仅排除一个可选条件情况。

95 谱的 rank-two 筛选来自 B16 的 353 个无简单整数根谱；本次已完成 **95** 父谱，检查 **99** 个秩二因子，`assessment_complete=true`。只有真正独立审计确认完整的逐父记录才能贡献排除。每份 metadata 先绑定完整投影记录，再由其普通记录路径、哈希和系数键绑定原父谱；不把删点类型或某个联合分支的排除计成父谱排除。

730/a0、triangle H2 及整数谱 8 的条件几何情况均不计新增谱。整数谱 8（一般源 36）仍未被本联合排除。

## 来源与重放

所有源编号都是 1718 源多项式列表的一基位置，谱键为原始降幂系数的紧凑 JSON 字节 SHA-256。程序核对旧 1125 集合、两个新增集合、原始系数和审计指纹，并拒绝任何重复计数。新的输入快照保留 B16 最终普通生产字节及全部外部证据哈希；不依赖未来移动的生产文件：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_exclusion_summary_projection.py
```

| 顶层输入 | SHA-256 |
| --- | --- |
| `spectral_general_enum.json` | `6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e` |
| `spectral_exclusion_summary_tail.json` | `fd8b6a573b041e18546d1d7cd1de9f413d3dc4ef1b1e3e73c5a14f2dc47b1293` |
| `spectral_exclusion_summary_tail_audit.json` | `2c588867a3e9b25b74bdbfe3edaea6d4c1210e29002990aab7e761287a6dbb63` |
| `spectral_exclusion_summary_tail_input.json` | `833e1c400ba76f311462053e0508d3579a1f8964bbc315ac1e41c6bf39e0992e` |
| `spectral_rank_one_two_core.json` | `80db19a9cb7884295ecede37c468a1a3073a79cf858390ad16cf4b56793f8499` |
| `spectral_rank_one_two_core_projector_audit.json` | `1fee8e391b3436ab9fad984c85a8a350b6066c6d0e926e358be9727a7a55865b` |
| `spectral_low_rank_projection_screen.json` | `e1ff7569e947c67e2f57a6202e1400da91653034b1e46e65876214358cbc217e` |
| `spectral_low_rank_projection_screen_audit.json` | `d16e24c1602037a4493dad7bed38a218bafab929d3264f14d5384399acb3229c` |
| `spectral_low_rank_projection_profile.json` | `1905126dfad6e37d012d7349149366f788407c2abaaf22a1c104b9fd64549c93` |
| `spectral_low_rank_projection_profile_audit.json` | `39f797e16fdb1fd11fc4a47575385ca63a94ffcd633f6d17e5cf231b57f038ba` |

## 语义

普通删除仍为 `admissible_deletion_complete=true`、`deletion_complete=false`：1214 个同余适用谱全部完成，504 个同余排除谱没有删除 deck。旧 642 普通有理谱的 289/353 简单整数根分类原样继承，不重新分类。

**矩阵存在性仍未解决。** 保留的有理投影配置或允许删除类型联合只是必要条件，不能替代整数计数、符号兼容或 Seidel 矩阵实现。本次只做来源、身份、完整范围和集合运算审计；不运行 LP 或旧数学求解。
