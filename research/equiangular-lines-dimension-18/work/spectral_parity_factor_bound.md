# Parity refinement of the spectral factor bound

## Scope

This independent audit strengthens the factor bound by retaining the nonzero integer evaluations at \(0,1,-1\). It does not alter the main enumerator or rerun any deletion deck. The arithmetic below uses the permanently archived [1140.017527209-second checkpoint](spectral_checkpoint/strong-1140.json), containing 1653 output polynomials and 110 frontier nodes in 47 unfinished cases.

As in [spectral_factor_bound.md](spectral_factor_bound.md), write

\[
F(t)=t^z(t-1)^u(t+1)^vR(t),\qquad m=u+v,\qquad D=\deg R.
\]

Here \(D+z+m=17\), \(R\) has leading coefficient 2, all roots of \(R\) are real, and \(R(0)R(1)R(-1)\ne0\). All copies of \(0,1,-1\) have been extracted. Put

\[
\epsilon=z\bmod2,\qquad \delta=m\bmod2,
\]

where both residues are specifically chosen in \(\{0,1\}\).

## Integer evaluation bound

The already established auxiliary inequality is

\[
y\ge a+\frac78\log y+\frac38\log|y-1|,
\qquad a=\frac12+\frac54\log2,
\]

for \(y>0\), \(y\ne1\). For the roots \(\rho_i\) of \(R\), the exact product identities are

\[
\prod_i\rho_i^2=\frac{R(0)^2}{4},\qquad
\prod_i|\rho_i^2-1|=\frac{|R(1)R(-1)|}{4}.
\]

Their square sum is \(D+z-3/4\). Summing the auxiliary inequality, without replacing the integer evaluations by 1, therefore gives

\[
\frac74\log|R(0)|+\frac38\log|R(1)R(-1)|
\le z-\frac34+\frac52\log2-(a-1)D.
\tag{1}
\]

This step permits repeated roots and does not assume that \(R\) is irreducible.

## Parity refinement

The condition that \(F\bmod2\) is a square gives

\[
\overline R(t)=t^\epsilon(t+1)^\delta H(t)^2
\quad\text{in }\mathbb F_2[t].
\]

If \(\epsilon=1\), the nonzero integer \(R(0)\) is even. If \(\delta=1\), both nonzero integers \(R(1)\) and \(R(-1)\) are even. Consequently,

\[
|R(0)|\ge2^\epsilon,\qquad
|R(1)R(-1)|\ge4^\delta.
\]

Substitution in (1), followed by multiplication by 4, proves the necessary inequality

\[
M-N\log2\ge0,
\qquad
M=4z-3+2D,\qquad
N=5D-10+7\epsilon+3\delta.
\tag{2}
\]

For \(D\ge3\), the coefficient \(N\) is positive. Using the strict bound

\[
\log2>\frac23+\frac2{81}=\frac{56}{81}
\]

and clearing denominators in (2) gives

\[
118D<324z+317-392\epsilon-168\delta.
\tag{3}
\]

The strict inequality matters. Formula (3) is also valid whenever \(N>0\), including every degree-2 case in the current table. The implementation checks the sign of \(N\) directly rather than applying the same inequality direction when it is negative.

## Block certificate

The accompanying [spectral_parity_factor_bound.json](spectral_parity_factor_bound.json) retains the checkpoint's entire 377-case table, its compact frontier, and the extracted \(z=3\) output. It records the SHA-256 of the full checkpoint. Its arithmetic is independently replayed by [spectral_parity_factor_bound.py](spectral_parity_factor_bound.py), using only exact integers and rational numbers.

For the tighter comparison in (2), the script uses

\[
L_{12}=2\sum_{k=0}^{11}\frac1{(2k+1)3^{2k+1}}
<\log2
<L_{12}+\frac9{4\cdot25\cdot3^{25}}.
\]

The upper remainder bound follows by replacing all remaining denominators by the first one and summing a geometric series. Every case comparison is strict with these bounds. On this table, the shorter bound (3) excludes exactly the same cases.

There are 44 excluded cases and 333 retained cases:

| \(D\) | \(z\) | Excluded case count |
| --- | --- | --- |
| 2 | 0 | 2 |
| 3 | 1 | 3 |
| 4 | 1 | 4 |
| 5 | 1 | 5 |
| 7 | 3 | 6 |
| 8 | 2 | 7 |
| 8 | 3 | 6 |
| 9 | 3 | 6 |
| 10 | 3 | 5 |

The excluded indices in the checkpoint's case table, numbered from zero, are

```text
4, 5,
52, 53, 54,
104, 105, 106, 107,
158, 159, 160, 161, 162,
264, 265, 266, 267, 268, 269,
297, 298, 299, 300, 301, 302, 303,
304, 305, 306, 307, 308, 309,
331, 332, 333, 334, 335, 336,
352, 353, 354, 355, 356.
```

Of the 47 unfinished cases in the frozen checkpoint, eleven are thereby excluded: indices 331 through 336 and 352 through 356. The other 36 remain unfinished. These counts describe the frozen input, not a later checkpoint produced concurrently.

