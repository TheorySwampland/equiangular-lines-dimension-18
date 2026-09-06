# Source 280 independent pair audit

The independent audit passes and excludes the complete surviving source-280 leaf. The frame equations force two coordinates of type 742, whereas their residual Gram matrix cannot contain a pair. This is a parent-spectrum exclusion within the inherited spectral and deletion framework; earlier global enumeration was not repeated.

The [independent auditor](spectral_number_field_pair_support_280_preflight_audit.py) reconstructs the mathematics from frozen inputs using its own rational polynomial Euclidean algorithm and traces of multiplication maps. The producer implementation was neither inspected nor imported. The [audit output](spectral_number_field_pair_support_280_preflight_audit.json) verifies the complete [producer certificate](spectral_number_field_pair_support_280_preflight.json), records all input hashes, and marks the source-280 exclusion complete.

## Complete leaf

The hash-bound [frame extension](spectral_number_field_projection_frame_extension.json) and [its independent audit](spectral_number_field_projection_frame_extension_audit.json) retain one complete source-280 leaf. Its identity is norm class 7, number-field class 0, inherited branch 2, support case 6, rank-one projection class 5. The allowed type order is

\[
I=(0,13,21,24,36,249,393,711,742,874,933).
\]

The new audit checks this identity and every allowed type against the old norm record, the rational projection record, the ordinary deletion record, and both prior audits. The rational factors are joined by eigenvalue, so the factor profile's ordering of \(15,9,11\) cannot exchange the \(9\)- and \(15\)-eigenspace data. Complete incoming coverage remains an inherited conclusion of the frozen frame audit.

The spectrum and square-free minimal polynomial are

\[
\begin{aligned}
q(x)&=x^3-38x^2+463x-1786,\\
\chi(x)&=(x+5)^{41}(x-11)^{13}(x-9)(x-15)q(x),\\
m(x)&=(x+5)(x-11)(x-9)(x-15)q(x).
\end{aligned}
\]

The factor multiplicities, degree, trace, and second moment are checked against the frozen records and elementary polynomial identities.

## Compact count certificate

Write the certified cubic square root as \(\beta_t=u_t+v_t\theta+w_t\theta^2\). Define the homogeneous quadratic form

\[
f(u,v,w)=\frac12(v+21w)(-u-11v-125w).
\]

The first factor vanishes at types \(0,13,21,36,249,874\); the second factor vanishes at \(24,393,711,933\). At type 742,

\[
(u,v,w)=(1/4,-13/8,1/8),
\qquad
(v+21w,-u-11v-125w)=(1,2).
\]

Thus \(f(\beta_t)\) is exactly the indicator of type 742 over the entire allowed domain.

The six frozen frame rows, in coordinate order

\[
(u^2,uv,uw,v^2,vw,w^2),
\]

have respective scales \((16,32,32,64,64,64)\). Their integer multiplier

\[
\ell=(0,-2,-42,-11,-356,-2625)
\]

therefore evaluates to \(128f(\beta_t)\) on every type column. The frozen target is

\[
(603902,-232446,10582,90286,-4134,190).
\]

Its product with \(\ell\) is

\[
464892-444444-993146+1471704-498750=256.
\]

Consequently every solution of the complete frame equations satisfies

\[
\boxed{128n_{742}=256,\qquad n_{742}=2.}
\]

The auditor verifies all 11 column products and the target independently after reconstructing the frame rows from the certified \(\beta_t\) and the raw trace form. It also checks the quadratic indicator against the inverse trace form, giving the same target \(2\).

## Residual obstruction

The common coordinate signs from the simple-cubic frame theorem permit a Seidel switching after which the cubic weighted projector has entries

