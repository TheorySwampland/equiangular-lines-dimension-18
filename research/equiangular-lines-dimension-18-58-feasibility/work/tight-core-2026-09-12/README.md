# 36线紧核心的完整十八维扩展

主报告：[58-tight-core.md](../../output/58-tight-core.md)。[自足证明](proof.md)区分一般三元格归约与两个明确核心的条件性上界。58 active，59优化pending；一般58仍未解决。

默认完整回放：

```sh
uv run python replay.py
```

只用 Python 标准库，重新生成两个核心的全部32768个签名、52个三元格及69个完整团判定。生成`verification.json`。复用同单元的`dimension-transfer-2026-09-12/transfer.py`和`route-review-2026-09-12/`中的`construction.py`、`exact.py`、`completion.py`；不使用旧谱表。

独立算术与C++实现审计：

```sh
uv run --extra audit python audit.py
```

需要本机`g++`。审计重新生成全部数据，通过直接内积逐位比较69张图，再调用另一份C++搜索；生成`independent-audit.json`。该选项不依赖网络上的数学服务，不使用GitHub Actions。两搜索程序采用相同数学着色界。

`symmetry.json`只是候选等距变换；默认回放先检查全部投影Gram元素和格Gram，再使用这些变换合并锚配置。没有假设其生成了完整自同构群。

直接大图的有限探索记录在交付包中；超时从未作为排除。最终证明包含50张全图、12张模三分块图和7张锚图的完整检查。所有混合投影位置均保留。

本目录只完成两个指定36核心的条件上界，不是一般58不存在性证书，也不是全部36线紧框架分类。

仓库内`verification-summary.json`与`audit-summary.json`是精简发布摘要。完整逐图输出由上述命令从头生成，并包含于交付包；不把摘要作为数学输入。
