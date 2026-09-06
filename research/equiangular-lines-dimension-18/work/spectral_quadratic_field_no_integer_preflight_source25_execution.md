# Source 25 execution record

Status: complete. Root fully read the complete main proof, independent root audit, producer, and independent checker, then separately approved their sole executions. The producer and checker each ran exactly once, both returned normal exit code 0, and both completed their checks. Each had a hard whole-process limit of one CPU second and a 0.75-second working deadline including imports, hashing, serialization, and output. No failure or interruption occurred, and no program was rerun.

The producer arithmetic was reviewed at SHA-256 aa09bf76e9e5e0a99b2de01c09d0d02149dcfc60e92ea755d7729c01ad19c37e. Root then requested packaging changes only: exclusive output creation before mathematics, refusal of an existing output, and clearing every conclusion flag after a late failure. The resulting producer has SHA-256 261bcdbb81215dbbd3ce8d9fbc5d2f25a5df6ecc3b1b3c3e82869d78aa8f69f4. Its arithmetic is unchanged, and AST parsing passed without importing or executing it.

The independent checker arithmetic core was frozen before the checker author read the producer, at SHA-256 3dfd20d7296ae71b5037d2ea05430880d8a5583328d1b102ac3e14f6afae1cca. Its binomial polynomial transform, quadratic-pair arithmetic, fixed kernel, and explicit inverse-Gram rank certificates were independently authored and fully read. The final complete adapter and failure handling were reviewed at SHA-256 87ff08794f10f74dc0399e31576c5857dad3ca4a1263def5821185b8b0d45b7c. After the producer succeeded, the checker author changed only the producer-output digest constant. Restoring that single constant exactly reproduced the reviewed hash. The final executed checker has SHA-256 4586ea8b1e1b089d6c4ec0b800fe1ea6be9229584d22fc327db3151359a66362. Neither program changed after its execution.

The actual commands, each invoked once from the repository root after its separate approval, were:

    UV_CACHE_DIR=/private/tmp/equiangular-uv-cache /usr/bin/time -p uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_preflight_source25.py > research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_preflight_source25_run.log 2> research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_preflight_source25_time.txt

    UV_CACHE_DIR=/private/tmp/equiangular-uv-cache /usr/bin/time -p uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_preflight_source25_numeric_audit.py > research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_preflight_source25_numeric_audit_run.log 2> research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_preflight_source25_numeric_audit_time.txt

The saved CPU values and external timing are:

| Program | CPU before JSON output | CPU through JSON output | External user | External system | External real | Exit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Producer | 0.154739 s | 0.155233 s | 0.14 s | 0.02 s | 0.17 s | 0 |
| Independent checker | 0.151164 s | 0.151570 s | 0.18 s | 0.02 s | 0.22 s | 0 |

The two internal samples through flushed JSON output total 0.306803 CPU seconds. These samples precede the completion log; the working timer remained active through that log and its final deadline check. The external timing covers the complete command including process exit. The hard process CPU limit also remained active through output and shutdown.

The frozen producer JSON has SHA-256 ff522e7b102a0e3fa77ce730fa1c181d61e524114adc81c1245588eea10336f0. Its assessment_complete, parent_excluded, and complete_incoming_coverage_verified fields are true, and failure is null. Its independent_audit_complete field remains false because it records the state before the independent checker ran; the producer artifact was not rewritten.

The frozen independent audit JSON has SHA-256 f262467632482309c5735ae6f734da6360c08ef5352541125b0fb189c6a8e0bd. Its audit field is pass; audit_complete, parent_excluded, complete_incoming_coverage_verified, and all_saved_certificate_sections_verified are true; failure is null. It independently verifies all 16 frozen input hashes, the source and producer-output hashes, the complete incoming identity, all three old projection classes, and every saved exact certificate section.

Both JSON files, sources, run logs, and external timing records are frozen. Only the main proof's opening status paragraph and the readiness and execution records were updated after success. No further mathematical execution or replay is authorized.

The certificate checks six full columns and rows, six original deletion transforms and quadratic identities, all 21 fixed quadratic kernel entries, the count certificate, and two fixed five-root representatives. Complete ADE exhaustion and universal dual-lattice arguments remain independently reviewed proof dependencies. No LP, catalog, root search, count or sign enumeration, or previous mathematical replay is in scope.
