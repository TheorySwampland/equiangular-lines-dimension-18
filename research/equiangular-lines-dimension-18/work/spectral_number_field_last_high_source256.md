# Source-256 residual projector exclusion

Source 256 is excluded: no Seidel matrix has characteristic polynomial

\[
\chi(x)=(x+5)^{41}(x-11)^{12}(x-13)^2
\bigl(x^4-47x^3+801x^2-5853x+15506\bigr).
\]

The proof uses one exact deletion-count identity, four within-type capacities and two forbidden type pairs. Its [independent numerical audit](spectral_number_field_last_high_source256_audit.json) passes, and the projector argument has a separate [theory audit](spectral_number_field_last_high_source256_theory_audit.md). This is a single parent-spectrum exclusion, not a resolution of the entire 59-line problem.

## Complete scope

The frozen [projection-frame output](spectral_number_field_projection_frame.json) and [its independent audit](spectral_number_field_projection_frame_audit.json) retain exactly one complete source-256 field leaf, with class indices \((0,0)\), and 22 deletion types. All 22 types and all 17 ordinary/frame equations were retained in the new calculation. The exact affine count space has rank 11 and dimension 11; the proof does not assume that the previously stored feasible witness is the only count vector.

The [preflight note](spectral_number_field_last_high_preflight.md) records the full type table and certified field square roots. The [preflight output](spectral_number_field_last_high_source256_preflight.json) records the complete count matrix, its row reduction and left transformation, the full affine parametrization, all 253 unordered kernel entries and every necessary pair test. Its historical `parent_excluded` field remains false. The present exclusion is established by this proof and the separate completed audit.

Completeness of the earlier spectral and deletion enumeration is inherited through the frozen frame audit's hash chain; it was not rerun. The new audit verifies that the entire retained leaf is covered.

## Projector normalization

Put

\[
q(x)=x^4-47x^3+801x^2-5853x+15506,
\qquad m(x)=(x+5)(x-11)(x-13)q(x).
\]

For deletion type \(t\), the frozen ordinary polynomial \(Q_t\) gives

\[
h_t(x)=64Q_t\!\left(\frac{x-11}{2}\right).
\]

