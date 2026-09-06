# Source-968 independent theory audit

**PASS.** The complete retained source-968 leaf has no nonnegative integer occurrence-count vector. Three exact row identities force \(n_{75}\) to be divisible by 3 and strictly between 3 and 6. Together with the completed frozen incoming coverage, this excludes source 968 within the inherited spectral/deletion framework.

The mathematical argument in the [closure proof](spectral_quadratic_field_no_integer_source968_preflight_closure.md) and [preflight note](spectral_quadratic_field_no_integer_source968_preflight.md) passes independent hand review. The separate [exact numerical audit](spectral_quadratic_field_no_integer_source968_preflight_audit.json) also passes. Its [checker](spectral_quadratic_field_no_integer_source968_preflight_audit.py) was written from the raw frozen records before seeing the producer output schema; it did not read, import or replay the producer implementation.

## Complete scope

The checker verifies all six frozen input hashes and the completion flags of the incoming B22 audit. It matches both old leaf identities and statuses across the frame, profile and audit. There is one inherited branch: branch 0, support case 1, family `rank_two`, original projection joint class 3. Its complete incoming order is \((1,2,3,5,13,14,25,59,75)\), which agrees with the sole feasible original rank-two joint class.

The unique retained field leaf is leaf 0, field-class list \([0]\), with complete allowed order

\[
I=(1,3,5,13,14,25,59,75).
\]

Leaf 1, field-class list \([1]\), contains only type 2 and has audited infeasible status. There are no omitted all-zero or joint classes, and no additional support-rejected branches at this stage. The saved witness has only six positive entries, but both reviews and the new checker retain all eight allowed columns. Earlier exclusions and classification completeness remain premises of their hash-bound completed audit; they are not rerun.

## Raw polynomial and matrix reconstruction

The actual characteristic polynomial is

\[
\chi(x)=(x+5)^{41}(x-11)^{10}(x-13)^2q(x)r(x)^2,
\qquad
q(x)=x^2-21x+94,
\quad
r(x)=x^2-24x+139.
\]

The simple roots belong to \(q\); each root of \(r\) has multiplicity two. These multiplicities are retained throughout the reconstruction.

For \(y=(x-11)/2\), put

\[
a(y)=y^2+\frac y2-4,
\qquad
b(y)=y^2-y-1,
\qquad
K(y)=y(y+8)(y-1).
\]

The raw record's degree-17 polynomial satisfies the fixed product identity

\[
F(y)=2y^9(y-1)^2a(y)b(y)^2.
\]

Its nine leading coefficients are \((2,-7,-4,40,-38,-20,34,1,-8)\), followed by nine zeros, matching all 18 raw coefficients. With \(P(y)=\tfrac12(y+8)^{41}yF(y)\), direct expansion verifies \(\chi(2y+11)=2^{59}P(y)\). The checker independently constructs both sides and the complete minimal polynomial

\[
m(x)=(x+5)(x-11)(x-13)q(x)r(x).
\]

