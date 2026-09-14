# 小模板的例外下降

58 active；59优化pending。先读[完整证明](proof.md)。六个12至15点模板各强迫一个例外数恰二的负五元核心，不限制环境维数；它们只在全局最小例外数至少三的分支中是禁型。一般58仍OPEN。

小定理与独立算术回放只需Python、SymPy及仓库已有的57线控制源码：

```sh
uv run --no-project --with sympy python replay.py --out <empty-directory>
```

已装SymPy时省略 `--with sympy`。不得将输出目录中的成功标记作为证明输入。数学输入只有 `templates.json`，两个实现分别枚举基符号及完整物理符号，重新求逆、检查核关系和投影范数。

可选全表应用需要g++及前序交付的三个原始输入。本目录不假装重新生成前序十点覆盖或重跑前序128个团终局：

```sh
uv run --no-project python replay.py --out <empty-directory> --cover <equiangular58-ten-group-cores.json.gz> --transport <equiangular58-core-transporter.txt.gz> --previous <equiangular58-conditional-graph-frontier.json>
```

仅使用 `--cover` 时只验证全表矩阵及新排除；同时给后两项才检查等距映射并输出含明确继承标签的联合前沿。输入均以解压或原始字节SHA256绑定。完整表的覆盖论证来自前序 `ten-group` 附件；本次会话材料包附带该证明和原输入，未把它们当作新发现。`catalogue.py` 会重新检查全部449216个残量PSD／秩；C++扫描只生成出现记录，验收逐项检查完整有符号Gram等距。

`evidence/verification.json`、`frontier.json` 和实际日志是执行输出，不是默认回放的数学输入。逐项新ID和出现输运可以由命令重新生成；完整原输入及本次输出随会话材料交付。`frontier.py` 不验证前序128份大图证书，其190个旧ID／98个代表保留为继承依赖。所有未命中和其他几何根继续OPEN。

运行秒数只描述本次硬件；不声称全域共同矩阵搜索资源可行。新代码在负责单元新增，旧源码、ENTRY、AGENTS和原59单元均不修改。
