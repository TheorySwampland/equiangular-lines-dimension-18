# Spectral projection support obstruction

## Result

The [complete profile](spectral_projection_support.json) applies a support-size obstruction to all 577 spectra remaining in the frozen [projection summary](spectral_exclusion_summary_projection.json). It checks 474,885 ordinary deletion types, all 611 retained rank-one branches on 239 parents, and all 116 retained rank-two branches on 80 parents. The other 258 parents receive the ordinary-deck test. No linear program is solved.

The filter excludes 28 of these 577 parents. Source 9 has a prior support proof and is not counted as a new discovery. The other 27 source IDs, in increasing order, are

$$
\begin{gathered}
7,15,21,26,76,109,176,198,207,213,285,297,372,374,\\
383,436,454,467,470,497,529,548,719,721,769,1011,1474.
\end{gathered}
$$

Source 7 also has an independently developed pair-support proof in the concurrent investigation; these are overlapping certificates for one spectrum. This file reports its own set and does not add independently developed exclusion totals. Relative to its frozen 577-parent input, the support filter alone leaves 549 parents.

| Required input | Excluded parent count | Source ID |
| --- | ---: | --- |
| Ordinary deletion deck | 18 | 7, 76, 176, 198, 207, 213, 372, 374, 383, 454, 467, 497, 548, 719, 721, 769, 1011, 1474 |
| Every retained projection branch | 10 | 9, 15, 21, 26, 109, 285, 297, 436, 470, 529 |

The profile also rejects 219 individual projection branches, comprising 191 rank-one and 28 rank-two branches. On 111 parents, some projection branch fails but the parent remains. A rejected branch is not a rejected parent unless every retained branch fails. No Seidel matrix is constructed or ruled out for a parent that merely survives this filter.

## Projection

Let \(S\) be a hypothetical order-59 Seidel matrix with least eigenvalue \(-5\), of multiplicity 41. Set \(T=(S-11I)/2\), and let \(q(t)\) be the squarefree part of its characteristic polynomial. At each actual coordinate \(i\), the deletion polynomial \(h_i(t)\) belongs to the complete ordinary deletion deck and satisfies

$$
\bigl((tI-T)^{-1}\bigr)_{ii}=\frac{h_i(t)}{q(t)}.
$$

For a monic irreducible factor \(f\mid q\), other than \(t+8\), write \(d=\deg f\), let \(m\) be its multiplicity in the characteristic polynomial, and let \(E_f\) be the sum of the orthogonal spectral projectors at the roots of \(f\). Its rank is \(R=md\).

Put \(g=q/f\) and \(v=g^{-1}\pmod f\). The sum-of-residues identity gives a rational linear functional of the deletion polynomial:

