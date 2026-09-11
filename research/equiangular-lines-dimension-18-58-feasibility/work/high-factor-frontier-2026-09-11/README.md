# 单位余因子与高次因子前沿

[证明](proof.md)给出不假设整数谱的单位余因子投影约束，完整处理两个高次因子基础层的369项，保留63项。一般58存在性未决定；59优化保持pending。

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay.py --with-cpp
```

第一条重生成全部五、六次因子及两个高次层，不调用优化器。依赖NumPy、SymPy；首次安装可用同目录`pyproject.toml`和`uv run python replay.py`。第二条另需g++及Boost头文件，编译和运行独立C++枚举；计算不在GitHub进行。

`small-factor-library.json`是冻结的130个五次因子和30个六次因子，包含全部迹符号。`frontier.json`使用这些有序库的零起索引，字段及排除码在文件内定义；剩余记录排除码为0，表示没有被本轮两个定理排除，不表示可实现。

`verify_unit.py`只用标准库检查新引理的有限算术部分；无限的几何推理由`proof.md`承担。`enumerate_factor.py`负责完整Python导数树，数值仅提议区间，符号与完整性用精确运算核验。`factor_tree.cpp`提供独立树；有deferred时不得宣称完整，默认回放会拒绝这样的结果。`frontier.py`给两种补部组合算法。

辅助函数与实际小矩阵控制从兄弟目录`global-transfer-2026-09-11/`导入，源版本绑定于本轮输入记录。`verification.json`可重新生成；记录中的秒数不是未来工期或硬件保证。`frontier-status.json`明确所有尚未覆盖的大层，`bounded-attempts.json`保留中止试验，不将部分十一阶树输出计作完整列表。
