# Source-968 integer count exclusion

The complete retained source-968 leaf has no nonnegative integer count vector. Three integer combinations of its count equations force \(n_{75}\) to be a multiple of 3 strictly between 3 and 6. Together with the frozen complete incoming coverage, this excludes the source-968 parent spectrum. The [independent numerical audit](spectral_quadratic_field_no_integer_source968_preflight_audit.json) passes, and the argument has a separate [theory audit](spectral_quadratic_field_no_integer_source968_preflight_theory_audit.md). This conclusion concerns source 968 within the inherited complete spectral/deletion framework.

The characteristic polynomial is

\[
\chi(x)=(x+5)^{41}(x-11)^{10}(x-13)^2q(x)r(x)^2,
\qquad
q(x)=x^2-21x+94,
\quad
r(x)=x^2-24x+139.
\]

## Complete domain and count equation

The frozen [B22 frame](spectral_quadratic_field_frame.json), [profile](spectral_quadratic_field_profile.json) and [independent audit](spectral_quadratic_field_audit.json) have exactly one inherited source-968 branch: support case 1, family `rank_two`, original projection joint class 3. This branch has two field leaves. Leaf 1, field-class list \([1]\), contains only type 2 and is already certified infeasible. Leaf 0, field-class list \([0]\), is the unique retained leaf, with the full allowed order

\[
I=(1,3,5,13,14,25,59,75).
\]

There are no omitted all-zero leaves or support-rejected branches at this stage. The original inherited domain of nine types agrees with the sole feasible joint class in [the source-968 low-rank record](spectral_low_rank_projection_screen_record/source-968.json). Earlier exclusions and deletion completeness remain bound to the completed incoming audit. The new proof applies to all eight retained types, including the two zero coordinates in the saved rational witness.

Let \(n_t\) count coordinates of ordinary deletion type \(t\). Each \(n_t\) must be a nonnegative integer. The complete necessary system is \(An=b\), with seven ordinary rows and one scaled field-norm row. Every entry is given in the [full preflight matrix](spectral_quadratic_field_no_integer_source968_preflight.md); its target is

\[
b=(59,59,-472,-139,1018,-160,-320,0)^{\mathsf T}.
\]

For the ordinary rows, put

\[
m(x)=(x+5)(x-11)(x-13)q(x)r(x),
\qquad D(x)=\frac{\chi(x)}{m(x)},
\qquad h_t(x)=64Q_t\!\left(\frac{x-11}{2}\right).
\]

The principal-deletion identity, divided by the common factor \(D\), gives

