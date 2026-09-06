# Source-79 orthogonality theory audit

The independent pure-theory review passes. Six necessary count identities, orthogonality of three simple eigenspaces, and a congruence modulo four exclude the sole surviving source-79 quadratic-frame leaf. At this preparation stage, the new producer and independent arithmetic checker have not run. The exclusion remains conditional on exact certification of the six identities, spectral normalizations, square identities, and complete incoming scope described below.

This review uses hand arithmetic and read-only inspection of the frozen records. It runs no mathematical program, linear program, count or sign enumeration, pair-kernel evaluation, or graph search. The proof does not require a search over integer count vectors or formal sign-sum vectors.

## Incoming scope

The [quadratic-frame record](spectral_quadratic_field_remaining_frame.json) marks source 79 complete. Its two inherited branches have 59 and 53 field leaves, respectively. The [independent audit](spectral_quadratic_field_remaining_audit.json) verifies all 112 leaves, all Cartesian signatures and omitted zero classes, the complete ordinary and signed-norm rows, and the full quadratic-frame identities. It also records the earlier rejected support branch.

Exactly one leaf remains rationally feasible. Its identity is inherited branch 1, support case 3, projection joint class 2 of [the general rank-one record](spectral_rank_one_general.json), and new joint leaf index 0 with field-class signature \((0)\). The inherited projection class 2 and the new field-leaf index 0 are different indices. The allowed deletion order is

\[
I=(2,4,8,31,70,98,169,246,552,805).
\]

The [raw ordinary record](spectral_deletion_resume_record/1460f7661a67d551d64019ed1a0d1e6f870169a8348d9519442f9098e7c89c58.json) supplies seven coefficient rows. The field leaf appends the signed-norm row

\[
(1,-1,-1,-4,4,5,-5,11,-16,5).
\]

The full target in this eight-row system is

\[
(59,59,-531,-285,1256,210,-660,0)^{\mathsf T}.
\]

All later arguments concern actual nonnegative integer type counts satisfying these full rows. The integer vector

\[
(18,0,12,15,1,2,0,8,3,0)
\]

satisfies them by direct hand substitution. Thus the count equations alone do not exclude the leaf. The obstruction below comes from compatibility with actual eigenvector signs.

## Count identity

Let \(n_i\) be the number of coordinates of deletion type \(i\). The new arithmetic certificate must verify each of the following as an original-row multiplier identity, evaluated against all ten complete eight-entry columns and the target:

\[
\begin{aligned}
\text{(A)}\quad &n_8+n_{98}+n_{169}=14,\\
\text{(B)}\quad &3n_{169}+2n_{246}+2n_4+2n_{70}+8n_{805}=18,\\
\text{(C)}\quad &2n_4+n_8+n_{70}+4n_{169}+6n_{805}=13,\\
\text{(D)}\quad &6n_{552}+3n_{169}-2n_{70}=16,\\
\text{(E)}\quad &3n_4+3n_{31}+7n_{70}+3n_{246}+12n_{805}=76,\\
\text{(F)}\quad &2n_2-n_{169}-2n_{70}-6n_{805}=34.
\end{aligned}
\]

Identity (B) modulo two makes \(n_{169}\) even. By nonnegativity, (C) gives \(4n_{169}\le13\). Consequently

\[
n_{169}\in\{0,2\}.
\]

Identity (D) modulo three gives \(n_{70}\equiv1\pmod3\), hence \(n_{70}\ge1\). If \(n_{169}=2\), identity (C) therefore gives

\[
n_8=5-2n_4-n_{70}-6n_{805}\le4.
\]

Identity (F) gives

\[
n_2=17+\frac{n_{169}}2+n_{70}+3n_{805}\ge18.
\]

Thus a type-2 reference coordinate is present. Identity (E) modulo two gives the further necessary parity relation

\[
n_4+n_{31}+n_{70}+n_{246}\equiv0\pmod2.
\]

These consequences use only the six displayed identities and count integrality. A full affine parametrization of the count space is unnecessary for the exclusion proof.

## Spectral normalization

