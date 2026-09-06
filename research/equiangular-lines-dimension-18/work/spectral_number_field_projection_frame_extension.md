# Number-field projection frame extension

The trace-frame condition completes the next exact count test on all 37 mixed-factor parents retained by the frozen number-field square-class extension. The single production pass processes all 44 feasible field leaves, retaining their projection and norm identities separately. Its independently audited certificates exclude 30 parents within this scope and retain seven parents, with eight feasible leaves. The arithmetic audit passes every leaf; canonical exclusion totals require a separate comparison with other exclusion routes.

## Input and scope

The input is [the frozen number-field square-class extension](spectral_number_field_squareclass_extension.json), SHA-256 `90bbe2ae55b8857d9165b9a106ff7591ccaf7ce2522876e1bc2e472ab1a0aca8`, and [its complete independent audit](spectral_number_field_squareclass_extension_audit.json), SHA-256 `ebc340e01316762da2a065ada7d831d737c31ec34927139f2d1066c2e2443ae5`. Their producer and auditor bindings and the complete inherited manifest were verified before the computation and rechecked by the producer. The frozen B20 frame audit is also bound as the completed preceding frame calculation; it supplies no new mixed-parent exclusion.

The scope contains every retained mixed parent, including any parent already excluded by another support route. There is no filtering by the later canonical union. Parentwise unions contain 631 allowed deletion types, while counting a type separately on every alternative leaf gives 710 allowed-column uses. These two statistics describe different domains: the LP always uses one complete feasible field leaf. Alternative leaves are neither combined nor replaced by their union.

Each output leaf preserves `norm_joint_class_index`, `number_field_class_index`, and the complete `inherited_projection_identity`, including the compact inherited-branch index, original support-case index, projection family, source file and digest, and projection joint-class index. The selected field class is `permitted_class_block[number_field_class_index]` inside that norm branch. All retained input leaves have certified partitions, nonzero references, no zero types, and no conservative fallback.

The retained parents have 21 cubic, 12 quartic, and four quintic selected simple factors. Their 44 feasible leaves comprise 26 cubic, 13 quartic, and five quintic leaves, requiring 361 upper-triangular frame rows and 666 non-reference square-root certificate uses.

## Necessary condition

The [independent theory and schema review](spectral_number_field_projection_frame_extension_theory_audit.md) applies the [B20 projector derivation](spectral_number_field_projection_frame_theory_audit.md) to the mixed-factor setting. Let \(m\) be the entire minimal polynomial of a rational symmetric matrix, and let \(q\mid m\) be the chosen irreducible factor with characteristic-polynomial multiplicity one. Set \(K=\mathbb Q(\theta)\), \(q(\theta)=0\), and \(d=\deg q\).

For each allowed deletion type, the branch supplies a certified comparison with its reference:

\[
h_i(\theta)=h_r(\theta)\beta_i^2,
\qquad
\beta_i=\sum_{a=0}^{d-1}(b_i)_a\theta^a.
\]

Define