\[
G_{ij}
=\operatorname{Tr}_{\mathbb Q(\theta)/\mathbb Q}
\left((\theta+5)\frac{h_0(\theta)}{m'(\theta)}
\beta_{t(i)}\beta_{t(j)}\right),
\qquad
h_t(x)=64Q_t\!\left(\frac{x-11}{2}\right).
\]

The residual identity is

\[
S+5I=G+R,
\qquad
R=14P_9+16P_{11}+20P_{15}\succeq0.
\]

The raw type-742 ordinary polynomial is

\[
Q_{742}(y)=y^6-y^5-10y^4+12y^3+12y^2-10y.
\]

Its values at \(-1,0,2\) are \(2,0,-4\). The minimal-polynomial derivatives at \(9,11,15\) are \(5376,-5120,-7680\), respectively. Therefore the corresponding projector diagonals are

\[
(P_9)_{ii}=\frac1{42},
\qquad
(P_{11})_{ii}=0,
\qquad
(P_{15})_{ii}=\frac1{30}.
\]

It follows that

\[
g_{742,742}
=5-\frac{14}{42}-\frac{20}{30}=4.
\]

This value is independently reproduced by the auditor's raw field trace. After the common-field switching, any two coordinates of this same type have \(G_{ij}=4\). Their principal residual block would thus be

\[
\begin{pmatrix}
1&s-4\\
s-4&1
\end{pmatrix},
\qquad s\in\{-1,1\}.
\]

The two possible determinants are \(-24\) and \(-8\). Both contradict \(R\succeq0\), so \(n_{742}\le1\). Together with the complete count identity \(n_{742}=2\), this excludes the entire surviving source-280 leaf.

No residual eigenspace orientation or rational-eigenvector sign choice is fixed in this proof. The short obstruction needs only positive semidefiniteness. It does not depend on solving either rational-cubic orthogonality condition or a simultaneous global sign assignment.

## Full diagnostic verification

The independently audited diagnostic is broader than the short proof. The verifier checks:

* Every input identity and the complete sole leaf.
* All 11 identities \(h_0\beta_t^2=h_t\pmod q\), using its own inverse of \(m'\) modulo \(q\).
* The positive trace form, its inverse, the weighted trace form, and all 66 unordered cubic kernel entries.
* The complete \(13\times11\) ordinary/frame matrix and its target, reconstructed from \(\chi'/(\chi/m)\) and the frame identities.
* Every entry of the supplied row transformation, the reduced pivots, and the complete affine parametrization. Seven pivots give rank at least 7; four checked independent kernel columns and a checked particular solution give rank and augmented rank exactly 7, with affine dimension 4.
* All projector diagonals, both rational magnitude arrays and their normalizations \(42,30\), joined by eigenvalue, and the reported rational-cubic and mutual rational orthogonality coefficient arrays.
* All \(66\cdot8=528\) local pair conditions, including every residual value, squared bound, and pass/fail decision.
* Both forms of the compact count certificate and the two negative residual determinants.

For the local checks, write the normalized rational eigenvector magnitudes as \(A_t,B_t\). With independent local pair signs \(r_9,r_{15}\in\{-1,1\}\) and Seidel entry \(s\in\{-1,1\}\), the necessary bound is

\[
\left(s-g_{tu}-\frac{r_9A_tA_u}{3}
-\frac{2r_{15}B_tB_u}{3}\right)^2
\le256(P_{11})_{ii}(P_{11})_{jj}.
\]

These are finitely many local certificate checks. The verifier does not search for compatible global signs or count vectors and does not call an LP solver. Its local conclusions are necessary conditions; the complete exclusion comes from the separately identified count and PSD contradiction.

A separate read-only theoretical reviewer independently checked the indicator form, its target product, \(g_{742,742}=4\), and the resulting contradiction before the numerical audit.

## Execution record

Exactly one mathematical audit process was run after the producer output was frozen:

~~~sh
UV_CACHE_DIR=/private/tmp/equiangular-source280-independent-audit-uv uv run python research/equiangular-lines-dimension-18/work/spectral_number_field_pair_support_280_preflight_audit.py
~~~

The working deadline was 1.5 process CPU seconds, with a two-second total limit through output. Timing uses process CPU time from process creation and includes imports. Profiling timers enforce the working deadline and remain active for final output; the process CPU resource limit also remains active. No second mathematical execution was performed.

| Audit checkpoint | Process CPU seconds |
| --- | --- |
| Before output serialization | 0.079115 |
| After JSON write and replacement | 0.079497 |
| After output hash, before final completion line | 0.079534 |

The last checkpoint excludes printing the final completion line and interpreter teardown; it is not an external measurement of complete process exit. The tool returned exit code zero. The JSON records audit completion and the verified source-280 exclusion, with no failure.

| Artifact | SHA-256 |
| --- | --- |
| Independent auditor | 43c8478b2679e8aadbcb3f9d92f1a75499c98ab8b7859ba647309446d8e26e53 |
| Independent audit output | 195ef497f8fa7a5c07158b3f9bc683bd8bd3b1ccd9e0c1d80d79d93c27d61675 |
| Frozen producer output | 4d2b0cc5e8aa38bfa0b49cd8d26b748f286330c8a556fc581a5a89818f0f17d9 |

The audit output contains the complete input manifest. Source-256 artifacts, other B24 artifacts, and all frozen source-280 producer and input records were left unchanged.
