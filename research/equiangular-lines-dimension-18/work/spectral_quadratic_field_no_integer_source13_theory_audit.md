# Source13 quadratic projector hand audit

The retained source13 quadratic-field leaf is impossible. Its complete count identity reduces the geometry to four elementary regimes, and the positive semidefinite projector constraints exclude each regime. The proof retains arbitrary vectors in every repeated eigenspace; its only common sign switch concerns the two conjugate simple eigenvalues.

All mathematical derivations in this note were performed by hand. No mathematical program, graph search, sign search, or integer-count enumeration was executed for this review. Filesystem reading, writing this new note, and its SHA-256 digest are separate bookkeeping operations. The scope is the source13 leaf specified below; the inherited leaf classification and the full coefficient-to-count identity are explicit arithmetic inputs for an independent certificate audit.

## Input

The characteristic polynomial is

\[
\chi_S(x)=(x+5)^{41}(x-9)^4(x-11)^8(x-13)^4q(x),
\qquad q(x)=x^2-29x+206.
\]

The quadratic discriminant is 17, and both quadratic roots are simple. Write them as \(\theta,\bar\theta\). After one rational diagonal sign switch, set

\[
C=(\theta+5)P_\theta+(\bar\theta+5)P_{\bar\theta},
\quad U=14P_9,\quad V=16P_{11},\quad W=18P_{13}.
\]

Then

\[
S+5I=C+U+V+W,
\qquad U,V,W\succeq0,
\qquad (\operatorname{rank}U,\operatorname{rank}V,\operatorname{rank}W)=(4,8,4).
\]

The allowed original deletion types are \(I=(1,2,7,11,13,19,27)\). Put \(\beta_1=1\) and \(\beta_2=-6+\theta/2\). The frozen quadratic-field root certificates give \(\beta_i=r_{i1}\beta_1+r_{i2}\beta_2\), with the following data.

| Type \(i\) | \(r_i\) | \(U_{jj}\) | \(V_{jj}\) | \(W_{jj}\) |
| --- | --- | --- | --- | --- |
| 1 | \((1,0)\) | \(16/13\) | 0 | 0 |
| 2 | \((0,1)\) | \(10/13\) | 2 | 2 |
| 7 | \((-1,2)\) | \(22/13\) | 0 | 2 |
| 11 | \((0,3)\) | \(12/13\) | 2 | 0 |
| 13 | \((-1,4)\) | \(4/13\) | 4 | 0 |
| 19 | \((-1,4)\) | \(30/13\) | 0 | 2 |
| 27 | \((-1,6)\) | \(40/13\) | 0 | 0 |

For coordinates of types \(i,j\), the switched quadratic contribution is

\[
C_{ij}=r_i^{\mathsf T}Mr_j,
\qquad M=\frac1{13}\begin{pmatrix}49&11\\11&3\end{pmatrix}.
\]

Here a type label in a matrix entry specifies the coordinate type; repeated coordinates of one type remain distinct coordinates.

The common switch is the one justified by the frozen [quadratic field theory audit](spectral_quadratic_field_theory_audit.md) and its [frame](spectral_quadratic_field_frame.json), [profile](spectral_quadratic_field_profile.json), and [independent audit](spectral_quadratic_field_audit.json). It does not require an actual coordinate of the chosen formal reference type1. Indeed, choose any present coordinate \(a\) of type \(k\). Rank one makes

\[
\varepsilon_j=
\frac{(P_\theta)_{ja}}{(P_\theta)_{aa}}\frac{\beta_k}{\beta_i}
\quad\text{for coordinate }j\text{ of type }i
\]

a member of \(\mathbb Q(\theta)\) whose square is 1. It is therefore a rational sign, fixed by conjugation. The same signs switch both conjugate rank-one projectors to the certified root products and give the displayed kernel \(C\). All listed roots are nonzero. This argument supplies no sign coherence for \(U,V,W\), and none is imposed below.

Write \(u_j,v_j,w_j\) for arbitrary Gram vectors of \(U,V,W\), respectively. A zero diagonal forces the corresponding vector to vanish. These zero vectors, Cauchy–Schwarz, and the rank bounds are the only restrictions on the repeated eigenspaces used in this proof.

## Count reduction

The complete inherited count equations imply the affine identity

\[
(n_1,n_2,n_7,n_{11},n_{13},n_{19},n_{27})
=(-10+f+2g,\ 13+f+3g,\ 23-2f-3g,\ 15-f-3g,\ 18,\ f,\ g),
\]

