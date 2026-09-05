# 六阶拉丁方分类

本批次只使用本地计算，没有联网查询研究文献。程序完整枚举了 9408 个六阶约化拉丁方，并将其精确分成 22 个 isotopy 类、12 个 paratopy 类。以下分类是继续验证所有拉丁方 36 线核心的有限归约，不是任意 59 线集合的分类。

## 等价关系

符号、行和列的指标均为 $0,\ldots,5$。约化拉丁方要求首行及首列均为 $0,1,\ldots,5$。Isotopy 允许分别置换行、列、符号；paratopy 还允许对三元组 $(i,j,S_{ij})$ 的三个角色作任意置换。

任意拉丁方都可约化，因此枚举约化方不会遗漏 isotopy 或 paratopy 类。所有约化方由回溯生成：首行、首列固定后，按顺序填写剩余 25 格，每一步尝试尚未出现在当前行、列的所有符号。递归没有基于经验的剪枝，也没有预设最终个数。

## 分类覆盖证明

给定拉丁方 $S$，选择一个旧行 $r$ 作为新首行，再任取列顺序 $c=(c_0,\ldots,c_5)$。符号重命名 $\sigma$ 被新首行唯一确定：

\[
\sigma(S_{r,c_j})=j.
\]

旧行 $i$ 的新行号再由新首列唯一确定为 $\sigma(S_{i,c_0})$。于是得到一个约化 isotope。枚举 $6\cdot6!=4320$ 种 $(r,c)$，恰覆盖 $S$ 的全部约化 isotopes。

完备性的理由是，任意约化 isotope 的旧首行及列顺序都在枚举中，而约化条件唯一决定其余两个置换。反之，每个枚举结果都由三个合法置换得到，确实属于原方的 isotopy 类。因此不同种子生成的轨道若不相交，便不可能同位。

生成程序从尚未分类的约化方中选字典序最小者，完整生成它的约化 isotopy 轨道，再删除这一轨道，直至没有剩余方阵。这样得到的 22 个轨道两两不交且覆盖所有 9408 个约化方。

随后对每个 isotopy 代表执行全部六个角色置换，约化后查找所在 isotopy 类，沿这些合法转移合并，得到 12 个 paratopy 类。角色置换将行、列、符号置换群共轭到自身，故这一操作覆盖完整的 paratopy 群，不依赖代表选择。

## 代表

[latin_classification_representative.json](latin_classification_representative.json) 中的 **class** 保存以下 12 个代表及其完整 $6\times6$ 数组。表中 $2\times2$ 子方数是额外校验指纹，不作为分类的充分判据。

| 类编号 | 约化方个数 | 所含 isotopy 类编号 | $2\times2$ 子方数 |
| --- | ---: | --- | ---: |
| 0 | 60 | 0 | 9 |
| 1 | 180 | 1 | 9 |
| 2 | 360 | 2, 16, 18 | 9 |
| 3 | 3240 | 3, 14, 17 | 5 |
| 4 | 20 | 4 | 27 |
| 5 | 540 | 5 | 19 |
| 6 | 1080 | 6, 8, 11 | 15 |
| 7 | 108 | 7, 12, 20 | 15 |
| 8 | 1080 | 9 | 11 |
| 9 | 1620 | 10, 13, 19 | 7 |
| 10 | 1080 | 15 | 4 |
| 11 | 40 | 21 | 0 |

这些编号由程序的字典序规则产生，仅在本证书内使用。已核验的循环方 $S_{ij}=i+j\bmod6$ 属于类 0；它的字典序最小代表为

\[
\begin{pmatrix}
0&1&2&3&4&5\\
1&0&3&2&5&4\\
2&3&4&5&0&1\\
3&2&5&4&1&0\\
4&5&0&1&2&3\\
5&4&1&0&3&2
\end{pmatrix}.
\]

完整的 [latin_classification_certificate.json](latin_classification_certificate.json) 包含全部 9408 个方的行优先 36 字符编码、每个方的两个类别编号、22 个 isotopy 代表以及每个代表的六个角色转移。按字典序将全部编码逐行连接并保留末尾换行，其 SHA-256 为

~~~text
796448ea622026214c4334a9e8df2e86e1b65230826ad989ce86312bda9c9787
~~~

## 独立复核

[latin_classification_audit.py](latin_classification_audit.py) 没有导入生成程序，使用两项不同实现复核证书。

* 按完整行排列回溯，独立枚举所有约化拉丁方，与逐格枚举的完整有序列表比较，结果完全相同。
* 对每个 paratopy 代表，直接枚举六个角色置换、一个首列选择和任意行顺序。首列确定符号重命名，首行再确定列顺序。这是生成程序所用首行与列顺序归一化的对偶实现。每个代表最多执行 $6\cdot6\cdot6!=25920$ 次转换。

第二项直接构造每个完整 paratopy 轨道，未使用 22 个 isotopy 类之间的角色转移。复核结果显示，每个直接轨道都与证书中的类别成员集合相同，12 个轨道两两不交且并集恰为全部 9408 个约化方。结果保存在 [latin_classification_audit.json](latin_classification_audit.json)。

## 对线构造的作用

拉丁方核心的线代表为 $\sqrt2(a_i,a_j,a_{S_{ij}})$，其中 $a_i=\mathbf1/6-e_i$。行、列、符号置换分别对应三个 $A_5$ 分量内部的坐标置换，角色互换对应三个分量互换，都是正交变换。因此同一 paratopy 类的 36 线核心具有等价的扩展问题。后续只需处理这 12 个代表，无需对 9408 个约化方逐个遍历扩展符号。

这一归约只覆盖包含某个完整拉丁方 36 线核心的集合。若试图据此证明任意 59 线不存在，还需要另行证明所有候选 59 线都包含这类核心，或处理不含核心的情形。

## 复现

从仓库根目录顺序运行以下命令；两程序都只用 Python 标准库，单进程执行。

~~~sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/latin_classification_enum.py
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project research/equiangular-lines-dimension-18/work/latin_classification_audit.py
~~~
