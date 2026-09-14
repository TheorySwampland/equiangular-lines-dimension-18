# 完整谱到真实共同矩阵

先读 [proof.md](proof.md)。58仍OPEN，59证明优化pending。

默认从一般根域重新生成464205项基础全表，再运行本文的全表投影筛选和完整谱型终局：

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --no-project python replay.py --out <empty-output-directory>
```

需要Python、NumPy、SymPy、g++及Boost头文件。上游完整谱代码在同单元的 `../exception-cover-2026-09-14/`，旧57构型控制使用未修改的 `../route-review-2026-09-12/` 三个文件。不联网、不用Actions、不能禁用assert。

仅重新检查一个已经冻结的全表：

```sh
uv run --no-project python replay.py --catalog <polynomials.json.gz> --out <empty-output-directory>
```

第二种模式显式记录跳过基础生成，不承担新的完整覆盖证明。全表字节必须匹配证明中的SHA256。

`projection_sieve.py`穷尽所有|R(a)|<=32的出现谱型并生成逐步整数证据；`audit_sieve.py`独立长除、行二次式、拒绝谱型的无界整数DP和Taylor解码核对全部全表ID。`unit_cycle.py`与`unit_terminal.py`从四类被强迫的周期核心生成全部位置并给着色；`audit_unit_terminal.py`改用循环差分的直接坐标，无逆矩阵、无平方差判边。`rejection_controls.py`拒绝六类损坏输入，独立终局另拒绝损坏色表。

上游及本轮verification是一次运行记录，默认回放不读其中的成功标记。生成的profile-certificates、相容图色表和survivor-ids均在指定输出目录。大型可再生成图和二进制不入库。正式终局覆盖整个(1,3,1)谱型；不是一般58不存在性，2052/1082的计数也不等于相对于所有旧证明的净新增。
