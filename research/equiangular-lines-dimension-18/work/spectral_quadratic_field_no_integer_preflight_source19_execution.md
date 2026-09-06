# Source 19 execution record

The exact source-19 producer and its genuinely independent arithmetic checker each ran once and exited with status 0. Both had a one-CPU-second hard limit and a 0.75-second working deadline, including imports and output. There was no retry, prior-classification replay, or additional mathematical pass.

## Production

The invocation from the repository root was:

~~~sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache /usr/bin/time -p uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_preflight_source19.py > research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_preflight_source19_run.log 2> research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_preflight_source19_time.txt
~~~

The output has true assessment-complete, complete-incoming-coverage and parent-excluded fields, and a null failure field. The producer's historical independent-audit flag remains false. The exact pass retained all six permitted types and all seven ordinary/norm rows, all three B22 leaf identities, the prior support rejection and the four original projection identities. It reconstructed raw deletion and field-square data before checking the direct count lower bound and decisive projector capacity.

Python reported 0.192021 CPU seconds before JSON output and 0.192896 seconds after JSON output, including imports. External timing reports 0.23 elapsed seconds, 0.17 user CPU seconds and 0.03 system CPU seconds.

## Independent audit

The sole checker invocation was:

~~~sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache /usr/bin/time -p uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_preflight_source19_numeric_audit.py > research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_preflight_source19_numeric_audit_run.log 2> research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_preflight_source19_numeric_audit_time.txt
~~~

The independent checker passes, with true completion and whole-parent exclusion flags and a null failure field. It reconstructs the full ordinary target and six deletion polynomials by direct polynomial arithmetic and binomial expansion, all six quadratic root identities, the seven-row count certificate, the exact type-107 projector data, and the residual capacity. Its complete source and branch identities bind all incoming alternatives to the frozen independent audits. It imports no producer, field helper, old executable auditor or mathematical library.

Python reported 0.191300 CPU seconds before JSON output and 0.191734 seconds after JSON output, including imports. External timing reports 0.33 elapsed seconds, 0.26 user CPU seconds and 0.03 system CPU seconds. The mathematical process and timing wrapper both completed normally.

## Frozen artifact

| Artifact | SHA-256 |
| --- | --- |
| [Producer](spectral_quadratic_field_no_integer_preflight_source19.py) | 46d417a6e7e224b5a985feaee2514df7090c858ce97adc9a469483f410fb4ba3 |
| [Production certificate](spectral_quadratic_field_no_integer_preflight_source19.json) | 05bb3943809b18ad282c235c6e2e373e335cd2ad8daa14fb7c69943ad9709feb |
| [Theory audit](spectral_quadratic_field_no_integer_preflight_source19_theory_audit.md) | 32896520520abefde3fb45328027c85062ad1babfb373a8653bcd1ec3d752139 |
| [Independent checker](spectral_quadratic_field_no_integer_preflight_source19_numeric_audit.py) | 65d73f927a5fe1bbebd0ae5dd10294fe1360877b84038bc0dfd591d49cb613f8 |
| [Independent audit result](spectral_quadratic_field_no_integer_preflight_source19_numeric_audit.json) | 380fce403d9517f0962eb82e45f3664f913143b393b2675c760c04acfef2151e |

The two after-JSON checkpoints sum to 0.384630 Python CPU seconds. Final completion-line output and launcher overhead are outside that sum. Static metadata extraction, hashes, AST parsing and pure hand review are separate from these two numerical-pass measurements. Source 12, source 334 and all preceding B22 records remain unchanged.
