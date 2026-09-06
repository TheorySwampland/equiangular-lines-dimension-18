# 一维投影二次域扩展与配对容量的冻结谱排除联合

## 结果

本记录固定 **B23** 的完整1718谱源，继承B22的 **1668** 项排除。三批一维投影二次域扩展新增13个完整父谱排除，source 120的配对容量矛盾再新增1个；两路无重叠。共排除 **1682** 谱，剩余 **36 = 26 含简单整数根 + 10 无简单整数根** 谱。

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
| `quadratic_field_norm_frame_extension` | 13 |
| `number_field_pair_capacity` | 1 |

完整逐谱系数键、当前状态、待办状态与历史证据见 [spectral_exclusion_summary_quadratic_extension.json](spectral_exclusion_summary_quadratic_extension.json)。历史九批共五十四份summary文件保持原字节，普通有理谱的289/353简单整数根分类沿已审来源继承，没有重算。

## 二次域扩展的已审范围与待办

[一维投影二次域扩展](spectral_quadratic_field_extension_profile.md) 的完整选择域为28父谱。本批三个独立冻结分片分别完成9、3、3父，共 **15父、15个简单二次因子、20个保留继承分支和2个既有支撑拒绝分支**。各分片生产与独审均完整；剩余 **13父尚未检查**。

| 分片 | 完成父谱 | 联合叶 | 按叶列使用数 | Farkas证书 | 有理见证 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 首片 | 9 | 194 | 260 | 193 | 1 |
| next | 3 | 186 | 221 | 186 | 0 |
| tail | 3 | 188 | 354 | 187 | 1 |
| 合计 | 15 | 568 | 835 | 566 | 2 |

本路排除 **`[29,45,56,64,98,99,106,116,128,189,231,281,1024]`**，保留 **source 102、129**。全部已完成父谱的备选分支和568个联合叶均单独核对，不能把逐父允许域并集用作叶的可行性域。

未检查父谱为 **`[23,75,79,80,217,263,282,296,586,673,712,778,1042]`**。它们继续属于当前存留谱，但没有本次扩展的通过结论。JSON明确区分全域 `selected=28 / completed=15 / pending=13` 与三片的局部完成状态；全域 `assessment_complete=false`、`independent_audit_complete=false`，仅已完成范围的相应标志为true。逐谱待办项标为 `pending-unexamined`，不标为本路保留或已完成。

已完成范围的输入类型逐父并集为707，按原分支带重为786，按联合叶带重为835。唯一零因子类型是source 64的删除索引139；其零坐标进入该因子的全部50个域类，使tail的原分支带重305增为联合叶带重354。这是完整域覆盖的必要重复，未形成新类型或额外父谱。

三份独审验证保存的11162次平方类决定，含217份正证书、10945份负证书；568个新增范数行形成566份Farkas证书和2份有理见证。Farkas中469份来自严格同号范数，其余条件由99次精确Phase I调用处理；有理见证中1份含非整数计数，2份均通过完整二乘二帧重建。本路保留域逐父并集与按保留叶带重均为16。本汇总仅核对这些冻结证据的哈希、身份、覆盖与集合，不重算平方类、LP或数学证书。

## Source 120的完整父谱排除

[配对容量障碍](spectral_number_field_pair_support_preflight.md) 及其独立理论、数值审计关闭source 120的唯一旧可行帧叶：norm class 0、field class 0、紧凑继承分支0、原支撑case 1、一维投影来源 `spectral_rank_one_odd.json` 的joint class 0。

完整普通删除加帧方程在允许类型 `[0,11,26,71,215,295]` 上唯一确定计数 `[14,29,9,4,3,0]`，因此类型71必须出现4次。固定三次数域坐标后，同类型两个不同坐标的加权三次投影项为12/5；13谱投影对角为1/18，11谱投影对角为1/10。13特征向量仍保留每个坐标各自的正负号。对Seidel元符号和两个13坐标的相对符号，11谱投影的正半定二阶条件只允许 `(s,tau)=(1,-1)`。

因此任意两个类型71坐标必须具有相反的13坐标符号；两个符号最多容纳两个这样的坐标，与必须出现4次矛盾。独审重新核对完整计数唯一性、全部15个实际类型对及36个局部符号情形，并确认这一叶覆盖整个尚未排除的source 120。这里没有假定同类型坐标的符号相同。

先前source 120跨因子正交条件的通过结果及source 146的单叶整数性矛盾保留为所需来源依赖，没有作为额外父谱排除计数。本容量证明不使用先前得到的零符号和。

## 去重、输入与重放

新排除 **`[29,45,56,64,98,99,106,116,120,128,189,231,281,1024]`** 全部属于最终B22的50个存留父谱，原始14项即为去重后的14项。二次域扩展唯一归属13父，配对容量唯一归属1父；未检查的13父不进入排除集。

输入快照继承B22的2113项固定输入与普通生产嵌入字节，绑定五十四份历史summary、本批26份最终新证据及跨因子来源的必要依赖。源编号为固定1718多项式列表的一基位置；谱键为完整原始降幂系数紧凑JSON字节的SHA-256。生产JSON保留写出时独审尚未完成的历史标志；本汇总依据随后冻结的独审结果。默认重放读取冻结快照，不跟随后续生产状态。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_exclusion_summary_quadratic_extension.py
```

| 顶层输入 | SHA-256 |
| --- | --- |
| `spectral_general_enum.json` | `6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e` |
| `spectral_exclusion_summary_quadratic.json` | `5f65bb6830f745428aeb7c10f32fc86efbff472b805c7a91a784b5e524c9cb52` |
| `spectral_exclusion_summary_quadratic_audit.json` | `e1120f35383e57e7f33b92cfe499882ea820ba2f1d39be2ed8b426227316af2b` |
| `spectral_exclusion_summary_quadratic_input.json` | `78bfbce1a3f84db585de979452d9a304195098f92fbac35fd5d4c5d8a7cb8507` |
| `spectral_quadratic_field_extension_audit.json` | `c077025c268a466e7c3a3a049b8bceb14b0b1e63cb0c1490f28caaee7b113747` |
| `spectral_quadratic_field_extension_next_audit.json` | `3d34e0b29bf5dfbed0ad1fb6546440d475766734adb3acff6a4fc3efab8fdb44` |
| `spectral_quadratic_field_extension_tail_audit.json` | `2cb140ac225b4c053e31750eb0cbc367a5f03dff7fcf03aeebf06bddbe612380` |
| `spectral_number_field_pair_support_preflight.json` | `1302c5eba091dd3ac9806ee9a07f291a9231d0e313663feb3f6cab05c6647221` |
| `spectral_number_field_pair_support_preflight_numeric_audit.json` | `75c077cde0cadcce2286c50e1846e16408c14778c3722b0c59de4ed329af0aa4` |

## 语义

普通删除仍有 `admissible_deletion_complete=true`、`deletion_complete=false`：1214个同余适用谱完成，504个同余排除谱没有删除deck。普通删除待办为0；本批另有13个二次域扩展父谱待办，这两个范围不可混同。

无简单整数根的10个存留中，source 256是唯一仅有高次简单因子的谱，其余9个含简单二次因子。条件K2/K3几何、source 676结构条件及后续B24证据不进入本批联合。

**矩阵存在性仍未解决。** 有理计数或投影帧的存留不能替代整数重数、共同符号和Seidel矩阵实现。`summary_complete`只表示本批已冻结证据的联合和范围核对完成，不表示28父的扩展全部完成。