$$
(E_f)_{ii}
=\sum_{f(\alpha)=0}\frac{h_i(\alpha)}{g(\alpha)f'(\alpha)}
=[t^{d-1}]\bigl(h_i(t)v(t)\bmod f(t)\bigr).
$$

Indeed, for every polynomial \(a\) of degree less than \(d\), \(\sum_\alpha a(\alpha)/f'(\alpha)\) is its coefficient of \(t^{d-1}\). The saved artifact records an integer coefficient vector and a positive common denominator for this functional, together with the cofactor inverse. It checks that all ordinary deletion types give nonnegative diagonal entries and that evaluating the functional at the deck target gives \(R\).

The cached factorization contains 1,910 non-\(-5\) factors over the 577 spectra, with degrees 1 through 8. Its independently audited input is reused; this calculation does not factor the spectra again. For an irreducible \(f\), vanishing of a rational deletion polynomial at one root implies divisibility by \(f\). Thus all conjugate eigenspaces have the same coordinate support, equal to the support of \(E_f\).

## Support moment

Let \(U\) be this support, let \(k=|U|\), and let the roots of the corresponding factor in the original \(S\)-variable have power sums \(p_1,p_2\). The principal submatrix \(S_U\) contains each of these roots with multiplicity at least \(m\). Since \(S+5I\) is positive semidefinite of rank 18, \(S_U\) also has at least

$$
\ell=\max(0,k-18)
$$

copies of the eigenvalue \(-5\). After removing these \(\ell\) roots and the \(md\) specified roots, the number, sum, and square sum of the remaining eigenvalues are

$$
\begin{aligned}
r&=k-md-\ell,\\
t_1&=5\ell-mp_1,\\
t_2&=k(k-1)-25\ell-mp_2.
\end{aligned}
$$

Consequently \(r\ge0\); when \(r=0\), both moments must vanish; when \(r>0\), \(rt_2\ge t_1^2\). The calculation records this original moment condition and uses the following stronger positive semidefinite version.

Shift each remaining eigenvalue by 5. These \(r\) numbers are nonnegative, with sum and square sum

$$
B=5k-m(p_1+5d),\qquad
C=k(k+24)-m(p_2+10p_1+25d).
$$

Their necessary moment conditions are

$$
\begin{cases}
B=C=0,&r=0,\\
B\ge0,\quad B^2\le rC,\quad C\le B^2,&r>0.
\end{cases}
$$

Here the lower square-sum inequality is Cauchy–Schwarz, and the upper one follows from nonnegativity of every product between distinct shifted eigenvalues. The test also requires \(k\ge md+1\). For a proper support, the nonzero off-diagonal block from \(U\) to its complement annihilates all \(md\) supported eigenvectors, so its kernel dimension is at most \(k-1\). For \(k=59\), the same inequality follows from \(md\le18\).

All integer support sizes from 0 to 59 are checked. These are necessary moment conditions, not a complete classification of principal Seidel spectra.

## Deletion support

For any ordinary or complete projection branch, let \(e_{\min},e_{\max}\) be the minimum and maximum positive diagonal values of \(E_f\) among its allowed deletion types. Since the 59 diagonal entries sum to \(R\), its support must satisfy

$$
\left\lceil\frac{R}{e_{\max}}\right\rceil
\le k\le
\min\left(59,\left\lfloor\frac{R}{e_{\min}}\right\rfloor\right).
$$

If every allowed type is positive, then \(k=59\); if none is positive, the positive trace is impossible. Intersecting this interval with the moment-allowed integer sizes can already give a contradiction.

When a branch has at most 64 allowed deletion types and has both zero and positive diagonal types, the profile also checks whether the support indicator is a linear functional of the deletion coefficients. Write \(L_f(h)\) for the projection-diagonal functional defined above. A saved rational vector \(c\) is accepted only after verifying

$$
c\cdot h_j=\mathbf1_{\{L_f(h_j)>0\}}
$$

for every allowed type. If \(q_j\) is the number of actual coordinates having allowed type \(h_j\), the ordinary deck identities are \(\sum_j q_jh_j=D\) and \(\sum_jq_j=59\). Thus the exact support count is \(k=\sum_jq_j\mathbf1_{\{L_f(h_j)>0\}}=c\cdot D\). A nonintegral value is impossible. This operation is exact linear algebra, with no linear programming. The profile finds 42 such functional certificates; 254 attempted indicators are not in the coefficient span, and 4,436 factor/branch tests do not attempt this optional step.

For example, source 26 has two retained rank-two branches. In joint class 2 the \(11\)-eigenspace support is forced to \(577/11\), contradicting integrality. In joint class 3 the \(13\)-eigenspace of multiplicity 3 has support 27, while the moment test requires at least 29. Both branches fail, so this source is excluded.

Most parent exclusions have an equally short scalar explanation. For example, a \(13\)-eigenspace of multiplicity 2 supported on 18 coordinates would already contribute \(2\cdot13^2=338\) to \(\operatorname{tr}(S_U^2)=18\cdot17=306\). A \(11\)-eigenspace of multiplicity 11 supported on 44 coordinates forces at least 26 additional \(-5\) roots, whose combined square contribution is \(11\cdot121+26\cdot25=1981>44\cdot43=1892\).

## Coverage

The frozen baseline SHA-256 is 7a69fcd670ab30fc462ddb01300700f05d92fa6e03fde3c41bc9bb6bb6b2d36a. The [profile result](spectral_projection_support.json) SHA-256 is a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64. Every ordinary record is read through the path and digest in that baseline. The full order-59 spectrum source remains the complete 1,718-item source with SHA-256 6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e.

Rank-one branch coverage is assembled from the general, odd, extension, tail, and last artifacts, with the odd-parity branch removals. The extension artifact is not globally complete: only its 39 individually completed candidates are accepted, through its independent audit and exact artifact digest. Its 16 interrupted or unprocessed candidates are never inferred complete from that file; subsequently completed cases are covered through the tail records. All 239 rank-one parents in the frozen baseline receive a nonempty complete retained-branch list. The 80 retained rank-two parents are covered by the completed rank-two screen records.

The initial preparation attempt stopped on the extension file's global incompleteness assertion before processing a parent. Because that failed attempt did not persist its elapsed CPU time, it is conservatively charged the full 8 CPU-second limit. The corrected complete profile used 5.927268 CPU seconds. A further bounded allowance was explicitly authorized before that corrected run. No interrupted partial parent is used.

The [producer](spectral_projection_support.py) writes only the new profile artifact. Its timer is 8 process CPU seconds, including preparation and Sage import. A future timed rerun may stop at a different point; the saved complete result and its independent audit are the evidence for this batch.

## Audit

The [independent audit](spectral_projection_support_audit.json), produced by a [standard-library verifier](spectral_projection_support_audit.py), is complete and passes for all 577 parents. It verifies all 1,910 factor identities and projection functionals, 474,885 ordinary deletion types, all support-moment tables and case restrictions, all 42 supplied support-count functionals, and all 219 rejected projection branches. Its 577 individual parent records each have audit status “pass”. The complete lists of 28 support-excluded parents and 27 parents after removing prior source 9 agree exactly.

The audit also checks all 319 projection-parent identities against the ordinary-record path and SHA-256 in the frozen baseline, including both outer and inner record bindings for tail and rank-two records. The ordinary bytes are then checked against that digest and the full-source polynomial. Thus a branch's deletion indices refer to the same ordered deck used by this calculation. Source hashes shared with the frozen baseline agree, and all 736 profile inputs are checked. The extension audit proves completion of its 39 accepted candidates; the tail covers all 16 extension cases that were unfinished there.

The audit does not repeat the 254 unsuccessful optional row-space searches, which contribute no constraint. It independently checks every supplied functional and every resulting restriction, including partial branch removals on parents that survive. The complete audited branch restrictions may therefore be reused in a later calculation.

The successful audit used 1.696194 CPU seconds. An earlier audit startup stopped at a mistyped baseline digest before entering the mathematical loop and is conservatively charged 0.3 CPU seconds. The corrected profile plus this audit therefore used at most 7.923462 CPU seconds including that failed audit preparation. Including the initial profile preparation's separate 8-second upper bound gives at most 15.923462 CPU seconds, below the authorized combined allowance. Neither producer nor verifier reruns an old linear program.

The audit artifact SHA-256 is 030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b. The final producer additionally asserts the same branch-to-ordinary digest bindings for future runs; those identity guards were independently checked without rerunning the numerical profile. No previously frozen research artifact was modified.
