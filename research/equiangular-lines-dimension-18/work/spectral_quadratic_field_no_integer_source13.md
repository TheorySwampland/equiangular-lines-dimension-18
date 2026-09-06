# Source 13 projector closure

The sole surviving quadratic-frame leaf for source 13 has four possible integer count regimes. Each is incompatible with the actual eigenspace at 9. For two type-27 vertices, projecting three type-11 vertices off their span gives a negative squared norm. For three type-27 vertices, the type-19 vertices force eighteen type-13 projections to coincide, leaving a matrix of rank at least twelve in an eight-dimensional eigenspace. Four type-27 vertices already span the four-dimensional eigenspace at 9 and force a type-19 vector to have the wrong norm.

The independent [theory audit](spectral_quadratic_field_no_integer_source13_theory_audit.md), the [bounded arithmetic production](spectral_quadratic_field_no_integer_source13.json), and the [independent arithmetic audit](spectral_quadratic_field_no_integer_source13_numeric_audit.json) all pass. The complete inherited branch binding and all four count regimes are verified, so this result excludes the whole source-13 parent. The global exclusion list is maintained separately.

## Inherited leaf

The characteristic polynomial is

\[
\chi_S(x)=(x+5)^{41}(x-9)^4(x-11)^8(x-13)^4q(x),
\qquad q(x)=x^2-29x+206.
\]

The frozen [B22 frame](spectral_quadratic_field_frame.json) and [complete independent audit](spectral_quadratic_field_audit.json) cover one inherited branch and one quadratic field leaf for this parent. Its identity is inherited branch 0, support case 1, family rank_two, source file spectral_low_rank_projection_screen_record/source-13.json, source SHA-256 d001ef14a2a25a18cb50174494df61e44b37ff8b932455a5ced7febd9fda0cd6, projection joint class 3, field-class vector [0], and joint leaf 0. No all-zero field class is omitted. The complete allowed order is

\[
I=(1,2,7,11,13,19,27).
\]

The original ordinary record is spectral_deletion_resume_record/ed64c53c3549d57a29c5fed09eb0e232c2af97a224633a6203002c2d0a11551c.json, SHA-256 9ac444d17e1b7a4108b533dabb58b146061f1ed0fccaba2e666e9ff16731ca48. All seven allowed columns are retained; the saved feasible witness is not used to restrict their support.

## Projector interface

Use the common coordinate switch supplied by the quadratic field certificate. For \(\theta^2-29\theta+206=0\), the field amplitudes are

\[
\beta_I=(1,-6+\theta/2,-13+\theta,-18+3\theta/2,
-25+2\theta,-25+2\theta,-37+3\theta).
\]

Put \(b=-6+\theta/2\). Their coordinates in the basis \((1,b)\) are

\[
r_I=((1,0),(0,1),(-1,2),(0,3),(-1,4),(-1,4),(-1,6)).
\]

Let \(C=(S+5I)Q\) denote the contribution of the quadratic eigenspaces and set

\[
U=14P_9,\qquad V=16P_{11},\qquad W=18P_{13}.
\]

Then

\[
S+5I=C+U+V+W,
\qquad
C_{ij}=r_i^{\mathsf T}\frac1{13}
\begin{pmatrix}49&11\\11&3\end{pmatrix}r_j.
\]

The matrices \(U,V,W\) are positive semidefinite with ranks at most 4, 8, and 4. Their vectors and signs remain unrestricted within each repeated eigenspace. Only the common quadratic contribution is constant on deletion-type blocks.

| Deletion type | \(C_{ii}\) | \(U_{ii}\) | \(V_{ii}\) | \(W_{ii}\) |
|---|---:|---:|---:|---:|
| 1 | \(49/13\) | \(16/13\) | 0 | 0 |
| 2 | \(3/13\) | \(10/13\) | 2 | 2 |
| 7 | \(17/13\) | \(22/13\) | 0 | 2 |
| 11 | \(27/13\) | \(12/13\) | 2 | 0 |
| 13 | \(9/13\) | \(4/13\) | 4 | 0 |
| 19 | \(9/13\) | \(30/13\) | 0 | 2 |
| 27 | \(25/13\) | \(40/13\) | 0 | 0 |