Assume that a real Seidel matrix \(S\) realizes the leaf. The frozen spectrum is

\[
\chi_S(x)=(x+5)^{41}(x-9)(x-11)^{11}(x-13)^3(x-14)q(x),
\qquad
q(x)=x^2-22x+101.
\]

The rational eigenvalues 9 and 14 are simple. The quadratic factor also has multiplicity one, with discriminant 80, so it defines two distinct real simple eigenvalues and the field \(K=\mathbb Q(\theta)\), \(q(\theta)=0\). The minimal polynomial is

\[
m(x)=(x+5)(x-9)(x-11)(x-13)(x-14)q(x).
\]

For the ordinary deletion polynomial \(Q_i\), the raw normalization is

\[
h_i(x)=64Q_i\!\left(\frac{x-11}{2}\right).
\]

The rank-one record has

\[
m'(9)=8960,\qquad m'(14)=-3135.
\]

At eigenvalue 9, the positive rank-one diagonal is 640 on

\[
A=\{8,98,169\}
\]

and zero on every other allowed type. Its trace is 8960. Hence a normalized real eigenvector at 9 has coordinates \(\varepsilon_v/\sqrt{14}\) on the active set, where \(\varepsilon_v\in\{-1,1\}\), and zero elsewhere.

At eigenvalue 14, the positive rank-one diagonal is \(5b_i^2\), with trace 3135, where

\[
(b_i)_{i\in I}=(1,5,3,5,7,1,3,3,1,9).
\]

Thus a normalized real eigenvector at 14 has coordinate \(\eta_v b_{t(v)}/\sqrt{627}\), where \(t(v)\) is the deletion type and \(\eta_v\in\{-1,1\}\). The negative derivative at 14 is accounted for by the positive diagonal \(-h_i(14)\). These global nonzero normalization factors cancel from the orthogonality equations used below.

## Common quadratic switching

The frozen square certificates give

\[
h_i(\theta)=h_2(\theta)\beta_i^2,
\qquad
\beta_2=1,
\qquad
h_2(\theta)\ne0.
\]

All ten certified \(\beta_i\) are nonzero. Let

\[
B(x)=m(x)(xI-S)^{-1}.
\]

The matrix \(B(\theta)\) has rank one over \(K\), because the quadratic eigenvalue is simple. Choose an actual type-2 coordinate \(r\), which exists by (F). For any coordinate \(v\), rank-one minors give

\[
\left(\frac{B_{vr}(\theta)}{h_2(\theta)\beta_{t(v)}}\right)^2=1.
\]

The displayed element of the field \(K\) is therefore the rational number \(+1\) or \(-1\). The same sign occurs in both embeddings. One rational diagonal switch consequently makes each quadratic eigenvector proportional, coordinate by coordinate, to the certified values \(\beta_{t(v)}\).

Apply this switch simultaneously to the matrix and all eigenvectors. It preserves the Seidel condition and every orthogonality relation. The signs \(\varepsilon_v\) and \(\eta_v\) below are the actual signs of the two rational eigenvectors after this switch. Their values need not agree within one deletion type or between the two eigenvectors. Products \(\varepsilon_v\eta_v\) always refer to the same actual coordinate; they are not treated as freely assignable aggregate data.

## Balanced eigenvalue-9 sign

For \(i\in A\), define

\[
Z_i=\sum_{t(v)=i}\varepsilon_v.
\]

The active square roots are

\[
\beta_8=\frac{13-\theta}{4},
\qquad
\beta_{98}=\frac{21-\theta}{4},
\qquad
\beta_{169}=\frac{43-3\theta}{4}.
\]

Orthogonality of the eigenvalue-9 eigenvector to either quadratic eigenvector gives an equality in \(K\):

\[
Z_8\beta_8+Z_{98}\beta_{98}+Z_{169}\beta_{169}=0.
\]

The coefficients of \(1\) and \(\theta\) therefore satisfy

\[
13Z_8+21Z_{98}+43Z_{169}=0,
\qquad
Z_8+Z_{98}+3Z_{169}=0.
\]

Solving these two equations gives

