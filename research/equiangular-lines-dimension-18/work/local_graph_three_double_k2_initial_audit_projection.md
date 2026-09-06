# Independent projection audit

Status: **PASS** for all eleven frozen \(K=2\) labels and all 396 candidate rows. The independent audit matched 201 retained rows, every generated root set, both actual-anchor constraints, capacities, means, rejection records, and virtual-middle records. This verifies finite necessary projection data; it does not settle the \(K=2\) branch or show that retained rows extend to configurations.

Lacia read the complete [ENTRY.md](../ENTRY.md). No production Python helper was imported, no frozen file was changed, and no count redistribution, LP, or graph search was performed.

## Independent method

The [audit program](local_graph_three_double_k2_initial_audit_projection.py) reconstructs the explicit two Euclidean four-coordinate blocks, their signed single-coordinate weights, the root \(q\) with \(q^2=2\), and the old seven actual-anchor coordinates. It derives all fourteen old projections and all their old anchor signs independently. New roots use the old parts \((f_0-f_3)/2\) for \(M\), and \(\kappa_i-q/2\) for \(H_i\), with \((\kappa_1,\kappa_2,\kappa_3,\kappa_4)=(\lambda_4,-\lambda_3,-\lambda_2,\lambda_1)\).

For each selected pair, Cauchy–Schwarz and the two original sign choices independently determine its residual Gram \(G_z\). The affine residual Gram is \(G_z/2\). Integer-scaled ambient reflections reconstruct the full root set, and every production root is independently embedded from its recorded basis before comparing the sets. The root Gram determinant is checked by the Schur complement over the old determinant 32.

For a candidate old projection \(p\) and assigned anchor signs \(s_j\), the direct residual projection equation is

$$
G_z\alpha=\bigl(s_j-2(p,p_j)\bigr)_{j=1}^2.
$$

In a collinear case the first equation determines the projection, after which both actual-point pairings are recomputed. Root rank eight therefore retains both actual-point constraints. The \(2M\) label selects two distinct actual points of old profile 12; both are subtracted exactly once from class sizes and means.

## Binding and result

The [exact audit output](local_graph_three_double_k2_initial_audit_projection.json) contains the complete fourteen-profile binding: old ID, name, class, root pairings, all seven old anchor signs, coordinates, projection norm, and residual norm. It also contains the complete eleven-label dictionary with source SHA-256, original regime index, both selected actual points, their old-profile multiplicities, and inherited count-vector count. Both frozen JSON copies of the fourteen profiles were compared. The old fourteen-by-fourteen projection Gram and seven-by-seven root Gram matched.

| Old regime | Selected profiles | Inherited vectors | Root lattice | Rank | Roots | Retained rows |
| ---: | --- | ---: | --- | ---: | ---: | ---: |
| 2 | \(12,12\) | 35 | \(D_4+A_3+A_1\) | 8 | 38 | 13 |
| 4 | \(11,12\) | 35 | \(D_6+A_3\) | 9 | 72 | 22 |
| 6 | \(9,12\) | 35 | \(D_6+A_3\) | 9 | 72 | 22 |
| 7 | \(9,11\) | 25 | \(A_5+A_3\) | 8 | 42 | 12 |
| 9 | \(2,12\) | 35 | \(D_6+A_3\) | 9 | 72 | 22 |
| 10 | \(2,11\) | 35 | \(D_6+A_3\) | 9 | 72 | 26 |
| 12 | \(2,9\) | 42 | \(A_5+A_3\) | 8 | 42 | 12 |
| 14 | \(0,12\) | 35 | \(D_6+A_3\) | 9 | 72 | 22 |
| 15 | \(0,11\) | 42 | \(A_5+A_3\) | 8 | 42 | 12 |
| 16 | \(0,9\) | 35 | \(D_6+A_3\) | 9 | 72 | 26 |
| 18 | \(0,2\) | 35 | \(A_5+A_3\) | 8 | 42 | 12 |

Each label has nine remaining old profiles and four sign pairs. All 396 candidate tuples agree, including ID, class, assigned and actual signs, coordinates, norms, basis pairings, acceptance, every applicable rejection reason, and every invalid root pairing indexed in the production root list. All accepted-profile Gram matrices also agree. Rejection counts overlap:

| Criterion | Count |
| --- | ---: |
| Projection squared norm exceeds 5 | 84 |
| Actual-anchor inner product mismatches an assigned sign | 119 |
| Nonintegral pairing with a generated root | 0 |
| Absolute pairing with a generated root exceeds 1 | 84 |

Every retained capacity was recomputed as the remaining normal-class size, further bounded by \(\lfloor4/(d-1)\rfloor\) when \(d>1\). The bound follows from \(0\le n(4-n(d-1))\), using residual norm \(5-d\) and maximum within-type off-diagonal residual pairing \(1-d\).

The frozen single-anchor means were rebased by adding back the selected anchor's self-pairing with its new root, then subtracting both actual selected points. All full-52-point new-root targets, remaining root-pairing sums, and class sizes matched. This independently checks the rebase of frozen mean data; it does not replace their prior analytic derivation.

For regimes 10 and 16, the virtual-middle coordinates, norm, selected-anchor pairings, and every candidate pairing matched. On retained rows the recorded pairing support is \(\{-3,-1,1,3\}\) in both cases. These pairings were recorded without filtering candidates or treating the virtual vector as an actual configuration point.

## Source digest

The audit JSON verifies and records all six frozen source SHA-256 digests. Its complete fourteen-profile and eleven-label bindings refer to the frozen double-core JSON with digest 696ce46b89bc46dba348a89b92f7602b20938729c001738fb9738cec0ede39cf. The primary projection JSON digest is 5248b30ad48be86f3ec2860a1088b80aec9269159c25f4b8d8eb96c5cbe36985.

The audited production Python digest is c6d51f24467866ae343fbdfbbd52f8d58cded218a797e4856f27176847a2585b. The audited production JSON digest is 693fc27c1543ac1a3592ae4d17b4ea894dd5f53abc774618ad10925078af8026.

## Execution record

There were **two mathematical Python executions**, each under a two-second CPU hard limit. A separate initial uv launcher failure happened before Python started and performed no mathematical computation. The [preserved failure record](local_graph_three_double_k2_initial_audit_projection_failed_launch.txt) records that launcher failure and the failed first mathematical execution.

The first mathematical execution matched all fourteen profile tuples and their old fourteen-by-fourteen Gram, then stopped before the eleven case checks. Its adapter compared string entries with integer entries in the old seven-by-seven root Gram. Read-only inspection established that encoding mismatch. Its exact CPU duration was not captured because the failure preceded the timing statement; the enforced upper bound was two seconds, and it is not counted as zero.

The comparison was corrected to exact numeric equality, and failure-path CPU reporting was added. The root agent explicitly authorized one replacement execution. That replacement **passed** and used **0.164673 CPU seconds after writing the audit JSON and summary output, including imports**. Its internal timestamp before output was 0.157729 seconds.

The successful replacement reported eleven cases, 396 candidates, 201 accepted rows, and rejection counts 84, 119, 0, 84 in the order tabulated above. No production computation was rerun. No further mathematical execution followed the successful replacement.
