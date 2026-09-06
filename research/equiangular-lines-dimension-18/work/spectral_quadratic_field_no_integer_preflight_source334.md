# Source 334 forbidden border

Source 334 is excluded: its only retained leaf forces a 60-by-60 Seidel extension with characteristic polynomial \((x+5)^{42}(x-11)^{15}(x-15)^3\), an independently excluded spectrum. The [independent theory audit](spectral_quadratic_field_no_integer_preflight_source334_theory_audit.md) and [sole independent arithmetic audit](spectral_quadratic_field_no_integer_preflight_source334_numeric_audit.json) both pass. The argument has no circular dependence on 59-line filtering.

## Complete count certificate

The frozen [B22 frame](spectral_quadratic_field_frame.json) and [independent audit](spectral_quadratic_field_audit.json) retain exactly one source-334 leaf: inherited branch 0, support case 1, old projection joint class 1, field class vector `[0]`, joint leaf 0. Its complete type order is

\[
I=(0,2,3,16).
\]

No other field leaf, support-rejected branch, or all-zero omission occurs at this stage. All four columns must be kept until the equations establish that type 16 is absent.

With \(n=(u,v,w,z)^{\mathsf T}\), the complete ordinary and quadratic signed-norm equations are

\[
An=t,
\qquad
A=\begin{pmatrix}
1&1&1&1\\
1&1&1&1\\
-8&-8&-8&-8\\
-4&-3&-2&3\\
16&15&12&4\\
4&-1&-14&14
\end{pmatrix},
\qquad
t=\begin{pmatrix}59\\59\\-472\\-192\\896\\0\end{pmatrix}.
\]

The ordinary equations give

\[
w=2-\frac52z,\qquad v=40-2z,\qquad u=17+\frac72z.
\]

The last row becomes \(65z=0\), so the complete real count space is

\[
\boxed{n=(17,40,2,0)^{\mathsf T}.}
\]

The direct zero-count certificate is

\[
y=\frac1{65}(64,0,0,1,-4,1),
\qquad yA=(0,0,0,1),\qquad yt=0.
\]

## A forced all-ones vector

The actual characteristic polynomial and its full square-free minimal polynomial are

\[
\chi_{59}(x)=(x+5)^{41}(x-11)^{14}(x-15)^2q(x),
\qquad q(x)=x^2-21x+94,
\]

\[
m(x)=(x+5)(x-11)(x-15)q(x).
\]

Both quadratic eigenvalues are simple. The repeated rational eigenspaces have their actual ranks 41, 14, and 2. For \(q(\theta)=0\), the frozen field class supplies

\[
(\beta_0,\beta_2,\beta_3,\beta_{16})
=\left(1,\frac72-\frac\theta4,6-\frac\theta2,8-\frac\theta2\right),
\qquad
h_i(\theta)=h_0(\theta)\beta_i^2,
\]

