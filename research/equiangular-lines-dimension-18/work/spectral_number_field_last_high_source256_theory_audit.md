# Source 256 independent audit

The independent exact audit passes and proves that the complete remaining source-256 projection-frame leaf cannot contain a Seidel matrix. This excludes source 256 within the inherited spectral/deletion framework. This note does not independently repeat earlier global enumeration or claim to settle another source.

The [auditor](spectral_number_field_last_high_source256_audit.py) implements rational polynomial division, the extended Euclidean algorithm, and multiplication-map traces using only the Python standard library. It imports neither the diagnostic producer nor another audit implementation. The [audit result](spectral_number_field_last_high_source256_audit.json) binds every input and the auditor by SHA-256, verifies the entire diagnostic, and records the exact count-row multiplier needed for the short contradiction.

## Scope

The hash-bound [frozen frame audit](spectral_number_field_projection_frame_audit.json) records exactly one complete surviving source-256 branch, with key `(0, 0)`, and the 22 allowed types listed in the [preflight theory](spectral_number_field_last_high_preflight.md). The new audit checks agreement among this complete branch, the [frozen frame output](spectral_number_field_projection_frame.json), the [factor profile](spectral_resultant_squareclass_profile.json), the [ordinary deletion record](spectral_deletion_resume_record/6a5def4358271409436015f4a649f3b2218511a2f4c6baebb6486f81ed1b3920.json), and the [diagnostic output](spectral_number_field_last_high_source256_preflight.json). Its coverage conclusion relies on the existing complete frame audit; it does not infer completeness from a single witness.

The audited spectrum is

\[
\begin{aligned}
q(x)&=x^4-47x^3+801x^2-5853x+15506,\\
m(x)&=(x+5)(x-11)(x-13)q(x),\\
\chi(x)&=(x+5)^{41}(x-11)^{12}(x-13)^2q(x).
\end{aligned}
\]

The \(13\)-eigenspace has dimension two. No step replaces it with a one-dimensional eigenspace or assumes that its coordinate vectors have a fixed direction.

## Independent reconstruction

For every allowed type, the auditor reconstructs

