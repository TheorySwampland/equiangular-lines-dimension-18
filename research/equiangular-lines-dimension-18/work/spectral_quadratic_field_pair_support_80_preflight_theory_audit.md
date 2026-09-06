# Source-80 independent theory audit

**Hand review: PASS. Independent numerical audit: PASS.** The complete retained leaf requires \(n_{117}+n_{190}+n_{379}=5\), while its projector constraints imply a sum at most four. The hand proof and sole independent numerical audit exclude a Seidel realization throughout the retained domain. Together with the frozen completed incoming coverage, they certify the source-80 parent-spectrum exclusion in B27.

The original hand-review version of the [main proof](spectral_quadratic_field_pair_support_80_preflight.md), SHA-256 `ebc9ae2519cdf5e3cd27ddede36c507465d2892ce4fe8080b95b440b7dff986c`, was read in full. No transcription error or logical gap was found. Its final opening and closing status paragraphs and appended execution record have also passed review. The finalized main proof is frozen at SHA-256 `38b28279cb5bbd499a705f75968e68dd215d0289a26a9770388becc2af7215eb`; its mathematics and displayed values are unchanged. The independent arithmetic core was prepared from raw frozen records and frozen before the producer ran. Its reviewer has never read, imported or replayed the producer implementation. After the producer JSON was frozen, only the data comparator was completed before separate full static review and explicit audit launch authorization.

## Complete domain and raw identity

The incoming tail frame, profile and independent audit cover 281 source-80 field leaves in four branches of sizes 71, 85, 54 and 71. Their unique retained leaf has inherited branch 2, support case 3, original rank-one projection joint class 2, joint leaf index 0 and field-class list \([0]\). Its full order is

\[
I=(0,7,13,117,123,190,205,379).
\]

All eight types are retained, including the three zero entries of the saved integer witness. The other 280 leaf exclusions, and the earlier classification and omission coverage, remain premises of the frozen completed incoming audit. They are not recalculated.

The actual characteristic polynomial is

\[
\chi(x)=(x+5)^{41}(x-7)(x-11)^{11}(x-13)^4(x^2-25x+142).
\]

The complete minimal polynomial has degree six. Consequently the raw degree-five ordinary polynomials obey \(h_t(x)=32Q_t((x-11)/2)\). The scale is 32. The repeated eigenspaces at 11 and 13 retain dimensions 11 and 4.

The raw characteristic polynomial, minimal polynomial, all eight \(h_t\), field-square identities, scaled norms, six ordinary target rows and full \(7\times8\) matrix have been independently checked by hand. The raw \(F\)-record has the fixed factor product

\[
F(y)=2y^{10}(y+2)(y-1)^4\left(y^2-\frac32y-3\right),
\qquad y=\frac{x-11}{2}.
\]

Its eight leading coefficients are \((2,-7,-4,34,-26,-23,36,-12)\), followed by ten zeros. The raw derivative target has descending coefficients \((59,118,-413,-838,168,528)\), with zero as the additional norm target.

The full seven-row multiplier

\[
(45,0,0,3,4,-1,1)
\]

has column products \((0,0,0,57,0,57,0,57)\) and target product 285. Thus, with \(d=n_{117}\), \(f=n_{190}\), \(h=n_{379}\),

\[
d+f+h=5.
\]

The full affine solution and its row-elimination proof in the main text also pass review. Its three parameters are \(d,n_{205},h\); the complete matrix has rank five.

## Projector normalization and sign

