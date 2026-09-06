# Source-217 integer count exclusion

The sole retained source-217 leaf has no integer count vector: an integer combination of its seven ordinary deletion equations forces \(n_{226}=3/4\). Together with the frozen complete incoming coverage, this gives a parent-spectrum exclusion. The [independent numerical audit](spectral_quadratic_field_pair_support_217_preflight_audit.json) passes, and the argument has a separate [theory audit](spectral_quadratic_field_pair_support_217_preflight_theory_audit.md). This conclusion concerns source 217 within the inherited complete spectral/deletion framework.

The characteristic polynomial is

\[
\chi(x)=(x+5)^{41}(x-9)(x-11)^{11}(x-13)^2(x-15)^2(x^2-19x+82).
\]

## Complete retained domain

The frozen [quadratic field frame](spectral_quadratic_field_remaining_frame.json), [profile](spectral_quadratic_field_remaining_profile.json) and [independent incoming audit](spectral_quadratic_field_remaining_audit.json) cover all 179 source-217 field leaves in three inherited branches of sizes 72, 59 and 48. Exactly one remains rationally feasible; the other 178 are certified infeasible. Three earlier rank-one support cases were rejected before these field leaves were formed.

The remaining leaf has inherited branch 0, support case 1, original rank-one joint class 0, joint leaf index 4 and field-class list \([4]\). Its full allowed deletion-type order is

\[
I=(8,9,20,49,194,211,226,273).
\]

The full domain has eight types even though the stored sample witness has only six positive coordinates. Every hypothetical matrix represented by this leaf must have nonnegative integer type counts \(n_t\), for \(t\in I\), totaling 59. The new argument applies to all such counts.

## Ordinary coefficient certificate

Let

\[
m(x)=(x+5)(x-9)(x-11)(x-13)(x-15)(x^2-19x+82),
\qquad D(x)=\frac{\chi(x)}{m(x)}.
\]

For each allowed type, its ordinary polynomial \(Q_t\) encodes the reduced deletion polynomial

\[
h_t(x)=64Q_t\!\left(\frac{x-11}{2}\right).
\]

