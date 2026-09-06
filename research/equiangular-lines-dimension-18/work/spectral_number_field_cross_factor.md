# Number-field cross-factor orthogonality

Source 120 survives the exact orthogonality condition between its simple rational eigenvalue 13 and its cubic spectral factor. Its complete formal sign-sum solution set has 1,200 vectors, described symbolically without enumeration. A separate exact count certificate excludes source 146's norm-class-0 leaf because it forces \(n_{121}=1/2\). Source 146's norm-class-3 leaf remains retained, so neither result adds a parent-spectrum exclusion.

The [producer](spectral_number_field_cross_factor.py) and [result](spectral_number_field_cross_factor.json) use the frozen [projection-frame extension](spectral_number_field_projection_frame_extension.json), its [independent audit](spectral_number_field_projection_frame_extension_audit.json), the corresponding ordinary deletion records, and the old [rational rank-one data](spectral_rank_one_odd.json) with [their audit](spectral_rank_one_odd_audit.json). The separate [preflight](spectral_number_field_cross_factor_preflight.md) records the complete count-space parametrizations and branch identities. The new signed-sum calculation covers only source 120. Source 146 is used only for the count-integrality certificate below; no other parent's sign system is tested.

## Orthogonality condition

Let \(q(\theta)=0\) be the simple cubic factor, and use the coordinate switch that makes its eigenvector entries \(\beta_{t(v)}\). For a distinct simple rational eigenvalue \(\lambda\), the old rank-one branch gives projector diagonals \(D_i=\delta a_i^2\), with \(a_i\ge0\) rational after a common normalization. The switched \(\lambda\)-eigenvector has coordinates \(\sigma_v a_{t(v)}\), where \(\sigma_v\in\{\pm1\}\) may vary between vertices of the same type.

Symmetry and \(\lambda\ne\theta\) imply

\[
\sum_i z_i a_i\beta_i=0\quad\text{in }K,
\qquad
z_i=\sum_{v:t(v)=i}\sigma_v,
\qquad |z_i|\le n_i,
\qquad z_i\equiv n_i\pmod2.
\]

There is no self-coordinate subtraction. This equality uses one sign-sum vector across all embeddings of the cubic field. If \(a_i=0\), its sign sum is formally arbitrary within the same bounds and parity, but contributes zero to the eigenvector. For an absent type, \(n_i=0\) forces \(z_i=0\).

After a common denominator is cleared, write the power-basis coefficient columns as \(c_i\in\mathbb Z^3\). A necessary parity condition is \(\sum_i n_i c_i\equiv0\pmod2\). Passing this congruence alone does not satisfy the bounded integer sign equation; an exact solution or a complete description is still needed. The derivation and the symbolic solution below received an independent theoretical review.

## Source 120

This is norm class 0, number-field class 0, original support case 1, and rational projection class 0. Its allowed order is

\[
I=(0,11,26,71,215,295).
\]

The complete 12-row ordinary-plus-frame system has coefficient and augmented rank six, fixing

\[
n=(14,29,9,4,3,0).
\]

The producer checks this vector against every original row. The cubic is

\[
q(x)=x^3-38x^2+455x-1658,
\]

and \(q(13)=32\ne0\). The old rational projection branch has \(\lambda=13\), \(\delta=1\), trace 1152, and

\[
D=(64,0,0,64,0,0).
\]

Exact integer-square-root reconstruction gives magnitudes \((8,0,0,8,0,0)\); each square is rechecked against \(D_i/\delta\). Dividing by the first nonzero magnitude gives

\[
a=(1,0,0,1,0,0).
\]

This reconstructs already certified squares; it performs no new square-class decision. The only contributing cubic entries are

\[
\beta_0=1,
\qquad
\beta_{71}=60-\frac{23}{2}\theta+\frac12\theta^2.
\]

Clearing the common denominator 2 gives the only nonzero columns

\[
c_0=(2,0,0)^{\mathsf T},
\qquad c_{71}=(120,-23,1)^{\mathsf T}.
\]

The count-weighted coefficient sum is \((508,-92,4)^{\mathsf T}\), so the modulo-2 test passes. The exact coefficient equations then force \(z_{71}=0\) from the \(\theta^2\) coordinate, followed by \(z_0=0\) from the constant coordinate. Both zero values have the required parity because \(n_0=14\) and \(n_{71}=4\) are even.

The full bounded solution set is

