# Evaluation bound from coefficient residues

## Necessary lower bound

Let \(R\in\mathbb Z[t]\), with \(R(0)R(1)R(-1)\ne0\). Fix its coefficient vector modulo 4 and choose an integer representative \(r(t)\). Put

\[
c=r(0)\bmod4,\qquad
A=r(1)\bmod8,\qquad
B=r(-1)\bmod8.
\]

Define the smallest absolute value of a nonzero integer in a residue class by

\[
\nu_q(a)=\min\{|x|:x\in\mathbb Z\setminus\{0\},\ x\equiv a\pmod q\}.
\]

In particular,

\[
(\nu_4(0),\ldots,\nu_4(3))=(4,1,2,1),
\]

\[
(\nu_8(0),\ldots,\nu_8(7))=(8,1,2,3,4,3,2,1).
\]

The zero residue must use 4 or 8 here, because the actual integer evaluation is nonzero.

Every lift has the form \(R=r+4K\), where \(K\in\mathbb Z[t]\). Since \(K(1)\equiv K(-1)\pmod2\), its two evaluations modulo 8 satisfy

\[
(R(1),R(-1))\bmod8
\in\{(A,B),(A+4,B+4)\}.
\tag{1}
\]

The two shifts are simultaneous. Allowing independent shifts would lose a valid restriction.

Consequently the following lower bounds are necessary:

\[
|R(0)|\ge c_0:=\nu_4(c),
\]

\[
|R(1)R(-1)|\ge p_0:=
\min\{\nu_8(A)\nu_8(B),\nu_8(A+4)\nu_8(B+4)\}.
\tag{2}
\]

Replacing the representative \(r\) by \(r+4L\) either preserves or exchanges the two pairs in (1), so the result is independent of the representative. Any constraints on allowed coefficient lifts can only remove possibilities from (1), and do not invalidate the lower bound.

The constant evaluation and the evaluation pair may be correlated through the same lift \(K\). Using their separate lower bounds remains safe: it enlarges the admitted set rather than excluding a possible polynomial.

Every integer polynomial satisfies \(A\equiv B\pmod2\). Checking the 32 such residue pairs gives

\[
p_0\in\{1,3,4,8,16,32\},
\qquad c_0\in\{1,2,4\}.
\]

## Exact budget comparison

The first auxiliary bound, retained in [spectral_parity_factor_bound.md](spectral_parity_factor_bound.md), gives

\[
\frac74\log c_0+\frac38\log p_0
\le z-\frac34+\frac52\log2
-\left(-\frac12+\frac54\log2\right)D.
\]

Write \(c_0=2^a\) and \(p_0=2^b3^c\). Only \(c=0,1\) occurs. After multiplication by 8, this necessary condition is

\[
E-N_2\log2-N_3\log3\ge0,
\]

\[
E=8z+4D-6,\qquad
N_2=10D-20+14a+3b,\qquad
N_3=3c.
\tag{3}
\]

The companion script computes rational lower and upper bounds for both logarithms using

\[
\log n=2\sum_{k\ge0}\frac{x^{2k+1}}{2k+1},
\qquad x=\frac{n-1}{n+1}.
\]

After \(K\) terms, the positive remainder is strictly less than

\[
\frac{2x^{2K+1}}{(2K+1)(1-x^2)}.
\]

A residue pattern can be rejected whenever the certified upper bound for the left side of (3) is negative. An interval containing zero is retained. Thus this implementation never turns numerical uncertainty into exclusion. The comparison is cheap because only the small discrete pair \((c_0,p_0)\) and the case parameters \((D,z)\) matter.

## Degree-13 sign distinction

For \(D=13,z=4,u=v=0\), the first auxiliary bound forces all three evaluation magnitudes to be 1. The full norm condition modulo 4 gives \(R(0)=1\) and, by its even coefficient part, \(R(1)=R(-1)=1\); the complete proof is in [spectral_parity_factor_bound.md](spectral_parity_factor_bound.md).

The paired residue test detects the same sign restriction. A pair whose least possible product is 1 must have both residues in \(\{1,7\}\). The odd-coefficient parity forces equality of the residues modulo 4, eliminating the mixed pairs. The even coefficient part of the norm condition eliminates \((7,7)\). Only \((1,1)\) remains. Therefore the paired test can reject a norm-compatible residue pattern which would be incorrectly retained by considering the two evaluations separately modulo 4.

## Verification

[spectral_evaluation_residue.py](spectral_evaluation_residue.py) is an independent standard-library implementation. It checks every same-parity pair of residues modulo 8 against explicit small integer representatives, all 32768 lifts modulo 8 of degree-at-most-4 coefficient vectors modulo 4, and the degree-13 sign implication for every norm-form residue polynomial with the required first three coefficients. It does not import or modify the main enumerator.

From the research-unit directory:

```sh
UV_CACHE_DIR=/private/tmp/lacia-uv-cache uv run python work/spectral_evaluation_residue.py
```

These finite checks support the general proof above. The residue lower bounds remain necessary conditions, and do not certify real roots or a Seidel realization.
