# 三维紧框架奇偶障碍：ID20 整谱闭合

[自足证明](proof.md)排除谱 `(-5)^40,7^3,9,11^6,13^8` 的全部参数与核心拓扑。只需投影 `72P7` 的整数格、判别式整除性和模四配对；不调用旧正交轴证明或循环标签搜索。

## 精确回放

```sh
uv run --no-project python replay.py
```

只需 Python 3.11 以上的标准库。默认回放不需要 NumPy、SymPy、求解器、任何旧枚举 JSON 或网络。输出 `verification.json`。不允许 `python -O`。

`verify_foundation.py` 以直接线性不等式与模四系数比较，独立重建全部四型；`verify_frame_parity.py` 核验所有有限算术，并验证三个满足偶数 C+D 的真实紧框架，避免将一切这样的框架都误判为不存在。通用无限格论由 `proof.md` 承担，不宣称形式化证明完成。

`prior-stage-audit.json` 记录本轮对上一轮附件基线的实际回放。那组完整输入仍不在远端；本次 ID20 定理完全不依赖它。`rank3-transfer-scan.json` 是另外五个低秩投影的有限适用性检查，未排除这些父谱；仅知道对角范数并不能推出矩阵可再整除。

58 为 `active`，59 优化保持 `pending`。
