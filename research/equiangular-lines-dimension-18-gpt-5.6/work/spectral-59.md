# Elementary spectral checks for a hypothetical 59-line system

This note records an independent, exact-arithmetic calculation for the
question in [`ENTRY.md`](../ENTRY.md).  It reads only the locked input source
[`input/arxiv-2206.04267v2/source/arXivJV.tex`](../input/arxiv-2206.04267v2/source/arXivJV.tex)
and does **not** use another research unit or its Git history.

The executable calculation is [`scripts/spectral_59.py`](../scripts/spectral_59.py).
Run it with:

```text
uv run --cache-dir /private/tmp/uv-cache python research/equiangular-lines-dimension-18-gpt-5.6/scripts/spectral_59.py
```

## Angle and Seidel reduction

The source states Neumann's observation that if `N_alpha(d)>2d`, then
`alpha=1/a` for an odd integer `a` (source lines 79--81).  Its introduction
also records `N_{1/3}(d)=2(d-1)` for `d>=15`, hence `N_{1/3}(18)=34`.
Using the usual relative-bound inequality

\[
n\leq \frac{d(a^2-1)}{a^2-d}\qquad(a^2>d),
\]

the value `n=59,d=18` leaves only `a=3,5` among odd `a`; `a=3` is excluded
by the stated `N_{1/3}(18)=34`.  Thus any 59-line candidate must have
`alpha=1/5` (this reduction is conditional on the cited standard relative
bound and the source's quoted fixed-angle result).

For completeness, the same angle restriction can be obtained directly from
the Gram moments.  Since `tr(G)=59`, `tr(G^2)=59+3422/a^2`, and `rank(G)<=18`,
the Cauchy inequality `tr(G)^2 <= 18 tr(G^2)` yields
`a^2 <= 61596/2419 = 25.465...`; odd `a` again leaves only 3 and 5.

For unit representatives, `G=I+S/5`, where `S` is a 59-by-59 Seidel matrix
(zero diagonal and off-diagonal entries `+/-1`).  Positive semidefiniteness
and rank at most 18 imply that `-5` is an eigenvalue of `S` with multiplicity
`m>=41`.  The moment inequality itself already forces full rank once `a=5`:
if `r=59-m`, Cauchy gives `r(3422-25m) >= (5m)^2`, or `m<=41`.
Consequently `m=41` and the span is 18.  This agrees with the source table's
independent fact `N(17)=48`.

## Exact moments

For `m=41`, write the other 18 Seidel eigenvalues as `lambda_i`.  Since

\[
\operatorname{tr}S=0,\qquad \operatorname{tr}S^2=59\cdot58=3422,
\]

we obtain

\[
\sum_i\lambda_i=205,\qquad \sum_i\lambda_i^2=2397.
\]

Consequently, if

\[
\phi(x)=\prod_{i=1}^{18}(x-\lambda_i),
\qquad \chi_S(x)=(x+5)^{41}\phi(x),
\]

then

\[
\phi(x)=x^{18}-205x^{17}+19814x^{16}+\cdots,
\]

because the second elementary symmetric function is
`(205^2-2397)/2=19814`.

Set `H=S+5I=5G`.  Its 41 zero eigenvalues leave 18 positive eigenvalues
`h_i=lambda_i+5`; therefore

\[
\sum_i h_i=295,\qquad \sum_i h_i^2=4897,
\]

and the nonzero-coordinate factor is

\[
\psi(y)=\phi(y-5)=y^{18}-295y^{17}+41064y^{16}+\cdots.
\]

The exact Cauchy gap is

\[
18\sum h_i^2-(\sum h_i)^2
 =18\cdot4897-295^2=1121>0.
\]

Applying Cauchy to the other 17 roots after fixing one root gives the useful
interval

\[
\frac{205-\sqrt{19057}}{18}\leq\lambda_i\leq
\frac{205+\sqrt{19057}}{18},
\]

approximately `3.72 <= lambda_i <= 19.06`; in particular all residual roots
are positive (as also required by positive semidefiniteness of `H`).

Thus the moments are feasible but close to equality; they do not prove
nonexistence.  The script also checks every odd `a` and every `m>=41` against
this elementary Cauchy test.  It leaves many `a=1`/`a=3` rows, and one `a=5`
row (`m=41`), showing explicitly that the moment filter alone is weak.

## Conditional integer-spectrum diagnostic

As a transparent finite experiment, the script enumerates multisets of 18
**integer** positive residual Seidel eigenvalues with sum 205 and square-sum
2397.  It finds 722 such multisets (the first five are printed).  This is not
a theorem: a Seidel matrix need not have integral eigenvalues, so the integer
restriction is stronger than the hypotheses.  The result is retained as a
reproducible diagnostic and must not be presented as a nonexistence argument.

The source's actual upper-bound proof instead enumerates 44 candidate
characteristic polynomials for 60 lines and eliminates them using interlacing,
certificates, and a Jacobi/clique computation.  The present 59-line spectral
calculation does not reproduce those 60-line certificates and therefore leaves
the existence of 59 lines unresolved.
