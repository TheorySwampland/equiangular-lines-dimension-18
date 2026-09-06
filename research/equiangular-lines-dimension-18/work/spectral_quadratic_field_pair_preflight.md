# Source 129 quadratic projector capacity

Source 129's only retained leaf forces five vertices of deletion type 7. Positivity of the eigenvalue-11 projector permits at most three, so this leaf is impossible and source 129 is excluded. The complete count equations, projector data, and capacity certificate have passed the sole exact production preflight and its separate independent arithmetic audit. Canonical whole-parent bookkeeping and the final publication review are handled separately.

The argument preserves independent rational eigenvector signs at every coordinate. Type 7 has a zero eigenvalue-17 projector row, so those signs disappear from the decisive block. No sign assignment search or graph search is required. The [independent theory audit](spectral_quadratic_field_pair_preflight_theory_audit.md) gives the complete proof from the frozen input.

## Retained scope

The frozen [B23 frame result](spectral_quadratic_field_extension_frame.json) and [its independent audit](spectral_quadratic_field_extension_audit.json) cover all 17 field leaves of source 129. Exactly one remains: inherited rank-one branch 0, support case 1, source `spectral_rank_one_odd.json`, old projection joint class 1, new quadratic field class 1 and joint leaf 1. Its allowed ordinary deletion indices are

\[
I=(2,7,41,60).
\]

The four columns retain their original indices in `spectral_deletion_resume_record/e6ebdfce8059b99a601c45a0231f435fea5177de90c1bad5788ee0c44b2b9162.json`. The B24 preflight binds the earlier profile, frame, their executable producers, their independent audit, the original ordinary and rank-one records, and the spectrum metadata by exact SHA-256. It inherits the other 16 leaves' audited infeasibility without replaying them.

The characteristic and minimal polynomials are

\[
\chi_S(x)=(x+5)^{41}(x-11)^{15}(x-17)q(x),
\qquad q(x)=x^2-23x+118,
\]

\[
m(x)=(x+5)(x-11)(x-17)q(x).
\]

The two quadratic roots \((23\pm\sqrt{57})/2\) and the rational eigenvalue 17 are simple. The two remaining projectors have ranks 15 and 41.

## Complete count equation

With \(n=(a,b,c,d)=(n_2,n_7,n_{41},n_{60})\), the original ordinary rows and the quadratic signed-norm row give

\[
A n=t,
\quad
A=\begin{pmatrix}
1&1&1&1\\
-1&-1&-1&-1\\
-10&-10&-10&-10\\
5&7&11&14\\
23&15&11&2\\
1&-12&-2&16
\end{pmatrix},
\qquad
t=\begin{pmatrix}59\\-59\\-590\\332\\1260\\0\end{pmatrix}.
\]

The ordinary five-row system has rank three and the entire affine solution space

\[
(a,b,c,d)=\left(49+d,\frac{23-3d}{4},\frac{17-5d}{4},d\right).
\]

The final row becomes \(a-12b-2c+16d=(57/2)(d-1)=0\). The complete coefficient and augmented matrices therefore both have rank four, and the unique real count vector is

\[
\boxed{n=(50,5,3,1).}
\]

The output stores a checked left inverse with one six-row multiplier for each count. A short certificate for the decisive count is

\[
y=\frac1{76}(436,0,0,-27,-13,-2),
\qquad yA=(0,1,0,0),\qquad yt=5.
\]

Thus \(n_7=5\) follows from the original equations, rather than from selecting one feasible witness. The preflight reconstructs the ordinary target from the full factorization and actual multiplicities, and reconstructs each original-variable deletion polynomial using

\[
h_i(x)=16Q_i\!\left(\frac{x-11}{2}\right).
\]

## Projector and coordinate sign

For \(q(\theta)=0\), the frozen class supplies

