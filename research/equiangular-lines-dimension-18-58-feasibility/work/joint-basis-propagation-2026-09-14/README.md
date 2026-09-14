# 必选小团与十五线条件禁型

先读 [proof.md](proof.md)。58 active；59优化 pending。结论仅适用于所述最小四单例外分支中的明确K15模板，不是一般58不存在性。

从本目录运行：

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run python replay.py --out run
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run python audit.py --directory run
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run python controls.py --directory run
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run python interface_control.py --out run/interface.json
```

依赖Python≥3.11、NumPy、SymPy及g++。默认重新生成全部核心、位置图和终局，不读取已发布摘要或色表证明关闭；audit独立重建并审计新生成的proof-tree.json.gz。任何资源守卫、错误或未完成状态拒绝验收。软件版本和本机秒数是执行记录，不是全域资源承诺。

只复用本研究单元内已经入库且未修改的route-review-2026-09-12/{exact,completion,construction}.py，以及pillar-kernel-2026-09-12/decision.cpp。旧C++源码的Git blob SHA运行时核对，全部冻结依赖SHA见evidence/source.json。新证明不依赖会话里的大谱附件或旧探索缓存。

geometry.py提供真实Gram与联合三线完整覆盖；quota_terminal.py执行可审计的小团配额传播、着色与精确搜索；replay.py组织完整条件证明；audit.py使用另一份有理求逆、Gray签名、残量判边和小团审计；controls.py包含阳性与损坏拒绝；interface_control.py重建此前OPEN的1416点图及其到K15的实际包含关系。

evidence保存本轮实际摘要、独立审计和来源；默认回放不以其中成功标记为输入。完整生成证据树随材料包提供，也可从源码重新生成；编译二进制和位置图缓存不提交。frontier.json区分已闭模板和全局未闭分支。