\[
\sum_{t\in I}n_th_t(x)=\frac{\chi'(x)}{D(x)}.
\]

After substituting \(x=2y+11\) and dividing by 64, its descending coefficients are the first seven rows of \(An=b\).

For the last row, let \(q(\theta)=0\). The frozen square roots \(\beta_t=u_t+v_t\theta\) satisfy \(h_t(\theta)=\beta_t^2h_1(\theta)\), with \(h_1(\theta)\ne0\). The previously audited orthogonality equation for the two simple conjugate \(q\)-eigenvalues is \(\sum_tn_t\operatorname{N}(\beta_t)=0\). Since

\[
\operatorname{N}(u+v\theta)=u^2+21uv+94v^2,
\]

its scaling by 2 gives the row

\[
(2,-5,18,-45,-8,-28,-32,80),\qquad b_8=0.
\]

The second quadratic factor \(r\) has multiplicity two in \(\chi\); this multiplicity is retained in the ordinary target reconstruction. The norm row uses the simple factor \(q\).

## Three integer row certificates

In the full eight-row order, use

\[
\begin{aligned}
\lambda_D&=(-1496,0,0,248,152,94,53,-1),\\
\lambda_L&=(-3374,0,0,774,349,164,59,6),\\
\lambda_U&=(-1948,0,0,388,203,98,63,2).
\end{aligned}
\]

The complete column and target evaluations are

\[
\begin{array}{c|rrrrrrrr|r}
&1&3&5&13&14&25&59&75&\lambda b\\\hline
\lambda_D A&0&0&0&78&0&0&0&-104&0\\
\lambda_L A&-130&0&0&0&0&-65&0&1105&3510\\
\lambda_U A&0&0&0&0&130&65&0&455&1950.
\end{array}
\]

Put \(h=n_{75}\). Dividing these equalities by 26, 65 and 65, respectively, gives

\[
3n_{13}=4h,\qquad
17h=54+2n_1+n_{25},\qquad
7h=30-2n_{14}-n_{25}.
\]

The first equality and integrality imply \(3\mid h\). Nonnegativity in the other two gives

\[
\frac{54}{17}\le h\le\frac{30}{7}.
\]

But \(54>51\) and \(30<42\), so \(3<h<6\). There is no multiple of 3 strictly between these consecutive multiples. This contradiction excludes the entire retained leaf, and the completed incoming coverage then excludes source 968.

The full eight-row coefficient and augmented ranks are 6. As an ancillary check, with \(f=n_{25}\) and \(g=n_{59}\), every rational solution is

\[
n=\left(-27+8f+17g,\;48-4f-8g,\;23-\frac{10f+23g}{3},\;\frac{4f+8g}{3},\;15-4f-7g,\;f,\;g,\;f+2g\right).
\]

The three direct certificates exclude every nonnegative integer vector in this equality space; they do not rely on a selected witness or count enumeration.

## Verification record

The [producer](spectral_quadratic_field_no_integer_source968_preflight.py) was executed exactly once using

```sh
UV_CACHE_DIR=/private/tmp/lacia-pair-support-uv-cache uv run python research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_source968_preflight.py > research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_source968_preflight_run.log
```

The command exited 0 with `assessment_complete=true`, `producer_certificate_complete=true` and no `incomplete_reason`. Its [run log](spectral_quadratic_field_no_integer_source968_preflight_run.log) records 0.052326 process CPU seconds through imports and JSON writing, and 0.052361 through output hashing. The producer used a 0.75-second working deadline and a one-second total CPU limit through output.

The [producer JSON](spectral_quadratic_field_no_integer_source968_preflight.json) is frozen at SHA-256 `afceda4c9dc16008d6fed5d1aa9e5f5719602506ed3b465d55c4c6959d789da0`. It binds all six raw inputs, both old leaf identities and the entire retained domain, reconstructs \(\chi,m,h_t\) and the ordinary target from the raw \(F\)-polynomial and factor data, verifies every frozen square identity and norm, and checks all 64 matrix entries, the three direct certificates, the exact interval and full affine/rank certificate.

The [genuinely independent checker](spectral_quadratic_field_no_integer_source968_preflight_audit.py) was prepared from the raw records without reading, importing or replaying the producer implementation. It independently reconstructs the raw \(F\)-polynomial product, full \(\chi,m,h_t\), both variable forms of the derivative target and a separate direct residue formula. It verifies both inherited leaf identities, every retained matrix entry and square/norm identity, all three row certificates, the exact contradiction \(1<h/3<2\), and the complete affine space. Its exact single launch was

```sh
UV_CACHE_DIR=/private/tmp/source968-independent-audit-uv uv run --no-project --python /usr/bin/python3 research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_source968_preflight_audit.py afceda4c9dc16008d6fed5d1aa9e5f5719602506ed3b465d55c4c6959d789da0 > research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_source968_preflight_audit_run.log 2>&1
```

It exited 0 with `audit_complete=true`, `assessment_complete=true`, `parent_excluded=true` and no failure. The audit JSON is frozen at SHA-256 `70de374a9b9dc63943ce6617a9e6cf260fbb986ed5254d56dca7917a2188c5c0`. Its [run log](spectral_quadratic_field_no_integer_source968_preflight_audit_run.log) records 0.058298 process CPU seconds through imports, JSON output and output hashing, within its one-second total CPU limit and 0.75-second working budget.

The final recorded producer and auditor checkpoints sum to 0.110659 process CPU seconds. Both include imports, JSON writing and output hashing, but exclude final completion-line printing, interpreter teardown and launcher overhead. There was one producer execution and one independent audit execution, with no rerun. The producer's pending-independent-audit flags remain unchanged as historical evidence; the separate audit JSON records the completed verification.

No kernel or pair calculation, LP, count-vector enumeration, sign enumeration, new field-square classification, factorization or prior-proof replay is part of this certificate. Source 968 is new B26 evidence; previously completed B25 artifacts remain frozen.
