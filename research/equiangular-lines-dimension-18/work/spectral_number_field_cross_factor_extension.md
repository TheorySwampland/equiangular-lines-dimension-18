# Number-field cross-factor extension

Source 235 survives orthogonality between its simple rational eigenvalue 15 and its cubic spectral factor. Its ordinary-plus-frame equations have a three-dimensional rational affine solution space, but nonnegativity forces a unique count vector. For those counts the active sign sums are fixed up to one overall sign. The complete formal aggregate sign-sum description has 286 vectors, including redundant signs on zero-amplitude coordinates. This is a necessary-condition survivor and adds no parent-spectrum exclusion.

The scope is only source 235, norm joint class 9, number-field class 0, original support case 2, and rational projection joint class 1. This is its sole surviving leaf in the frozen [projection-frame extension](spectral_number_field_projection_frame_extension.json); the [independent frame audit](spectral_number_field_projection_frame_extension_audit.json) verifies its full inherited coverage and identity. The [producer](spectral_number_field_cross_factor_extension.py) and [result](spectral_number_field_cross_factor_extension.json) preserve that identity. All earlier cross-factor, row, symmetry, and frame files remain unchanged.

## Unique nonnegative count

The complete allowed order is

\[
I=(1,9,10,33,82,169,261,338,360,434,519).
\]

The full system consists of seven ordinary coefficient rows and six scaled frame rows. Its coefficient and augmented ranks are eight, with free counts \(n_{360},n_{434},n_{519}\). Exact linear combinations of those 13 original rows give

\[
\begin{aligned}
n_{169}+n_{360}&=0,\\
n_{82}+2n_{519}&=2,\\
n_{33}-n_{360}+n_{434}&=2,\\
n_{261}+n_{360}-n_{434}-n_{519}&=-3.
\end{aligned}
\]

Nonnegativity in the first relation forces \(n_{169}=n_{360}=0\). Half the second relation plus the third and fourth gives

\[
n_{33}+\frac12n_{82}+n_{261}=0.
\]

Thus these three counts are also zero. It follows that \(n_{519}=1\) and \(n_{434}=2\). Equivalently, the second, third, and fourth relations give \(n_{519}\le1\), \(n_{434}\le2\), and \(n_{434}+n_{519}\ge3\), forcing both upper bounds to be attained.

All three free parameters are fixed. Appending the five forced-zero count equations raises the rank to eleven and fixes

\[
n=(10,33,12,0,0,0,0,1,0,2,1).
\]

The producer verifies this nonnegative integer vector against every original equation. It stores the original-row multipliers for all four identities and the positive-coefficient zero sum, so the uniqueness proof can be checked without trusting a solver or the RREF pivot path. This proves uniqueness over the nonnegative reals, before imposing count integrality.

## Rational eigenvector data

The old [rank-one data](spectral_rank_one_odd.json) and [their audit](spectral_rank_one_odd_audit.json) identify the simple root \(\lambda=15\), squarefree class \(\delta=2\), and positive projector trace 5120. In the full allowed order,

\[
\frac{D}{\delta}=(0,64,0,0,64,64,0,64,64,64,256).
\]

Exact reconstruction and re-squaring give magnitudes \((0,8,0,0,8,8,0,8,8,8,16)\). Dividing by the nonzero type-9 magnitude yields

\[
a=(0,1,0,0,1,1,0,1,1,1,2).
\]

The selected cubic is

\[
q(x)=x^3-30x^2+283x-838,
\qquad q(15)=32\ne0.
\]

After the cubic eigenvector switch, the cross-factor condition is

\[
\sum_i z_i a_i\beta_i=0\quad\text{in }K,
\qquad |z_i|\le n_i,
\qquad z_i\equiv n_i\pmod2.
\]

The derivation and sign qualifications are recorded in [the preceding cross-factor note](spectral_number_field_cross_factor.md). Signs may differ within a type, and one sign-sum vector must work across every cubic embedding. This extension does not assume that all rows of a type share one coordinate sign.

## Complete sign description

Only types \(9,338,434,519\) are both present and have nonzero rational amplitude. Multiplying all power-basis coefficient columns \(a_i\beta_i\) by 12 gives their integer columns:

| Type | Count | Cleared coefficient column |
| --- | --- | --- |
| 9 | 33 | \((86,-19,1)^{\mathsf T}\) |
| 338 | 1 | \((110,-19,1)^{\mathsf T}\) |
| 434 | 2 | \((206,-31,1)^{\mathsf T}\) |
| 519 | 1 | \((560,-100,4)^{\mathsf T}\) |

The complete count-weighted coefficient sum is \((3920,-808,40)^{\mathsf T}\), so the modulo-2 necessary condition passes. The first three columns have determinant \(-288\), and exact coefficient reduction gives

\[
(z_9,z_{338},z_{434},z_{519})=(-3t,t,-2t,t).
\]

For example, the linear coefficient equation plus 19 times the quadratic coefficient equation gives \(z_{434}=-2z_{519}\). The remaining equations then give \(z_{338}=z_{519}\) and \(z_9=-3z_{519}\). Because \(n_{519}=1\), its parity and bound require \(t=\pm1\). Both choices satisfy all four active bounds and parities.

Types 1 and 10 occur with zero rational amplitude. Their formal sign sums range independently over

\[
z_1\in\{-10,-8,\ldots,10\},
\qquad
z_{10}\in\{-12,-10,\ldots,12\}.
\]

Every absent type has sign sum zero. Hence the full formal solution count is \(2\cdot11\cdot13=286\), proved by this Cartesian description without enumeration. One exact witness in the full allowed order is

\[
z=(-10,-3,-12,0,0,0,0,1,0,-2,1).
\]

The signs on zero-amplitude coordinates do not change the rational eigenvector. The number 286 therefore counts formal aggregate sign-sum vectors, not individual sign assignments, distinct eigenvectors, or Seidel matrices. The count-uniqueness and complete sign arguments also received an independent theoretical review.

## Verification and cost

The single producer run used only standard-library `Fraction` arithmetic and reconstruction of certified integer squares. It performed no LP, integer-count search, sign-vector enumeration, square-class classification, or graph search. Its two-process-CPU-second budget includes imports and JSON output. The checkpoint before output is 0.057600 seconds; the checkpoint after JSON output is 0.057915 seconds. These exclude launcher overhead and complete process-exit work.

The successful invocation was

```sh
uv run --cache-dir /private/tmp/equiangular-frame-row-uv-cache python research/equiangular-lines-dimension-18/work/spectral_number_field_cross_factor_extension.py
```

Its final output was

```json
{"assessment_complete": true, "source_id": 235, "excluded": false, "unique_nonnegative_count": true, "formal_signed_sum_count": 286, "process_cpu_seconds_including_import_after_output": 0.057915}
```

Independent numerical verification passes in [the auditor](spectral_number_field_cross_factor_extension_audit.py) and [audit result](spectral_number_field_cross_factor_extension_audit.json). The auditor imports neither the producer nor a solver. It verifies all five input digests and inherited audit bindings, independently rebuilds the full count matrix and ranks, checks every original-row multiplier and the positive zero sum, and verifies the unique nonnegative count vector. It reconstructs the rational projector diagonals from the ordinary deletion data and checks the simple eigenvalue, magnitudes, all eleven coefficient columns, parity sums, nonzero minor, kernel, bounds, witness, and complete symbolic solution description. No sign vector is enumerated.

The sole independent audit invocation was `uv run --cache-dir /private/tmp/equiangular-frame-row-uv-cache python research/equiangular-lines-dimension-18/work/spectral_number_field_cross_factor_extension_audit.py`, under a one-process-CPU-second limit including imports and output. Its checkpoint before output is 0.076861 seconds and its checkpoint after JSON output is 0.077203 seconds. The production and audit after-output checkpoints sum to 0.135118 seconds. Both commands returned exit status zero. The producer's `independent_audit_complete` flag remains false by design; the independent record supplies its own completion status.

The production JSON SHA-256 is `6b1f6e94272e3e900d26c94d421471714c5be6611753ba3b1ac41be1d8b82e40`; the independent audit JSON SHA-256 is `553f1c3c6a9f93044d81c563d1d00d0fe836ea73bcb40bf97c6f29d2ffafbe99`.