where \(h_i(x)=16Q_i((x-11)/2)\). The projector normalization is \(h_0(\theta)/m'(\theta)\), using the full minimal polynomial.

The field's rank-one projector gives one rational sign per actual coordinate, and conjugation preserves that same sign. After this common Seidel switch, write the quadratic eigenvector as \(a+\theta b\), with rational coordinate columns \(a,b\). On all three occurring types,

\[
a_j+10b_j=1.
\]

For type 16 this expression would equal 3, but its count is zero. Thus the actual vector satisfies \(\mathbf1=a+10b\), and belongs to the quadratic spectral space. The eigenvector equation gives

\[
Sa=-94b,\qquad Sb=a+21b,
\qquad S\mathbf1=10a+116b.
\]

The last vector has type values \(10,6,2\) on types \(0,2,3\), respectively. Consequently

\[
\mathbf1^{\mathsf T}\mathbf1=59,
\qquad
\mathbf1^{\mathsf T}S\mathbf1=17\cdot10+40\cdot6+2\cdot2=414.
\]

These statements do not require an equitable type partition or a sign description of the repeated rational projectors.

## Bordering contradiction

On the quadratic spectral space, \(S^2-21S+94I=0\). Therefore

\[
\mathbf1^{\mathsf T}(xI-S)^{-1}\mathbf1
=\frac{59(x-21)+414}{q(x)}
=\frac{59x-825}{q(x)}.
\]

Border the actual switched matrix by the all-ones vector:

\[
\widehat S=\begin{pmatrix}0&\mathbf1^{\mathsf T}\\\mathbf1&S\end{pmatrix}.
\]

This is a 60-by-60 Seidel matrix. By the Schur complement and the exact cubic identity

\[
xq(x)-59x+825=(x+5)(x-11)(x-15),
\]

its characteristic polynomial is

\[
\boxed{\chi_{\widehat S}(x)
=\chi_{59}(x)\left(x-\frac{59x-825}{q(x)}\right)
=(x+5)^{42}(x-11)^{15}(x-15)^3.}
\]

The conditional impossibility of precisely this 60-spectrum is established by [regularization](regularization.md), the [four-cycle proof](regularization-cycle.md), and the independent [projection audit](regularization-audit.md) and [support audit](regularization-support-audit.md). It uses only that 60-spectrum and elementary Seidel geometry, ending in an impossible perfect matching on five coordinates. Its proof does not depend on any 59-line candidate list or on source 334, so the border argument is noncircular. Equivalently, \(\widehat S+5I\) would be a positive semidefinite rank-18 Gram matrix for sixty equiangular lines.

## Exact scope and verification

The new [producer](spectral_quadratic_field_no_integer_preflight_source334.py) retains all four original columns and six count rows, proves the complete count vector with an exact left inverse, reconstructs every original deletion polynomial and field-square identity from \(h_i/m'\), and checks the active coordinate functional, two-dimensional coefficient action, scalar moments, resolvent numerator and cubic product. The [certificate](spectral_quadratic_field_no_integer_preflight_source334.json) binds the full incoming B22 leaf identity and the four independent 60-spectrum proof files by SHA-256.

The separate [independent checker](spectral_quadratic_field_no_integer_preflight_source334_numeric_audit.py) reconstructs those identities using standard-library rational arithmetic, without importing a producer, replaying an old classification or running a search. Its [audit record](spectral_quadratic_field_no_integer_preflight_source334_numeric_audit.json) determines numerical acceptance. Neither pass expands a degree-sixty characteristic polynomial or reexecutes the old 60-spectrum proof.

Each single authorized numerical pass had a one-CPU-second hard limit and 0.75-CPU-second working deadline, including imports and output. Both ran exactly once and exited normally. The independent record has a passing audit, true complete-coverage and parent-exclusion flags, and a null failure field.

| Pass | Python CPU before JSON output | Python CPU including JSON output | External user + system CPU |
| --- | ---: | ---: | ---: |
| Production | 0.151349 s | 0.151964 s | 0.16 s |
| Independent audit | 0.069204 s | 0.069600 s | 0.09 s |
| Total | 0.220553 s | 0.221564 s | 0.25 s |

The production [run log](spectral_quadratic_field_no_integer_preflight_source334_run.log) and [timing record](spectral_quadratic_field_no_integer_preflight_source334_time.txt), and the independent [run log](spectral_quadratic_field_no_integer_preflight_source334_numeric_audit_run.log) and [timing record](spectral_quadratic_field_no_integer_preflight_source334_numeric_audit_time.txt), all record successful completion. Final completion-line output and launcher overhead are outside the saved Python after-output checkpoints. The [execution record](spectral_quadratic_field_no_integer_preflight_source334_execution.md) preserves the exact commands and frozen artifact hashes.

The complete producer JSON has SHA-256 f707bb002d1f8aa3f6ca3fc977999d78804a4d0ce449e7b60a24e336716e755b; the independent audit JSON has SHA-256 b721222f9b6980d80af4e79e1cc3deb270b43827121d47b81e48b9ca32a02da3. No LP, count enumeration, new square classification, factorization, pair-kernel scan, or sign assignment search occurred. Source 12 and all preceding B22 artifacts remain frozen.