These values follow from the full minimal polynomial \(m=(x+5)(x-9)(x-11)(x-13)q\) and \((P_\lambda)_{ii}=h_i(\lambda)/m'(\lambda)\), where \(h_i(x)=32d_i((x-11)/2)\) uses the original ordinary deletion polynomial. In particular,

\[
m'(9)=2912,\qquad m'(11)=-512,\qquad m'(13)=-288.
\]

Thus \(U_{ii}=2d_i(-1)/13\), \(V_{ii}=-d_i(0)\), and \(W_{ii}=-2d_i(1)\). The weighted quadratic trace form in the power basis \((1,\theta)\) is

\[
\frac1{13}\begin{pmatrix}49&610\\610&7596\end{pmatrix}.
\]

## Complete count reduction

Write \((A,B,D_7,D,E,f,g)=(n_1,n_2,n_7,n_{11},n_{13},n_{19},n_{27})\). The complete ordinary and quadratic-norm equations reduce to

\[
\begin{aligned}
A+B+D_7+D+E+f+g&=59,\\
A+B&=3+2f+5g,\\
B+D+2E&=64,\\
2A+3B+3D+5E-2f-4g&=154,\\
2A+B-4D_7+9D-2E-2f+8g&=0.
\end{aligned}
\]

The two omitted ordinary rows are exactly minus the total row and minus seven times the total row. Eliminating \(B,D,D_7\) gives

\[
A-f-2g=(E-38)/2,
\qquad
7(A-f-2g)=12E-286.
\]

Consequently \(17E=306\), so \(E=18\), and the full affine solution is

\[
n_I=(-10+f+2g,\;13+f+3g,\;23-2f-3g,
\;15-f-3g,\;18,\;f,\;g).
\]

Every count is a nonnegative integer. The following necessary capacities use actual projector Gram matrices.

* Two type-1 vertices would have \(U\)-inner product at most \(-36/13\), larger in absolute value than their squared norm \(16/13\). Hence \(A\le1\).
* On \(k\) type-11 vertices, \(U+V\) has diagonal \(38/13\) and off-diagonal entries at most \(-14/13\). Its all-ones quadratic form is at most \(k(52-14k)/13\), so \(D\le3\).
* On \(k\) type-27 vertices, \(U\) has diagonal \(40/13\) and off-diagonal entries at most \(-12/13\). The same bound gives \(k(52-12k)/13\ge0\), so \(g\le4\).
* Types 1 and 11 cannot coexist. Their \(U\)-inner product is \(s-33/13\), whose absolute value is at least \(20/13\), whereas the squared Cauchy bound is only \((16/13)(12/13)=192/169<400/169\).

Thus \(A\in\{0,1\}\), \(AD=0\), \(D\le3\), and \(g\le4\). The affine formulas give \(f=10+A-2g\) and \(D=5-A-g\). If \(A=0\), then \(g=2,3,4\) and \(f=6,4,2\), respectively. If \(A=1\), then \(D=0\), \(g=4\), and \(f=3\). These are algebraic consequences of the complete count equations and capacities; no count search is performed.

| \((f,g)\) | Full count vector in order \(I\) |
|---|---|
| \((6,2)\) | \((0,25,5,3,18,6,2)\) |
| \((4,3)\) | \((0,26,6,2,18,4,3)\) |
| \((2,4)\) | \((0,27,7,1,18,2,4)\) |
| \((3,4)\) | \((1,28,5,0,18,3,4)\) |

## Type-27 span

Let \(u_1,\ldots,u_g\) be the type-27 vectors in a Gram representation of \(U\). Their Gram matrix is

\[
G_g=4I_g-\frac{12}{13}J_g
\]

in every remaining regime. To see this, a negative Seidel edge lowers the all-ones quadratic form by four. For \(g=3\) the all-positive value is \(48/13<4\), and for \(g=4\) it is \(16/13<4\); hence no such edge is possible. For \(g=2\), a negative edge would give \(\|u_1+u_2\|^2=4/13\). Every type-11 vertex has inner product \(-8/13\) with each type-27 vertex: the alternative \(-34/13\) violates Cauchy because \(34^2>12\cdot40\). Since this regime has three type-11 vertices, Cauchy against the pair sum would require \(256/169\le48/169\), a contradiction.

The matrix \(G_g\) is positive definite for \(2\le g\le4\), with inverse

\[
G_g^{-1}=\frac14I_g+\frac{3}{4(13-3g)}J_g.
\]

Every type-13 vertex has inner product \(2/13\) with every type-27 vertex: the other possibility is \(-24/13\), which violates \(24^2>4\cdot40\). Every type-13/type-19 inner product in \(U\) is \(4/13\): the other possibility \(-22/13\) violates \(22^2>4\cdot30\). These conclusions use the zero rows of \(V\) and \(W\) at the corresponding endpoints.

## Two type-27 vertices

Here \((f,g)=(6,2)\) and \(D=3\). Each type-11 vector has the same projection

\[
q=-\frac27(u_1+u_2),
\qquad \|q\|^2=\frac{32}{91}
\]

onto the type-27 span. After removing these projections, the three type-11 vertices have a positive semidefinite Gram matrix formed from their residual \(U\)-vectors and their \(V\)-vectors. Its diagonal and off-diagonal entries are

\[
\frac{12}{13}+2-\frac{32}{91}=\frac{18}{7},
\qquad
s-\frac{27}{13}-\frac{32}{91}=s-\frac{17}{7}\le-\frac{10}{7}.
\]

Its all-ones quadratic form is at most

\[
3\frac{18}{7}-6\frac{10}{7}=-\frac67<0,
\]

which is impossible.

## Three type-27 vertices

Here \((f,g)=(4,3)\). The type-27 span has dimension three, leaving at most one dimension in the \(U\)-space. Put

\[
p=\frac18(u_1+u_2+u_3),\qquad \|p\|^2=\frac3{52}.
\]

Each type-13 vector has projection \(p\) and residual squared norm \(4/13-3/52=1/4\). Thus, for a common unit vector \(e\) perpendicular to this span, it is \(p+\sigma e/2\), with an individual sign \(\sigma\in\{\pm1\}\).

Take any type-19 vector. Its inner products with the three type-27 vectors are \(2/13\) or \(-24/13\). Let \(k\in\{0,1,2,3\}\) count the latter. The squared norm of its projection is

\[
\frac{39k^2+26k+3}{52}.
\]

For \(k\ge2\), this is at least \(211/52>30/13\), impossible. If \(k=0\), its projection is \(p\) and its residual has squared norm \(9/4\). Its inner product with a type-13 vector would then be \(3/52\pm3/4\), whereas the required value \(4/13\) needs residual product \(1/4\). Hence \(k=0\) is impossible.

If \(k=1\), the projection has squared norm \(17/13\), the residual has squared norm one, and its projection inner product with \(p\) is \(-5/26\). The required inner product \(4/13\) therefore demands residual product \(1/2\). All type-13 residual signs must match this type-19 residual. Since \(f=4>0\), all eighteen type-13 vectors in \(U\) coincide.

On these eighteen vertices, the \(V\)-Gram matrix has diagonal four and off-diagonal entries \(s-1\in\{0,-2\}\). Write it as \(4I-2A\), where \(A\) is the adjacency matrix defined by negative Seidel entries. This is only a proof definition; no graph is constructed. Positive semidefiniteness gives spectral radius at most two on each connected component. Perron–Frobenius gives nullity at most one per connected component, and a singular component needs at least three vertices. Thus the total nullity is at most six, so the rank is at least twelve. This contradicts \(\operatorname{rank}V\le8\).

## Four type-27 vertices

This covers both \((f,g)=(2,4)\) and \((3,4)\). The four type-27 vectors span the entire four-dimensional \(U\)-space. Put \(p=u_1+u_2+u_3+u_4\), so \(\|p\|^2=16/13\). Since every type-13/type-27 inner product is \(2/13\), every type-13 vector equals \(p/2\), whose squared norm is \(4/13\).

There is at least one type-19 vertex because \(f\ge2\). Its inner product with \(p/2\) must be \(4/13\); therefore its four inner products with the type-27 vectors sum to \(8/13\). Each is \(2/13\) or \(-24/13\), so all four must be \(2/13\). Since the type-27 vectors span the entire space, this type-19 vector also equals \(p/2\). Its squared norm would then be \(4/13\), contradicting the actual value \(30/13\).

All count regimes are impossible. The independent arithmetic and inherited-binding checks below pass, closing the sole complete incoming leaf and therefore the whole source-13 parent.

## Verification scope

The six new files in this group comprise this main note, the frozen theory audit, a scalar producer and its result, and an independent arithmetic auditor and its result. The theory audit is fixed at SHA-256 a507f35961e02469a8858b8b6a17a0e7dfc39df8326efbaf1044137636864193. Earlier source-12, source-146, B22, and canonical files remain unchanged.

Exactly one [producer pass](spectral_quadratic_field_no_integer_source13.py) and one [independent audit](spectral_quadratic_field_no_integer_source13_numeric_audit.py) were executed after full static review, each with a two-CPU-second limit including imports and output and a 1.5-second working deadline. Production used 0.057543 CPU seconds before output and 0.058693 after output; external timing was 0.12 seconds real, 0.05 user, and 0.01 system. The independent audit used 0.076875 CPU seconds before output and 0.077603 after output; external timing was 0.10 seconds real, 0.07 user, and 0.01 system. Both exited successfully, and neither was replayed.

The finite arithmetic scope is the complete seven-column count system and its two-parameter affine identity, all seven original deletion transforms and saved quadratic square identities, all twenty-eight unordered quadratic kernel entries including seven diagonal entries, all twenty-one normalized rational-projector diagonal entries, the capacity and coexistence inequalities, the four prescribed count regimes, the fixed type-27 Gram matrices of orders two through four, and the four local type-19 cross-count values in the three-vertex case. The ordinary target is rebuilt from the complete minimal polynomial with its characteristic multiplicities, and the quadratic normalization uses the two-by-two unweighted trace form. Verifying the fixed count vectors records the analytic case split above; it does not search for integer counts.

The independent auditor reconstructed the arithmetic without importing the producer or earlier auditors and verified all 39 producer input bindings and all 43 certificate fields. It used Cramer's rule on a prescribed five-by-five count minor, independently obtaining determinant 68, together with substitution into all seven original rows. Its number-field operations used multiplication matrices, and its fixed Gram inverses used adjugates and positive leading principal minors. These differ from the producer's elimination and polynomial-remainder arithmetic.

The direct multiplier

\[
\frac1{17}(-52,0,0,8,7,4,-1)
\]

was also checked against every original column: its column evaluation is \((0,0,0,0,1,0,0)\), and its target evaluation is 18. This separately certifies the fixed type-13 count used by the geometric argument.

The audit_complete, parent_excluded, complete_incoming_coverage_verified, and all_four_prescribed_regimes_excluded fields are true, with failure null. No LP, new field-square decision, factorization, unknown Seidel matrix or graph construction, vertex-sign enumeration, or arithmetic for another parent was run. The Perron–Frobenius rank implication and the interpretation of Gram projections are covered by the frozen hand audit.

The scalar artifact SHA-256 bindings are:

| Artifact | SHA-256 |
|---|---|
| [Producer](spectral_quadratic_field_no_integer_source13.py) | 7c5d7875b2e6e2d50cae16ec8b511558b87eed55fc679ee043952d26aaeea952 |
| [Production result](spectral_quadratic_field_no_integer_source13.json) | 82f22da4d7cda62e732161aafa2d5c23f7958f8e93f7718c42b8095c43b00a24 |
| [Independent auditor](spectral_quadratic_field_no_integer_source13_numeric_audit.py) | 2df6186223ae3f9f39649e8f3f25b95c9099d94b1b7d9f8e14e7795f50db0cf7 |
| [Independent audit result](spectral_quadratic_field_no_integer_source13_numeric_audit.json) | e31acde91e720d033557eabb17a2320cf6f5e103bb71a646189cfbc0a2290a07 |
