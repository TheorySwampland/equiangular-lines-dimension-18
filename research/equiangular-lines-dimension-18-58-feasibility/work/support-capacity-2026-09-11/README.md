# 支撑容量阶段的精确回放

本目录恢复此前附件中的支撑容量研究。当前合并状态见 [STATUS.md](../../STATUS.md)。发布基线 `c4e31cd7baea674302f2038c7406d395a27e03e0` 已排除 ID4、ID18 并恢复 ID20；本目录补入的 ID3 不与这些结果重复计数。

## 回放

```sh
uv run --no-project python replay.py
```

只需 Python 标准库；不访问网络，不调用优化器，不运行 GitHub Actions。程序先核对全部归档部件、组合档案及三个原始输入的 SHA-256，再在内存中读取原始 JSON，不向文件系统解包。

* `verify_short.py` 自行重建 ID3、ID4、ID18 的 301 个删除系数盒点。它证明 ID3、ID18 完整排除，以及 ID4 的 k=0 必要条件；ID4 的完整排除另见 [dyadic-frame 证明](../dyadic-frame-2026-09-11/proof.md)。
* `verify_occupancy.py` 检查历史阶段全部 109 个分支的覆盖、39 份排除证书和 70 份有理见证。数学检查部分保留原代码，仅将输入读取改为可审计的压缩归档。70 个存留只指该阶段线性条件的有理可行性。
* `controls.py` 用实际向量坐标检查 238 个矩阵投影恒等式和 1326 个子集压缩不等式。

## 输入与状态口径

`replay-input.tar.xz.part0` 至 `part3` 是同一压缩档案的四个连续片段。`archive-manifest.json` 记录它们的大小和哈希；`input-manifest.json` 记录解码后三个完整字节流。输入包含全部父谱类型、旧整数分支和支撑容量证书，未截成只保留成功个案的子表。

`proof.md` 与 [阶段报告](../../output/58-support-capacity.md) 保留附件研究时的论证和历史计数。其“21 个存留”“ID4 未排除”只描述当时范围；合并远端 ID4 的完整排除后，当前共八项排除、二十项整数父谱存留。一般非整数谱仍未完整覆盖。

`verification.json` 将本目录实际执行的检查与继承的远端证明链分开。脚本只对合并账目作集合去重，不声称重新证明远端 dyadic-frame 的全部结论。

大体积发现日志、优化器中间输出及旧累积补丁仍保存在原会话材料包中，没有重复上传到本目录。仓库内上述数学回放不依赖这些日志。源文件身份与发布范围见 `publication-audit.json` 及 [来源记录](../../input/58-support-capacity-source.md)。
