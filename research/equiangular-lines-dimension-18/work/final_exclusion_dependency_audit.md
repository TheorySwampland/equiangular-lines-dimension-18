# 最终排除的依赖审查

**最终审查：PASS。** 数学依赖链、完整枚举的本轮独立静态复审及最终 B30 联合门槛均已通过。source 38 新主稿与两份独立全文手审已经接受，完整九文件核心组和最终元数据均已实际冻结。全部 1718 项均已排除，故不存在所需的 59 条等角线。

本审查只使用本单元的证明、源码及已冻结证书，未联网研究，未运行数学程序、旧枚举、旧数值审计或搜索。最初审阅的[结果页](../output/result.md)记录 B29 的历史状态；该页的结论文字不是以下任何数学推论的前提。本稿只新增此文件，不修改 ENTRY、原始源、旧证明或 canonical 输出。

## 任意线系进入谱域

[独立谱归约](independent-spectral.md) 从任意 59 条不同直线及其单位向量出发。共同角余弦满足 \(0<\alpha<1\)，且 \(G=I+\alpha S\) 的秩至多 18。特征值 \(-1/\alpha\) 的重数至少 41；整系数特征多项式的不可约因子若次数至少二，会占据至少 82 次，故 \(1/\alpha=k\) 是整数。模二特征多项式 \(x(x+1)^{58}\) 使 k 为奇数，而迹秩界给出 \(41k^2\le1044\)。因此只有 \(k=3,5\)。负三团或负四团的三类正交投影证明在维数 18 给出共同角 \(1/3\) 时至多 34 条，故本问题必为 \(\alpha=1/5\)。

对 \(H=S+5I\)，有 \(\operatorname{tr}H=295\)、\(\operatorname{tr}H^2=4897\)，所以

\[
18\ge\operatorname{rank}H\ge\frac{1475}{83}>17.
\]

秩因而恰为 18，\(-5\) 的重数恰为 41；初始向量张成低于 18 维的可能性已在这里排除。余因子 \(q\in\mathbb Z[x]\) 的次数为 18，根和、平方和分别为 205、2397。它们全部为实根，且矩界使每根严格为正；没有假设这些根是整数。

奇元素主子式整除性适用于 \(S-11I\)，除去全部偶整数根 \(-16\) 后仍成立。若 \(q(11)\ne0\)，则 \(\left|\prod(\lambda_i-11)\right|\ge2^{17}\)，与平方和 65 的 AM–GM 界矛盾。因此

\[
F(t)=\frac{q(2t+11)}{2^{17}t}
=2t^{17}-7t^{16}-4t^{15}+\cdots\in\mathbb Z[t].
\]

这个变换可逆：\(q(x)=2^{16}(x-11)F((x-11)/2)\)。任何真实矩阵都有一个唯一的规范 F 系数键。

11 重数至少五的加强也有独立依赖链：[低重数证明](spectral-low-multiplicity.md) 与旧独审关闭零根重数 \(z\le2\)；[奇偶因子界](spectral_parity_factor_bound.md) 对 \(z=3\) 给出剩余次数 \(D\le6\)，联合已完成的低次分块枚举，得到唯一多项式 \(t^3(t+1)^4(t-1)^8(2t^2+t-4)\)，再由[九项删除证书](spectral-general-deletion.md)排除。早期文稿的局部编号 6 应按这个多项式匹配，不能当作最终 source 6。最终 1718 域的初始构造覆盖所有 z，并不以这项后来的重数加强为前提，所以不存在利用下游排除来证明自身枚举范围的循环。

## 完整一般枚举

[一般枚举证明](spectral-general-enumeration.md)、[枚举独审](spectral-enumeration-audit.md)、[因子界独审](spectral-factor-audit.md)、[区间取整证明](spectral-interval-bound.md) 和 [mod 4 证明](spectral_mod4.md) 是本层的证明输入。F 的全实根条件允许非整数根、可约因子和重复根；完整抽取 \(0,1,-1\) 后，剩余因子的三个整数评价均非零。一般因子界及其加强给出剩余次数至多 11，不要求根系或谱先为整数。

