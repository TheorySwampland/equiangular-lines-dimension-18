# Four-core frame count bound

This note concerns a hypothetical system of 59 vectors of squared norm 5, with pairwise inner products in \(\{\pm1\}\), spanning dimension 18, and maximum negative clique size under switching equal to four. Its Gram matrix is \(G=S+5I\). The four core vectors have Gram matrix \(B_0=6I-J\). After switching, the 55 other vectors occupy four one-negative pillars and three two-negative pillars. Write their sizes as \(a_1,\ldots,a_4\) and \(b_1,b_2,b_3\), and put

\[
N=\sum a_i,\quad M=\sum b_j=55-N,\quad
A=\sum a_i^2,\quad B=\sum b_j^2.
\]

The finite calculation assumes the separately derived bounds \(0\le a_i\le13\), \(0\le b_j\le26\), and \(M\le49\). It treats the sorted lists \(a\) and \(b\) independently. These are necessary count representatives, not a classification of geometric orbits: the actual core symmetry need not realize every independent permutation.

## Frame identity

Decompose each outside vector as \(x=p+r\), where \(p\) belongs to the core span. Let \(P\) denote the outside projection Gram matrix, and let the total frame operator, in the core span and its 14-dimensional orthogonal complement, be

\[
\mathcal F=\begin{pmatrix}H&C\\C^T&D\end{pmatrix},\qquad
H=B_0+\sum pp^T,\quad C=\sum pr^T,\quad D=\sum rr^T.
\]

Here \(B_0\) denotes the core frame operator, whose eigenvalues are \(6,6,6,2\). A one-negative projection has squared norm 1, a two-negative projection has squared norm \(2/3\), and every projection satisfies \(p^TB_0p=4\). Distinct one-negative projection types have inner product \(1/3\); different two-negative types are orthogonal; a mixed pair has inner product \(\pm1/3\). It follows by summing squared inner products, including diagonal terms, that

\[
T:=9\operatorname{tr}P^2
=8A+4B+N(110-N),
\]

\[
\operatorname{tr}H=\frac{170+N}{3},\qquad
\operatorname{tr}H^2=552+\frac T9,\qquad
\operatorname{tr}D=\frac{715-N}{3}.
\]

The full frame has trace 295 and squared trace 4897. Thus, if

\[
L=112A+56B+110N-13N^2,\qquad g=36245-L,
\]

then the exact identity is

\[
g=252\|C\|_F^2+
126\left(\operatorname{tr}D^2-\frac{(\operatorname{tr}D)^2}{14}\right).
\]

In particular \(L\le36245\). Substituting \(A\ge N^2/4\) and \(B\ge(55-N)^2/3\) gives

\[
101N^2-5830N+60665\le0.
\]

The quadratic is positive at 13 and 45, negative at 14 and 44, and convex; its vertex lies between 14 and 44. Consequently the integer range is \(14\le N\le44\).

## Exact cross-block quantization

Let \(R\) be the outside residual Gram matrix and \(G_o\) the outside principal submatrix of \(G\). Then

\[
\|C\|_F^2=\operatorname{tr}(PR)=\operatorname{tr}(PG_o)-\operatorname{tr}P^2.
\]

All entries of \(3P\) are integers. The diagonal contribution to \(\operatorname{tr}(PG_o)\) is \(5(N+2M/3)=5(N+110)/3\), and its off-diagonal contribution is in \((2/3)\mathbb Z\). Hence

\[
Q:=9\|C\|_F^2\in\mathbb Z_{\ge0},\qquad
Q\equiv15(N+110)-T\pmod6.
\]

Let \(r\in\{0,1,\ldots,5\}\) be this residue. The necessary count inequality strengthens to \(L+28r\le36245\).

There is a further elementary improvement when \(r=0\). If \(C=0\), the core space is invariant under the full frame, so every eigenvalue of \(H\) is an algebraic integer, since the nonzero full frame spectrum equals that of the integer matrix \(G\). Its rational first and second spectral moments must therefore be integers. Thus \(C=0\) requires