where \(f=n_{19}\), \(g=n_{27}\), and every count is a nonnegative integer. This identity, including its derivation from the full inherited coefficient and field rows, is an input to the present geometric argument. The restrictions that now reduce it are proved directly.

Put \(A=n_1\), \(D=n_{11}\). Two type1 coordinates would have \(U\)-inner product \(-36/13\) or \(-62/13\), since \(C_{1,1}=49/13\), while both squared norms are \(16/13\). Thus \(A\le1\).

A type1 and a type11 coordinate would have \(U\)-inner product \(-20/13\) or \(-46/13\), since \(C_{1,11}=33/13\). Both values violate Cauchy–Schwarz because \(20^2>16\cdot12\). Consequently \(AD=0\).

On the type11 block, \(U+V\) has diagonal \(38/13\) and off-diagonal entries at most \(-14/13\). Its all-ones quadratic form is at most

\[
\frac{D(52-14D)}{13}.
\]

Positivity and integrality therefore give \(D\le3\). On the type27 block, \(U\) has diagonal \(40/13\) and off-diagonal entries \(-12/13\) or \(-38/13\), because \(C_{27,27}=25/13\). Its all-ones quadratic form is at most \(g(52-12g)/13\), so \(g\le4\).

The count identity now reads

\[
f=10+A-2g,\qquad D=5-A-g.
\]

For \(A=0\), the inequalities \(0\le D\le3\) and \(g\le4\) give \(g\in\{2,3,4\}\). For \(A=1\), the equation \(AD=0\) gives \(D=0\) and \(g=4\). These are the following four regimes; no search over count vectors is involved.

| \((f,g)\) | Count vector in order \(I\) |
| --- | --- |
| \((6,2)\) | \((0,25,5,3,18,6,2)\) |
| \((4,3)\) | \((0,26,6,2,18,4,3)\) |
| \((2,4)\) | \((0,27,7,1,18,2,4)\) |
| \((3,4)\) | \((1,28,5,0,18,3,4)\) |

## Forced cross entry

The kernel and zero rows give the following three restrictions.

| Coordinate types | \(C_{ij}\) | Candidate \(U\)-entries | Forced \(U\)-entry |
| --- | --- | --- | --- |
| 13 and 27 | \(11/13\) | \(2/13,-24/13\) | \(2/13\) |
| 11 and 27 | \(21/13\) | \(-8/13,-34/13\) | \(-8/13\) |
| 13 and 19 | \(9/13\) | \(4/13,-22/13\) | \(4/13\) |

The discarded values violate Cauchy–Schwarz, respectively because

\[
24^2>4\cdot40,\qquad 34^2>12\cdot40,\qquad 22^2>4\cdot30.
\]

These are pairwise necessary conditions for arbitrary repeated-eigenspace vectors.

## Type27 block

Let \(b_1,\ldots,b_g\) be its \(U\)-vectors. If all internal Seidel entries are positive, their Gram matrix is

\[
K_g=4I_g-\frac{12}{13}J_g.
\]

A negative Seidel entry lowers the all-ones quadratic form by 4. For \(g=3\), its value with all positive entries is \(48/13<4\); for \(g=4\), it is \(16/13<4\). Positivity therefore forces all internal entries positive in both regimes.

For \(g=2\), a negative internal entry would give

\[
\|b_1+b_2\|^2=4/13.
\]

There are three type11 coordinates in this regime. Any one of their \(U\)-vectors \(a\) satisfies \(\langle a,b_1+b_2\rangle=-16/13\). Its projection onto this sum would have squared norm \(64/13\), exceeding \(\|a\|^2=12/13\). Thus this regime also has the Gram matrix \(K_2\).

For \(1\le g\le4\), \(K_g\) is positive definite and

\[
K_g^{-1}=\frac14I_g+\frac{3}{4(13-3g)}J_g.
\]

In particular, the type27 vectors span a \(g\)-dimensional subspace of the four-dimensional \(U\)-space.

## Four type27 coordinates

When \(g=4\), the forced type11-to-type27 entries would give any type11 vector a projection of squared norm

\[
(-8/13)^2\mathbf1^{\mathsf T}K_4^{-1}\mathbf1=64/13>12/13.
\]

There can therefore be no type11 coordinate, excluding \((f,g)=(2,4)\).

For \((f,g)=(3,4)\), the four type27 vectors span the whole \(U\)-space. Every type13 vector is consequently

\[
u=\frac12(b_1+b_2+b_3+b_4),\qquad \|u\|^2=4/13,
\]