377 个参数块是原 \(D\le13\) 界所列的完整块表；\(D=12,13\) 的空块保留原索引，并由后续必要评价界排空。导数递归枚举全部整数系数前缀：相邻归一化层满足 \(P'_{d+1}=(d+1)P_d\)，临界值的交替弱符号条件包含重根边界；只有经过证明的必要矩、评价和同余条件才可剪枝。区间端点只有在两端的向上或向下整数取整一致时才可直接决定，否则转入精确代数数比较。完整 mod 4 范数条件来自 59 阶一般行列式与 Pfaffian 论证；两个 Euler 比特来自每个 59 阶 Seidel switching 类的 Euler 图代表，不限定某一选定图。

最终 [1718 项源](spectral_general_enum.json) 的 SHA-256 为 `6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e`。完整性必须联合使用全部块、递归覆盖和冻结空前沿；[候选独立核验](spectral_general_validation.json) 的有理 Sturm、同余、唯一性和分块复核只证明保存项合法，不能单独代替无遗漏证明。最终源包含 17 个整数谱及 1701 个非整数谱；较弱历史域的 28 个整数谱不是另一个尚未覆盖的分支。

本轮独立静态复审及两个专门子审均通过。已核对 [最终 producer](spectral_general_factor_enum.py) 第 343 行仅以 `complete = not frontier` 决定完成，第 245 行只有完成时才选择正式结果文件；未完成的保存保留 frontier，键在正式完成文件中按设计省略。周期保存发生在完整节点边界；处理中断时保留上一完整边界，不保存已经弹出而未处理完的节点。历史 2340 秒快照虽已有 1718 项，frontier 仍非空，所以不能据候选数宣布完成。最终非空块 372 及四个空模式占位块 373–376 都已离开前沿。

旧枚举独审绑定较早代码，最终绑定还需 [区间验证记录](spectral_interlacing_validation.json)：它保存 producer SHA-256 `3ed7574a2c4f0c7780fae0de1ce4197a9be98dfe9c5c5d8b12a7724967f966b8` 与[区间模块](spectral_interlacing_interval.py) SHA-256 `a14a285b4a46ba8c5616abb303ad63eb0eea8f2c324ebac0f5b677017115cb56`，本轮独立重哈希吻合。这份记录的 5000 节点对照只作补充核查；无遗漏仍来自已逐行审阅的精确边界和遍历不变量。

## 全部父谱的证据联合

已冻结 [B29 主记录](spectral_exclusion_summary_final_integer.json) 与[独立审计](spectral_exclusion_summary_final_integer_audit.json) 分别绑定 SHA-256 `e8624718aa280f931fe20691d4a40d624639d802d3bba529cd4a1a5f4bd4b741`、`f85cbdbcc9e7f18b136d917d7af6d1ed4d90bccb63f7fe613442aca3fc698d9f`。它们按完整 F 系数键覆盖全部 1718 项，已排除 1717 项，唯一余项为 source 38。[证明索引](spectral_exclusion_summary_final_integer.md) 逐谱继承普通删除、同余、平方类、投影、数域与后续手证的完整证据。

这里依赖的是各层已独立核验的有限证书及完整分支范围，不是把 `excluded` 布尔值视作数学证明。Farkas 证书在完整允许列上非负、在目标上严格为负；平方类细分必须覆盖所有实际可能类并保留零对角；父谱排除须关闭每个继承分支。后续手证的允许域不能替换成某份有理见证的非零支撑。联合器按规范系数键去重，并继承旧输入的固定字节及独审身份。

普通删除的 `deletion_complete=false` 与上述全域覆盖不冲突：504 项已由更前面的无条件同余排除，其删除列表无须再枚举；剩余 1214 项的 `admissible_deletion_complete=true` 才是需要满足的门槛。完成某个核验程序、完成可用删除范围和证明全部父谱不存在是三件不同的事。

## 最后 source 38 的完整覆盖

已直接读取其原 ordinary 与 general 秩一范围和旧独审。原 ordinary 有 186 种删除类型；三个简单根为 \((10,7,15)\)。旧平方类覆盖有 11 个保存的联合类，其中九个有 Farkas 证书；另外 21 个笛卡儿分支因必有零投影迹而省略，62 个算术类排除亦有旧独审。仅 joint 0、7 保留，完整允许域分别为

\[
I_0=(0,3,14,25,28,41,42,74,87,98,105,154,169),
\]

\[
I_7=(3,5,28,41,43,101,154).
\]

完整闭合只需以下九份已冻结核心文稿。

| 范围 | 证明及独审 | 终端 |
| --- | --- | --- |
| joint 0 的完整十三型 | [主稿](spectral_integer_source38_branch0_hand.md)、[独审](spectral_integer_source38_branch0_hand_audit.md) | 五个类型的整数多项式行与共同特征向量正交矛盾，再与罕见类型总数三冲突 |
| joint 7 的完整七型 | [基础](spectral_integer_source38_hand.md)、[基础独审](spectral_integer_source38_hand_audit.md) | 计数为 \((18+f,24,0,2-f,12-f,f,3)\)，\(f=0,1,2\)；实际投影排除 \(f=1\) |
| joint 7、\(f=2\) | [主稿](spectral_integer_source38_f2_hand.md)、[独审](spectral_integer_source38_f2_hand_audit.md) | 全部 E 分布、四点诱导图及终端配对均被关闭 |
| joint 7、\(f=0\) | [新主稿](spectral_integer_source38_f0_root_closure.md)、[全文独审](spectral_integer_source38_f0_root_closure_audit.md)、[独立复审](spectral_integer_source38_f0_root_closure_independent_audit.md) | 整数 Gram \(R=18P_{13}+48P_7\)，B 根重数至多四；实际 B 根格的所有秩至多七及其正交余量均矛盾 |

新 f0 主稿及两份全文独审的 SHA-256 分别为 `c6dc7e5fb47bb9ec31c527b32519d0384b272a06a2c41a0537e3e75f7849a31e`、`2c0fd659d8a50c4375d9d11c2f13acabafac01bd648270ab7acdd119a017a4d0`、`5e03dd4a6a327a6c718eb0f7b427defc34cfb952ebde3b4fdfbd643926104d29`，本轮已核对。新证明允许重复 B 根、非满秩根格及 E 的非零正交余量；ADE 对偶的小范数列表与可约型预算在主稿和两个独审中逐项给出。

该核心链不使用旧 f0 的六 E 子情形、整数 11 投影模型、负六团不存在或仿射格根系满秩。基础文稿后半的格根探索不是最后 f0 证明的前提。较弱条件下仍存留的有理见证与投影模型，也不与更强条件的最终矛盾冲突。

## 无循环性与最终联合

source 334 是唯一需要特别区分的 60 阶引用。其[强制加边证明](spectral_quadratic_field_no_integer_preflight_source334.md) 从实际 59 阶矩阵构造出谱为 \((-5)^{42},11^{15},15^3\) 的 60 阶 Seidel 矩阵；所调用的[正则化](regularization.md)、[四圈匹配矛盾](regularization-cycle.md)及[两个](regularization-audit.md)[独审](regularization-support-audit.md)只假设这个明确的 60 谱。本轮已全文逐式复核这条条件证明，它不需要 59 项筛选、source 334 或最后 59 不存在结论。因此没有 59 与 60 排除互相依赖的循环，也不需要把完整旧 \(N(18)\le59\) 上界作为最后一步的前提。

最终 [B30 联合说明](spectral_exclusion_summary_complete.md)、[逐谱记录](spectral_exclusion_summary_complete.json)及[独立元数据审计](spectral_exclusion_summary_complete_audit.json)已实际生成，唯一的独审运行正常退出并通过。它们绑定全部 2557 项输入和 96 份历史汇总，完整继承 1718 个规范 F 键，合并 B29 的 1717 个排除与 source 38，所得排除数为 1718、余项为零。source 38 的[完整清单](spectral_integer_source38_closure_manifest.json)另绑定九份核心文稿、全部原始类型与旧联合类；该清单 SHA-256 为 `09a039673fb1f9fa723fee28a711c68e1b269f708eeae48350cd0cc3d70c816d`。

本轮已只读核对这些实际字节、原始类型域及最终逐谱状态，并静态审阅独审的 `baseline`、`check_union` 与 `run`：它从冻结源重建每个系数键，比较全部候选行，确认旧排除与新 source 38 互斥并覆盖整个源，而不是仅比较两个总数。关键最终绑定如下。

| 文件 | SHA-256 |
| --- | --- |
| [B30 逐谱记录](spectral_exclusion_summary_complete.json) | `b376d9b630862c9e36259a5655a38ebe16e0902bd2d9b75c16a944ede7c395d0` |
| [B30 输入快照](spectral_exclusion_summary_complete_input.json) | `8f86b7eff197dc121680e36b69256da6db2c2df0572707ef4f51b4465e4061d2` |
| [B30 独审程序](spectral_exclusion_summary_complete_audit.py) | `c016709997ea4e1df9ad3cd2aa391360b79024bdb02173d20dcb38d7f2c572d6` |
| [B30 独审记录](spectral_exclusion_summary_complete_audit.json) | `a9dac79281b52cce0625860e13ad0bacc1b027035a112c6b3cedd0fc9dc98cc2` |

本轮也已独立全文审阅[整合定理稿](../output/nonexistence.md)，确认其明确区分原始 1718 项较大必要域与后来的 11 重数加强，并保留 58 条存在性未定的结论范围。该稿和本审查是证明导航与最终依赖审阅，不是 B30 的输入前提，因此没有汇总与审查相互证明的循环。

最终逻辑结论为

\[
\text{59 条线于 }\mathbb R^{18}
\Longrightarrow\text{完整 1718 谱域中的一项}
\Longrightarrow\bot.
\]

不存在 59 条线便直接推出 \(N(18)\le58\)：任何更多条的等角线系都会包含 59 条子系。已有 57 条构造若一并引用，只给出 \(57\le N(18)\le58\)，本任务不决定 58 条是否存在，也不推出 \(N(18)=57\)。
