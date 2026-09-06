# Number-field frame row constraint

The source-69 row condition excludes its second number-field branch, but its first branch survives. Both complete ordinary-plus-frame countspaces have dimension zero, so this tests every possible count vector in the two branches. Source 69 is not excluded, source 256 was not searched, and no global parent-exclusion count changes.

The inputs are the frozen [projection-frame result](spectral_number_field_projection_frame.json), its [numerical audit](spectral_number_field_projection_frame_audit.json), and its [theory audit](spectral_number_field_projection_frame_theory_audit.md). The new [producer](spectral_number_field_frame_row.py) records the exact reduced systems and every feasible row pattern in [the result](spectral_number_field_frame_row.json). A separate [theory review](spectral_number_field_frame_row_theory_audit.md) verifies the count dimensions, row condition, and enumeration completeness.

## Necessary row condition

For source 69, the verified factor identities give

\[
\chi(x)=(x+5)^{41}(x-11)^{10}(x-13)^5q(x),
\qquad
q(x)=x^3-30x^2+279x-818,
\]

and \(m(x)=(x+5)(x-11)(x-13)q(x)\). The producer checks the minimal-polynomial product and the corresponding factorization of the frozen shifted residual polynomial. No new factorization algorithm is run.

Put \(K=\mathbb Q(\theta)\), with \(q(\theta)=0\). The preceding frame argument gives rational coordinate signs \(\varepsilon_a\in\{\pm1\}\) for which \(\varepsilon_a\beta_{t(a)}\) is a \(\theta\)-eigenvector coordinate. After the actual switching \(S'=DSD\), where \(D=\operatorname{diag}(\varepsilon_a)\), the vector \(v_a=\beta_{t(a)}\) satisfies \(S'v=\theta v\). The same switch works at every embedding; this does not assert that a chosen \(\beta_i\) has the same sign at every real embedding.

For an actual row of type \(i\), let \(R_j\) be its signed sum over columns of type \(j\), omitting its diagonal entry. If \(n_j\) is the occurrence count, then

\[
\sum_jR_j\beta_j=\theta\beta_i,
\qquad R_j\in\mathbb Z,
\qquad |R_j|\le n_j-\delta_{ij},
\qquad R_j\equiv n_j-\delta_{ij}\pmod2.
\]

This is a degree-three rational coefficient equation. It must have a solution for every type with \(n_i>0\). Rows of the same actual type may choose different solutions. Absent types are not required rows, and their column sums are zero. The condition treats rows separately and does not enforce compatibility or matrix symmetry between their choices.

## Complete countspace

The branch orders and unique count vectors are

| Branch | Allowed deletion index, in order | Unique count, in the same order | Frame rank | Ordinary plus frame rank |
| --- | --- | --- | --- | --- |
| 0 | 0, 15, 49, 63, 95, 101, 245 | 30, 16, 5, 0, 2, 5, 1 | 6 | 7 |
| 1 | 1, 7, 48, 69, 121, 246 | 33, 11, 3, 5, 6, 1 | 5 | 6 |

For branch 0, the frame rows alone give \(n_{95}=2\), \(n_{49}=n_{101}=5\), and, with \(g=n_{245}\),

\[
n_{63}=2g-2,\qquad n_{15}=19-3g,\qquad n_0=54-24g.
\]

The total count is \(83-24g=59\), so \(g=1\). For branch 1, the frame rows fix \(n_7=11\), \(n_{48}=3\), \(n_{121}=6\), \(n_{246}=1\), and \(n_1+9n_{69}=78\). The total count gives \(n_1+n_{69}=38\), hence \(n_{69}=5\) and \(n_1=33\). Both vectors satisfy every ordinary equation. Their uniqueness is over the rationals, before integrality and nonnegativity are imposed.

## Short contradiction for branch 1

Its type 246 must occur exactly once, and \(\beta_{246}=\theta-11\). The quadratic and linear coefficients in its row equation give

\[
R_7+R_{48}+R_{121}=2,
\qquad
-\frac{21}{2}(R_7+R_{48})-\frac{23}{2}R_{121}+R_{246}=-11.
\]

