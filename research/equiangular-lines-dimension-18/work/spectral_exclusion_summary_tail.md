# 第三份冻结谱排除联合清单

## 结果

完整 **1718** 谱源中，本次八项无条件全谱必要条件筛选联合排除 **1125** 谱，剩余 **593** 谱全部属于普通有理可行部分，普通删除待枚举谱为 **0**。八组排除两两不交。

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

最终普通删除结果为 **1214 = 572 排除 + 642 有理可行**。旧 rank-one **40** 项继承已冻结的上一份联合清单与独审；本次 75 谱尾批增加 **8** 项，最后五谱批次再增加 **1** 项（编号 1408），rank-one 联合共有 **49** 项，全部位于这 642 个普通有理可行谱中。因此最终为 **1125 = 572 + 504 + 49** 项排除，以及 **593 = 642 − 49** 项未排除。旧 1210 个普通完整记录逐字节保留；原 summary 与 next 两批十二文件均保持原字节。

全部逐谱系数键、排除方法、`remain`、普通删除状态及 tail 状态见 [`spectral_exclusion_summary_tail.json`](spectral_exclusion_summary_tail.json)。

## 完成边界

本次普通删除的 **`admissible_deletion_complete=true`**，因为全部 1214 个同余适用谱的删除 deck 已完成；**`deletion_complete=false`** 仍然保留，因为 504 个同余排除谱被跳过，没有删除 deck。跳过同余谱与尚待普通删除枚举是不同状态。

尾批选定 75 谱，来源恰为上一扩展的 16 个未处理谱和 59 个延后谱；本次完成 **75**，其 **`assessment_complete=true`** 仅针对这 75 谱。`last_fragment_complete` 只表示一次调用结束，不能代替范围完整性。最后五谱的独立批次也已完整评估并通过审计，本清单合并其正式排除结果。

## 简单整数根覆盖

在最终 642 个普通有理谱中，五个互不重叠的完整评估集合共覆盖 **289 = 33 + 137 + 39 + 75 + 5** 个含简单整数特征根的谱，其余 **353** 个没有简单整数特征根。这个完整性声明严格限于这 642 个普通有理谱；不表示所有筛选方法都已完成，也不表示矩阵存在性已解决。最终 593 个未排除谱分为 **240** 个保留有理必要条件见证的简单整数根谱，以及 **353** 个不适用本 rank-one 方法的谱。

分类证据分开记录：旧 399 谱域的两份选择审计，以及 extension 审计对新增 232 谱 profile 的完整独立重建，已证明 284 个含简单整数根、347 个无简单整数根。最后五谱的审计证明选定五谱及全部分支完整，不能据其 `scope_complete` 推断另六个被标作 deferred 的谱没有简单整数根。因此本汇总仅为编号 **721、1305、1327、1658、1664、1670** 补充新的精确分类算术，旧 284 个简单根谱及旧 347 个无简单根谱不重新分类。

59 阶 Seidel 矩阵每行的非对角绝对值和为 58，Gershgorin 定理保证全部特征根位于 **[-58,58]**。从源多项式使用恒等式 `χ(x)=(x+5)^41·2^17·tF(t)`，其中 `t=(x−11)/2`。固定特征根 −5 的重数至少为 41，不能是简单根。对六谱逐一检查该区间内全部 117 个整数：在 x=11 时简单性等价于 F(0) 非零；其余 x≠−5,11 时等价于 F(t)=0 且 F′(t)≠0。程序用整数 Horner 计算半整数点的分母清除值，六谱均无简单整数根，从而补齐 353 项分类。

## 身份与重放

尾批 metadata 的 `record_file` 指向逐父 rank-one checkpoint，其文件名不是谱系数键。程序先核 checkpoint 字节哈希、输入指纹、`source_id` 和完整标志，再从内层 `candidate` 的普通记录路径与哈希核对原始降幂系数键；还要求真正尾批独审绑定同一 checkpoint，并给出完整的基础证书及原始奇根支持证书覆盖。没有把旧基线审计误当成尾批审计。

[`spectral_exclusion_summary_tail_input.json`](spectral_exclusion_summary_tail_input.json) 内嵌最终普通生产 manifest 与 audit 的原始 UTF-8 字节，并固定全部外部文件的路径和哈希。默认重放只使用这份新冻结输入：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_exclusion_summary_tail.py
```

| 顶层输入 | SHA-256 |
| --- | --- |
| `spectral_general_enum.json` | `6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e` |
| `spectral_deletion_resume.json` | `77ad87bd6809693f91f754a3a455770f83249b7af32d629fcb116ba0edb26c08` |
| `spectral_deletion_resume_audit.json` | `19ca5c36ca395a6cbac05497c84d02b6ddd23a6cc5c32917d831bf60ef654797` |
| `spectral_higher_congruence.json` | `2fd588eea68696d58f75e7572e0cc42383a8226e019433535bc78d88c2fee6cb` |
| `spectral_exclusion_summary_next.json` | `389daf302699c52319fabb2283087d8ab90530b81c034768670e5c86a3efc18d` |
| `spectral_exclusion_summary_next_audit.json` | `514050ee08cdd892a19e2af0ab55b81c1140cd8a33d6276ac284698e8e2f70b4` |
| `spectral_exclusion_summary_next_input.json` | `debcd134ddfb71a92c9f63bad2da068fb6702819b3d04537e94e6bf3bd92f14d` |
| `spectral_rank_one_tail.json` | `5d7f76933a7b3f57478c1529f06cfee716cf176bafb12a9e075803f695b7a4e2` |
| `spectral_rank_one_tail_audit.json` | `da70f650a265db643c9120fb34b2a774f26352f439cdd260f4e01e1b0e3790f1` |
| `spectral_rank_one_last.json` | `6f1cbb670d945dbc2d1cc88d89b7a4c16d1c6db457f16b7fc69baa83b785aeef` |
| `spectral_rank_one_last_audit.json` | `4eb5f79d26e315c3917ef0f4ec8f1be7a2321048d0526b59e46c80085021751f` |
| `spectral_rank_one_last_freeze.json` | `e49db84a61cfba98e10fe7ed971fb3a9298c950da2d3e6f02e141b940066aafa` |

## 语义

**矩阵存在性仍未解决。** 源枚举、联合清单、普通删除与特定 rank-one 范围的完整标志各有不同含义。普通有理可行只提供必要的有理计数见证，未保证整数计数、符号兼容或 Seidel 矩阵实现。条件 \(q=46\) 图、一般图搜索、C4 及局部三维结构排除均未计入全谱排除。本记录固定 B16 输入，不纳入后续批次的新排除。

本程序复核冻结证据的哈希、编号、系数键、完成状态及集合运算，并仅对上述六谱新增精确整点评价分类；不重新运行 LP、删除枚举或排除证书求解。共用前一冻结脚本的纯输入与身份辅助函数，不调用其评估函数。