\[
(Z_8,Z_{98},Z_{169})=(5t,t,-2t),
\qquad t=Z_{98}\in\mathbb Z.
\]

If \(n_{169}=0\), then \(Z_{169}=0\), so \(t=0\). If \(n_{169}=2\), then \(|Z_{169}|\le2\), while the count bound gives \(n_8\le4\). A nonzero integer \(t\) would force \(|Z_8|=5|t|\ge5>n_8\), again impossible. Hence

\[
Z_8=Z_{98}=Z_{169}=0.
\]

Within each active type, the eigenvalue-9 signs are balanced. In particular, every active count is even.

## First congruence

For every allowed type define \(W_i=\sum_{t(v)=i}\eta_v\), and for active types define

\[
P_i=\sum_{t(v)=i}\varepsilon_v\eta_v.
\]

Balanced \(\varepsilon\) signs imply

\[
W_i+P_i=2\sum_{\substack{t(v)=i\\\varepsilon_v=1}}\eta_v
\equiv n_i\pmod4,
\qquad i\in A.
\]

Indeed, the sum on the right contains exactly \(n_i/2\) terms, each congruent to one modulo two.

The two rational eigenvectors are orthogonal. Since the eigenvalue-14 amplitudes on \((8,98,169)\) are \((3,1,3)\), this gives

\[
3P_8+P_{98}+3P_{169}=0.
\]

Set

\[
R=3W_8+W_{98}+3W_{169}.
\]

The congruence for \(W_i+P_i\) and identity (A) yield

\[
\begin{aligned}
R&\equiv3n_8+n_{98}+3n_{169}\\
 &=14+2(n_8+n_{169})\equiv2\pmod4,
\end{aligned}
\]

because \(n_8\) and \(n_{169}\) are even.

## Second congruence

Orthogonality of the eigenvalue-14 eigenvector to the quadratic eigenspace gives

\[
\sum_{i\in I}b_iW_i\beta_i=0
\quad\text{in }K.
\]

The frozen square roots, in the allowed order, are

\[
\left(
1,\frac{15-\theta}{2},\frac{13-\theta}{4},
\frac{13-\theta}{2},\frac{17-\theta}{2},\frac{21-\theta}{4},
\frac{43-3\theta}{4},\frac{19-\theta}{2},13-\theta,16-\theta
\right).
\]

Multiplying the coefficient of \(\theta\) in the orthogonality equation by \(-4\) gives the exact integer identity

\[
10W_4+3W_8+10W_{31}+14W_{70}+W_{98}
+9W_{169}+6W_{246}+4W_{552}+36W_{805}=0.
\]

Its reduction modulo four is

\[
0\equiv R+2(W_4+W_{31}+W_{70}+W_{246})+6W_{169}\pmod4.
\]

For every type, \(W_i\equiv n_i\pmod2\), because \(W_i\) is a sum of \(n_i\) signs. Identity (E) therefore makes \(W_4+W_{31}+W_{70}+W_{246}\) even. The count \(n_{169}\) is also even, so \(W_{169}\) is even. Both extra terms vanish modulo four, giving

\[
R\equiv0\pmod4.
\]

This contradicts the first congruence \(R\equiv2\pmod4\).

## Review conclusion

The orthogonality congruence is mathematically valid and rules out every actual Seidel realization of the retained leaf. It respects the common quadratic switch and the coordinatewise correlation of the rational eigenvector signs. The proof needs no sign enumeration, weighted cubic or quadratic projector kernel, positive-semidefinite pair bound, equitability assumption, or construction from a formal sign witness.

The new producer and independent arithmetic checker must bind the frozen frame and rank-one records and their audits, preserve coverage of all 112 incoming field leaves and the earlier support rejection, reconstruct the full eight-row system, verify the six original-row multipliers, verify all ten quadratic square identities and rational projector normalizations, and check the displayed orthogonality coefficients. When these exact checks pass, the contradiction excludes source 79 alone. It does not establish a global equiangular-line bound or exclude any other source. Earlier source-235 and source-164 artifacts remain unchanged.
