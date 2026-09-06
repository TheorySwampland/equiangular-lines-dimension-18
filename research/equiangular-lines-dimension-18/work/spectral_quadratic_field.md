# Quadratic field refinement

The B22 calculation excludes sources **27, 259, and 1190** from the twelve rank-two parents retained by the frozen B21 summary. The [combined independent audit](spectral_quadratic_field_audit.md) verifies every field partition and every joint-alternative certificate, including complete coverage of all three excluded parents. The other nine selected parents retain rational necessary-condition witnesses. No rank-one parent was assessed in this batch.

The calculation refines the earlier quadratic area squareclasses to exact squareclasses in the quadratic field, then adds the signed-norm equation equivalent to the remaining quadratic trace-frame condition. The [independent theory audit](spectral_quadratic_field_theory_audit.md) proves the square test, exhaustive negative certificates, conjugate-sign rule, and equivalence of the reduced row to the full frame. It also explains why the true eigenvalue multiplicity must be one and why the full minimal polynomial is required.

## Scope

The selected sources are `12, 13, 16, 19, 25, 27, 259, 334, 891, 968, 1105, 1190`. They are reselected directly from the final [B21 summary](spectral_exclusion_summary_frame_extension.json) and [audit](spectral_exclusion_summary_frame_extension_audit.json): each is a remaining parent with a simple quadratic factor and no simple integer root. Source 259 has two simple quadratic factors; the other eleven parents each have one. The selection does not use the temporary preflight file as mathematical evidence.

| Quantity | Count |
| --- | ---: |
| Selected parent | 12 |
| Simple quadratic factor | 13 |
| Old projection alternative | 14 |
| Previously rejected support alternative | 2 |
| Surviving inherited alternative | 12 |
| Inherited parent-union and branch-weighted type | 113 |
| Inherited factor-weighted type | 127 |
| Certified field class | 26 |
| Joint field alternative | 25 |
| Joint-alternative weighted type | 122 |
| Positive square certificate | 98 |
| Exhaustive negative square certificate | 25 |
| Zero factor-type | 3 |
| Appended signed-norm row | 29 |
| Farkas certificate | 16 |
| Retained rational witness | 9 |
| Fractional retained rational witness | 3 |
| Retained parent-union and branch-weighted type | 77 |

The nine retained sources are `12, 13, 16, 19, 25, 334, 891, 968, 1105`. Every old support-case identity and original deletion index is preserved. Source 259 uses all Cartesian choices of its two field partitions, including its zero types; its four joint alternatives receive both quadratic norm rows. No all-zero Cartesian alternative was omitted in this particular input. Alternative domains were neither combined nor replaced by their union.

## Necessary equation

For a selected factor \(q(x)=x^2-tx+p\), let \(q(\theta)=0\). If a field class has nonzero reference \(h_r\), its certificates give

\[
h_i(\theta)=h_r(\theta)\beta_i^2,
\qquad \beta_i=a_i+b_i\theta.
\]

The full ordinary coefficient system already supplies the two residue equations. Orthogonality of the conjugate rank-one eigenspaces adds

\[
\sum_i n_i N_{\mathbb Q(\theta)/\mathbb Q}(\beta_i)
=\sum_i n_i(a_i^2+ta_ib_i+pb_i^2)=0.
\]

The coefficient is the signed norm, not its absolute value. Both real embeddings must use the same coordinate sign; replacing \(\beta_i\) by its negative leaves its norm unchanged. A reference can be absent from the final Cartesian intersection, since its certified identities remain valid for every permitted type. Zero types have root zero.

The exact square test uses rational arithmetic and integer square roots. It handles rational field elements separately, testing both \(A\) and \(A/D\), and records both required signed norm-root failures for a nonsquare \(A+B\sqrt D\). The 25 negative certificates comprise 14 rational-element failures and 11 failures of both signed norm-root candidates; none is merely a rational norm obstruction. The independent checker verifies the saved integer square-root bounds and positive root identities directly, without repeating a square search or importing producer helpers.

## Source 27 certificate

Source 27 has one surviving inherited alternative, with original deletion indices \(2,8,33,89\), and all four types belong to one field class. Here

\[
q(x)=x^2-25x+130,\qquad
(\beta_2,\beta_8,\beta_{33},\beta_{89})
=(1,\theta-7,\theta-9,2\theta-13).
\]