\[
T_{ab}=\operatorname{Tr}_{K/\mathbb Q}
\left(\frac{h_r(\theta)}{m'(\theta)}\theta^{a+b}\right),
\qquad 0\leq a,b<d.
\]

The full \(q\)-spectral projector has rank \(d\), and its idempotence gives the necessary count equation

\[
\boxed{\sum_i n_i b_i b_i^{\mathsf T}=T^{-1}.}
\]

The complete \(m\), including all mixed low-degree factors, is required in the denominator. The selected factor must be simple in the characteristic polynomial. Reference occurrence is unnecessary, and changing the sign of a certified \(\beta_i\) leaves the outer product unchanged.

The producer rebuilds deletion values by integer Horner evaluation of \(h_i(x)=2^{e-1}Q_i((x-11)/2)\), where \(e=\deg m\). It directly verifies every stored positive root and ratio congruence before constructing the field trace matrix. It checks positive definiteness, the inverse matrix identity, and each rational upper-triangular equation. A positive integer scale clears denominators jointly for that row's target and every allowed column.

The frame equations are appended to the complete ordinary deletion target. That target is the normalization of

\[
G(x)=41\frac{m(x)}{x+5}
+\sum_j r_jq_j'(x)\frac{m(x)}{q_j(x)},
\]

where the metadata factors have characteristic-polynomial multiplicities \(r_j\). In general \(G\) differs from \(m'\); their residues agree modulo the selected simple factor. The ordinary target must therefore remain complete. The exact `upper_spectrum.phase_one` solver omits its two universal redundant ordinary rows internally; the producer first checks that redundancy and then verifies the returned certificate against every ordinary and frame row.

## Result

| Statistic | Input | After frame test |
| --- | ---: | ---: |
| Parent | 37 | 7 |
| Feasible leaf | 44 | 8 |
| Parentwise allowed-type union | 631 | 81 |
| Allowed type counted on every feasible leaf | 710 | 86 |

The completed pass supplies 36 Farkas certificates and eight rational witnesses, of which two have fractional counts. The audit verifies every one of the 624 allowed-column uses on infeasible leaves and all 86 allowed-column uses on feasible leaves. Every parent has at least one inherited feasible leaf, and a parent is excluded only when all of its leaves have an infeasibility certificate. The following seven parents remain rationally feasible in this count system.

| Source | Feasible norm joint-class index | Allowed-type union | Leaf-weighted allowed type |
| --- | --- | ---: | ---: |
| 93 | 6 | 14 | 14 |
| 120 | 0 | 6 | 6 |
| 146 | 0, 3 | 16 | 21 |
| 164 | 0 | 13 | 13 |
| 235 | 9 | 11 | 11 |
| 280 | 7 | 11 | 11 |
| 408 | 0 | 10 | 10 |

Source 146 also has an infeasible norm leaf 7, and source 93 has an infeasible norm leaf 0. These are retained as separate checked alternatives in the output. For this input, each surviving leaf's `number_field_class_index` is zero; that observation does not replace its norm and projection identity.

The 30 within-scope excluded source IDs are

\[
\begin{gathered}
65,66,89,180,184,200,206,209,211,243,295,300,356,380,384,\\
396,397,469,471,477,492,500,558,625,630,657,680,947,1046,1236.
\end{gathered}
\]

This is a necessary-condition screen. A rational witness does not provide coordinate signs, an integral deletion multiset, or a Seidel matrix. No field square decision, polynomial factorization, integer-count search, graph search, or new support interval was performed.

## Artifact and verification

The [producer](spectral_number_field_projection_frame_extension.py) has SHA-256 `8482ff0b887872f3d9273e3b130266b19e06cdfea57dee686ca43772a6e98800`; [the complete output](spectral_number_field_projection_frame_extension.json) has SHA-256 `0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7`. It contains all roots, trace matrices, inverses, denominator scales, full frame columns and targets, primal or dual certificates, inherited identities, and input digests. Its `assessment_complete` is true, with no pending or active parent. The producer's `independent_audit_complete` remains false so that its own output does not assert an external audit.

The [independent numerical auditor](spectral_number_field_projection_frame_extension_audit.py), SHA-256 `18f8e94ea88491db2e26588e929f57567351b7ae01eda05b6792981723c7f228`, completed its sole pass successfully. Its [audit output](spectral_number_field_projection_frame_extension_audit.json), SHA-256 `e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802`, records `audit_complete: true`, `all_selected_parents_audited: true`, no pending parent, and no failure. It verifies 162 file bindings, all 666 non-reference root certificates, all 44 trace forms and 361 frame rows, and every primal or Farkas certificate. The [audit explanation](spectral_number_field_projection_frame_extension_audit.md) records its scope.

The auditor uses standard-library rational arithmetic, polynomial Euclid, Newton sums, and exact positive LDL decomposition, without importing the producer, Sage, another executable auditor, or the LP solver. It rebuilds the full ordinary target from all spectral factors and rechecks every allowed column and every target coefficient. The original projection source and support-case mapping are checked directly through the inherited norm record, preserving every alternative leaf.

## CPU scope

Exactly one production process was run, with numerical thread counts set to one. Its working timer starts before Sage import and stops mathematical work at 9.2 process CPU seconds, reserving 0.8 seconds of the ten-second whole-process cap for the fail-safe checkpoint and shutdown. A hard ten-second CPU limit is also installed. Incomplete parents would remain pending and would never enter the excluded list.

The completed production checkpoint is 7.335985 process CPU seconds, including imports and calculation, measured before output serialization. The external [timing record](spectral_number_field_projection_frame_extension_time.txt) reports 6.74 user plus 0.89 system seconds, or approximately 7.63 CPU seconds, for the command including the Sage and uv launcher chain. Wall time was 9.05 seconds. These measurements have different scope and precision.

The `/usr/bin/time -l` wrapper returned exit status 1 after the producer completed because the sandbox denied its final `kern.clockrate` query. Its basic user/system/wall timing was already printed, and the complete producer JSON records no failure. There was no second production attempt. The [run log](spectral_number_field_projection_frame_extension_run.log) contains all 37 completion records and the final complete summary.

The sole independent audit is separately limited to five CPU seconds including imports, with a 4.5-second working deadline that reserves time for output. Its checkpoint is 0.564583 process CPU seconds before serialization; the external [audit timing record](spectral_number_field_projection_frame_extension_audit_time.txt) reports 0.52 user plus 0.06 system seconds, approximately 0.58 CPU seconds, and 0.65 seconds wall time. The audit command returned exit status zero. The two external CPU measurements total approximately 8.21 seconds, while the two process checkpoints total 7.900568 seconds and omit final output and launcher overhead.

Code preparation, read-only file/hash/schema inspection, and the independent theoretical review are outside the two numerical-pass measurements; no numerical profiling pass was performed. There was exactly one producer run and one independent arithmetic-audit run.
