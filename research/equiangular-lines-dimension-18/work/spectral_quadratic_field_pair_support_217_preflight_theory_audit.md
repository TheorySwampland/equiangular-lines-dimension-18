# Source-217 independent theory audit

**PASS.** The complete retained source-217 leaf has no integer occurrence-count vector. Its seven ordinary coefficient equations force \(16n_{226}=12\), hence \(n_{226}=3/4\). The completed frozen incoming audit excludes every alternative leaf and records the earlier support rejections, so the new certificate excludes source 217 within that audited spectral/deletion framework.

This review covers the mathematical argument in the [closure proof](spectral_quadratic_field_pair_support_217_preflight_closure.md), the frozen [producer output](spectral_quadratic_field_pair_support_217_preflight.json), and a separate [independent exact audit](spectral_quadratic_field_pair_support_217_preflight_audit.json). The independent checker was written from the raw frozen records before reading the producer output schema. It did not read, import or replay the producer implementation.

## Complete scope

The checker verified the SHA-256 and completion status of the incoming frame/profile/audit chain, bound the source-217 raw ordinary record and factor profile, and matched all 179 prior leaf identities and statuses across the frozen records. The three inherited branch sizes are 72, 59 and 48. Exactly 178 leaves have audited infeasible status; the unique retained leaf has inherited branch 0, support case 1, original rank-one projection joint class 0, joint leaf index 4 and field-class list \([4]\). The three earlier rejected support cases also agree exactly between the profile and incoming audit.

The complete retained order is

\[
I=(8,9,20,49,194,211,226,273).
\]

Every one of these eight columns is retained, including the two zero coordinates in the old sample witness. The earlier 178 infeasibility proofs and three support rejections are inherited from their hash-bound completed audit; they were not recalculated in this review.

## Independent reconstruction

Let \(F(y)\) be the degree-17 polynomial encoded by the raw record's 18 descending `F_coefficient` entries. The checker constructs

\[
P(y)=\frac12(y+8)^{41}yF(y)
\]

and independently verifies the full polynomial identity

\[
\chi(2y+11)=2^{59}P(y),
\qquad
\chi(x)=(x+5)^{41}(x-9)(x-11)^{11}(x-13)^2(x-15)^2(x^2-19x+82).
\]

It rebuilds the minimal polynomial \(m\) from all six distinct irreducible factors, verifies its complete coefficients against the frozen records, and forms \(D=\chi/m\). The actual multiplicities 41, 1, 11, 2, 2 and 1 are retained. For every allowed type it reconstructs

\[
h_t(x)=64Q_t\!\left(\frac{x-11}{2}\right)
\]

from the raw ordinary column, verifies the reverse substitution, and obtains the seven-row target directly from \(\chi'/D\). The independent calculation also checks the derivative identity in the raw \(y\)-variable. Thus neither a copied transformed target nor the producer's polynomial arithmetic is used as a premise for the new certificate.

The principal-deletion identity gives \(\sum_t n_th_t=\chi'/D\): each multiplicity can decrease by at most one under a principal deletion, so \(D\) divides every deletion polynomial. On substituting \(x=2y+11\) and dividing by 64, this is exactly the raw ordinary coefficient system. Its descending-coefficient target is

\[
b=(59,118,-354,-490,583,312,-264)^{\mathsf T}.
\]

The checker separately rebuilds all eight field norms from the frozen square-root coefficients in \(\mathbb Q(\theta)\), where \(\theta^2-19\theta+82=0\). For \(\beta=u+v\theta\), the norm is \(u^2+19uv+82v^2\). The raw identities \(h_t(\theta)=\beta_t^2h_8(\theta)\) and \(h_8(\theta)\ne0\) are verified directly. Multiplication by 8 gives the eighth count row

\[
(8,-1,-1,-9,6,6,-1,-4),
\qquad b_8=0.
\]

All 64 matrix entries and all eight target entries agree with the frozen retained leaf and the producer output.

## Integer obstruction

Let \(A\) contain the seven ordinary rows, with columns ordered by \(I\). The exact integer multiplier

\[
\lambda=(-13,0,0,1,3,1,3)
\]

satisfies

\[
\lambda A=(0,0,0,0,0,0,16,0),
\qquad
\lambda b=-767-490+1749+312-792=12.
\]

Each of the eight column products was independently checked. Therefore every solution of the necessary count equations has

\[
n_{226}=\frac{12}{16}=\frac34.
\]

Occurrence counts must be integers. This contradiction does not require a chosen nonnegative witness, eigenvector signs or any projector realization. The coefficient of the field-norm row is zero in the complete eight-row multiplier.

## Complete affine solution

Independent Gauss-Jordan elimination of the full augmented matrix gives coefficient and augmented rank 6, with free coordinates \(f=n_{211}\) and \(h=n_{273}\). Direct substitution in every row and the independent rank computation establish that the full rational solution set is

\[
n=(1/4+h,\;35/4+f+2h,\;39-f-h,\;1-h,\;37/4-f-2h,\;f,\;3/4,\;h).
\]

The complete nonnegative region is

\[
0\le h\le1,
\qquad
0\le f\le\frac{37}{4}-2h.
\]

Necessity follows from coordinates \(n_{273},n_{49},n_{211},n_{194}\). Conversely, the remaining coordinates are nonnegative throughout this region; in particular \(n_{20}=39-f-h\ge119/4+h>0\). The old witness is the point \(f=h=0\), while \(n_{226}=3/4\) is fixed throughout the equality space. The checker also verified the producer's displayed RREF and left-transform certificate against the independently reconstructed full matrix.

## Single execution record

After separate static review, the independent checker was executed exactly once with this command from the repository root:

```sh
UV_CACHE_DIR=/private/tmp/source217-independent-audit-uv uv run --no-project --python /usr/bin/python3 research/equiangular-lines-dimension-18/work/spectral_quadratic_field_pair_support_217_preflight_audit.py dffa5388ce24091078bf3b0ca9b4ab5cd57ed207d4cf8d93725d3266c5c2827e > research/equiangular-lines-dimension-18/work/spectral_quadratic_field_pair_support_217_preflight_audit_run.log 2>&1
```

The command exited 0. The audit reports `status="pass"`, `audit_complete=true`, `assessment_complete=true` and `parent_excluded=true`, with no failure. Process CPU was 0.138710 seconds through verification and imports, before JSON output; the [run log](spectral_quadratic_field_pair_support_217_preflight_audit_run.log) records 0.141029 seconds through JSON output and hashing. This final checkpoint excludes completion-line printing, interpreter teardown and launcher overhead. The process enforced a 0.75-second working deadline and a one-second total CPU limit including imports and output. There was no rerun.

| Frozen artifact | SHA-256 |
| --- | --- |
| Producer output | `dffa5388ce24091078bf3b0ca9b4ab5cd57ed207d4cf8d93725d3266c5c2827e` |
| Independent checker | `acb4e126423c7babbc041e6f44e5c0173e41e5972ec13a79e0323b2bc6b70f3b` |
| Independent audit output | `b72095d546dfa53631b017a8ca9eead72da7a609fb1f932a2a8e8af1850f31d4` |
| Independent audit run log | `c22b93457877e64e0d4e304f4d34c067cc813a1c43ec7dd1f96c74140aadb063` |

The independent audit output records the frozen upstream input digests, all 179 prior leaf identities and statuses, the complete reconstructed polynomial and count data, the new integer certificate and the complete affine verification. No kernel or pair calculation, LP, count-vector search, sign enumeration or prior-certificate recomputation was performed. Only the new independent checker, its JSON output, its run log and this review were written by the reviewer.
