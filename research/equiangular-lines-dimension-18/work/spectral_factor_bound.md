# Spectral factor bound

## Scope

This is an independent algebraic restriction on the general spectral-polynomial search, including nonintegral spectra. It does not prove the existence or nonexistence of 59 equiangular lines. No research literature was consulted for this argument.

The spectral reduction supplies a polynomial

\[
F(t)=2t^{17}-7t^{16}-4t^{15}+\cdots\in\mathbb Z[t]
\]

whose 17 roots are all real. Its root sum and root square sum are respectively \(7/2\) and \(65/4\). For a candidate Seidel matrix, the roots are the numbers \((\lambda-11)/2\) remaining after removing the 41 eigenvalues \(-5\) and one eigenvalue \(11\).

Write

\[
F(t)=t^z(t-1)^u(t+1)^vR(t),\qquad D=\deg R,
\]

where all copies of the roots \(0,1,-1\) have been removed. Then \(R\in\mathbb Z[t]\) has leading coefficient 2, has only real roots, and satisfies \(R(0)R(1)R(-1)\ne0\). The result below is

\[
D\le\left\lfloor\frac{324z+317}{118}\right\rfloor.
\]

In particular, if \(F(0)\ne0\), then

\[
F(t)=(2t+1)(t-1)^{10}(t+1)^6.
\]

The latter statement says that if the Seidel eigenvalue 11 is simple, the only possible spectrum is

\[
(-5)^{41},\quad 9^6,\quad 10^1,\quad 11^1,\quad 13^{10}.
\]

## Auxiliary inequality

For \(y>0\), \(y\ne1\), set

\[
h(y)=y-\frac78\log y-\frac38\log|y-1|,
\qquad a=\frac12+\frac54\log2.
\]

Then \(h(y)\ge a\). To prove this without a numerical comparison, differentiate:

\[
h'(y)=\frac{(2y-1)(4y-7)}{8y(y-1)}.
\]

On \((0,1)\), this derivative is negative before \(1/2\) and positive after \(1/2\). On \((1,\infty)\), it is negative before \(7/4\) and positive after \(7/4\). Also, \(h\) tends to positive infinity as \(y\) approaches 0, either side of 1, or positive infinity. Thus the only possible global minima are \(1/2\) and \(7/4\).

The first value is \(h(1/2)=a\). Their difference is

\[
h(7/4)-h(1/2)
=\frac18\left(10-\log\frac{7^7 3^3}{2^{10}}\right)>0.
\]

The strict inequality follows from the entirely rational certificate

\[
e^{10}>
\sum_{k=0}^{18}\frac{10^k}{k!}
=\frac{1314680481773}{60118443}
>
\frac{22235661}{1024}
=\frac{7^7 3^3}{2^{10}}.
\]

The difference between the two displayed rational numbers is

\[
\frac{9459494939729}{61561285632}>0.
\]

Consequently,

\[
y\ge a+\frac78\log y+\frac38\log|y-1|.
\]

## Degree bound

Let \(\rho_1,\ldots,\rho_D\) be the roots of \(R\), counted with multiplicity, and put \(y_i=\rho_i^2\). They are positive and distinct from 1. Since \(R\) has leading coefficient 2 and its evaluations at \(0,1,-1\) are nonzero integers,

\[
\prod_i y_i=\frac{R(0)^2}{4}\ge\frac14,
\qquad
\prod_i|y_i-1|=\frac{|R(1)R(-1)|}{4}\ge\frac14.
\]

The removed roots give

\[
\sum_i y_i
=\frac{65}{4}-u-v
=D+z-\frac34.
\]

Summing the auxiliary inequality therefore yields

\[
(a-1)D\le z-\frac34+\frac52\log2.
\tag{1}
\]

This argument allows repeated roots and does not assume that \(R\) is irreducible.

The positive series

\[
\log2=2\sum_{k=0}^{\infty}\frac{1}{(2k+1)3^{2k+1}}
>\frac23+\frac2{81}=\frac{56}{81}
\]

converts (1) into a rational bound. If \(D>2\), rewrite (1) as

\[
\left(\frac54D-\frac52\right)\log2
\le z-\frac34+\frac12D.
\]

Replacing \(\log2\) on the left by its strict lower bound and clearing denominators gives

\[
118D<324z+317.
\]

The right side is odd and cannot be a multiple of 118. For \(D\le2\), the same asserted floor bound is immediate from \(z\ge0\). This proves

\[
D\le\left\lfloor\frac{324z+317}{118}\right\rfloor.
\]

For \(z=0,1,2,3\), this bounds \(D\) by \(2,5,8,10\), respectively. Since \(u+v=17-z-D\), the corresponding lower bounds on the total multiplicity of the roots \(1,-1\) are \(15,11,7,4\).

Globally, \(D\le13\): when \(z\le4\), the displayed bound is at most 13, and when \(z\ge4\), the elementary bound \(D\le17-z\) is at most 13. Thus a search which first extracts the roots \(0,1,-1\) needs to enumerate a remaining polynomial of degree at most 13.

## Case of a nonzero constant coefficient

Suppose \(z=0\). Then \(D\le2\).

If \(D=0\), then \(R=2\), so every coefficient of \(F\) is even, contradicting its coefficient \(-7\).

If \(D=1\), write \(R=2t+b\). Its root square sum is \(D-3/4=1/4\), so \(b=\pm1\). There are 16 roots equal to \(1\) or \(-1\). Their sum is an even integer. The total root sum \(7/2\) therefore forces the remaining root to be \(-1/2\), with ten roots equal to 1 and six equal to \(-1\).

If \(D=2\), write \(R=2t^2+bt+c\), with \(b,c\in\mathbb Z\). Its root square sum is \(5/4\), so

\[
c=\frac{b^2-5}{4}.
\]

Thus \(b\) is odd. The roots are real only if their discriminant

\[
b^2-8c=10-b^2
\]

is nonnegative. Hence \(b\in\{-3,-1,1,3\}\). These four possibilities factor as

| \(b\) | \(c\) | \(R(t)\) |
| --- | --- | --- |
| \(-3\) | \(1\) | \((2t-1)(t-1)\) |
| \(-1\) | \(-1\) | \((2t+1)(t-1)\) |
| \(1\) | \(-1\) | \((2t-1)(t+1)\) |
| \(3\) | \(1\) | \((2t+1)(t+1)\) |

Every case has a root equal to 1 or \(-1\), contrary to the definition of \(R\). This completes the classification for \(F(0)\ne0\).

## Verification

The companion script [spectral_factor_bound.py](spectral_factor_bound.py) checks the rational exponential certificate, the stationary-point factorization, the four quadratic factorizations, and the coefficients and Seidel moments of the unique polynomial. It uses only the Python standard library.

From the research-unit directory, run:

```sh
UV_CACHE_DIR=/private/tmp/lacia-uv-cache uv run python work/spectral_factor_bound.py
```

To additionally check the structural bound on every polynomial already emitted by the general enumerator, pass its completed or partial JSON artifact:

```sh
UV_CACHE_DIR=/private/tmp/lacia-uv-cache uv run python work/spectral_factor_bound.py <enumeration-json>
```

The optional audit checks the necessary algebraic restriction on the supplied polynomial list. It does not independently certify that list's real-root tests or completeness. In particular, a partial enumeration remains partial.
