# Source 79 orthogonality obstruction

The sole surviving source-79 leaf is impossible: the actual signs of its eigenvalue-9 and eigenvalue-14 eigenvectors force one integer to be congruent to both 0 and 2 modulo 4. The argument requires no pair-kernel calculation, enumeration of signs, or linear program. The independent pure-theory review, sole exact producer run, and sole independent arithmetic audit all pass. Source 79 is excluded relative to the complete audited incoming scope.

## Scope

The frozen B24 quadratic profile, frame, and audit cover all 112 source-79 leaves in the two inherited branches: 59 leaves in old rank-one joint class 1 and 53 leaves in old rank-one joint class 2. Exactly one leaf remains rationally feasible. Its identity is inherited branch 1, support case 3, source `spectral_rank_one_general.json`, projection joint class 2, new joint leaf 0, and field-class tuple `(0)`. The separately support-rejected old joint class 0 remains excluded by the frozen input. Thus excluding this sole remaining leaf excludes source 79 relative to the complete audited incoming scope.

Its allowed deletion types, in the fixed order used throughout, are

\[
I=(2,4,8,31,70,98,169,246,552,805).
\]

Each count \(n_i\) is a nonnegative integer. No union of alternative branches is used. The ordinary input is `spectral_deletion_resume_record/1460f7661a67d551d64019ed1a0d1e6f870169a8348d9519442f9098e7c89c58.json`, with SHA-256 `05995a79d4532e7c4cab4d49fb0a4001691a11518e3f100a250419754bf873f2`.

## Count identity

The full eight-row system consists of all seven ordinary rows and the signed quadratic-norm row. In the order \(I\), its rows and targets are

\[
\begin{array}{c|rrrrrrrrrr|r}
 &2&4&8&31&70&98&169&246&552&805&\text{target}\\\hline
R_0&1&1&1&1&1&1&1&1&1&1&59\\
R_1&1&1&1&1&1&1&1&1&1&1&59\\
R_2&-9&-9&-9&-9&-9&-9&-9&-9&-9&-9&-531\\
R_3&-6&-5&-5&-5&-4&-4&-3&-3&-2&0&-285\\
R_4&23&20&21&22&19&20&16&18&19&9&1256\\
R_5&6&5&1&4&3&0&0&3&1&0&210\\
R_6&-14&-11&-6&-14&-11&-5&0&-9&-11&0&-660\\
R_7&1&-1&-1&-4&4&5&-5&11&-16&5&0
\end{array}
\]

The matrix has rank 6. The independent checker verifies a determinant of 2400 for the minor on rows \((R_0,R_3,R_4,R_5,R_6,R_7)\) and types \((2,31,98,169,246,552)\); the two displayed universal row dependencies give the matching upper bound. Only the following six fixed row-space identities are needed. The producer and independent checker verify every column and the target against the original rows.

\[
\begin{aligned}
\text{(A)}\quad &n_8+n_{98}+n_{169}=14,\\
\text{(B)}\quad &3n_{169}+2n_{246}+2n_4+2n_{70}+8n_{805}=18,\\
\text{(C)}\quad &2n_4+n_8+n_{70}+4n_{169}+6n_{805}=13,\\
\text{(D)}\quad &6n_{552}+3n_{169}-2n_{70}=16,\\
\text{(E)}\quad &3n_4+3n_{31}+7n_{70}+3n_{246}+12n_{805}=76,\\
\text{(F)}\quad &2n_2-n_{169}-2n_{70}-6n_{805}=34.
\end{aligned}
\]

The exact original-row multipliers are the following vectors divided by the indicated denominator. Their entries follow \((R_0,\ldots,R_7)\); the zero coefficients retain the two redundant ordinary rows explicitly.

| Identity | Numerator vector | Denominator |
|---|---|---:|
| A | \((-9,0,0,-1,1,-1,1,0)\) | 10 |
| B | \((179,0,0,-9,-11,1,-1,0)\) | 10 |
| C | \((319,0,0,-29,-21,1,1,-2)\) | 20 |
| D | \((-67,0,0,17,8,7,4,-1)\) | 5 |
| E | \((887,0,0,-97,-73,-47,-35,2)\) | 20 |
| F | \((-213,0,0,23,17,13,7,0)\) | 10 |

Identity (B) modulo 2 makes \(n_{169}\) even, while (C) gives \(4n_{169}\le13\). Consequently \(n_{169}\in\{0,2\}\). Identity (D) modulo 3 gives \(n_{70}\equiv1\pmod3\), so \(n_{70}\ge1\). If \(n_{169}=2\), (C) therefore gives \(n_8\le4\). Identity (F) gives \(n_2\ge18\), ensuring that the reference type 2 is present. Finally, (E) modulo 2 gives

