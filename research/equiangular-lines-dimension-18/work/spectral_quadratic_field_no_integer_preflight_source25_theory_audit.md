# Source25 hand theory audit

The exclusions \(e=1\) and \((e,d)=(0,0),(0,1),(0,2)\) in the [source25 hand investigation](spectral_quadratic_field_no_integer_preflight_source25_hand.md) pass this independent review. The two cases \((e,d)=(0,3),(0,4)\) remain open. This is partial progress and does not exclude source25.

The review uses the full exploration [entry](../ENTRY.md), the source25 entries of the frozen [B22 frame](spectral_quadratic_field_frame.json), [field profile](spectral_quadratic_field_profile.json), and [independent audit](spectral_quadratic_field_audit.json), and the previously reviewed [common-conjugate switching theorem](spectral_quadratic_field_theory_audit.md). No mathematical program, enumeration, or research code was run or written. The computations below are hand derivations. Only this new note was written; the source19 and source334 artifacts remain frozen.

## Input

The sole retained source25 leaf has inherited branch 0, support case 1, old projection joint class 2, field class 0, and joint leaf 0. Its original type order is \((0,3,26,35,78,80)\). The complete columns and target are

\[
A=\begin{pmatrix}
1&1&1&1&1&1\\
2&2&2&2&2&2\\
-7&-7&-7&-7&-7&-7\\
-9&-9&-5&-5&3&4\\
9&12&0&9&0&0\\
3&-4&-6&-27&-66&72
\end{pmatrix},
\qquad
b=(59,118,-413,-502,576,0)^{\mathsf T}.
\]

The actual spectrum is

\[
\chi_S(x)=(x+5)^{41}(x-11)^{12}(x-13)^4q(x),
\qquad q(x)=x^2-21x+86.
\]

The quadratic has discriminant 97 and characteristic-polynomial multiplicity one. The frozen square roots relative to type0 are

\[
\beta=\alpha+\theta\gamma=
\left(1,\frac{-7+\theta}{3},\frac{13-\theta}{3},
\frac{-17+2\theta}{3},-9+\theta,\frac{5+\theta}{3}\right).
\]

The rational coordinate vectors \(\alpha,\gamma\) are used after the same coordinate switch at both conjugate roots. Consequently

\[
S\alpha=-86\gamma,\qquad S\gamma=\alpha+21\gamma.
\]

No rank-one parametrization is asserted for either repeated integer eigenvalue.

## Count

Write \(d=n_{35}\), \(e=n_{78}\), and \(f=n_{80}\). Eliminating \(n_{26}\) with the count row and dividing the constant coefficient row by 3 gives

\[
3n_0+4n_3+3d=192,
\]

\[
4(n_0+n_3)-8e-9f=207,
\qquad
9n_0+2n_3-21d-60e+78f=354.
\]

Set \(X=n_3+3d+6e\). Elimination of \(n_0\) gives

\[
4X+27f=147,\qquad 5X-39f=111.
\]

Multiplying these equations by 5 and 4 and subtracting gives \(291f=291\). Thus \(f=1\) already over the real count system. Back substitution gives its complete affine solution

\[
n=(24+3d+8e,\ 30-3d-6e,\ 4-d-3e,\ d,\ e,\ 1).
\]

Substitution verifies all six original rows. Nonnegative integer counts therefore require

\[
e\in\{0,1\},\qquad 0\le d\le4-3e.
\]

## Distinguished coordinate

Let \(G=S+5I\) and \(g=\alpha+10\gamma\). Its entries are 1 on the first five types and 5 on the unique type80 coordinate \(r\). Thus \(\|g\|^2=58+25=83\). A Seidel matrix has \((S^2)_{rr}=58\), so \(\|Ge_r\|^2=83\) as well. Furthermore,

\[
Gg=15\alpha+174\gamma,
\qquad
\langle g,Ge_r\rangle=(Gg)_r
=15\frac53+174\frac13=83.
\]

It follows that \(\|g-Ge_r\|^2=0\). Hence \(Ge_r=g\), and the entire off-diagonal type80 row is \(+1\).

The normalized deletion polynomial factors by hand as

\[
Q_{80}(y)=y^4+2y^3-7y^2+4y=y(y-1)^2(y+4).
\]

The full degree-five minimal polynomial of \(S\) gives the transform \(h=16Q((x-11)/2)\). Therefore, deleting coordinate \(r\) produces a Seidel matrix \(T\) with

\[
\chi_T(x)=(x+5)^{40}(x-3)(x-11)^{12}(x-13)^5.
\]

## Weighted graph

Restrict \(\alpha,\gamma\) to the remaining coordinates. There \(\alpha=\mathbf1-10\gamma\), while \(\gamma_r=1/3\). The equations for \(S\alpha,S\gamma\), together with the bordering row of ones, give

\[
T\mathbf1=5\mathbf1+24\gamma,
\qquad
T\gamma=\frac23\mathbf1+11\gamma.
\]

