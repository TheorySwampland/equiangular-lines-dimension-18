# Source 12 execution record

The authorized source-12 production preflight and its genuinely independent arithmetic checker each ran exactly once. Both mathematical processes completed successfully within the one-second CPU limit, including imports and output. There was no retry or mathematical execution for another parent.

## Production

The exact invocation, from the repository root, was:

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache /usr/bin/time -p uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_preflight.py > research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_preflight_run.log 2> research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_preflight_time.txt
```

The process and wrapper returned status 0. The complete five-column, seven-row, fifteen-kernel, two-inherited-leaf scope passed. The output sets `assessment_complete`, `parent_excluded`, and `complete_incoming_coverage_verified` to true and has a null failure field. The independent-audit flag in this historical producer record remains false.

Python reported 0.155557 CPU seconds before JSON output and 0.156276 seconds after JSON output, including imports. `/usr/bin/time -p` reported 0.17 seconds elapsed, 0.14 seconds user CPU, and 0.01 seconds system CPU. The hard limit was one CPU second and the working deadline was 0.75 CPU seconds.

## Independent audit

The exact invocation was:

```sh
/usr/bin/time -l env UV_CACHE_DIR=/private/tmp/equiangular-lines-dimension-18-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_preflight_numeric_audit.py > research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_preflight_numeric_audit_run.log 2> research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_preflight_numeric_audit_time.txt
```

The checker completed successfully and saved `audit == "pass"`, `audit_complete == true`, `parent_excluded == true`, `complete_incoming_coverage_verified == true`, and a null failure field. Its independent implementation reconstructs deletion polynomials by binomial expansion, the complete multiplicity-weighted target, direct quadratic multiplication and two-by-two inversion, all projector data, and the complete count matrix before checking the saved certificates. It does not import the producer, its helpers, or an old executable auditor.

Python reported 0.046230 CPU seconds before JSON output and 0.046525 seconds after JSON output, including imports. The self-reported peak resident set was 45,629,440 bytes. The external wrapper reported 0.06 seconds elapsed, 0.04 seconds user CPU, and 0.01 seconds system CPU, then returned status 1 because its extended timing-statistics query `sysctl kern.clockrate` was denied. This occurred after the mathematical checker had successfully written its complete audit output and completion log. No rerun was performed. The hard and working CPU limits were one second and 0.75 seconds.

## Frozen artifact

| Artifact | SHA-256 |
| --- | --- |
| [Producer](spectral_quadratic_field_no_integer_preflight.py) | `4409d7868de42c38e34d37324bae97bf34e99487cd4faa71d6c742ec3324d847` |
| [Production certificate](spectral_quadratic_field_no_integer_preflight.json) | `246dee291de1d5ccf1c2cde8ab6a2480d54119501d90b97f41236c6cf0287658` |
| [Theory audit](spectral_quadratic_field_no_integer_preflight_theory_audit.md) | `203dc2a3a2b12097f97f09585cb919fc822301cac4ae63b45ed872ee9f1462ae` |
| [Independent checker](spectral_quadratic_field_no_integer_preflight_numeric_audit.py) | `f07df2029e2c22556ff2edd872e8afa1344c7af2cce9b270adbbf126fb7a85db` |
| [Independent audit result](spectral_quadratic_field_no_integer_preflight_numeric_audit.json) | `b3fa55c2dee636675a8ccd286dc15d33bcd492582fce7e7ed165f06930d778a2` |

The two after-JSON checkpoints sum to 0.202801 Python CPU seconds. Final completion-line output and launcher overhead are outside that sum. Read-only metadata extraction, hashing, static AST parsing, and pure hand review are not mathematical-program passes. All original B22 files remain unchanged. The nine-parent metadata selection and the separate unexecuted source-334 hand readiness are recorded in the [readiness note](spectral_quadratic_field_no_integer_preflight_readiness.md).