\[
170+N\equiv0\pmod3,\qquad T\equiv0\pmod9.
\]

If either congruence fails, replace the lower bound \(Q\ge0\) by \(Q\ge6\). Define \(r_*\) to equal 6 in this case, and otherwise to equal \(r\). The resulting count condition is \(L+28r_*\le36245\).

## One-pillar trace condition

This independent condition was supplied by the parent route and checked directly here. Let \(Q_1\) be the residual Gram matrix of all \(N\) one-negative vectors, and let \(E\) count negative inner products between different one-negative pillars. Their residual inner products are \(2/3\) or \(-4/3\), while each individual pillar consists of orthogonal residual vectors of squared norm 4. With \(P_1=(N^2-A)/2\),

\[
0\le\left\|\sum r\right\|^2=4N+\frac43P_1-4E,
\]

\[
\operatorname{tr}Q_1^2=16N+\frac89P_1+\frac83E
\le\frac{56N}{3}+\frac89(N^2-A).
\]

The rank bound gives \(\operatorname{tr}Q_1^2\ge(4N)^2/14\), and therefore

\[
2N^2+7A\le147N.
\]

In particular \(N\le39\). The computation retains this full inequality, which is stronger than the range restriction alone. The independently reviewed [single-pillar bound](pillar_four_bound.md) additionally excludes \(N=39\) by its integer spectral and zero-sum arguments, so the final calculation imposes \(N\le38\). The 47 count lists removed at this step are excluded by that independent proof.

The same reference proves that a pillar of size 13 forces each other one-negative pillar to have size at most 10, and that two pillars of size 12 force each of the other two to have size at most 6. Both restrictions are imposed on the sorted list \(a\); their application needs no further graph enumeration.

## Finite count result

[The script](pillar_four_trace.py) uses integer arithmetic and enumerates all independent sorted count lists within the stated finite bounds; it performs no graph search. [The JSON result](pillar_four_trace.json) records the 21,552 count lists satisfying both trace bounds, the improved quantization condition, and the independent total and pair restrictions. The final run took approximately 0.059 seconds, including writing the JSON file.

| Condition | Count |
| --- | ---: |
| Full frame bound | 23,599 |
| Also cross-block residue | 23,096 |
| Also one-pillar trace bound | 22,112 |
| Also the two invariant-core congruences | 21,760 |
| Also the independent exclusion of \(N=39\) | 21,713 |
| Also the two pair restrictions | 21,552 |

All retained values have \(14\le N\le38\). The pair restrictions remove a further 161 count lists after the \(N=39\) exclusion. At \(N=14\), exactly one independent sorted list remains:

\[
a=(3,3,4,4),\qquad b=(13,14,14).
\]

The residue bound initially also permits \(b=(13,13,15)\), with \(g=125\) and \(r=0\), but then \(Q\le125/28<6\) forces \(C=0\), contrary to \(\operatorname{tr}H=184/3\).

## Historical upper endpoint check

Before applying the stronger one-pillar trace bound, the only \(N=44\) list is \(a=(11,11,11,11)\), \(b=(3,4,4)\). It gives \(g=69\), \(r=2\), hence \(\|C\|_F^2=2/9\), and \(H\) has eigenvalues \(24,16,16,46/3\). Thus \(\lambda_{\max}(G)\ge24\).

For comparison with the already frozen necessary spectral enumeration, let \(F\) be its degree-17 polynomial whose roots are \((\lambda(G)-16)/2\), after removing one zero root. Its root-square sum is \(65/4\), so at most one root can be at least 4. Therefore \(\lambda_{\max}(G)\ge24\) requires \(F(4)\le0\). Exact Horner evaluation of all 1,718 entries in `spectral_general_enum.json` leaves only zero-based index 29:

\[
F(t)=t^{15}(t-4)(2t+1),\qquad
\operatorname{spec}_{>0}(G)=\{24,16^{(16)},15\}.
\]

This endpoint reduction is a cross-check, not an additional exclusion. The endpoint is already excluded by the one-pillar trace inequality.