because its inner product with each \(b_j\) is \(2/13\). For any type19 vector \(a\), each \(\langle a,b_j\rangle\) is \(2/13\) or \(-24/13\). The forced type13-to-type19 entry gives

\[
\frac12\sum_{j=1}^4\langle a,b_j\rangle=4/13.
\]

The sum reaches its maximum possible value \(8/13\), so every term is \(2/13\). Since the \(b_j\) span the whole space, \(a=u\), contradicting the type19 squared norm \(30/13\). Both regimes with \(g=4\) are excluded.

## Three type27 coordinates

Now \((f,g)=(4,3)\). Let

\[
p=\frac18(b_1+b_2+b_3),\qquad \|p\|^2=3/52.
\]

Every type13 \(U\)-vector has projection \(p\) onto the type27 span. Its remaining squared norm is \(4/13-3/52=1/4\). Choose a unit vector \(e\) in the one-dimensional orthogonal complement; the 18 type13 vectors are therefore \(p+\varepsilon_j e/2\), with unrestricted individual signs \(\varepsilon_j\in\{1,-1\}\).

Choose a type19 vector \(a\), which exists because \(f=4\). Let \(k\) be the number of its three type27 inner products equal to \(-24/13\); the remaining ones equal \(2/13\). For their column vector \(c\), the squared norm of the type27 projection is

\[
c^{\mathsf T}K_3^{-1}c
=\frac{3+26k+39k^2}{52}.
\]

For \(k\ge2\), this is at least \(211/52>30/13\), so \(k\) is 0 or 1. If \(k=0\), the projection is \(p\), and the residual is \(\pm3e/2\). The forced entry \(\langle p+\varepsilon_j e/2,a\rangle=4/13\) would require a residual product of

\[
4/13-3/52=1/4,
\]

whereas the actual product is \(\pm3/4\). Thus \(k=1\).

For \(k=1\), the projection squared norm is \(17/13\), the residual squared norm is 1, and its projection has inner product \(-5/26\) with \(p\). The same forced entry now requires residual product

\[
4/13+5/26=1/2.
\]

Hence all 18 signs \(\varepsilon_j\) equal the sign of the residual of this one type19 vector. All 18 type13 \(U\)-vectors coincide.

The type13 \(V\)-block therefore has diagonal 4 and off-diagonal entries 0 or \(-2\): its \(C\)-entries are \(9/13\), its \(U\)-entries are \(4/13\), and its \(W\)-entries vanish. Write it as \(4I_{18}-2B\), where \(B\) is a symmetric zero-diagonal matrix with entries 0 or 1. Positivity gives \(\lambda_{\max}(B)\le2\). On each connected component, Perron–Frobenius implies that eigenvalue 2, if present, is simple. A component of size one or two cannot have eigenvalue 2. Thus every component that contributes to the nullity of \(4I_{18}-2B\) consumes at least three coordinates and contributes exactly one. Its nullity is at most 6, so its rank is at least 12. This contradicts \(\operatorname{rank}V=8\).

This last argument uses the spectral theorem and Perron–Frobenius directly; it invokes no classification or enumeration of graphs.

## Two type27 coordinates

Finally \((f,g)=(6,2)\), and there are three type11 coordinates. Their \(U\)-vectors all have the same projection

\[
q=-\frac27(b_1+b_2),\qquad \|q\|^2=32/91,
\]

onto the type27 span. Subtracting this common projection from their \(U\)-vectors, and retaining their arbitrary \(V\)-vectors, produces a positive semidefinite three-by-three Gram matrix \(H\). The \(W\)-vectors vanish on type11. Since \(C_{11,11}=27/13\), its diagonal and off-diagonal entries satisfy

\[
H_{jj}=12/13+2-32/91=18/7,
\]

\[
H_{jk}=S_{jk}-27/13-32/91
=S_{jk}-17/7\le-10/7\qquad(j\ne k).
\]

Consequently

\[
\mathbf1^{\mathsf T}H\mathbf1
\le3(18/7)-6(10/7)=-6/7<0,
\]

contradicting positive semidefiniteness.

## Audit finding

The displayed four count regimes exhaust every nonnegative integer count vector satisfying the inherited affine identity together with the proved projector bounds. Every regime is excluded, so the specified retained source13 leaf has no Seidel realization.

The hand proof passes its independent geometric review. An independent arithmetic certificate must bind the frozen incoming leaf, recover the complete affine count identity from its full rows, and verify the quadratic root and projector data used here. This note does not report an arithmetic program run, revise the frozen B22 result, or assert coverage of another source. Its geometric proof does not depend on any integer search or any assignment of coherent signs inside a repeated eigenspace.