The raw derivative values are \(m'(7)=4608\), \(m'(11)=1536\), \(m'(13)=-3024\). The resulting complete diagonal arrays agree with the main proof. In particular,

\[
P_7=\frac1{24}uu^{\mathsf T},
\qquad
|u_i|=\alpha_{t(i)},
\qquad
\alpha=(0,0,1,0,1,1,0,2).
\]

For \(q(\theta)=\theta^2-25\theta+142=0\), the raw reference values are \(h_0(\theta)=-203+13\theta\) and \(m'(\theta)=-33489+3639\theta\). Direct field division gives

\[
\frac{(\theta+5)h_0(\theta)}{m'(\theta)}=\frac{605-37\theta}{399}.
\]

Taking traces verifies the complete bilinear formula for the weighted quadratic projector:

\[
G_{t,s}=\frac17(a_t,b_t)
\begin{pmatrix}5&44\\44&390\end{pmatrix}
\begin{pmatrix}a_s\\b_s\end{pmatrix},
\qquad \beta_t=a_t+b_t\theta.
\]

Its normalization does not assume that type 0 occurs. A nonzero eigenvector over \(\mathbb Q(\theta)\) has coordinate ratios \(\pm\beta_t/\beta_s\) relative to any actual nonzero coordinate of type \(s\). One real diagonal switch removes those rational signs for both conjugates. If the projector coefficient is \(\kappa\), its actual diagonal at \(s\) gives \(\kappa\beta_s^2=h_s/m'=\beta_s^2h_0/m'\); hence \(\kappa=h_0/m'\) even when type 0 is absent. The signs of the independent 7-eigenvector remain free.

The exact decomposition is

\[
S+5I=G+\frac12uu^{\mathsf T}+16P_{11}+18P_{13}.
\]

The repeated projectors remain full positive semidefinite matrices. The argument forces parallel vectors only when a displayed Cauchy--Schwarz inequality attains equality.

## Capacity and coexistence

The five kernel entries used by the proof are

\[
G_{117,117}=\frac{19}7,
\quad G_{190,190}=\frac{27}{14},
\quad G_{379,379}=\frac{13}7,
\quad G_{117,190}=\frac{15}7,
\quad G_{190,379}=\frac{12}7.
\]

All five have been independently verified from the raw field formula. No complete pair sweep is required.

The global capacities follow from the stated principal positive semidefinite blocks:

* Type 117 has block \(4I_d-(12/7)J_d\), so \(d\le2\).
* Each 7-sign class of type 190 has block \(4I_k-(10/7)J_k\), so each class has at most two coordinates and \(f\le4\).
* Two type-379 coordinates with equal 7-sign would have residual magnitude at least \(20/7\), exceeding their residual diagonal \(8/7\). Hence \(h\le2\).

For a type-379/type-190 pair, the weighted \(P_{13}\) squared bound is \(32/49\). Equal 7-signs give a squared residual at least \(144/49\), which is impossible. Opposite signs permit only the Seidel value \(+1\). Therefore \(h,f>0\) forces one common sign for all type-379 coordinates and the opposite sign for all type-190 coordinates, giving \(h\le1,f\le2\).

For a type-117/type-190 pair, the weighted \(P_{13}\) bound is \(8/7\). The only allowed Seidel value \(+1\) attains its negative endpoint, so the type-190 Gram vector is \(-1/2\) times the type-117 vector. If both types occur, all type-117 vectors coincide, contradicting the known inner product of any two distinct such coordinates. Thus \(d\le1\). All type-190 \(P_{13}\)-vectors also coincide. The remaining block is then

\[
16P_{11}[190]=4I_f-\frac32J_f-\frac12\varepsilon\varepsilon^{\mathsf T}\succeq0.
\]

Its all-ones quadratic form is \(4f-(3/2)f^2-(1/2)(\sum\varepsilon_i)^2\), which is negative for every integer \(f\ge3\). Hence \(d,f>0\) also implies \(f\le2\).

The four cases in the main proof are exhaustive and each gives \(d+f+h\le4\). This contradicts the complete count identity. No eigenspace of multiplicity greater than one was replaced by scalar signs, and no sign assignment or count vector was searched.

## Independent numerical record

The independent checker was executed exactly once after the frozen producer JSON and complete checker received the required reviews and explicit launch authorization. The command, issued from the repository root, was

```sh
UV_CACHE_DIR=/private/tmp/source80-independent-audit-uv /usr/bin/time -p uv run --no-project --python /usr/bin/python3 research/equiangular-lines-dimension-18/work/spectral_quadratic_field_pair_support_80_preflight_audit.py b80ac2cca7ccc04266e04597cdff0d8a3758c4788c403368ce75872169df3c0d > research/equiangular-lines-dimension-18/work/spectral_quadratic_field_pair_support_80_preflight_audit_run.log 2>&1
```

It exited 0. The frozen JSON reports `status="pass"`, `audit_complete=true`, `assessment_complete=true`, `parent_excluded=true`, and no failure. Complete incoming scope, the sole full retained leaf, the full affine equality space and the comparison with the frozen producer output all passed. It reconstructed all eight rational and quadratic projector diagonal entries and exactly the five specified kernel pairs, verified all seven count rows and all eight multiplier products, and checked the fixed scalar capacity and saturation inequalities. All 281 incoming leaf identities were matched; the prior mathematical certificates and classifications remain frozen premises.

The process had a 1.5-second working deadline and a two-second total CPU limit including imports and output. Its CPU checkpoint was 0.222120 seconds before JSON writing and 0.225823 seconds through JSON writing and output hashing. The latter excludes final completion-line printing, interpreter teardown and launcher overhead. The actual `/usr/bin/time -p` record, retained with stdout and stderr, is `real 0.60`, `user 0.34`, `sys 0.09`. No second execution was attempted.

| Frozen evidence | SHA-256 |
| --- | --- |
| [Producer JSON](spectral_quadratic_field_pair_support_80_preflight.json) | `b80ac2cca7ccc04266e04597cdff0d8a3758c4788c403368ce75872169df3c0d` |
| [Independent checker](spectral_quadratic_field_pair_support_80_preflight_audit.py) | `86efc627541199da9dd83eee32f675cf17e46c65c49fb4198c4887cd9749ebf4` |
| [Independent audit JSON](spectral_quadratic_field_pair_support_80_preflight_audit.json) | `b3d514b57fa217a1d25ec8dcb941cc2d2d26eb018f10fc497115829455521015` |
| [Independent audit run log](spectral_quadratic_field_pair_support_80_preflight_audit_run.log) | `f7c843154b89d49de843b4e8f03cff2912e2ede28a357343b8254943ddc22848` |

The complete numerical result agrees with the hand proof: the required special count is five and its maximum projector capacity is four. No complete pair scan, LP, count-vector or global sign-assignment search, new square-class classification, factorization or prior-certificate replay occurred. All previously completed source-968, source-217 and other frozen evidence remains unchanged.