\[
(\beta_2,\beta_7,\beta_{41},\beta_{60})
=(1,13-\theta,15-\theta,17-\theta),
\qquad
w=\frac{h_2(\theta)}{m'(\theta)}
=\frac{-284+47\theta}{34314}.
\]

The preflight checks every identity \(h_i(\theta)=h_2(\theta)\beta_i^2\) directly. The common coordinate switch of the frozen field theory makes the actual quadratic amplitudes equal to these type values at both embeddings. It preserves the Seidel condition. Write \(Q=E_\theta+E_{23-\theta}\) and \(C=(S+5I)Q\) for the switched matrix.

In the ascending basis \((1,\theta)\), the exact trace and weighted trace matrices are

\[
T=\frac1{602}\begin{pmatrix}9&127\\127&1859\end{pmatrix},
\qquad
\Gamma=\frac17\begin{pmatrix}2&29\\29&431\end{pmatrix}.
\]

Here \(T_{ab}=\operatorname{Tr}(w\theta^{a+b})\) and \(\Gamma_{ab}=\operatorname{Tr}((\theta+5)w\theta^{a+b})\). The computed count Gram matrix \(\sum_i n_i b_i b_i^{\mathsf T}\) is \(T^{-1}\), where \(b_i\) is the coefficient vector of \(\beta_i\). The entire weighted quadratic type kernel is

\[
C_{uv}=c_{t(u),t(v)},
\qquad
(c_{ij})=\frac17
\begin{pmatrix}
2&-3&1&5\\
-3&15&9&3\\
1&9&11&13\\
5&3&13&23
\end{pmatrix}.
\]

The rational-17 projector is normalized by \(m'(17)=2112\). Its original diagonal numerators are \((32,0,128,128)\), so

\[
(E_{17})_{uv}=\frac{\sigma_u\sigma_v\alpha_{t(u)}\alpha_{t(v)}}{66},
\qquad (\alpha_2,\alpha_7,\alpha_{41},\alpha_{60})=(1,0,2,2).
\]

Each supported coordinate has its own arbitrary \(\sigma_v\in\{\pm1\}\), including coordinates of the same type. No sign is prescribed at a zero coordinate. The quadratic switch does not fix these rational eigenvector signs.

The remaining projectors satisfy

\[
16E_{11}=S+5I-C-22E_{17},
\qquad E_{-5}=I-Q-E_{17}-E_{11}.
\]

Their type diagonals are

\[
\operatorname{diag}_{I}(E_{11})
=\left(\frac{23}{84},\frac5{28},\frac{11}{84},\frac1{42}\right),
\]

\[
\operatorname{diag}_{I}(E_{-5})
=\left(\frac{1317}{1892},\frac{119}{172},\frac{1297}{1892},\frac{643}{946}\right).
\]

The preflight verifies these values both from the displayed spectral decomposition and directly as \(h_i(\lambda)/m'(\lambda)\) for \(\lambda=11,-5\). The count-weighted traces of \(Q,E_{17},E_{11},E_{-5}\) are \(2,1,15,41\).

## Capacity contradiction

For type 7, \((E_{17})_{vv}=0\). Positivity of \(E_{17}\) makes its whole row zero, regardless of the signs at other coordinates. Every quadratic amplitude of this type is identical after the common switch, so its entire weighted quadratic block has value \(c_{77}=15/7\).

For two distinct type-7 vertices,

\[
16(E_{11})_{vv}=\frac{20}{7},
\qquad
16(E_{11})_{uv}=S_{uv}-\frac{15}{7}\le-\frac87.
\]

If the type has \(k\) vertices, positivity on the all-ones vector gives

\[
0\le\mathbf1^{\mathsf T}(16E_{11})[7]\mathbf1
\le\frac{20k-8k(k-1)}7
=\frac{4k(7-2k)}7.
\]

Hence a positive integer count satisfies \(k\le3\). The forced value \(k=5\) gives the upper bound \(-60/7\), or \(-15/28\) before multiplication by 16, a contradiction. This bound already covers all within-type Seidel signs.

The local two-by-two check gives the additional exact description: \(|7S_{uv}-15|\le20\) forces \(S_{uv}=1\) within this type. Its projector block is therefore \(E_{11}[7]=I_k/4-J_k/14\), whose all-ones value at \(k=5\) is exactly \(-15/28\).

## Complete local pair scope

The unique counts allow nine unordered type pairs, treating a same-type pair as two distinct vertices and omitting \((60,60)\) because \(n_{60}=1\). Five pairs have nonzero rational-17 amplitudes at both endpoints and receive all four local \((s,\tau)\in\{\pm1\}^2\) cases, with \(\tau=\sigma_u\sigma_v\). The other four pairs receive both \(s\) cases with rational cross entry zero. All 28 cases are stored.

For every case, the exact equations used are

\[
r_{ij}=\frac{\tau\alpha_i\alpha_j}{66},
\qquad
e_{ij}=\frac{s-c_{ij}-22r_{ij}}{16},
\qquad
f_{ij}=-Q_{ij}-r_{ij}-e_{ij},
\]

with \(r_{ij}=0\) when an endpoint has zero amplitude. The output checks \(e_{ij}^2\le(E_{11})_{ii}(E_{11})_{jj}\) and \(f_{ij}^2\le(E_{-5})_{ii}(E_{-5})_{jj}\). Twenty-one local cases pass and seven fail. No compatibility search across pairs is performed; local allowed cases are only necessary conditions. None is needed beyond the type-7 capacity proof.

## Verification and cost

The [production script](spectral_quadratic_field_pair_preflight.py) and [complete result](spectral_quadratic_field_pair_preflight.json) bind 11 input files. The sole run completed normally in 0.083103 Python CPU seconds before output and 0.083607 seconds including output. External `/usr/bin/time -p` reports 0.07 user and 0.03 system CPU seconds. The hard budget was one CPU second, including imports and output, with a 0.75-second working deadline.

The [independent numerical checker](spectral_quadratic_field_pair_preflight_numeric_audit.py) and [its passing output](spectral_quadratic_field_pair_preflight_numeric_audit.json) reconstruct the full count system, its affine space and all four count multipliers, every saved quadratic kernel and projector diagonal, all 56 two-by-two determinant values across the 28 cases, and the capacity certificate. The audit also binds all 17 incoming leaf statuses and verifies that leaf 1 is the unique survivor. It imports no producer, field helper, or old mathematical auditor and does not replay earlier mathematical certificates.

The audit's sole run completed normally in 0.077081 Python CPU seconds before output and 0.077469 seconds including output. External timing reports 0.07 user and 0.01 system CPU seconds. Its hard bound was one CPU second, with a 0.85-second working deadline. Its complete flags and whole-source exclusion flag pass, and its failure field is null.

| Actual invocation | Python CPU before output | Python CPU including output | External user + system CPU |
| --- | ---: | ---: | ---: |
| Production preflight | 0.083103 s | 0.083607 s | 0.10 s |
| Independent numerical audit | 0.077081 s | 0.077469 s | 0.08 s |
| Total | 0.160184 s | 0.161076 s | 0.18 s |

Each program ran exactly once. Read-only preparation, hashing, source inspection, and hand theory review are separate from these numerical-pass measurements. The mathematical data and both executable files are frozen; no retry, interruption, or repeated pass occurred.

No LP, integer-count search, new field-square decision, factorization, sign assignment enumeration, or graph search ran. All earlier B23 artifacts remain frozen; no other source was included in this arithmetic pass. Canonical publication owns the final source-ID union separately.
