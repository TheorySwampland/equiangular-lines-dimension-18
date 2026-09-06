# Source 19 quadratic residual capacity

Source 19 is excluded: its complete retained count equations force at least four vertices of deletion type 107, while a positive semidefinite residual permits at most two. The [independent hand audit](spectral_quadratic_field_no_integer_preflight_source19_theory_audit.md) and [sole independent arithmetic audit](spectral_quadratic_field_no_integer_preflight_source19_numeric_audit.json) both pass, including complete coverage of every inherited alternative.

## Complete count certificate

The frozen [B22 frame](spectral_quadratic_field_frame.json) and [independent audit](spectral_quadratic_field_audit.json) retain one source-19 leaf: inherited branch 0, support case 1, old projection joint class 0, field class `[0]`, joint leaf 0. Its complete type order is \(I=(1,4,10,49,82,107)\), with full column matrix and target

\[
A=\begin{pmatrix}
1&1&1&1&1&1\\
1&1&1&1&1&1\\
-8&-8&-8&-8&-8&-8\\
-11&-10&-9&-8&-6&-5\\
4&3&0&7&6&7\\
7&4&0&7&0&4\\
3&-6&8&27&4&-54
\end{pmatrix},
\qquad
t=\begin{pmatrix}59\\59\\-472\\-562\\272\\320\\0\end{pmatrix}.
\]

The first six rows are the ordinary polynomial coefficients; the last is the signed quadratic norm row. Every actual nonnegative count vector satisfies \(An=t\). The exact multiplier

\[
y=\frac1{146}(-236,0,0,-38,-2,-27,5)
\]

has

\[
yA=(0,0,1,0,0,-3),\qquad yt=-12.
\]

Thus \(n_{10}-3n_{107}=-12\), and nonnegativity immediately gives

\[
\boxed{n_{107}\ge4.}
\]

No integrality or uniqueness claim is needed.

## Residual capacity

The actual characteristic and minimal polynomials are

\[
\chi_S(x)=(x+5)^{41}(x-9)^2(x-11)^{10}(x-13)^4q(x),
\qquad q(x)=x^2-25x+138,
\]

\[
m(x)=(x+5)(x-9)(x-11)(x-13)q(x).
\]

Both quadratic roots are simple; the repeated rational projector ranks are \(2,10,4\) at \(9,11,13\). The original deletion transform is \(h_i(x)=32Q_i((x-11)/2)\). Type 107 has

\[
Q_{107}(y)=y^5+y^4-8y^3-5y^2+7y+4,
\qquad Q_{107}(-1)=Q_{107}(1)=0,\quad Q_{107}(0)=4.
\]

Since \(m'(11)=16\cdot2\cdot(-2)\cdot(-16)=1024\), its projector diagonals are

\[
(P_9)_{jj}=(P_{13})_{jj}=0,
\qquad (P_{11})_{jj}=128/1024=1/8.
\]

Let \(J\) be the type-107 coordinates, with \(|J|=k\ge4\). At either simple quadratic root, all projector diagonals on \(J\) are the same nonzero field value. Relative to any actual coordinate of \(J\), rank-one minors force every amplitude ratio to be \(\pm1\). These signs are rational and fixed by conjugation, so one coordinate switch makes both conjugate projector blocks constant simultaneously. This leaves the repeated rational eigenspaces unrestricted.

After this switch, the weighted quadratic contribution

\[
C=(\theta+5)P_\theta+(25-\theta+5)P_{25-\theta}
\]

is constant on \(J\times J\). Its diagonal, and therefore its entire block value, is \(5-16(1/8)=3\). The residual

\[
R=S+5I-C=14P_9+16P_{11}+18P_{13}\succeq0
\]

has diagonal 2 on \(J\), and every off-diagonal entry there is \(S_{uv}-3\le-2\). Hence

\[
0\le\mathbf1^{\mathsf T}R[J,J]\mathbf1
\le2k-2k(k-1)=2k(2-k).
\]

A positive count must satisfy \(k\le2\), contradicting \(k\ge4\). At the lower bound four, the upper quadratic-form value is already \(-16\).

## Coverage and verification

The other two B22 leaves are the singleton types 8 and 27, each already independently excluded. The earlier support case 2 / old projection joint class 1 is also excluded; its eigenvalue-9 projector would have rank 2 supported on fourteen coordinates, violating the principal Seidel submatrix trace bound \(324\le240\). The other two old projection joint classes have complete saved Farkas certificates. The [theory audit](spectral_quadratic_field_no_integer_preflight_source19_theory_audit.md) gives their full identities and hand checks. No alternative domain is merged with the retained six-column domain.

The [new producer](spectral_quadratic_field_no_integer_preflight_source19.py) reconstructs all six original deletion transforms, the full multiplicity-weighted target, all six frozen field-square identities and the complete seven-row system, then checks the direct count multiplier and only the decisive type-107 projector value. Its [certificate](spectral_quadratic_field_no_integer_preflight_source19.json) binds all three B22 leaf identities, the support rejection, original projection identities, and frozen input hashes. The separately written [independent checker](spectral_quadratic_field_no_integer_preflight_source19_numeric_audit.py) verifies those data from raw polynomials without importing the producer or an old executable auditor; its [audit record](spectral_quadratic_field_no_integer_preflight_source19_numeric_audit.json) supplies numerical acceptance.

Each numerical pass ran exactly once, with a one-CPU-second hard limit and a 0.75-second working deadline, including imports and output. Both commands exited normally. The independent record passes, with true completion and whole-parent exclusion flags and a null failure field.

| Pass | Python CPU before JSON output | Python CPU including JSON output | External user + system CPU |
| --- | ---: | ---: | ---: |
| Production | 0.192021 s | 0.192896 s | 0.20 s |
| Independent audit | 0.191300 s | 0.191734 s | 0.29 s |
| Total | 0.383321 s | 0.384630 s | 0.49 s |

The production [run log](spectral_quadratic_field_no_integer_preflight_source19_run.log) and [timing record](spectral_quadratic_field_no_integer_preflight_source19_time.txt), and the independent [run log](spectral_quadratic_field_no_integer_preflight_source19_numeric_audit_run.log) and [timing record](spectral_quadratic_field_no_integer_preflight_source19_numeric_audit_time.txt), record the sole successful passes. Final completion-line output and launcher overhead are outside the Python after-output checkpoints. The [execution record](spectral_quadratic_field_no_integer_preflight_source19_execution.md) preserves the exact invocations and frozen artifact identities.

The producer JSON has SHA-256 05bb3943809b18ad282c235c6e2e373e335cd2ad8daa14fb7c69943ad9709feb; the independent audit JSON has SHA-256 380fce403d9517f0962eb82e45f3664f913143b393b2675c760c04acfef2151e. No LP, full affine-space computation, pair-kernel scan, new square decision, factorization, count enumeration, or sign search ran. All earlier artifacts remain frozen.
