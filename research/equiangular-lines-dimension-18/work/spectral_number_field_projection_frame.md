# Number-field projection frame

The full projector onto a simple irreducible spectral factor imposes a rational matrix identity on deletion-type counts. Applying it to the 19 surviving parents of the first number-field square-class screen excludes 17 of those parents. Three of these, sources 82, 447 and 510, were already excluded by the subsequent support screen, so this contributes 14 new exclusions relative to the B19 summary. Sources 69 and 256 survive this necessary condition. This does not decide whether 59 equiangular lines exist in dimension 18.

The input is the frozen [number-field square-class screen](spectral_number_field_squareclass_screen.md), including all its 20 surviving branches and 226 branch-weighted deletion types. Each old alternative is handled separately. The [producer](spectral_number_field_projection_frame.py) records its exact trace matrices, inverse matrices, rational square roots, count equations and certificates in [the output](spectral_number_field_projection_frame.json). The mathematical derivation has a separate [theory audit](spectral_number_field_projection_frame_theory_audit.md).

## Projector identity

Let \(S\) be a rational symmetric matrix, with characteristic polynomial \(\chi\) and entire square-free minimal polynomial \(m\). Let \(q\mid m\) be irreducible of degree \(d\), with multiplicity **one in \(\chi\)**. Write \(K=\mathbb Q(\theta)\), where \(q(\theta)=0\). The matrix polynomial

\[
B(x)=m(x)(xI-S)^{-1}
\]