Thus

\[
w=3\gamma-\mathbf1
=\frac{T\mathbf1-13\mathbf1}{8}
\]

has values \((-1,0,-2,1,2)\) on types \((0,3,26,35,78)\), and

\[
Tw=3w,\qquad \mathbf1^{\mathsf T}w=-32,
\qquad \|w\|^2=40.
\]

For the graph adjacency matrix \(K=(J-I-T)/2\), these identities imply

\[
K\mathbf1=22\mathbf1-4w,
\qquad Kw=-16\mathbf1-2w.
\]

If \(e=1\), the unique weight-2 vertex has degree 14 and required neighbor-weight sum \(-20\). There are at most \(n_{26}=1-d\le1\) vertices of weight \(-2\), and every other potential neighbor has weight at least \(-1\). Its neighbor-weight sum is at least \(-2-13=-15\). This excludes \(e=1\).

Henceforth \(e=0\). Denote the type classes \((0,3,26,35)\) by \((A_0,B,C,D)\), with sizes

\[
(a,b,c,d)=(24+3d,30-3d,4-d,d).
\]

## Residual

Let \(P_{11}\) be the eigenvalue-11 projector of \(T\), and set \(Z=16P_{11}\). The corresponding eigenspace of \(S\) is orthogonal to \(e_r\), because \(Ge_r\) lies in the quadratic eigenspace; hence deleting \(r\) preserves this eigenspace and its projector entries. The full minimal-polynomial derivative is

\[
m_S'(11)=16(-2)(-24)=768.
\]

The four normalized constant coefficients \((9,12,0,9)\) therefore give

\[
\operatorname{diag}Z=(3,4,0,3).
\]

The unique eigenvalue-3 projector is \(ww^{\mathsf T}/40\). Also, \(u=5\mathbf1+4w\) satisfies \(Tu=13u\) and \(\|u\|^2=810\). Define

\[
R=18\left(P_{13}-\frac{uu^{\mathsf T}}{810}\right)
=T+5I-Z-\frac{ww^{\mathsf T}}5-\frac{uu^{\mathsf T}}{45}.
\]

This matrix is 18 times a rank-four orthogonal projector. Its diagonal on \((A_0,B,C,D)\) is

\[
\left(\frac{16}{9},\frac49,4,0\right).
\]

Represent \(R\) as a Gram matrix of vectors \(r_j\). Its zero \(D\) diagonal forces \(r_j=0\) on \(D\). For a distinct pair with \(i\in C\), the zero \(Z\) row gives

\[
R_{ij}=T_{ij}+\frac13+\frac23w_j.
\]

In particular, every \(C\)-\(D\) pair is an edge of \(K\). Distinct \(C\) vectors have inner product 0 or \(-2\). A \(B\) nonneighbor of a \(C\) vertex gives inner product \(4/3\), attaining equality in Cauchy–Schwarz, so \(r_C=3r_B\). Since distinct \(C\) vectors cannot coincide, every \(B\) vertex has at most one \(C\) nonneighbor.

For a \(C\) vertex with \(k_C\) neighbors inside \(C\), its degree and weighted degree imply

\[
k_{A_0}=12-2k_C+d,
\qquad k_B=18+k_C-2d.
\]

Therefore

\[
|E(C,B)|=(4-d)(18-2d)+2|E(C,C)|.
\]

When \(d=0\), every \(B\) vertex has at least three \(C\) neighbors, giving at least 90 such edges. The last formula gives at most \(72+12=84\). This excludes \(d=0\).

## Modular minor

The common closing argument for \(d=1,2\) is valid over the ring \(\mathbb Z[1/2]\). The projector formula

\[
P_{11}=\frac{(T+5I)(T-3I)(T-13I)}{-256}
\]

shows that \(Z\) has dyadic entries. Suppose the \(C\) vectors span a plane, all \(B,C,D\) vectors lie in that plane, and the vectors with nonzero orthogonal remainder split into three nonempty \(A_0\) classes whose planar projections have squared norm \(4/9\) and pairwise inner product \(-2/9\) across classes. Their orthogonal remainders then have diagonal \(4/3\) and rank at most two.

For distinct \(A_0\) vertices, the displayed formula for \(R\) gives

\[
R_{ij}=T_{ij}-Z_{ij}-\frac29.
\]

After subtracting their planar contribution, an entry between different classes is \(T_{ij}-Z_{ij}\). Thus the normalized remainder Gram matrix \(H=3R_{\mathrm{tail}}/4\) has diagonal 1 and entries in \(3\mathbb Z[1/2]\) between different classes. A principal minor on one vertex from each class reduces to \(I_3\) over \(\mathbb F_3\), so its determinant is nonzero. This contradicts rank at most two. Reduction modulo 3 is legitimate because powers of 2 are units in \(\mathbb F_3\).

