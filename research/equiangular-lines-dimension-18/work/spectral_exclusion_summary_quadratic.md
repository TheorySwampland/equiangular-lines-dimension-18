# 二次域与投影零元障碍的冻结谱排除联合

## 结果

本记录固定 **B22** 的完整 1718 谱源，继承 B21 的 **1664** 项排除。两组完整且独立审计的父谱证据新增 **4** 项，共排除 **1668** 谱，剩余 **50 = 40 含简单整数根 + 10 无简单整数根** 谱。全部存留谱仍有普通有理删除见证；普通删除待办为 0。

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
| `quadratic_field_norm_frame` | 3 |
| `number_field_projector_zero` | 1 |

完整逐谱系数键、当前状态、本批证据及历史状态见 [spectral_exclusion_summary_quadratic.json](spectral_exclusion_summary_quadratic.json)。历史八批共四十八份 summary 文件保持原字节；普通有理谱的 289/353 简单整数根分类沿已审来源继承，没有重算。

## 二次域证据

[二次域平方类与范数帧](spectral_quadratic_field.md) 完整覆盖 B21 无简单整数根而含简单二次因子的 **12** 个父谱、**13** 个二次因子。原支撑的 14 个投影分支中，12 个保留分支全部继承，2 个既有拒绝分支保留身份记录。26 个域类的完整笛卡尔交产生 **25** 个联合叶，没有省略叶。

输入删除类型逐父并集与按原分支带重均为 **113**；按因子及分支带重为 **127**，按联合叶带重为 **122**。仅 source 259 含两个二次因子；同一父谱的备选叶分别核对，不能把父谱并集作为可行性域。

[独立审计](spectral_quadratic_field_audit.md) 验证全部 123 次保存的平方类决定，含 **98** 份正证书、**25** 份负证书，以及 **29** 个范数帧行、**16** 份 Farkas 证书和 **9** 份有理见证。9 份见证均通过完整二乘二帧重建，其中3份含非整数计数。所有父谱与叶均完成，无失败或待办。

该路排除 **source 27、259、1190**，保留 9 父。保留域逐父并集和按保留叶带重均为 **77**。其理论使用整个最小多项式及特征多项式中重数为1的真实二次因子；保存的平方类证书与普通完整系数条件共同保证范数帧条件必要。本汇总只继承已审结果，不重新判断平方类或求解 LP。

## Source 69 完整覆盖

[旧行审计](spectral_number_field_frame_row.md) 完整处理 source 69 的两个旧可行数域帧叶 `(j0,k0)` 和 `(j1,k0)`，并已排除后一叶。其全源排除标志仍为 false，不能单独计入全局联合。

[新投影零元障碍](spectral_number_field_frame_block_preflight.md) 及其独立数值审计关闭前一叶。该叶唯一计数在允许类型 `[0,15,49,63,95,101,245]` 上为 `[30,16,5,0,2,5,1]`；因此类型49与15分别必定出现5次和16次。独立审计确认类型49的11谱投影对角为零、类型15的13谱投影对角为零，且两类型之间的加权三次数域投影项为零。正半定投影的零对角迫使整行列为零，从而这两个不同坐标的 Seidel 元必须为0，与其只能取正负1矛盾。

本批将新 `(j0,k0)` 证据与旧 `(j1,k0)` 证据合并，恰好关闭全部两叶，因此新增排除完整父谱 **source 69**。旧 row 七份文件及新证据实际消费的 symmetry 文件均固定哈希；symmetry 条件本身没有作为独立排除方法计数。

## 去重与来源

四个新排除 **`[27,69,259,1190]`** 均属于最终 B21 的54个存留父谱，两路之间没有重叠，亦无既有排除重叠。二次域方法唯一归属3父，投影零元方法唯一归属1父。源编号为固定1718多项式列表的一基位置；谱键为完整原始降幂系数紧凑JSON字节的SHA-256。

输入快照继承 B21 的2074项固定输入与普通生产嵌入字节，绑定四十八份历史 summary、本批二十二份最终证据及所需历史依赖。生产JSON保留写出时独审未完成的标志；本汇总依据随后冻结的独立审计、实际输出散列、完整输入范围和逐父逐叶完成记录。默认重放读取冻结快照，不跟随后续生产状态。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_exclusion_summary_quadratic.py
```

| 顶层输入 | SHA-256 |
| --- | --- |
| `spectral_general_enum.json` | `6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e` |
| `spectral_exclusion_summary_frame_extension.json` | `76e9e1079373d5d6e14219e0bcc02f9767920d3ceb5fedefa0ce09f64f137c12` |
| `spectral_exclusion_summary_frame_extension_audit.json` | `5bee537c724d645036be2c9064010d54752a01be45b6222ba2a17217e653c60b` |
| `spectral_exclusion_summary_frame_extension_input.json` | `5a25041309ee1647606883758d3b12a01f19c85f36bdbf00bd87292094aa4721` |
| `spectral_quadratic_field_profile.json` | `8b9d54ec4ce517de4e17906bd9e2e545db8510792d2c68fc6da64ed094743ce4` |
| `spectral_quadratic_field_frame.json` | `a4ebd099284b8c711ff8c1a39360dfb738f5ee9f4a5a41b366cd9968469f61c0` |
| `spectral_quadratic_field_audit.json` | `9f4465bbdd6f21a3b14cc1ca485846180f8d5aebbb49e8ecd79f6cf6d2ef4158` |
| `spectral_number_field_frame_row.json` | `7f15f264a8eeb1afb97c60cd19a57ac1970ca8c4687b72e053205633ff46e9e9` |
| `spectral_number_field_frame_row_audit.json` | `b47b5d575131b1943a6e8a3ae35425d4857cd59272d5f331d96f2afdaef687d5` |
| `spectral_number_field_frame_block_preflight.json` | `94db494e22f081a32088ed32cb740f7f4fe882a584be415f909489b2030ae357` |
| `spectral_number_field_frame_block_preflight_numeric_audit.json` | `1866ae691695f498a2c250c07f52f61cd2ff70d3da1675317064419e94a4e541` |

## 语义

普通删除保持 `admissible_deletion_complete=true`、`deletion_complete=false`：1214个同余适用谱完成，504个同余排除谱没有删除deck。无简单整数根的10个存留中，1个仅有高次简单因子，9个含简单二次因子。条件K2/K3几何及后续二次域扩展、跨因子工作不在本批范围。

**矩阵存在性仍未解决。** 有理计数、支撑大小或投影帧的存留不能替代整数重数、共同符号和Seidel矩阵实现。`summary_complete`只表示本次固定证据的完整联合及范围核对。