Each normalized deletion polynomial has the form \(Q_i(y)=y^4-10y^2+c_i y+d_i\). The necessary equations use the following exact data.

| Deletion index \(i\) | \(c_i\) | \(d_i\) | \(N(\beta_i)\) |
| --- | ---: | ---: | ---: |
| 2 | -5 | 6 | 1 |
| 8 | -5 | 12 | 4 |
| 33 | -2 | 0 | -14 |
| 89 | 3 | 6 | 39 |

Their targets are \(\sum_i n_i=59\), \(\sum_i c_i n_i=-258\), \(\sum_i d_i n_i=672\), and \(\sum_i N(\beta_i)n_i=0\). Multiplying these equations by \(82,6,-6,5\), respectively, and adding gives

\[
21n_2+259n_{89}
=82\cdot59+6(-258)-6\cdot672
=-742.
\]

This contradicts \(n_i\ge0\). It is the complete saved Farkas certificate \((82,0,0,6,-6,5)\); its four column evaluations are \((21,0,0,259)\). The contradiction can therefore be checked directly without rerunning an LP. Coverage of all earlier alternatives comes from the frozen rank-two and support audits.

## Artifact

The [arithmetic helper](spectral_quadratic_field.py) and [classification producer](spectral_quadratic_field_profile.py) produce the [square certificate and partition record](spectral_quadratic_field_profile.json). The [frame producer](spectral_quadratic_field_frame.py) consumes that frozen record and saves every complete ordinary column, signed-norm column, target, rational witness, and Farkas vector in the [frame record](spectral_quadratic_field_frame.json). The separate [independent checker](spectral_quadratic_field_audit.py) saves its complete branch identities and verification results in the [audit record](spectral_quadratic_field_audit.json). No second field classification or LP run occurred.

The fixed final B21 summary SHA-256 is `76e9e1079373d5d6e14219e0bcc02f9767920d3ceb5fedefa0ce09f64f137c12`; its audit SHA-256 is `5bee537c724d645036be2c9064010d54752a01be45b6222ba2a17217e653c60b`. Each new producer records all consumed input hashes. Factor multiplicity, irreducibility, deletion interlacing, and earlier rejected alternatives are inherited through these frozen identities; they are not reenumerated or refactored.

The frame producer verifies the first three ordinary rows are universal proportional rows before using the inherited phase-one solver, which omits rows 1 and 2 internally. The classification pilot checks the same ordinary-row identities without using an LP solver. Every resulting count certificate is checked against all ordinary rows and all added rows. A parent is complete only after every inherited field alternative is covered; interrupted parents remain pending.

## Cost

| Pass | Authorized whole-process CPU limit | Python CPU before serialization, including imports |
| --- | ---: | ---: |
| Classification pilot | 2 seconds | 0.421373 seconds |
| Joint frame LP | 5 seconds | 0.232119 seconds |
| Combined independent audit | 3 seconds | 0.215207 seconds |

The pilot's [output log](spectral_quadratic_field_profile_run.log) reports successful completion, no failure, and no pending parent. Its [external timing log](spectral_quadratic_field_profile_time.txt) records 0.37 user and 0.07 system seconds; the `/usr/bin/time -l` wrapper returned status 1 because the sandbox denied `sysctl kern.clockrate` while collecting extended timing statistics. This was a timing-wrapper failure, not a producer failure. The pilot was not rerun. The frame used `/usr/bin/time -p`, which completed normally; its [timing log](spectral_quadratic_field_frame_time.txt) records 0.21 user and 0.02 system seconds, and its [output log](spectral_quadratic_field_frame_run.log) reports complete coverage. The single combined audit also completed normally; its [timing log](spectral_quadratic_field_audit_time.txt) records 0.28 user and 0.02 system seconds, and its [output log](spectral_quadratic_field_audit_run.log) reports `pass`. The three Python CPU readings before serialization sum to 0.868699 seconds; the external timings also include launcher overhead.

No Sage, prime factorization, polynomial factorization, new high-degree field calculation, or rank-one extension was run. Passing the remaining rational conditions does not establish integer multiplicities, compatible coordinate signs, or a Seidel matrix. The global existence question remains unresolved.