\[
\begin{aligned}
z_0&=z_{71}=z_{295}=0,\\
z_{11}&\in\{-29,-27,\ldots,29\},\\
z_{26}&\in\{-9,-7,\ldots,9\},\\
z_{215}&\in\{-3,-1,1,3\}.
\end{aligned}
\]

All free coefficient columns are zero, and the two nonzero columns are independent. Thus this Cartesian description is complete, with exactly \(30\cdot10\cdot4=1200\) formal vectors. For example, \((0,-29,-9,0,-3,0)\) satisfies every bound, parity requirement, and exact coefficient equation. The signs on zero-amplitude coordinates are redundant; this is not a count of distinct eigenvectors or matrices. No enumeration of these 1,200 vectors was run.

## Source 146 count certificate

For source 146, norm class 0 and number-field class 0, use

\[
I=(0,3,10,11,12,44,56,58,121).
\]

Let \(A\) have these nine type columns, with the seven ordinary coefficient rows followed by the six frozen scaled frame rows, and let \(b\) be the complete 13-entry target. Exact row reduction supplies a rational multiplier \(y\) with

\[
y^{\mathsf T}A=e_{121}^{\mathsf T},
\qquad y^{\mathsf T}b=\frac12.
\]

The stored multiplier in this row order is

\[
y=\left(
\frac{1967040}{299209},0,0,
\frac{375267}{299209},-\frac{298766}{299209},
\frac{303952}{299209},-\frac{342986}{299209},
\frac{7025}{299209},\frac{117}{1094},1,0,0,0
\right)^{\mathsf T}.
\]

The result stores all original columns, the full target, the multiplier, and every exact evaluation. Consequently every count solution satisfies \(2n_{121}=1\), impossible for integer occurrence counts. This certificate applies to the entire leaf, independently of the one free count parameter and without imposing a sign choice or solving an integer program.

The separate norm-class-3 leaf remains rationally feasible in the frozen frame result. This calculation makes no exclusion claim for parent 146 and does not merge the two alternatives.

## Verification and cost

The sole producer pass used standard-library `Fraction` arithmetic and `isqrt` reconstruction, with a two-process-CPU-second limit including imports and JSON output. It solved no LP, enumerated no integer count or sign vector, and performed no graph search. Its CPU checkpoint before output is 0.056396 seconds; its checkpoint after JSON output is 0.056651 seconds. These omit `uv` launcher overhead and complete process-exit work.

The successful invocation was

```sh
uv run --cache-dir /private/tmp/equiangular-frame-row-uv-cache python research/equiangular-lines-dimension-18/work/spectral_number_field_cross_factor.py
```

Its final output was

```json
{"assessment_complete": true, "source120_retained": true, "complete_formal_signed_sum_count": 1200, "source146_norm0_excluded": true, "new_excluded_parent_source_id": [], "process_cpu_seconds_including_import_after_output": 0.056651}
```

The independent [auditor](spectral_number_field_cross_factor_audit.py) and [audit result](spectral_number_field_cross_factor_audit.json) pass. The auditor imports neither the producer nor a solver. It rebuilds the source-120 full count system, verifies rank six and every count equation, reconstructs its selected rational projector diagonals from the ordinary deletion data, verifies the simple eigenvalue through the frozen spectral factor identity, and checks all reconstructed magnitudes, coefficient columns, parity conditions, and symbolic solution ranges. The nonzero-column minor proves completeness without enumerating the formal vectors. For source 146 it verifies every entry of \(y^{\mathsf T}A\) and \(y^{\mathsf T}b\) directly, without relying on the producer's rank metadata.

The sole independent audit invocation was `uv run --cache-dir /private/tmp/equiangular-frame-row-uv-cache python research/equiangular-lines-dimension-18/work/spectral_number_field_cross_factor_audit.py`, with a one-process-CPU-second limit including imports and output. Its checkpoint before output is 0.076296 seconds and its checkpoint after JSON output is 0.076593 seconds. The production and independent after-output checkpoints sum to 0.133244 seconds. Both commands returned exit status zero. The producer's `independent_audit_complete` flag remains false by design; the independent record supplies its own completion status.

The production JSON SHA-256 is `d70ed751810d63b4aceed1de5d1a39436235f45dd82b300ee831c0bbaf08072c`; the independent audit JSON SHA-256 is `1e59e4eecc51ba31e47ddc32dc93126313e3d25fad865eb896018b792612e802`.