satisfies \(B(\lambda)=m'(\lambda)E_\lambda\) at every root \(\lambda\) of \(q\), where \(E_\lambda\) is a rank-one orthogonal projector. The diagonal entry associated with deletion type \(i\) is

\[
h_i(x)=\frac{\chi_i(x)}{\chi(x)/m(x)}.
\]

The prior screen partitions nonzero types into square classes in \(K\). Fix one permitted class and reference type \(r\), with certified elements

\[
h_i(\theta)=h_r(\theta)\beta_i^2,
\qquad
\beta_i=\sum_{a=0}^{d-1}(b_i)_a\theta^a,
\qquad b_i\in\mathbb Q^d.
\]

Any zero type has \(\beta_i=0\). The reference type need not occur in an actual matrix. Instead choose an actual coordinate \(a\) with nonzero projector diagonal. Rank-one minors show that

\[
\varepsilon_j=
\frac{B_{ja}(\theta)}{h_r(\theta)\beta_{t(j)}\beta_{t(a)}}
\in\{1,-1\}
\]

for every nonzero coordinate type \(t(j)\). Thus these signs are rational and are fixed by all embeddings of \(K\). Another rank-one minor gives

\[
B_{jk}(\theta)=h_r(\theta)\varepsilon_j\varepsilon_k
\beta_{t(j)}\beta_{t(k)}.
\]

Zero diagonal types give zero rows and columns; their signs are irrelevant. Signs may differ between coordinates having the same type.

Put \(w=h_r(\theta)/m'(\theta)\), and define the rational trace matrix

\[
T_{ab}=\operatorname{Tr}_{K/\mathbb Q}
\left(w\theta^{a+b}\right),
\qquad 0\le a,b<d.
\]

At each real embedding \(\sigma\), the actual anchor has positive projector diagonal \(\sigma(w)\sigma(\beta_{t(a)})^2\), so \(\sigma(w)>0\). The Vandermonde matrix of the distinct roots of \(q\) is invertible; consequently \(T\) is positive definite. This argument does not assume that reference type \(r\) is present.

Let \(U\) have row \(j\) equal to \(\varepsilon_j b_{t(j)}^{\mathsf T}\). Summing the rank-one projectors over all conjugate roots gives the rank-\(d\) orthogonal projector

\[
E_q=UTU^{\mathsf T}.
\]

Hence \(U\) has full column rank. Using a left inverse of \(U\) in \(E_q^2=E_q\) yields \(T(U^{\mathsf T}U)T=T\). If \(n_i\) is the number of coordinates of type \(i\), then

\[
\boxed{\sum_i n_i b_i b_i^{\mathsf T}=T^{-1}.}
\]

This is at most \(d(d+1)/2\) rational linear equations in the counts, and it is unchanged by replacing any chosen \(\beta_i\) by \(-\beta_i\). Under the embedding matrix, its diagonal equations recover the previous identity \(\sum_i n_i h_i(\theta)=m'(\theta)\). Its off-diagonal equations impose orthogonality of distinct conjugate eigenvectors. Some equations can be dependent on a particular deck; strict improvement is not automatic.

## Exact count test

For each surviving field branch the producer takes the already certified square roots relative to that branch's own reference. With \(e=\deg m\) and the stored shifted ordinary-deletion polynomial \(Q_i\), it reconstructs

\[
h_i(x)=2^{e-1}Q_i\!\left(\frac{x-11}{2}\right).
\]

It checks integrality and every equality \(h_r\beta_i^2=h_i\) in \(K\), computes \(T\) and \(T^{-1}\) exactly, and checks positive leading principal minors and the inverse identity. Each upper-triangular frame equation is multiplied by the least common multiple of all column and target denominators. These integer rows are appended to the complete ordinary deletion-count equations, including \(\sum_i n_i=59\).

The inherited rational phase-one solver searches for nonnegative rational counts. Its two omitted universal moment rows are explicitly checked to be multiples of the count row. Every returned witness or Farkas certificate is then verified against **all** original and new rows. A dual certificate has nonnegative value on every allowed type column and negative value on the target. A parent is excluded only if every inherited feasible field branch has such a certificate.

| Result | Source |
| --- | --- |
| Excluded by the frame test | 41, 60, 82, 94, 103, 111, 126, 168, 174, 181, 230, 237, 258, 447, 510, 660, 1519 |
| Previously excluded among these | 82, 447, 510 |
| Retained | 69, 256 |

There are 17 infeasible branches and three rationally feasible branches. Source 69 retains two alternatives, with seven and six allowed types; source 256 retains one, with 22 allowed types. A feasible rational count vector is only a necessary-condition witness and does not construct a Seidel matrix.

## Short certificate for source 126

This parent has

\[
q(x)=x^3-40x^2+509x-2026,
\qquad m(x)=(x+5)(x-11)q(x).
\]

The four permitted deletion indices are \(1,8,9,50\). In that order their square-root coefficient vectors are

\[
(1,0,0),\quad
\left(\frac{47}{8},-\frac{21}{16},\frac1{16}\right),\quad
\left(\frac{99}{4},-\frac{29}{8},\frac18\right),\quad
\left(\frac{253}{8},-\frac{79}{16},\frac3{16}\right).
\]

The trace matrix and its inverse are

\[
T=\frac1{356}
\begin{pmatrix}
19&261&3679\\
261&3679&52805\\
3679&52805&768375
\end{pmatrix},
\qquad
T^{-1}=\begin{pmatrix}
27025/4&-8815/8&347/8\\
-8815/8&2989/16&-121/16\\
347/8&-121/16&5/16
\end{pmatrix}.
\]

The quadratic expression

\[
f(b)=3b_1^2+8b_0b_2+254b_1b_2+3259b_2^2
\]

vanishes on all four permitted vectors. But the corresponding linear functional of the required frame matrix is

\[
3\frac{2989}{16}+8\frac{347}{8}
-254\frac{121}{16}+3259\frac5{16}=5.
\]

Thus the frame identity would force \(\sum_i n_i f(b_i)=5\), whereas its left side is zero. This contradiction does not require count integrality or nonnegativity.

## Verification and cost

The one production run completed all 19 parents within its ten-second process-CPU budget. Its recorded checkpoint is 5.915808 process CPU seconds, including imports and preceding calculation, measured before final output serialization. It is not a measurement of serialization or launcher overhead. No new square-root decision or graph search was run.

The [independent numerical auditor](spectral_number_field_projection_frame_audit.py) and [audit record](spectral_number_field_projection_frame_audit.json) pass all 19 parents, 20 branches and 226 types. Without Sage, solver calls or importing the producer, the auditor reconstructs the polynomial quotient arithmetic, the inverse of the full \(m'\) modulo \(q\), Newton traces, all 20 trace matrices, their inverses and positive LDL decompositions. It checks 206 non-reference square-root certificates, all 175 frame rows, all 17 Farkas certificates on 191 allowed columns, and the three complete feasible witnesses. All three surviving witnesses have integer counts. It also independently verifies the short source-126 contradiction above.

The one independent run used 0.172299 process CPU seconds including imports, measured before output serialization. The producer and auditor checkpoints sum to 6.088107 seconds; output and launcher overhead are outside that sum. The producer's `independent_audit_complete` field remains false by design: the separate audit records completion and binds the producer and input bytes. Audit script SHA-256 is `516643200c74ff435c59fc35139c0e334081be7119aebcfc839b7d4ca54f408f`; audit record SHA-256 is `3aa5acfb600da8d740b5bf37764c9242260edeb30f564a4ab08cde7e16755e63`.