\[
h_t(x)=64Q_t\!\left(\frac{x-11}{2}\right),
\qquad
w=\frac{h_0(\theta)}{m'(\theta)}\in\mathbb Q(\theta),
\qquad q(\theta)=0.
\]

Its own extended Euclidean algorithm computes the inverse of \(m'\) modulo \(q\). It checks all 22 identities \(h_0\beta_t^2=h_t\pmod q\). A field trace is computed as the trace of multiplication by a polynomial in the basis \(1,\theta,\theta^2,\theta^3\); the audit does not take the producer's trace recurrence or kernel values as inputs to this reconstruction. These traces independently reproduce \(T\), all eight recorded moments, and \(T_5\). An exact positive LDL decomposition checks \(T\succ0\), and multiplication checks its supplied inverse.

The ordinary target is reconstructed from

\[
\frac{\chi'}{\chi/m}
=41\frac{m}{x+5}+12\frac{m}{x-11}
+2\frac{m}{x-13}+(x+5)(x-11)(x-13)q',
\]

followed by \(x=2y+11\) and division by \(64\). Frame row scales are recomputed from rational denominators. This reproduces every entry of the complete \(17\times22\) count matrix and its target.

The audit verifies the full \(17\times17\) left transformation of the augmented matrix and checks every RREF pivot. Its 11 nonzero rows establish rank at least 11. Independently, the reported affine parametrization supplies a particular solution and 11 kernel columns with an identity block on the free coordinates; the auditor checks them against the reconstructed original matrix. These columns establish rank at most 11, so the matrix rank and augmented rank are both 11 and the complete affine solution space has dimension 11. This argument does not assume that a merely supplied left transformation is invertible.

All 253 unordered weighted-kernel entries are recomputed directly as

\[
g_{tu}=\operatorname{Tr}\!\left((\theta+5)w\beta_t\beta_u\right).
\]

Each is also checked against the independently reconstructed bilinear form. The audit verifies both exact Cauchy sign certificates for every pair, all 16 complementary zero-row pairs, all 22 capacities, and the 16 fixed triple certificates for types 40 and 182. These fixed small determinant checks are certificate verification; no search over count vectors or residual graphs is performed.

## Projector argument

The common rational coordinate signs supplied by the simple-quartic frame theorem allow a Seidel switching after which

\[
S+5I=G+16P_{11}+18P_{13},
\]

with \(P_{11},P_{13}\succeq0\), of ranks 12 and 2. They retain arbitrary orientations. The diagonal entries are

\[
a_t=(P_{11})_{ii}=-\frac{Q_t(0)}{64},
\qquad
b_t=(P_{13})_{ii}=\frac{2Q_t(1)}{99},
\qquad
g_{tt}=5-16a_t-18b_t.
\]

For \(n_t=n>0\), its within-type residual Gram block has diagonal \(5-g_{tt}\) and off-diagonal entries \(\pm1-g_{tt}\). If \(e\) counts negative switched Seidel pairs, positive semidefiniteness implies

\[
0\le\boldsymbol1^{\mathsf T}R\boldsymbol1
=n\bigl(4-n(g_{tt}-1)\bigr)-4e.
\]

At type 33, \(g_{33,33}=3/2\), so \(n_{33}\le8\). At types 522, 550 and 1331, the respective diagonal kernel entries are \(69/22,39/11,51/11\), all greater than 3. Two occurrences would already have a negative two-by-two residual determinant: the absolute value of either permitted off-diagonal residual exceeds its diagonal. Hence

\[
n_{33}\le8,
\qquad n_{522},n_{550},n_{1331}\le1.
\]

These four bounds suffice for the closure. The other audited capacities and the rank-two triple determinants are not needed in the final contradiction.

## Complete leaf contradiction

The audited count-row multiplier proves, for every count vector in the complete leaf,

\[
\boxed{n_{33}-n_{182}+n_{522}+n_{550}+n_{1331}=10.}
\]

Because counts are nonnegative and the last three positive terms are each at most one, this identity forces \(n_{33}\ge7\). Type 33 therefore occurs.

The raw endpoint calculation gives \(b_{33}=0\) and \(a_{550}=a_{1331}=0\). A zero diagonal in a positive semidefinite matrix forces its entire row and column to vanish. Thus both residual projectors vanish in each entry joining type 33 to type 550 or 1331. The independently reconstructed kernel entries are

\[
g_{33,550}=2,
\qquad
g_{33,1331}=0.
\]

Either simultaneous occurrence would force an off-diagonal Seidel entry to equal 2 or 0, contradicting its required value in \(\{-1,1\}\). Consequently \(n_{550}=n_{1331}=0\). The same count identity now gives

\[
10=n_{33}-n_{182}+n_{522}\le8+1=9,
\]

a contradiction. The additionally audited incompatibility between types 33 and 182 is unnecessary. Sign conventions cannot remove the two required obstructions: changing a chosen square-root sign can only negate 2 or 0, which remains outside \(\{-1,1\}\).

The contradiction applies to the complete leaf, rather than only its previously stored witness. A separate read-only theoretical reviewer also checked this implication before numerical certification.

## Execution record

Exactly one mathematical audit process was run:

```sh
UV_CACHE_DIR=/private/tmp/equiangular-source256-independent-audit-uv uv run python research/equiangular-lines-dimension-18/work/spectral_number_field_last_high_source256_audit.py
```

The computation deadline was 1.5 process CPU seconds, with a two-second total limit. Timing uses process CPU time from process creation, so imports are included. A profiling timer bounds computation; output retains a profiling timer and the process CPU resource limit. No second mathematical execution was used.

| Checkpoint | Process CPU seconds |
| --- | --- |
| Before output serialization | 0.106999 |
| After JSON write and replacement | 0.107353 |
| After output hash, before final completion line | 0.107390 |

The last checkpoint excludes printing that final completion line and interpreter teardown. It is not presented as a complete external process measurement. The tool reported exit code zero, and the audit JSON records `audit_complete: true` and `source_256_excluded_by_verified_certificate: true`.

| Artifact | SHA-256 |
| --- | --- |
| Independent auditor | `9ca237762855ebacc68df21adf7f9dc3a7b760873952a41d559862b58de01165` |
| Independent audit output | `fbf875ce73b9145bbb5a98178c02bb2a0ff0721a29b1236f5c096c9a84a34962` |
| Audited diagnostic output | `b6b3860c650512d121ae49c360fb6ebc6fd3a2174d1c56464bb113ddef26f898` |

The complete input manifest is in the audit output. Frozen producer and input artifacts were not edited.