For \(d=1\), the edge count bounds force the three \(C\) vertices to form a triangle and every \(B\) vertex to have exactly two \(C\) neighbors. The \(C\) Gram matrix has diagonal 4 and off-diagonal \(-2\), so the three vectors sum to zero and span a plane. Each \(B\) vector equals one \(r_{C_i}/3\), with nine vertices of each kind. Summing the three \(C\)-\(A_0\) inner products shows every \(A_0\) vertex has exactly one \(C\) neighbor. These form three classes of size nine, with planar projections \(-r_{C_i}/3\). All hypotheses of the modular-minor argument hold, excluding \(d=1\).

For \(d=2\), if the two \(C\) vertices were nonadjacent, their Gram vectors would be orthogonal. A \(B\) nonneighbor of either would force its inner product with the other \(C\) vector, after multiplication by 3, to be either 4 or \(-2\), contrary to orthogonality. Hence all 24 \(B\) vertices would be adjacent to both \(C\) vertices, producing 48 edges instead of the required 28. Therefore the two \(C\) vertices are adjacent.

Their Gram matrix has diagonal 4 and off-diagonal \(-2\). Each has 15 neighbors in \(B\), and all \(B\) vectors belong to the \(C\) plane. The three possibilities are

\[
\frac{r_{C_1}}3,\quad \frac{r_{C_2}}3,
\quad-\frac{r_{C_1}+r_{C_2}}3,
\]

with counts \(9,9,6\). The \(A_0\) vertices, classified by their two adjacency bits \(00,10,01,11\), have planar projections

\[
\frac{r_{C_1}+r_{C_2}}3,\quad
-\frac{r_{C_1}}3,\quad-\frac{r_{C_2}}3,
\quad-\frac{2(r_{C_1}+r_{C_2})}3.
\]

The corresponding orthogonal remainder norms squared are \(4/3,4/3,4/3,0\). Each \(C\) vertex has 12 neighbors in \(A_0\), so the four class sizes are \((6+z,12-z,12-z,z)\).

Since \(R\) is 18 times a rank-four projector, splitting off its two-dimensional \(C\) Gram space leaves 18 times a rank-two projector. This assertion concerns a split of the Gram space, not a coordinate restriction: if \(R=YY^{\mathsf T}\) with \(Y^{\mathsf T}Y=18I_4\), the orthogonal split gives the claim directly. The remainder has trace 36. Therefore \((4/3)(30-z)=36\), forcing \(z=3\). The three positive remainder classes each have size nine and the planar projections required by the modular-minor argument. This excludes \(d=2\), independently of the adjacency inside \(D\).

## Remaining constraint

For any two distinct \(D\) vertices, their \(Z\) inner product is \(T_{ij}-2\in\{-1,-3\}\), with squared norm 3. The value \(-3\) makes two vectors antipodal; a third \(D\) vector would then need negative inner product with both antipodes, which is impossible. Thus \(D\) is independent in \(K\) for \(d\ge3\).

At \(d=3\), the \(D\) Gram matrix is \(4I_3-J_3\), with inverse \((I_3+J_3)/4\). Each \(D\) vertex has 16 neighbors in \(A_0\), one in \(B\), and its one \(C\) neighbor. If a \(B\) vertex has \(k\) neighbors in \(D\), its squared projection norm onto the \(D\) Gram space is \(k(k+1)\), bounded by its full squared norm 4. Thus \(k\le1\), and the three \(D\)-\(B\) edges have distinct \(B\) endpoints.

For an \(A_0\) vertex with \(k\) neighbors in \(D\), that projection norm is

\[
\frac{3+(3-2k)^2}{4}.
\]

It equals 3 for \(k=0,3\) and 1 for \(k=1,2\). Removing the \(D\) Gram space from \(Z=16P_{11}\) leaves 16 times a rank-nine projector, with trace 144. The 21 \(B\) vertices contribute \(18\cdot4+3\cdot2=78\) to this trace. The 33 \(A_0\) vertices must therefore each contribute 2. Every \(A_0\) vertex has one or two \(D\) neighbors; their numbers are respectively 18 and 15. If \(x_j\) counts vertices whose unique \(D\) neighbor is \(j\), and \(y_j\) counts vertices whose only \(D\) nonneighbor is \(j\), then \(x_j-y_j=1\).

At \(d=4\), the \(D\) Gram matrix is \(4I_4-J_4\), a rank-three simplex whose vectors sum to zero. Its inner products with \(A_0\) force exactly two \(D\) neighbors for every \(A_0\) vertex, while its nonpositive inner products with \(B\) force no \(D\)-\(B\) edge. These conclusions agree with the degree equations. Neither set of constraints presently yields a contradiction.

The review therefore validates the reduction to exactly the two remaining count cases \(d=3,4\), with \(e=0\). It makes no claim that either case is realizable and no claim that source25 is fully excluded. Any later execution or global-summary promotion is outside this hand review.
