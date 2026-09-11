# Independent audit of the \(N(18)\le 59\) upper bound

This note checks the argument in the designated source
[arXivJV.tex](../input/arxiv-2206.04267v2/source/arXivJV.tex) and records an exact local reconstruction of its final finite computation. I read only this research unit's ENTRY.md, input/README.md, and the 2206.04267v2 source. The compressed source has SHA-256 13be0006e252e1635b287c291990b315b8ec3d436ceba9ece489285bfe7d03e7; the expanded TeX has SHA-256 169f3f3f4f7e9dbf24b5a4f4eb05bc7be8d1c24726399532ddeb9ef55d54cd52.

## What must be ruled out

For \(n>d\) equiangular lines, unit representatives have Gram matrix \(G\) with off-diagonal entries \(\pm\alpha\), and the Seidel matrix is \(S=(G-I)/\alpha\) (source lines 99--102). Thus 60 lines in \(\mathbb R^{18}\) would give a \(60\times60\) Seidel matrix. It is enough to exclude 60: a system with at least 60 lines contains a 60-line subsystem, and \(N(18)\) is integral.

The source's candidate theorem (lines 149--193) is the exhaustive hinge. It gives
\[
\operatorname{Char}_S(x)=(x+5)^{42}(x-11)^6\phi(x),
\]
where \(\phi\) is monic, integral, degree 12, totally real, and has all roots greater than \(-5\). Newton identities applied to \(\operatorname{tr}S=0\) and \(\operatorname{tr}S^2=60\cdot59=3540\) give \(b_0=1,b_1=-144,b_2=9486\) for \(\phi(x)=\sum b_t x^{12-t}\). The shifted polynomial \(\phi(x-1)\) has leading coefficients \(1,-156,11136\) and must satisfy the stated type-2 divisibility condition. The cited polynomial-enumeration algorithm then returns exactly 44 candidates: 39 in the appendix table, the following four, and one final survivor:
\[
\begin{aligned}
&(x+5)^{42}(x-9)^3(x-11)^6(x-13)^9,\\
&(x+5)^{42}(x-11)^{14}(x-13)^3(x-17),\\
&(x+5)^{42}(x-9)^2(x-11)^9(x-13)^6(x-15),\\
&(x+5)^{42}(x-11)^{10}(x-13)^6(x^2-22x+109),\\
&(x+5)^{42}(x-11)^{15}(x-15)^3.
\end{aligned}
\]
The count is \(39+4+1=44\).

## Elimination of the first 43 candidates

The source defines interlacing characteristic polynomials and the necessary configuration equation
\[
\sum_{\mathfrak f\in\operatorname{Deck}(p)}n_{\mathfrak f}\mathfrak f(x)=p'(x),
\]
with nonnegative integer \(n_{\mathfrak f}\) (lines 226--267). Its Farkas certificate criterion (Corollary infeasibility, lines 287--298) proves nonexistence when a displayed coefficient vector has the required signs. Every one of the 39 appendix candidates is accompanied by such a tuple (lines 1376--1552); hence the source's 39-way exclusion is mechanically checkable once the omitted Deck/coefficient matrices are regenerated.

For the four separately displayed candidates, the source gives these contradictions:

1. For \(p=(x+5)^{42}(x-9)^3(x-11)^6(x-13)^9\), the Deck has two members and the unique configuration is \((28,32)\) (lines 338--344). The extraction lemma gives a principal \(32\times32\) submatrix \(T\) with eigenvalue 11 of multiplicity at least 6; Cauchy interlacing gives eigenvalue \(-5\) of multiplicity at least 14. Since \(\operatorname{tr}(T^2)=32\cdot31=992\), but the forced eigenvalues contribute \(14\cdot25+6\cdot121=1076\), this is impossible (lines 344--348).
2. For \(p=(x+5)^{42}(x-11)^{14}(x-13)^3(x-17)\), the second Deck member is excluded by its Farkas certificate. The remaining unique configuration is \((33,0,27)\), and extraction gives a \(27\times27\) principal submatrix with eigenvalue 13 of multiplicity at least 3 and \(-5\) of multiplicity at least 9. Here \(27\cdot26=702<9\cdot25+3\cdot169=732\), again contradicting \(\operatorname{tr}(T^2)\) (lines 350--375).
3. For \(p=(x+5)^{42}(x-9)^2(x-11)^9(x-13)^6(x-15)\), the first Deck polynomial is warranted by (45911387, 0, 0, 10146, 0), so it must occur as a principal deletion polynomial. The same polynomial has the displayed infeasibility tuple (1132367732240930, 0, 0, 71075114863, 6707563763, 649903361, 64522780, 6545789), a contradiction (lines 408--435).
4. For \(p=(x+5)^{42}(x-11)^{10}(x-13)^6(x^2-22x+109)\), the first Deck polynomial is warranted by (16485427, 0, 0, 0, -1859). Compatibility leaves only \(f_1,f_3,f_8\), and the coefficient equation has the unique solution
\[
(n_{f_1},n_{f_3},n_{f_8})=(207/4,6,9/4),
\]
which is not integral, contradicting the configuration lemma (lines 492--522).

The source therefore reduces the problem to \(p_S(x)=(x+5)^{42}(x-11)^{15}(x-15)^3\). The cited switching result identifies this case with a regular graph \(\Gamma\) whose adjacency matrix \(A\) has spectrum \(\{22^1,2^{42},(-6)^{15},(-8)^2\}\) (source lines 568--575).

## Structure forced on the putative graph

Set \(M=3A^2+12A-36I-28J\). Using the displayed spectrum, the source states that \(M\succeq0\), has diagonal 2, and has off-diagonal entries in \(\{-1,2\}\), because \(A^2+4A\) is integral (lines 580--585). In fact the spectrum gives \(\operatorname{rank}M=2\); the resulting 3-by-3 minor argument shows that \(i\sim j\iff M_{ij}=2\) is transitive. Then \(MJ=0\) forces three equivalence classes of size 20. In block form,
\[
M=\begin{bmatrix}2&-1&-1\\-1&2&-1\\-1&-1&2\end{bmatrix}\otimes J_{20},
\qquad A^2+4A-12I=9J+I_3\otimes J_{20}.
\]
Combining this with \((A+8I)(A+6I)(A-2I)=280J\) gives an equitable partition with quotient \(Q=\begin{bmatrix}2&10&10\\10&2&10\\10&10&2\end{bmatrix}\). Therefore each class induces a disjoint union of cycles, and every vertex outside a class has exactly 10 neighbors in it (lines 636--704).

## Jacobi determinant condition and the \(5C_4\) classes

Jacobi's complementary-minor identity is
\[
\det(xI-A[\overline{\mathcal T}])=\det(xI-A)\det((xI-A)^{-1}[\mathcal T]).
\]
The source derives the resolvent (Proposition cinv, lines 737--774)
\[
(xI-A)^{-1}=
\frac{(x-22)(x+8)(A+(x+4)I)+(9x+82)J+(x-22)I_3\otimes J_{20}}
{(x-22)(x-2)(x+6)(x+8)}.
\]
Since every induced-subgraph characteristic polynomial is integral, Jacobi yields the determinant divisibility condition in Corollary decaen (lines 779--799). Applied to a class, the matrix determinant lemma shows that the class has at least five cycle components (lines 807--826). Applying the same condition to a class plus an outside vertex and evaluating at \(x=-6\) gives
\[
0=5-\sum_i\frac{(\mathbf1^T\mathbf u[\mathcal C_i])^2}{|\mathcal C_i|}.
\]
Cauchy--Schwarz and \(\mathbf1^T\mathbf u=10\) force equality and hence \(\mathbf1^T\mathbf u[\mathcal C_i]=|\mathcal C_i|/2\). These are integers, so every cycle is even. At least five even cycles on 20 vertices means exactly five 4-cycles: every class is \(5C_4\) (lines 828--932).

## Exact neighborhood constraints

