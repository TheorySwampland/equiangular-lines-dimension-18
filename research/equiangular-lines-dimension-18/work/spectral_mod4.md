# Spectral congruence modulo 4

## Result

For every 59-line candidate in the general spectral reduction, the degree-17 polynomial

\[
F(t)=2t^{17}-7t^{16}-4t^{15}+\cdots\in\mathbb Z[t]
\]

necessarily satisfies

\[
F(t)\equiv h(t)^2+2t\,g(t)^2\pmod4
\tag{1}
\]

for some \(h,g\in\mathbb Z[t]\). The polynomial \(h\) can be taken to have coefficients 0 or 1 and is then uniquely determined by

\[
h(t)=\sqrt{F(t)\bmod2}\in\mathbb F_2[t].
\]

Thus (1) is a stronger necessary condition than the previously used condition that \(F\bmod2\) is a square. It does not imply that a surviving polynomial is realizable by a Seidel matrix.

If \(F(t)=\sum_k a_kt^k\), the condition is equivalent to both of the following tests:

* Every \(a_k\) with odd \(k\) is even.
* Define \(h_i=a_{2i}\bmod2\), choosing \(h_i\in\{0,1\}\). For every even \(k\), require

    \[
    a_k\equiv\sum_{i+j=k}h_i h_j\pmod4.
    \]

The square on the right must be calculated over the integers before reducing modulo 4. Squaring directly in \(\mathbb F_2[t]\) loses the required cross terms.

## Even diagonal determinant

Let \(K\) be a symmetric matrix of even order \(2m\) over \(\mathbb Z[t]\), with every diagonal entry divisible by 2. Let \(U\) be the skew-symmetric matrix with zero diagonal, the same strict upper triangle as \(K\), and the negative of that triangle below the diagonal. Then

\[
\det K\equiv(-1)^m\det U
=(-1)^m\operatorname{Pf}(U)^2\pmod4.
\tag{2}
\]

Here the Pfaffian is the usual signed sum over perfect matchings, so it is a polynomial with integer coefficients. The identity \(\det U=\operatorname{Pf}(U)^2\) is the standard even-order skew-symmetric determinant identity.

For completeness, the congruence in (2) follows directly from the permutation expansion. Group each permutation together with the reversals of its cycles of length at least 3. In the symmetric determinant, each such cycle gives a factor 2; each fixed point gives a factor 2 from the diagonal. Consequently, a group with at least two fixed points or long cycles has contribution divisible by 4.

Since the matrix order is even, a group with exactly one fixed point must also have an odd cycle of length at least 3, so it also vanishes modulo 4. A group with no fixed points and an odd cycle has at least two odd cycles, and vanishes as well. Only two kinds of group remain:

* All cycles have length 2. The symmetric determinant contributes \((-1)^m\prod K_{ij}^2\), whereas the corresponding skew-symmetric determinant contributes \(\prod K_{ij}^2\).
* There is exactly one cycle of even length at least 4, with all other cycles of length 2. Its two orientations contribute twice the same monomial, up to sign. The signs are irrelevant modulo 4, since \(2\equiv-2\pmod4\).

In the skew-symmetric determinant, any group containing an odd cycle cancels between its two orientations, and any group with at least two long even cycles is divisible by 4. These observations account for all groups on both sides and prove (2).

The sign in (2) is essential. At order 58 it is \((-1)^{29}=-1\).

## Application to the Seidel polynomial

Let \(S\) be the candidate Seidel matrix of order 59 and let

\[
A=\frac{J-I-S}{2},\qquad
B(t)=(t+6)I+A,\qquad
p(t)=\det B(t),\qquad
r(t)=\boldsymbol1^T\operatorname{adj}(B(t))\boldsymbol1.
\]

The matrix \(A\) is an integer symmetric matrix with zero diagonal. The rank-one determinant identity gives the integer polynomial

\[
Q(t):=2\det\left(tI-\frac{S-11I}{2}\right)
=2p(t)-r(t).
\tag{3}
\]

Let \(V\) be the \(59\times58\) matrix whose columns are \(e_i-e_{59}\), for \(1\le i\le58\). Cauchy–Binet, or its cofactor expansion, gives

\[
r(t)=\det\bigl(V^TB(t)V\bigr).
\tag{4}
\]

One way to check the signs in (4) is to note that the maximal minor of \(V\) obtained by deleting row \(i\) is \((-1)^{59-i}\). The products of these minors supply exactly the cofactor signs \((-1)^{i+j}\) in the sum of all entries of the adjugate.

The matrix \(K(t)=V^TB(t)V\) is symmetric of order 58. Its diagonal entries are

\[
K_{ii}(t)=2(t+6)-2A_{i,59},
\]

which are even. Applying (2) therefore gives an integer polynomial \(H\) with