## Complete reduction of the fourfold-11 branch

When \(z=3\), the earlier factor bound gives \(D\le10\). Here \(\epsilon=1\) and \(\delta=D\bmod2\). The four remaining high degrees are excluded by the following short integer certificates:

| \(D\) | \(M\) | \(N\) | \(81M-56N\) |
| --- | --- | --- | --- |
| 7 | 23 | 35 | \(-97\) |
| 8 | 25 | 37 | \(-47\) |
| 9 | 27 | 45 | \(-333\) |
| 10 | 29 | 47 | \(-283\) |

Thus \(z=3\) actually requires \(D\le6\). Every corresponding low-degree case has already left the frozen frontier, and the completed output contains exactly one \(z=3\) polynomial:

\[
F(t)=t^3(t+1)^4(t-1)^8(2t^2+t-4).
\tag{4}
\]

The resulting characteristic polynomial is

\[
\chi_S(x)=(x+5)^{41}(x-9)^4(x-11)^4(x-13)^8
\bigl(x^2-21x+102\bigr).
\]

The frontier-to-coverage implication relies on the already reviewed exhaustive case search and checkpoint semantics in [spectral-enumeration-audit.md](spectral-enumeration-audit.md). The present certificate verifies that no \(z=3\) case is simultaneously unfinished and unexcluded by the new bound. It does not claim that the full 59-line enumeration is complete.

Polynomial (4) is the source-index-6 candidate excluded by the nine-element deletion deck in [spectral-general-deletion.md](spectral-general-deletion.md). Combining that independently audited exclusion with the coverage above rules out Seidel eigenvalue 11 of multiplicity exactly 4. Together with the separately certified exclusions for \(z=0,1,2\), this yields multiplicity at least 5. The deletion arguments are external inputs to that final combined statement and were not rerun in this audit.

## Degree-13 evaluation and interpolation

There is a separate useful consequence for the unique parameter block

\[
D=13,\qquad z=4,\qquad u=v=0.
\]

In this block, four times (1) reads

\[
7\log|R(0)|+\frac32\log|R(1)R(-1)|
\le39-55\log2.
\]

If any of the three nonzero integer evaluations has absolute value at least 2, the left side is at least \((3/2)\log2\). This would give

\[
39\ge\frac{113}{2}\log2
>\frac{113}{2}\frac{56}{81}
=39+\frac5{81},
\]

which is impossible. Hence all three absolute values equal 1.

The full modulo-4 condition [spectral_mod4.md](spectral_mod4.md), after cancelling the even power \(t^4\) by that document's coefficient argument, gives

\[
R\equiv h^2+2tg^2\pmod4.
\]

The constant coefficient is a square modulo 4, so \(R(0)=1\). Every odd-power coefficient of \(R\) is even, so \(R(1)-R(-1)\) is divisible by 4. Since both evaluations are in \(\{1,-1\}\), they are equal, say to \(\eta\).

To determine their common sign, project the polynomial congruence onto its even-power coefficients before evaluating at 1. Write

\[
h(t)=h_e(t^2)+t h_o(t^2).
\]

The even-power coefficients of \(2tg^2\) are divisible by 4, while the sum of the even-power coefficients of \(h^2\) equals \(h_e(1)^2+h_o(1)^2\). Thus

\[
\eta=\frac{R(1)+R(-1)}2
\equiv h_e(1)^2+h_o(1)^2\pmod4.
\]

A sum of two squares modulo 4 is in \(\{0,1,2\}\), so \(\eta=-1\) is impossible. This argument uses coefficient projection; it does not divide a congruence modulo 4 by 2. Therefore

\[
R(0)=R(1)=R(-1)=1.
\]

If the high-degree part \(P(t)=\sum_{k\ge3}r_kt^k\) is fixed, the final three coefficients are uniquely determined:

\[
r_0=1,\qquad
r_1=-\sum_{\substack{k\ge3\\k\text{ odd}}}r_k,
\qquad
r_2=-\sum_{\substack{k\ge4\\k\text{ even}}}r_k.
\]

Equivalently, \(R=1+t(t^2-1)Q\), where \(Q\in\mathbb Z[t]\) has degree 10 and leading coefficients \([2,-7,-2]\). This is a necessary restriction for the specified block; real-rootedness and the remaining spectral conditions must still be checked. It has not been connected to the main enumerator in this audit.

## Replay

From the research-unit directory:

```sh
UV_CACHE_DIR=/private/tmp/lacia-uv-cache uv run python work/spectral_parity_factor_bound.py --verify work/spectral_parity_factor_bound.json
```

The stored compact extract permits independent replay of the bound arithmetic and the stated frontier check without relying on a later, changing checkpoint. Its source hash matches the complete [archived input](spectral_checkpoint/strong-1140.json). To rebuild the audit directly from that input, replace the verify arguments with `work/spectral_checkpoint/strong-1140.json`. Large low-degree evaluation boxes were not enumerated.
