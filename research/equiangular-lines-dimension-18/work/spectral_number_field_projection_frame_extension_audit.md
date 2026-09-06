# Projection frame extension arithmetic audit

The independent arithmetic audit passes all 37 frozen mixed-factor parents and all 44 feasible field leaves. It confirms 30 excluded parents and seven retained parents within the extension scope. Every inherited projection and norm identity, complete ordinary target, frame matrix, and primal or Farkas certificate is verified. There is no pending parent or failure.

## Frozen artifact

| Artifact | SHA-256 |
| --- | --- |
| [Producer](spectral_number_field_projection_frame_extension.py) | `8482ff0b887872f3d9273e3b130266b19e06cdfea57dee686ca43772a6e98800` |
| [Producer output](spectral_number_field_projection_frame_extension.json) | `0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7` |
| [Independent auditor](spectral_number_field_projection_frame_extension_audit.py) | `18f8e94ea88491db2e26588e929f57567351b7ae01eda05b6792981723c7f228` |
| [Audit output](spectral_number_field_projection_frame_extension_audit.json) | `e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802` |

The auditor receives the exact producer and output digests as required command-line arguments. It binds the complete frozen square-class extension and its independent audit, their inherited manifest, and every consumed ordinary, norm, and original projection record. The final manifest verifies 162 distinct files. The producer output remains unchanged after the audit, including its deliberately false `independent_audit_complete` field; completion is asserted in the separate audit artifact.

## Independent method

The auditor uses only Python standard-library arithmetic and file handling. It imports neither the producer, Sage, an older executable auditor, nor the linear-program solver. It performs no LP solve, polynomial factorization, number-field square decision, numerical embedding calculation, or prime search. Factor irreducibility, true spectral multiplicity, deletion interlacing, and preceding discarded alternatives are inherited through the verified frozen audit chain.

For each parent, it multiplies all distinct metadata factors together with \(x+5\) to reconstruct the entire minimal polynomial \(m\), and verifies total characteristic-polynomial degree \(41+\sum_j r_j\deg q_j=59\). It identifies the chosen simple irreducible factor \(q\), independently inverts \(m'\) modulo \(q\) with rational polynomial Euclid, and reconstructs every coefficient of the full ordinary target from

\[
G=41\frac{m}{x+5}+\sum_j r_jq_j'\frac{m}{q_j}.
\]

Each allowed deletion polynomial is returned to the original variable by integer Horner arithmetic. For every saved non-reference comparison, the auditor verifies its rational root vector, saved ratio, square congruence, and \(h_r\beta_i^2=h_i\pmod q\). It computes the weight \(h_r(m')^{-1}\pmod q\), reconstructs the trace form using Newton power sums through \(3\deg q-3\), verifies its positive rational LDL decomposition, and checks every entry of its proposed inverse product.

Every upper-triangular frame coordinate and positive denominator scale is rebuilt. The auditor verifies all scaled outer-product columns and target entries, appends the complete ordinary system, and checks the two omitted ordinary solver rows are universal multiples of the count row. Farkas evaluation is nonnegative on every permitted column and strictly negative on the full target. A primal witness has distinct allowed support indices, positive counts summing to 59, and exact equality in every ordinary and frame row.

The mathematical projector argument is covered by the separate [theory and schema audit](spectral_number_field_projection_frame_extension_theory_audit.md). This arithmetic audit certifies the implementation of that necessary condition and the supplied numerical certificates.

## Identity and coverage

The auditor verifies ordered equality with every feasible leaf in the frozen extension and its earlier audit. It preserves `norm_joint_class_index`, `number_field_class_index`, the complete allowed list, and all six fields of `inherited_projection_identity`. For each leaf, the norm joint class leads to the compact inherited index, which in turn identifies the original projection source and joint class. The original support-case index is checked in the frozen `spectral_projection_support.json`, and the actual projection-source allowed columns must agree.

Parentwise unions are used only for coverage counts. Alternative leaves remain separate, including overlaps and alternatives belonging to parents already excluded by another route. The field class and representative are selected inside the corresponding norm branch; no root is transferred from another class or reference. A completed parent is appended atomically only after every expected leaf is verified. The audit's incomplete-result policy leaves every other selected parent pending and never counts it as excluded.

| Verified statistic | Count |
| --- | ---: |
| Parent | 37 |
| Feasible input leaf | 44 |
| Input parentwise allowed-type union | 631 |
| Input leaf-weighted allowed type | 710 |
| Non-reference positive root certificate | 666 |
| Trace form and inverse | 44 |
| Upper-triangular frame row | 361 |
| Farkas certificate | 36 |
| Allowed-column use on infeasible leaf | 624 |
| Rational witness | 8 |
| Rational witness with fractional count | 2 |
| Retained parent | 7 |
| Retained parentwise allowed-type union | 81 |
| Retained leaf-weighted allowed type | 86 |

The retained source IDs are \(93,120,146,164,235,280,408\). Source 146 retains two leaves; every other retained parent has one. The 30 parent exclusions belong to this 37-parent scope. They must be deduplicated against other frozen routes before changing a canonical exclusion total. Feasible rational counts do not construct an integral multiset, compatible signs, or a Seidel matrix.

## CPU record

The auditor was prepared and syntax checked before its single actual run. The exact invocation was

```sh
/usr/bin/time -p env UV_CACHE_DIR=/private/tmp/codex-uv-cache OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 uv run --offline --no-project python research/equiangular-lines-dimension-18/work/spectral_number_field_projection_frame_extension_audit.py --expected-producer-sha256 8482ff0b887872f3d9273e3b130266b19e06cdfea57dee686ca43772a6e98800 --expected-output-sha256 0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7
```

The five-second CPU limit includes imports; the working deadline is 4.5 seconds, reserving the remainder for output and shutdown. The successful process checkpoint is 0.564583 CPU seconds before serialization. The external [timing record](spectral_number_field_projection_frame_extension_audit_time.txt) reports 0.52 user plus 0.06 system seconds, approximately 0.58 whole-command CPU seconds, and 0.65 seconds wall time. The command exited with status zero; [its log](spectral_number_field_projection_frame_extension_audit_run.log) records the completed result.

The preceding sole producer run used approximately 7.63 external CPU seconds within its ten-second limit. Its `/usr/bin/time -l` wrapper reported a final sandbox-denied `kern.clockrate` query after the successful producer had written its complete output; that diagnostic did not trigger another run. The two external CPU measurements total approximately 8.21 seconds. File/hash/schema inspection, code preparation, and the independent theoretical review are outside these two numerical-pass measurements. No numerical profiling pass or replay was performed.