Its transformed monic version is \(K(y)a(y)b(y)\), which agrees with the raw squarefree polynomial. Writing \(D=\chi/m\), the ordinary target is reconstructed both from \(\chi'/D\) and from the independent low-degree identity

\[
T(y)=(53y^2+45y-80)a(y)b(y)+K(y)\bigl(a'(y)b(y)+2a(y)b'(y)\bigr).
\]

Its descending coefficients are exactly

\[
(59,59,-472,-139,1018,-160,-320).
\]

The common factor \(D\) divides every principal-deletion polynomial: each eigenvalue multiplicity decreases by at most one on a principal deletion. Consequently the principal-deletion derivative identity gives \(\sum_t n_th_t=\chi'/D\). The change of variable \(h_t(x)=64Q_t((x-11)/2)\) converts this to the seven raw ordinary count rows. The checker reconstructs every \(h_t\), verifies the reverse substitution, and matches every ordinary column to the raw record.

The eighth row is inherited from the previously audited orthogonality condition for the two simple conjugate \(q\)-eigenvalues. For \(q(\theta)=0\), the frozen \(\beta_t=u_t+v_t\theta\) satisfy \(h_t(\theta)=\beta_t^2h_1(\theta)\), with \(h_1(\theta)=-595+41\theta\ne0\). The checker verifies all eight identities directly from the raw \(h_t\). An additional independent coefficient formula checks the reductions: if

\[
Q_t(y)=y^6+y^5-8y^4+ay^3+by^2+cy+d,
\]

then the constant and linear coefficients of \(h_t(\theta)\) are

\[
\bigl(-14043-1624a+432b-352c+64d,\;833+136a-16b+32c\bigr).
\]

All eight norms \(u_t^2+21u_tv_t+94v_t^2\) are recomputed. Their scaling by 2 gives

\[
(2,-5,18,-45,-8,-28,-32,80),
\qquad b_8=0.
\]

The checker verifies every entry of the complete \(8\times8\) matrix and all eight target entries against both the frozen retained leaf and producer output.

## Three exact certificates

For the full eight-row matrix \(A\), the independently checked integer multipliers are

\[
\begin{aligned}
\lambda_D&=(-1496,0,0,248,152,94,53,-1),\\
\lambda_L&=(-3374,0,0,774,349,164,59,6),\\
\lambda_U&=(-1948,0,0,388,203,98,63,2).
\end{aligned}
\]

All 24 column products and three target products agree with

\[
\begin{array}{c|rrrrrrrr|r}
&1&3&5&13&14&25&59&75&\lambda b\\\hline
\lambda_D A&0&0&0&78&0&0&0&-104&0\\
\lambda_L A&-130&0&0&0&0&-65&0&1105&3510\\
\lambda_U A&0&0&0&0&130&65&0&455&1950.
\end{array}
\]

Dividing by 26, 65 and 65, respectively, and writing \(h=n_{75}\), gives

\[
3n_{13}=4h,
\qquad
17h=54+2n_1+n_{25},
\qquad
7h=30-2n_{14}-n_{25}.
\]

Since \(\gcd(3,4)=1\), the first identity implies \(3\mid h\) for integer counts. Nonnegativity of \(n_1,n_{14},n_{25}\) in the other two gives

\[
\frac{54}{17}\le h\le\frac{30}{7}.
\]

The strict inequalities \(54>3\cdot17\) and \(30<6\cdot7\) imply \(3<h<6\). Equivalently, the integer \(h/3\) would lie strictly between 1 and 2. This is impossible. The argument applies to the entire retained domain and needs no enumeration or chosen witness.

As an ancillary check, independent Gauss-Jordan elimination gives coefficient and augmented rank 6. Direct substitution of the constant and both independent directions in all eight rows proves that the complete rational equality space, parameterized by \(f=n_{25}\) and \(g=n_{59}\), is

\[
n=\left(-27+8f+17g,\;48-4f-8g,\;23-\frac{10f+23g}{3},\;\frac{4f+8g}{3},\;15-4f-7g,\;f,\;g,\;f+2g\right).
\]

The checker also verifies the producer's RREF and left-transform certificate against the independently rebuilt matrix. The old witness is checked at its actual parameters \(f=0,g=27/17\), while retaining all eight types.

## Single execution record

After the required static reviews, the independent checker was executed exactly once from the repository root:

```sh
UV_CACHE_DIR=/private/tmp/source968-independent-audit-uv uv run --no-project --python /usr/bin/python3 research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_source968_preflight_audit.py afceda4c9dc16008d6fed5d1aa9e5f5719602506ed3b465d55c4c6959d789da0 > research/equiangular-lines-dimension-18/work/spectral_quadratic_field_no_integer_source968_preflight_audit_run.log 2>&1
```

The command exited 0. The audit reports `status="pass"`, `audit_complete=true`, `assessment_complete=true` and `parent_excluded=true`, with no failure. Process CPU was 0.057554 seconds through imports and verification, before JSON output. The [run log](spectral_quadratic_field_no_integer_source968_preflight_audit_run.log) records 0.058298 seconds through JSON output and output hashing. This checkpoint excludes final completion-line printing, interpreter teardown and launcher overhead. The process enforced a 0.75-second working deadline and a one-second total CPU limit including imports and output. There was no rerun.

| Frozen artifact | SHA-256 |
| --- | --- |
| Producer output | `afceda4c9dc16008d6fed5d1aa9e5f5719602506ed3b465d55c4c6959d789da0` |
| Independent checker | `56f57f29f2750c34097f5258831c0e598ea516850697cecd1f0ef89453de8063` |
| Independent audit output | `70de374a9b9dc63943ce6617a9e6cf260fbb986ed5254d56dca7917a2188c5c0` |
| Independent audit run log | `83374f24918df3aed679947b461409758d7f774c9c763b8cd076dabd6d29832e` |

The new checker verifies fixed polynomial products and saved square identities; it performs no factorization algorithm or new square classification. No kernel or pair calculation, LP, count-vector search, sign enumeration or prior-proof replay was performed. Only the new independent checker, its JSON output, its run log and this theory review were written by the reviewer. All source-217 and other previously frozen artifacts remain unchanged.