\[
r(t)\equiv-H(t)^2\pmod4.
\tag{5}
\]

Also, in characteristic 2 the characteristic polynomial of an odd-order symmetric matrix with zero diagonal has only odd powers. Indeed, in the determinant expansion every cycle of length at least 3 cancels with its reversed orientation; a remaining permutation consists of fixed points and transpositions. Because the order is odd, the number of fixed points is odd. Thus

\[
p(t)\equiv tG(t)^2\pmod2
\]

for an integer polynomial \(G\). The shift by 6 disappears modulo 2. Combining this with (3) and (5) proves

\[
Q(t)\equiv H(t)^2+2tG(t)^2\pmod4.
\tag{6}
\]

The plus sign before \(H^2\) arises because \(Q=2p-r\) and the sign in (5) is negative. For comparison, at a general odd order \(n\), that sign in (6) would be \((-1)^{(n+1)/2}\); order 5 would have a minus sign.

## Cancellation of the factor

The spectral reduction is

\[
\chi_S(x)=(x+5)^{41}q(x),\qquad
2^{-17}q(2t+11)=tF(t).
\]

It follows exactly, including the powers of 2, that

\[
Q(t)=t(t+8)^{41}F(t)
\equiv t^{42}F(t)\pmod4.
\tag{7}
\]

Here is the full argument for cancelling the factor in (7); cancellation inside \(\mathbb Z/4\mathbb Z\) is not justified by a field argument.

First reduce (6) and (7) modulo 2. In the polynomial ring \(\mathbb F_2[t]\),

\[
\overline H(t)^2=t^{42}\overline F(t).
\]

Consequently \(\overline H\) is divisible by \(t^{21}\), and \(\overline F\) is a square. Replace \(H\) by its coefficientwise representative \(H_0\) with coefficients 0 or 1. This does not change its square modulo 4, because

\[
(H+2L)^2-H^2=4HL+4L^2.
\]

We now have an exact integer factorization \(H_0=t^{21}h\). From (6) and (7), the polynomial \(2tG^2\) is divisible by \(t^{42}\) modulo 4. Equivalently, the reduction \(t\overline G^2\) is divisible by \(t^{42}\) in \(\mathbb F_2[t]\). If \(\overline G\ne0\) has least nonzero exponent \(j\), then

\[
1+2j\ge42,
\]

so \(j\ge21\). If \(\overline G=0\), the same divisibility is automatic. Replace \(G\) by its 0-or-1 representative \(G_0=t^{21}g\), which also preserves \(2tG^2\) modulo 4. Thus

\[
t^{42}F(t)\equiv t^{42}\bigl(h(t)^2+2t g(t)^2\bigr)\pmod4.
\]

Multiplication by the monomial \(t^{42}\) merely shifts a polynomial's coefficients, even over \(\mathbb Z/4\mathbb Z\). Comparing the shifted coefficients therefore gives (1).

## Coefficient test and verification

The stated coefficient test is necessary by (1). Conversely, suppose that test passes. The polynomial \(F-h^2\) then has all even-power coefficients divisible by 4 and all odd-power coefficients even. For each \(i\), choose

\[
g_i\equiv\frac{[t^{2i+1}](F-h^2)}{2}\pmod2.
\]

Since the cross terms of \(2t(\sum_i g_i t^i)^2\) are divisible by 4, these choices give (1). Thus the test is exactly equivalent to this norm form modulo 4, although the norm form remains only a necessary condition for a Seidel realization.

The companion script [spectral_mod4.py](spectral_mod4.py) uses only the Python standard library and never writes to its input files. With no argument, it verifies the determinant identity and the corresponding norm condition on every graph of order 3 and 5, on 100 deterministically sampled graphs of order 7, and on the order-1 case. It also checks (2) for 256 deterministic integer symmetric matrices of orders 2, 4, 6, and 8 with even diagonal. Every calculation uses exact integers. These finite checks supplement the general proofs above.

From the research-unit directory, run the certificate with:

```sh
UV_CACHE_DIR=/private/tmp/lacia-uv-cache uv run python work/spectral_mod4.py
```

To filter any completed or partial JSON artifact in the general enumerator's schema, run:

```sh
UV_CACHE_DIR=/private/tmp/lacia-uv-cache uv run python work/spectral_mod4.py <enumeration-json> [<enumeration-json> ...]
```

The output gives retained and rejected counts and retained row indices, numbered from zero in the supplied artifact's `polynomial` list. Any pre-existing `id` values are also retained. Use `--summary-only` to omit the retained indices, or `--self-check` to run the finite certificate together with the requested filtering. The output records the input file's SHA-256 digest and its declared completion status. Filtering a partial artifact does not complete its enumeration, and the script does not certify real-rootedness or realizability.
