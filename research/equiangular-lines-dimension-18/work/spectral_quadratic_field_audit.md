# Quadratic field certificate audit

The single combined independent audit **passes**. It verifies complete coverage of the twelve selected B21 rank-two parents, all thirteen quadratic factors, all twenty-five joint field alternatives, and all 122 permitted-column uses. It confirms the whole-parent exclusions **27, 259, and 1190**. The nine retained parents have nine rational witnesses, three with fractional counts; these are necessary-condition witnesses, not matrix constructions.

The [checker](spectral_quadratic_field_audit.py) uses only the Python standard library. It imports neither producer, arithmetic helper, old executable auditor, Sage, field package, nor LP solver. It makes no new square decisions and performs no integer or polynomial factorization. The [theory audit](spectral_quadratic_field_theory_audit.md) separately proves the exact field-square criterion and reduced signed-norm frame equation; this arithmetic audit verifies the stated certificate scheme on the frozen inputs.

## Frozen artifact

| Artifact | SHA-256 |
| --- | --- |
| [Field partition](spectral_quadratic_field_profile.json) | `8b9d54ec4ce517de4e17906bd9e2e545db8510792d2c68fc6da64ed094743ce4` |
| [Frame certificate](spectral_quadratic_field_frame.json) | `a4ebd099284b8c711ff8c1a39360dfb738f5ee9f4a5a41b366cd9968469f61c0` |
| [Independent checker](spectral_quadratic_field_audit.py) | `a09c9285bfe5e4c80c3b2a9b265361a144e18eaed133ca7308304391f47a78ca` |
| [Independent audit result](spectral_quadratic_field_audit.json) | `9f4465bbdd6f21a3b14cc1ca485846180f8d5aebbb49e8ecd79f6cf6d2ef4158` |

The final record has `audit == "pass"`, `mode == "profile_and_frame"`, and true values for `audit_complete`, `profile_audit_complete`, `frame_audit_complete`, `complete_frozen_incoming_scope_verified`, and `all_selected_parents_audited`. Selected and completed source lists agree; the pending list is empty and the failure field is null. Producer records retain their original false `independent_audit_complete` flags; the separate audit record supplies independent acceptance.

## Exact verification

The checker derives the source selection from the final frozen B21 summary and reconciles its audit, factor profile, support audit, all consumed hashes, original support-case indices, old rank-two joint indices, and ordinary deletion-record identities. Earlier rejected alternatives remain covered by the inherited frozen audits. Every retained alternative receives an explicit ordered identity record; an aggregate count alone is not used as a coverage certificate.

The full minimal polynomial and ordinary target are rebuilt from all metadata factors with their true multiplicities and the multiplicity 41 on \(x+5\). Deletion polynomials are reconstructed by the binomial theorem, independently of the producer's affine Horner implementation. Direct field reduction and a rational two-by-two inverse reconstruct every field value and ratio. The checker verifies the inherited rank-two \(A_i,B_i,C_i\) identities, zero types, and total positivity of every nonzero weight.

The 98 positive square certificates are verified by direct multiplication modulo the selected quadratic. The 25 negative certificates are verified from exact integer square-root interval bounds and exhaustive special-case coverage, without computing new square roots. The complete greedy comparison transcript reconstructs all 26 field classes, including reference separation, membership, and original index order. Cartesian intersections are rebuilt independently for every factor of every branch. Source 259 has two factors and four joint alternatives; its shared zero types and both signed-norm rows remain present. No all-zero alternative was omitted in this input.

Every signed norm and positive denominator-clearing row scale is reconstructed. All full ordinary and frame columns and targets are compared with the saved data. The audit checks 16 Farkas certificates by nonnegative evaluation on every permitted column and strictly negative evaluation on the target. It checks nine rational witnesses for nonnegative counts, total count 59, and equality in every full ordinary and added row, including the two universal rows omitted internally by the solver. It additionally verifies all nine rational witnesses against the full two-by-two trace-frame matrix identity.

The checker separately confirms the [source 27 hand certificate](spectral_quadratic_field.md): the dual vector \((82,0,0,6,-6,5)\) has column evaluations \((21,0,0,259)\) and target evaluation \(-742\). Thus its contradiction is exactly \(21n_2+259n_{89}=-742\).

## Execution

Exactly one combined audit was run, after both producer outputs were final. There was no profile-only audit or duplicate LP verification run. Its whole-process CPU limit was 3 seconds, with a 2.65-second working deadline and a reserve for serialization. The Python process reported 0.215207 CPU seconds before output, including imports. The [external timing](spectral_quadratic_field_audit_time.txt) reports 0.28 user and 0.02 system seconds, with normal exit status; the [run log](spectral_quadratic_field_audit_run.log) records successful completion.

Factor irreducibility, true multiplicity, interlacing, and preceding exclusions are inherited through the identified frozen input chain. The audit establishes this necessary-condition exclusion batch only; the global existence question remains open.
