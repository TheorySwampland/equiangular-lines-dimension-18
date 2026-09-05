# Second spectral factor bound

## Result

The general spectral reduction has

\[
F(t)=t^z(t-1)^u(t+1)^vR(t)
=2t^{17}-7t^{16}-4t^{15}+\cdots,
\]

where all roots are real and every copy of the roots \(0,1,-1\) has been removed from \(R\). Write \(D=\deg R\), \(\epsilon=z\bmod2\), and \(\delta=(u+v)\bmod2\), with both residues chosen in \(\{0,1\}\). A second auxiliary function gives the strict necessary inequality

\[
\frac{91}{200}D
<z-\frac34+
\left(\frac{19}{6}-\frac32\epsilon-\frac53\delta\right)\log2.
\tag{1}
\]

Together with the original [spectral factor bound](spectral_factor_bound.md), this proves

\[
D\le11.
\]

It also excludes \(D=11,z=5\). These are necessary spectral restrictions, not an existence or nonexistence proof for 59 equiangular lines. No research literature was consulted.

## Rational logarithm certificate

For a rational number \(x>1\), put \(r=(x-1)/(x+1)\) and define

\[
L(x)=2\sum_{k=0}^{2}\frac{r^{2k+1}}{2k+1},
\qquad
U(x)=L(x)+\frac{2r^7}{7(1-r^2)}.
\]

The convergent positive series for \(\log x=2\operatorname{artanh}r\) gives

\[
L(x)<\log x<U(x).
\]

Indeed, replacing every denominator in the tail by 7 yields the displayed geometric upper bound, strictly because later denominators exceed 7. Thus the following are entirely rational certificates:

\[
\frac13+\frac34L(3)+\frac56L(3/2)-\frac{291}{200}
=\frac{68567}{1800000}>0,
\]

\[
\frac94-\frac32U(3/2)-\frac56U(5/4)-\frac{291}{200}
=\frac{263297263}{310007250000}>0,
\]

\[
\frac{347}{500}-U(2)=\frac{361}{425250}>0.
\]

In particular, \(\log2<347/500\). The same lower series also gives \(\log2>56/81\), the lower bound used by the first auxiliary function.

## Auxiliary inequality

For \(y>0\), \(y\ne1\), let

\[
h_2(y)=y-\frac34\log y-\frac56\log|y-1|.
\]

Its derivative is

\[
h_2'(y)=\frac{(y-1/3)(y-9/4)}{y(y-1)}.
\]

On \((0,1)\), the unique minimum is at \(1/3\); on \((1,\infty)\), the unique minimum is at \(9/4\). The function tends to positive infinity at the other boundaries. Their values are

\[
h_2(1/3)=\frac13+\frac34\log3+\frac56\log(3/2),
\qquad
h_2(9/4)=\frac94-\frac32\log(3/2)-\frac56\log(5/4).
\]

The preceding rational certificates prove that both exceed \(291/200\). Therefore

\[
y>\frac{291}{200}+\frac34\log y+\frac56\log|y-1|
\tag{2}
\]

throughout the domain, with strict inequality.

## Application to the residual polynomial

Let \(\rho_1,\ldots,\rho_D\) be the roots of \(R\), with multiplicity, and set \(y_i=\rho_i^2\). Then

\[
\sum_i y_i=D+z-\frac34,
\qquad
\prod_i y_i=\frac{R(0)^2}{4},
\qquad
\prod_i|y_i-1|=\frac{|R(1)R(-1)|}{4}.
\]

The necessary condition \(F\bmod2\) being a square follows, for example, from [the modulo 4 spectral congruence](spectral_mod4.md). Since \(F\bmod2\ne0\), its valuations at \(t=0\) and \(t=1\) are even. Consequently, \(R(0)\) is even if \(\epsilon=1\), and both \(R(1)\) and \(R(-1)\) are even if \(\delta=1\). The evaluations are nonzero integers by the definition of \(R\), so

\[
|R(0)|\ge2^\epsilon,
\qquad
|R(1)R(-1)|\ge4^\delta.
\]

Here \(\epsilon,\delta\) are parity residues, not arbitrary multiplicities; divisibility modulo 2 does not establish higher powers of 2.

Summing (2) gives

\[
D+z-\frac34>
\frac{291}{200}D
+\frac32\log|R(0)|
+\frac56\log|R(1)R(-1)|
-\frac{19}{6}\log2.
\]

Inserting the integer evaluation bounds proves (1). Its logarithm coefficient is one of \(19/6,5/3,3/2,0\), hence is nonnegative. Every surviving parameter pair must therefore satisfy the purely rational strict inequality

\[
\frac{91}{200}D
<z-\frac34+
\left(\frac{19}{6}-\frac32\epsilon-\frac53\delta\right)\frac{347}{500}.
\tag{3}
\]

The original bound gives \(D\le13\). If \(D=13\), the original bound and \(D+z\le17\) force \(z=4\). If \(D=12\), they force \(z=4\) or \(z=5\). All three cases contradict (3). For transparency, the left side minus the right side in (3) is:

| \(z\) | \(D\) | Positive exclusion gap |
| --- | --- | --- |
| 4 | 13 | \(701/1500\) |
| 4 | 12 | \(1169/1000\) |
| 5 | 12 | \(4/75\) |
| 5 | 11 | \(151/200\) |

This proves \(D\le11\) and the additional stated exclusion. The argument permits repeated roots and reducible residual polynomials.

## Frozen snapshot audit

The companion [exact certificate script](spectral_second_factor_bound.py) uses only the Python standard library. It verifies the rational identities, checks all integer parameter pairs allowed by the original factor bound, and optionally audits a supplied enumeration artifact. It never changes the input or the enumerator.

The [saved audit](spectral_second_factor_bound.json) uses the permanently archived [1140-second checkpoint](spectral_checkpoint/strong-1140.json), which declared 1140.0175272090055 elapsed seconds, 377 parameter cases, 1653 emitted polynomials, and incomplete enumeration. Its original temporary basename was `lacia-spectral-evaluation-snapshot.json`; the archived copy has the identical SHA-256 digest recorded in the saved result. Case indices in the audit are zero-based positions in that snapshot.

For comparison, the first auxiliary function with the same parity evaluation bounds gives

\[
M-N\log2\ge0,
\qquad
M=4z-3+2D,
\qquad
N=5D-10+7\epsilon+3\delta.
\]

The script uses \(56/81<\log2<347/500\) to obtain a conservative rational necessary filter from this inequality. Of the 377 cases, that prior filter retains 333, while (3) retains 310; the intersection also has 310. The second bound thus excludes 23 additional cases, grouped as follows:

| \(z\) | \(D\) | Additional excluded case count |
| --- | --- | --- |
| 2 | 6 | 7 |
| 3 | 5 | 6 |
| 4 | 10 | 4 |
| 4 | 12 | 2 |
| 4 | 13 | 1 |
| 5 | 11 | 2 |
| 5 | 12 | 1 |

The snapshot has 110 frontier entries across 47 distinct cases. The prior filter retains 99 entries across 36 cases; the second bound retains 89 entries across 26 cases, removing another 10 unfinished cases. All 1653 already emitted polynomials pass both parameter bounds. This audit neither rechecks their real roots nor completes the enumeration.

From the research-unit directory, verify the certificate with:

```sh
UV_CACHE_DIR=/private/tmp/lacia-uv-cache uv run python work/spectral_second_factor_bound.py work/spectral_checkpoint/strong-1140.json
```

To audit another artifact, replace the input path. The resulting JSON is printed to standard output. The frozen snapshot itself is not modified by this audit.