The principal-deletion identity \(\sum_i\chi_{S[i]}(x)=\chi'(x)\), after division by the common factor \(D\), therefore gives

\[
\sum_{t\in I}n_th_t(x)=\frac{\chi'(x)}{D(x)}.
\]

With \(y=(x-11)/2\), the resulting seven ordinary coefficient equations are \(An=b\), with descending powers \(y^6,\ldots,1\). Their eight columns, read from the [ordinary source record](spectral_deletion_resume_record/b2079bf244c5bbc373b36b2d1fba43f2264ee24f722a50906a3b912e8e0f6a7e.json), are:

| Type | Ordinary column |
| --- | --- |
| 8 | \((1,2,-6,-9,8,7,-3)\) |
| 9 | \((1,2,-6,-9,9,4,-3)\) |
| 20 | \((1,2,-6,-9,11,7,-6)\) |
| 49 | \((1,2,-6,-8,8,6,-3)\) |
| 194 | \((1,2,-6,-5,6,0,0)\) |
| 211 | \((1,2,-6,-5,8,3,-3)\) |
| 226 | \((1,2,-6,-5,13,-5,0)\) |
| 273 | \((1,2,-6,0,5,-2,0)\) |

The exact target is

\[
b=(59,118,-354,-490,583,312,-264)^{\mathsf T}.
\]

Use the integer row multiplier

\[
\lambda=(-13,0,0,1,3,1,3).
\]

Direct evaluation on every allowed column gives

\[
\lambda A=(0,0,0,0,0,0,16,0),
\]

while

\[
\lambda b=-13(59)-490+3(583)+312+3(-264)=12.
\]

Consequently every count vector in the complete leaf satisfies

\[
\boxed{16n_{226}=12,\qquad n_{226}=\frac34,}
\]

contrary to integrality. This excludes the whole leaf and hence source 217 within the inherited complete spectral/deletion framework.

The [preflight note](spectral_quadratic_field_pair_support_217_preflight.md) and [producer output](spectral_quadratic_field_pair_support_217_preflight.json) retain the additional scaled norm row

\[
(8,-1,-1,-9,6,6,-1,-4),\qquad b_{\mathrm{norm}}=0.
\]

Its multiplier in the proof is zero. The full eight-row system has coefficient and augmented ranks 6. Its complete affine solution, with \(f=n_{211}\) and \(h=n_{273}\), is

\[
n=(1/4+h,\;35/4+f+2h,\;39-f-h,\;1-h,\;37/4-f-2h,\;f,\;3/4,\;h).
\]

Nonnegativity is equivalent to \(0\le h\le1\) and \(0\le f\le37/4-2h\). This parametrization confirms that the fraction \(n_{226}=3/4\) persists over the whole equality space; the integer row certificate already proves the contradiction by itself.

## Verification record

The [producer](spectral_quadratic_field_pair_support_217_preflight.py) was run once using

```sh
UV_CACHE_DIR=/private/tmp/lacia-pair-support-uv-cache uv run python research/equiangular-lines-dimension-18/work/spectral_quadratic_field_pair_support_217_preflight.py > research/equiangular-lines-dimension-18/work/spectral_quadratic_field_pair_support_217_preflight_run.log
```

It exited 0 with `assessment_complete=true`, `producer_certificate_complete=true` and no `incomplete_reason`. Its [run log](spectral_quadratic_field_pair_support_217_preflight_run.log) records 0.124533 process CPU seconds through imports and JSON output, and 0.124616 through output hashing. The producer used a 0.75-second working deadline and a one-second total process CPU limit through output.

The producer output is frozen at SHA-256 `dffa5388ce24091078bf3b0ca9b4ab5cd57ed207d4cf8d93725d3266c5c2827e`. It binds the raw source record and incoming profile/frame/audit, verifies all 179 old leaf identities and statuses against that frozen audit, retains all eight allowed columns and all eight equations, reconstructs \(\chi,m,h_t\) and the ordinary target, and checks the integer multiplier and complete affine solution.

The [separate independent auditor](spectral_quadratic_field_pair_support_217_preflight_audit.py) was written from the raw frozen inputs without reading, importing or replaying the producer implementation. It reconstructs the full characteristic polynomial independently from the ordinary record's \(F\)-polynomial, checks the raw \(h_t\) identities and target, and verifies the complete inherited domain, every matrix entry, the ordinary row certificate and the full affine space. Its exact single launch was

```sh
UV_CACHE_DIR=/private/tmp/source217-independent-audit-uv uv run --no-project --python /usr/bin/python3 research/equiangular-lines-dimension-18/work/spectral_quadratic_field_pair_support_217_preflight_audit.py dffa5388ce24091078bf3b0ca9b4ab5cd57ed207d4cf8d93725d3266c5c2827e > research/equiangular-lines-dimension-18/work/spectral_quadratic_field_pair_support_217_preflight_audit_run.log 2>&1
```

It exited 0 with `audit_complete=true`, `assessment_complete=true`, `parent_excluded=true` and no failure. The audit JSON is frozen at SHA-256 `b72095d546dfa53631b017a8ca9eead72da7a609fb1f932a2a8e8af1850f31d4`. Its [run log](spectral_quadratic_field_pair_support_217_preflight_audit_run.log) records 0.141029 process CPU seconds including imports, JSON output and output hashing, within its one-second total limit and 0.75-second working budget.

The producer's final recorded checkpoint and the auditor's final recorded checkpoint sum to 0.265645 process CPU seconds. Both include imports, JSON writing and output hashing, but exclude final completion-line printing, interpreter teardown and launcher overhead. There was one producer execution and one independent audit execution, with no rerun. The producer's pending-independent-audit fields remain unchanged as historical evidence; completed verification is recorded by the separate audit JSON.

No new kernel or pair calculation, LP, count-vector enumeration or sign enumeration is part of this certificate. The prior 178 infeasibility proofs are inherited from their hash-bound completed audit and are not rerun by the new producer.
