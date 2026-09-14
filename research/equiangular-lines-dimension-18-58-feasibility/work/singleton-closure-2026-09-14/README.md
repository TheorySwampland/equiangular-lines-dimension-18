# 最小四例外分支：完整九点根回放

[完整证明](proof.md)完整排除全局最小例外数四的四单例外分支。结合既有最小(2,1,1)定理和初等形状／奇单位论证，整个最小四例外分支关闭。一般58仍OPEN，59优化pending。

从空输出目录重新生成全部九点根证明，并用独立算术核验：

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay.py --out <empty-output-directory>
```

只核验先前生成的证书，不运行生产器（路径使用前一条命令的输出）：

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python verify.py <generated-certificate.json.gz> --out <audit-output.json>
uv run --no-project python controls.py --certificate <generated-certificate.json.gz> --out <control-output.json>
uv run --no-project python frontier.py --out <frontier-output.json>
uv run --no-project python audit_frontier.py <frontier-output.json> --out <frontier-audit.json>
```

需要Python、NumPy、SymPy。运行环境版本在验收JSON中记录；缺依赖可用 `uv run --no-project --with numpy --with sympy python replay.py --out <empty-output-directory>`。本程序不使用优化器、C++或GitHub Actions；计算均本地执行。

`kernel.py`和`clique.py`复用前序marked-core附件的精确算术与证书骨架，本目录自足保存新回放实际使用的源码，不要求先应用任何旧附件补丁。`symmetry.py`验证真实带符号锚自同构；`producer.py`把例外柱唯一性接入顶点、边和联合补块。`audit_kernel.py`与`verify.py`以Fraction、Gray顺序、直接残量坐标和无界整数补块消元独立重建，不调用主生成器或DFS。

证书只证明明确标记的目标：58条、维数≤18、角余弦1/5、全局最小例外数四。最小(2,1,1)禁型是明确继承数学依赖，见 `provenance.json`；本次没有将其完整SDP回放冒充为重新执行。这项依赖不能被移除后继续接受本证书，也不能把本程序的例外柱唯一性用于最小二／三的分支。

最终根证明有1640个几何节点、580个平方类图；所有叶关闭。控制包含真实57线、120个带标记小图、600个PSD／秩实例及损坏拒绝。有限理论与程序未Lean形式化；两套算术共享同一数学原理，不称为两个独立理论。

`frontier.json`保留五种最小二／三锚根、无C12六元分支和八个一般秩四基；全部OPEN。谱表和稳定谱筛选ID没有在本轮重算或合并。没有从几何主分支关闭扣除任何全局父谱ID。

`evidence/verification.json`与`evidence/controls.json`是实际运行输出，不是数学输入。完整覆盖树和色类由根生成器写入输出目录的 `certificate.json.gz`。`evidence/reference.json`只保存原证明的内容哈希；重放先从根生成后才比较该哈希；任何限时、节点上限或整数守卫都必须留下OPEN并拒绝验收。本轮实际运行时间不是剩余全域的资源可行性证明。

## 本次归档复核

接续基线99b473c后，从九点根重新生成全部证明，随后比较得到同一证书内容哈希；前序附件证书也另行通过独立算术回放，1640节点、580图及全部位置对均重建。两次计算是分别执行的，见evidence/continuation-generation.json和evidence/continuation-audit.json。正式归档不要求下载前序附件：数学源码在本目录，默认从九点根重建证书。引用旧最小(2,1,1)定理的依赖不变。原二进制参考证书只作为会话附件保留，远端默认回放仅在计算结束后核对内容哈希。