Subtracting the first relation multiplied by \(-21/2\) yields \(R_{246}-R_{121}=10\). Because the unique type-246 coordinate is the row itself, \(R_{246}=0\). Therefore \(R_{121}=-10\), contradicting \(|R_{121}|\le n_{121}=6\). This excludes the entire branch and needs no parity argument or row enumeration.

The enumeration also finds no solution for required type 121. Its coefficient equations force \(R_{121}=R_{246}+10\); since \(R_{246}=\pm1\), this violates the self-class bound \(|R_{121}|\le5\).

## Complete row result

The producer solves the coefficient equations using pivot types \((0,15,49)\) in branch 0 and \((1,7,121)\) in branch 1. Each pivot matrix has determinant \(1/2\). It enumerates all parity-allowed values of the remaining class sums and retains the uniquely determined pivot solution exactly when it satisfies integrality, parity, and bounds. The independent theory review supplies explicit pivot formulas and proves that this covers the full row-sum space.

| Branch | Present row type | Occurrence count | Free tuples examined | Feasible signed-sum patterns |
| --- | --- | --- | --- | --- |
| 0 | 0 | 30 | 36 | 32 |
| 0 | 15 | 16 | 36 | 26 |
| 0 | 49 | 5 | 36 | 12 |
| 0 | 95 | 2 | 24 | 5 |
| 0 | 101 | 5 | 30 | 12 |
| 0 | 245 | 1 | 18 | 1 |
| 1 | 1 | 33 | 48 | 48 |
| 1 | 7 | 11 | 48 | 30 |
| 1 | 48 | 3 | 36 | 14 |
| 1 | 69 | 5 | 40 | 25 |
| 1 | 121 | 6 | 48 | 0 |
| 1 | 246 | 1 | 24 | 0 |

There are 424 free tuples in total. Branch 0's absent type 63 is never tested as an actual row. Its required type 245 has the unique signed-sum pattern

\[
(R_0,R_{15},R_{49},R_{63},R_{95},R_{101},R_{245})
=(30,16,-5,0,2,5,0).
\]

All 88 feasible patterns from branch 0 and all 117 from branch 1 are retained in the result. The surviving branch is a necessary-condition survivor, not a Seidel matrix construction. No further symmetry, degree, or graph search was run.

## Verification and cost

The sole production calculation used exact Python `Fraction` arithmetic in one process, with a five-process-CPU-second limit including imports. Its recorded pre-output checkpoint is 0.054590 seconds; the launcher-reported checkpoint after output serialization is 0.055254 seconds. An earlier `uv` invocation failed while initializing its default cache, before Python or the producer started. The successful invocation used a writable temporary cache. The [execution record](spectral_number_field_frame_row_time.txt) distinguishes these launcher and computation events.

Independent numerical verification passes in [the auditor](spectral_number_field_frame_row_audit.py) and [its result](spectral_number_field_frame_row_audit.json). Without importing the producer, Sage, SymPy, or a solver, the auditor rebuilds every ordinary and frame equation, proves the full count ranks by integer elimination, and independently enumerates plus-entry counts \(P_j=(R_j+n_j-\delta_{ij})/2\) using integer Cramer's rule. It matches all 424 cases and every complete pattern list. It also verifies the spectral factor identities, frozen hashes, and both short branch-1 contradiction certificates.

The sole independent numerical run had a two-process-CPU-second budget including imports. Its pre-output checkpoint is 0.041038 seconds and its checkpoint after output is 0.041379 seconds. The producer and auditor checkpoints after output sum to 0.096633 seconds; these are not full process-exit or launcher measurements. The producer's `independent_audit_complete` flag remains false by design; the separate audit records its own completion.

The production JSON SHA-256 is `7f15f264a8eeb1afb97c60cd19a57ac1970ca8c4687b72e053205633ff46e9e9`; the independent audit JSON SHA-256 is `b47b5d575131b1943a6e8a3ae35425d4857cd59272d5f331d96f2afdaef687d5`.