In \(K=\mathbb Q(\theta)\), \(q(\theta)=0\), the certified field square roots satisfy \(h_t(\theta)=h_0(\theta)\beta_t^2\). Let \(w=h_0(\theta)/m'(\theta)\). The rank-one projector argument at the four simple conjugate roots supplies one sign per coordinate, common to all embeddings. After switching by these signs, the weighted quartic projector has entries

\[
G_{ij}=g_{t(i),t(j)}
=\operatorname{Tr}_{K/\mathbb Q}
\bigl((\theta+5)w\beta_{t(i)}\beta_{t(j)}\bigr).
\]

The reference type 0 need not occur. The frame argument uses an actual nonzero coordinate as an anchor and remains valid for an unused reference.

The residual identity is

\[
\boxed{S+5I=G+16P_{11}+18P_{13}.}
\]

Both residual projectors are positive semidefinite. Their ranks are 12 and 2, respectively; no coordinate-sign parametrization of the two-dimensional 13-eigenspace is assumed. In fact, the short exclusion below uses positivity and zero projector rows without using these ranks.

The projector diagonals follow directly from the ordinary polynomials:

\[
a_t=(P_{11})_{ii}=-\frac{Q_t(0)}{64},
\qquad b_t=(P_{13})_{ii}=\frac{2Q_t(1)}{99},
\qquad g_{tt}=5-16a_t-18b_t.
\]

Here \(m'(11)=-4096\) and \(m'(13)=3168\). The independent audit reconstructs these values from the full minimal polynomial, rather than treating the 13-eigenvalue as simple.

## Four capacities and two forbidden pairs

The four relevant ordinary polynomials and diagonals are:

| Type | \(Q_t(y)\) | \(a_t\) | \(b_t\) | \(g_{tt}\) |
| --- | --- | --- | --- | --- |
| 33 | \(y^6-10y^4-y^3+24y^2-14\) | \(7/32\) | \(0\) | \(3/2\) |
| 522 | \(y^6-10y^4+2y^3+16y^2-2y-6\) | \(3/32\) | \(2/99\) | \(69/22\) |
| 550 | \(y^6-10y^4+2y^3+17y^2-6y\) | \(0\) | \(8/99\) | \(39/11\) |
| 1331 | \(y^6-10y^4+5y^3+19y^2-14y\) | \(0\) | \(2/99\) | \(51/11\) |

Let \(R=16P_{11}+18P_{13}\). On \(n_t\) coordinates of one type, its diagonal is \(5-g_{tt}\) and each off-diagonal entry is \(\pm1-g_{tt}\).

For type 33, positivity on the all-ones vector gives

\[
0\le\boldsymbol1^{\mathsf T}R\boldsymbol1
\le\frac{n_{33}(8-n_{33})}{2},
\qquad\text{so}\qquad n_{33}\le8.
\]

For each of types 522, 550 and 1331, \(g_{tt}>3\). If two coordinates of that type occurred, their residual off-diagonal entry would have absolute value at least \(g_{tt}-1>5-g_{tt}\), contrary to the positive semidefinite two-by-two minor with both diagonals \(5-g_{tt}\). Therefore

\[
n_{522},n_{550},n_{1331}\le1.
\]

The exact weighted field kernel gives

\[
\boxed{g_{33,550}=2,\qquad g_{33,1331}=0.}
\]

These two values can also be checked by a four-dimensional rational matrix product. Let \(v_t\) be 16 times the coefficient vector of \(\beta_t\), and put

\[
N=\begin{pmatrix}
9&117&1587&22105\\
117&1587&22105&312995\\
1587&22105&312995&4479169\\
22105&312995&4479169&64584491
\end{pmatrix}.
\]

Then \(g_{tu}=v_t^{\mathsf T}Nv_u/5632\), and the relevant certified vectors are

\[
\begin{aligned}
v_{33}&=(-3916,1010,-80,2),\\
v_{550}&=(-9438,2441,-196,5),\\
v_{1331}&=(-11418,3083,-260,7).
\end{aligned}
\]

The two numerator products are respectively 11264 and 0. The audit independently obtains the same kernel from raw \(h_0/m'\) modulo \(q\), using polynomial Euclid and traces of multiplication maps.

Type 33 has a zero row in \(P_{13}\); types 550 and 1331 have zero rows in \(P_{11}\). A positive semidefinite matrix with a zero diagonal entry has a zero row and column. Thus a coordinate of type 33 paired with either other type would have both residual off-diagonal terms zero, forcing its Seidel entry to be 2 or 0. Each is impossible. Consequently,

\[
n_{33}>0\quad\Longrightarrow\quad n_{550}=n_{1331}=0.
\]

## Count contradiction

The complete ordinary/frame count equations imply the exact identity

\[
\boxed{n_{33}-n_{182}+n_{522}+n_{550}+n_{1331}=10.}
\]

This is not inferred from a sample witness. The fourth row of the preflight's `rref_augmented_matrix` is this identity. Its corresponding 17-entry `rref_left_transform` row is an exact rational multiplier certificate against every allowed type column and the target. The independent audit reconstructs the original matrix and verifies that multiplier, as well as the full affine parametrization.

Nonnegativity and the three singleton capacities give

\[
10=n_{33}-n_{182}+n_{522}+n_{550}+n_{1331}
\le n_{33}+3,
\]

so \(n_{33}\ge7\). The two forbidden pairs therefore force \(n_{550}=n_{1331}=0\). The same identity now gives

\[
10=n_{33}-n_{182}+n_{522}
\le8+1=9,
\]

a contradiction. This excludes every count vector in the sole retained source-256 leaf and hence excludes the parent spectrum.

## Verification and cost

The [producer](spectral_number_field_last_high_source256_preflight.py) ran once with a 1.5-second computation deadline and a two-second total process CPU limit, including output. It completed the full count-space and 253-pair diagnostic. Its checkpoint after writing JSON output was 0.054615 process CPU seconds including imports. A subsequent timing-wrapper `sysctl` error occurred after successful completion of the mathematical process; it did not trigger a rerun. The [separate execution record](spectral_number_field_last_high_source256_execution.md) records that distinction and the measurement boundary.

The [independent auditor](spectral_number_field_last_high_source256_audit.py) also ran once under the same deadlines, without importing the producer, a previous audit implementation, a numerical algebra package or an LP solver. It checked the sole complete leaf, all 22 field square identities, the reconstructed 17-by-22 count matrix and target, the rank and full affine parametrization, all 253 kernel pairs and 506 exact Cauchy tests, all 22 capacities, 16 additional rank-two triple certificates, and the short exclusion certificate above.

The auditor's checkpoint after JSON output was 0.107353 process CPU seconds including imports; after hashing that output it was 0.107390 seconds, before the final completion line. The two checkpoints after JSON output sum to 0.161968 seconds; final completion-line output and launcher overhead are outside that sum. Profiling timers remained active through final output. No LP, count-vector enumeration or graph-sign assignment search was run.

The completed independent audit JSON has SHA-256 `fbf875ce73b9145bbb5a98178c02bb2a0ff0721a29b1236f5c096c9a84a34962`. The historical preflight JSON remains bound to SHA-256 `b6b3860c650512d121ae49c360fb6ebc6fd3a2174d1c56464bb113ddef26f898`.