\[
n_4+n_{31}+n_{70}+n_{246}\equiv0\pmod2.
\]

Counts alone do not exclude this leaf: \((18,0,12,15,1,2,0,8,3,0)\) is a nonnegative integral solution of all eight rows. No assertion that an arbitrary feasible count vector has realizable eigenvector signs is made.

## Eigenvector normalization

The characteristic and minimal polynomials are

\[
\chi(x)=(x+5)^{41}(x-9)(x-11)^{11}(x-13)^3(x-14)q(x),
\qquad q(x)=x^2-22x+101,
\]

\[
m(x)=(x+5)(x-9)(x-11)(x-13)(x-14)q(x).
\]

The quadratic has discriminant 80 and is irreducible over \(\mathbb Q\); both roots are simple. If \(Q_i(t)\) is the ordinary deletion polynomial, put \(h_i(x)=64Q_i((x-11)/2)\). The diagonal of the eigenvalue-\(r\) projector is \(h_i(r)/m'(r)\). In particular,

\[
m'(9)=8960,\qquad m'(14)=-3135.
\]

The eigenvalue-9 diagonal is \(1/14\) on the active types \(A=\{8,98,169\}\) and zero elsewhere. The eigenvalue-14 diagonal is \(b_i^2/627\), where the amplitudes \(b_i\), the quadratic-coordinate ratios \(\beta_i\), and the signed norms are

| Type \(i\) | \(b_i\) | \(\beta_i(\theta)\), \(q(\theta)=0\) | \(N(\beta_i)\) |
|---|---:|---|---:|
| 2 | 1 | \(1\) | 1 |
| 4 | 5 | \((15-\theta)/2\) | -1 |
| 8 | 3 | \((13-\theta)/4\) | -1 |
| 31 | 5 | \((13-\theta)/2\) | -4 |
| 70 | 7 | \((17-\theta)/2\) | 4 |
| 98 | 1 | \((21-\theta)/4\) | 5 |
| 169 | 3 | \((43-3\theta)/4\) | -5 |
| 246 | 3 | \((19-\theta)/2\) | 11 |
| 552 | 1 | \(13-\theta\) | -16 |
| 805 | 9 | \(16-\theta\) | 5 |

The frozen rank-one root order is `(14,9)`, with squarefree-class tuple `(5,10)`. Roots are joined by eigenvalue, rather than by their list positions. Its positive polynomial diagonals are \(5b_i^2\) for eigenvalue 14 and 640 on \(A\) for eigenvalue 9, with positive traces 3135 and 8960 respectively. The new certificate reconstructs these values directly from \(h_i\) and \(m'\).

The ten frozen quadratic square identities are

\[
h_i(\theta)=h_2(\theta)\beta_i(\theta)^2,
\qquad h_2(\theta)=-288+32\theta\ne0.
\]

They justify a single rational diagonal switching shared by both quadratic embeddings. Indeed, over \(K=\mathbb Q(\theta)\) the quadratic eigenspace has dimension one. Relative to a present type-2 coordinate, each eigenvector-coordinate ratio squares to \(\beta_i^2\), so it equals \(\pm\beta_i\) in \(K\). Each sign is a rational \(\pm1\), hence it is the same under both embeddings. Switch each coordinate by that sign. After this switching, a quadratic eigenvector is a nonzero common scalar times the vector of the displayed \(\beta_i\).

Retain the actual independent coordinate signs of the two rational eigenvectors after this same switching. For a coordinate \(v\) of type \(i\), their entries are

\[
u_9(v)=\begin{cases}\varepsilon_v/\sqrt{14},&i\in A,\\0,&i\notin A,\end{cases}
\qquad u_{14}(v)=b_i\eta_v/\sqrt{627},
\qquad \varepsilon_v,\eta_v\in\{\pm1\}.
\]

No sign for one rational eigenspace is identified with a sign for the other. Orthogonality is unaffected by the common diagonal switching or by either nonzero normalization factor.

## Orthogonality contradiction

For each active type let \(Z_i=\sum_{v\text{ of type }i}\varepsilon_v\). Orthogonality of \(u_9\) to the quadratic eigenvector, followed by comparison of the two coefficients in the basis \((1,\theta)\), gives

\[
13Z_8+21Z_{98}+43Z_{169}=0,
\qquad Z_8+Z_{98}+3Z_{169}=0.
\]

Subtracting 13 times the second equation from the first gives \(2Z_{98}+Z_{169}=0\). Hence

\[
(Z_8,Z_{98},Z_{169})=(5t,t,-2t),\qquad t\in\mathbb Z.
\]

If \(n_{169}=0\), its sign sum is zero and \(t=0\). If \(n_{169}=2\), then \(|t|\le1\); the already proved \(n_8\le4\) and \(|Z_8|=5|t|\le n_8\) again give \(t=0\). Therefore all three active types have balanced \(\varepsilon\)-signs, and all three active counts are even.

For every type put \(W_i=\sum\eta_v\), and for an active type put \(P_i=\sum\varepsilon_v\eta_v\). These are sums of the actual coordinate signs and their actual products. Since exactly half the coordinates of each active type have \(\varepsilon_v=1\),

\[
W_i+P_i=2\sum_{\varepsilon_v=1}\eta_v\equiv n_i\pmod4.
\]

Orthogonality \(u_9\perp u_{14}\) gives \(3P_8+P_{98}+3P_{169}=0\). Therefore, setting \(S=3W_8+W_{98}+3W_{169}\) and using (A),

\[
S\equiv3n_8+n_{98}+3n_{169}
=14+2(n_8+n_{169})\equiv2\pmod4.
\]

On the other hand, the \(\theta\)-coefficient of \(u_{14}\perp u_\theta\), multiplied by \(-4\), is

\[
10W_4+3W_8+10W_{31}+14W_{70}+W_{98}
+9W_{169}+6W_{246}+4W_{552}+36W_{805}=0.
\]

Modulo 4 this reads

\[
0\equiv S+2(W_4+W_{31}+W_{70}+W_{246})+6W_{169}.
\]

Every \(W_i\equiv n_i\pmod2\). The four-type count sum is even by (E), and \(n_{169}\) is even by (B). The last two terms vanish modulo 4, leaving \(S\equiv0\pmod4\). This contradicts \(S\equiv2\pmod4\).

Thus the sole surviving leaf is impossible, and complete inherited coverage transfers the exclusion to source 79. The argument is necessary for every actual configuration; it makes no independence assumption about aggregated sign sums or products.

## Verification boundary

Only the new `spectral_quadratic_field_pair_support_79_preflight*` files were written for this diagnostic. All preceding source-164, source-235, B24 quadratic, rank-one, and ordinary files remain frozen. The [producer](spectral_quadratic_field_pair_support_79_preflight.py) and its [exact result](spectral_quadratic_field_pair_support_79_preflight.json) reconstruct the full eight rows and their target, prove rank 6, certify the six original-row identities, check all ten quadratic square identities and norms, reconstruct the full spectrum and the rational projector diagonals, and verify the exact coefficients and modular reductions used above. Fourteen input files are bound by SHA-256, including the frozen B24 profile/frame/scope and audit, rank-one producer and audit, raw ordinary record, and the new pure-theory review. All 112 incoming leaf identities are compared with the frozen audit, with exactly one surviving leaf and the previous support rejection retained.

The [independent checker](spectral_quadratic_field_pair_support_79_preflight_audit.py) and its [result](spectral_quadratic_field_pair_support_79_preflight_audit.json) pass. The checker imports neither the producer nor an earlier auditor. It uses direct quadratic-pair Horner evaluation for \(h_i(\theta)\), a binomial formula for the full \(h_i\) coefficients, direct raw-polynomial evaluation at 9 and 14, and a fixed-minor Bareiss determinant for rank. It independently substitutes all six saved multipliers into every full column and the target; it also verifies the ordinary \(F\) and squarefree polynomial identities and the complete orthogonality congruence. In particular, it verifies the squared-norm identities \(\sum_{i\in A}n_i=14\) and \(\sum_i b_i^2n_i=627\) against all original rows. The earlier [pure-theory audit](spectral_quadratic_field_pair_support_79_preflight_theory_audit.md) remains frozen as the prelaunch review record.

There was exactly one producer launch and one independent audit launch. Both had a 1.5-process-CPU-second working deadline and a 2-process-CPU-second total deadline active through complete output serialization and writing. Actual process CPU including imports and full JSON output was 0.110173 seconds for the producer and 0.141330 seconds for the checker, totaling 0.251503 seconds. Both programs evaluated zero pair-kernel entries and performed zero sign or integer-count enumerations, factorization searches, or linear programs. No producer replay occurred.

The frozen producer-program SHA-256 is `992917cbe35d77a2fe4033b1fe5ad9403f242be4fc041f1b46f69f52a61031c6`, its result SHA-256 is `0070dafddd6c1e6ff7ecaf09938321489cf70ca3c672b70f5bbae19345a9ae60`, and the independent checker-program SHA-256 is `d806afe18c78284212ae32cea2f9b6c58db84405659ee6c7e637dc0676017483`. The checker binds both released producer hashes and all fourteen producer inputs. This diagnostic excludes source 79 only; it makes no claim that every remaining source or the global equiangular-line problem has been settled.