The second Schur/Jacobi condition (Lemma decaenBlock, lines 941--982) gives, for an outside vertex \(u\) and its \(0/1\) incidence vector on a class \(T=5C_4\),
\[
\mathbf u^T\mathbf u=10,\qquad \mathbf u^TA[T]\mathbf u=6,\qquad \mathbf u^TA[T]^2\mathbf u=28.
\]
Writing \(T\) as five 4-cycles, these moments imply exactly two selected vertices per cycle; the \(A\)-moment says three cycles contribute an adjacent pair and two cycles contribute opposite vertices. Hence \(\Gamma[N(u)\cap T]=3K_2+4K_1\), with \(\binom52 2^2 4^3=2560\) possible neighborhoods (lines 1133--1155).

For two nonadjacent vertices \(u,v\) in another class, the determinant condition gives
\[
\begin{aligned}
384\alpha^2+132\beta^2+624\alpha\beta-12000\alpha-6240\beta+68400&=0,\\
32\alpha^2-16\beta^2-56\alpha\beta+560\alpha+680\beta-6000&=0,
\end{aligned}
\]
where \(\alpha=\mathbf u^T\mathbf v\) and \(\beta=\mathbf u^TA[T]\mathbf v\). An explicit elimination check factors the combinations as
\[
E_1-12E_2=36(4\alpha+\beta-30)(9\beta-130),
\qquad
E_1+21E_2=12(4\alpha+\beta-30)(22\alpha-17\beta+160).
\]
Because \(\alpha,\beta\in\mathbb Z\), the branch \(9\beta-130=0\) is impossible; hence \(\beta+4\alpha=30\). Directly from the five-cycle description, \(\beta\in\{6,8,10,12,14\}\); combining this with \(\alpha\in\mathbb Z\) and \(\beta+4\alpha=30\) removes 8 and 12, leaving \(\beta\in\{6,10,14\}\) and therefore \((\alpha,\beta)\in\{(4,14),(5,10),(6,6)\}\).

## Independent reconstruction of the final finite obstruction

Fix a canonical \(5C_4\) on vertices \(0,\ldots,19\), with cycle \(b\) on \(4b,4b+1,4b+2,4b+3\). Choose \(u\) to select opposite vertices on cycles 0 and 1 and an adjacent pair on cycles 2, 3, and 4. Enumerate all 10-subsets \(K\subseteq T\) and retain exactly those whose characteristic vector \(v\) satisfies
\[
v^Tv=10,\quad v^TAv=6,\quad v^TA^2v=28,\quad
(u^Tv,u^TAv)\in\{(4,14),(5,10),(6,6)\}.
\]
The enumeration (integer bit masks; no floating point and no external package) gives:

* \(|\mathfrak B_u|=454\);
* type counts 15 for \((4,14)\), 424 for \((5,10)\), and 15 for \((6,6)\);
* 18,540 edges in \(G_u\);
* edge-type counts 1,614, 15,312, 1,614, respectively;
* vertex degrees between 36 and 420.

An exact branch-and-bound maximum-clique search with greedy coloring bounds visited 28,366 search nodes and returned \(\omega(G_u)=7\). This reproduces the source's reported 454 vertices and clique number 7 (lines 1213--1242), independently of Magma/Mathematica.

The other equivalence class is \(5C_4\), which contains an independent set of 10 vertices (two opposite vertices from each cycle). Choosing such a set containing \(u\), Lemma 22 says that the nine remaining incidence vectors form a 9-clique in \(G_u\), forcing \(\omega(G_u)\ge9\), contradicting the exact computation \(\omega(G_u)=7\). Therefore \(\Gamma\) cannot exist, and consequently the last Seidel polynomial cannot occur.

## Verdict and remaining provenance caveats

The logical implication established by the source and the local reconstruction is
\[
60\text{ equiangular lines in }\mathbb R^{18}
\Longrightarrow \text{one of 44 Seidel polynomials}
\Longrightarrow \text{contradiction}.
\]
Hence the audited conclusion is \(N(18)\le59\).

The final 454-vertex/clique computation has been independently reproduced here. The remaining non-local provenance dependencies are the source's cited Seidel-to-regular-graph switching equivalence, the type-2 polynomial enumeration, and the 39 Farkas-certificate Deck computations: the designated input prints their outputs and tuples but not all intermediate matrices or enumeration logs. This note therefore distinguishes a verified arithmetic/local computation from those cited computational certificates; it does not claim a new self-contained proof of every external lemma.
