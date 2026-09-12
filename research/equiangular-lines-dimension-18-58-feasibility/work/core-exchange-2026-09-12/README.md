# 负五元核心的例外下降

[证明](proof.md)给出普遍五到四例外下降；[阶段报告](../../output/58-core-exchange.md)区分新结果、旧附件同步和未解范围。58 active；59优化 pending。

默认核验仅用标准库，不调用优化器：

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay.py
```

显式加上独立坐标审计及旧五元强迫／柱耦合的回放：

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay.py --audit --with-dependencies
```

独立审计需SymPy；旧柱耦合审计还需NumPy。`pyproject.toml`记录依赖，可用`uv run python replay.py --audit --with-dependencies`建立环境。本轮验收在已有依赖的环境用`--no-project`执行。

`verify.py`从整数十点Gram生成五算子Gram，再检查恒等式、全部主点签名和核心交换；`audit.py`改用正定加权有理坐标直接形成算子，并独立检查四例外的限定标量见证、无序柱数。

`scalar-controls.json`的两份向量只通过明确列出的标量条件，不是完整58线系或完整PSD模型见证。默认成功不意味着独立审计或旧阶段回放也执行过，输出中分别记录。

`pillar-coupling-2026-09-12`是此前附件的原字节同步，`pillar-synthesis-2026-09-12`是读取的远端并行结果，两者各自保留。组合得到2522个无序必要大小向量，不是2522个矩阵。其完整生成不读取大谱账本。

执行摘要与失败记录见`execution-record.json`。探索程序、数值日志和中途不通过见证在会话材料包的`exploration/`中保留；它们不承担最终证明。
