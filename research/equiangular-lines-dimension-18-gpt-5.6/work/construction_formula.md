# Explicit 57-line construction and exact check

This note is an independent reconstruction of the construction in
arXiv:2606.10421v1, source lines 454--1105. The source file is
[`input/arxiv-2606.10421v1/source/arXiv20260609.tex`](../input/arxiv-2606.10421v1/source/arXiv20260609.tex).
The exact checker is
[`work/verify_57_construction.py`](verify_57_construction.py). It uses only
`fractions.Fraction`; no numerical tolerance or external mathematical package
is used.

## Coordinate model

Work in the orthogonal direct sum

\[
V=(\mathbb R^6)^3\oplus(\mathbb R^2)^4\simeq\mathbb R^{26},
\]

with three six-coordinate blocks followed by four two-coordinate blocks. Let

\[
\alpha _5=(1/6,1/6,1/6,1/6,1/6,-5/6),
\qquad \alpha _1=(1/2,-1/2).
\]

For `i` in `[6]`, let `alpha_5^(i)` be `alpha_5` with the exceptional
`-5/6` entry moved to coordinate `i`. For a three-subset `I` of `[6]`, set

\[
\alpha_I=\frac12\left(\sum_{j\notin I}e_j-\sum_{j\in I}e_j\right).
\]

Thus every coordinate in the formulas below is an explicit rational number.

The root lattice and its integral overlattice (source lines 464--480) are

\[
\Lambda=A_5^3\oplus A_1^4,
\qquad L=\langle\Lambda,\beta _0,\beta _1,\beta _2,\beta _3\rangle,
\]

where

\[
\begin{aligned}
\beta _0&=(\alpha _5,\alpha _5,\alpha _5,0,0,0,\alpha _1),\\
\beta _1&=(3\alpha _5,0,0,0,\alpha _1,\alpha _1,\alpha _1),\\
\beta _2&=(0,3\alpha _5,0,\alpha _1,0,\alpha _1,\alpha _1),\\
\beta _3&=(0,0,3\alpha _5,\alpha _1,\alpha _1,0,\alpha _1).
\end{aligned}
\]

The relation `beta_3 - 3 beta_0 + beta_1 + beta_2 in Lambda` is checked by the
script. The switching root is

\[
\rho=(0,0,0,0,0,0,2\alpha _1)=(0^{18},0,0,0,0,1,-1).
\]

## The 57 affine vectors

Use the cyclic Latin square

\[
S_{ij}=1+((i+j-2)\bmod 6),\qquad i,j\in[6].
\]

The first block of 36 vectors is

\[
\omega _0=\{x_{i,j,S_{ij}}:i,j\in[6]\},
\qquad
x_{i,j,k}=(\alpha _5^{(i)},\alpha _5^{(j)},\alpha _5^{(k)},0,0,0,\alpha _1).
\]

For `I` in `binom([6],3)` and `epsilon` in `{+1,-1}`, define the normalized
vectors (the second sign is fixed to `+1`):

\[
\begin{aligned}
x^{(1)}_{I,\varepsilon,1}&=(\alpha_I,0,0,0,\varepsilon\alpha_1,\alpha_1,\alpha_1),\\
x^{(2)}_{I,\varepsilon,1}&=(0,\alpha_I,0,\alpha_1,0,\varepsilon\alpha_1,\alpha_1),\\
x^{(3)}_{I,\varepsilon,1}&=(0,0,\alpha_I,\varepsilon\alpha_1,\alpha_1,0,\alpha_1).
\end{aligned}
\]

Take any of the following two seven-element sets of `(I,epsilon)` pairs (the
two representatives are the `c_1,c_2` in source lines 922--938):

\[
\begin{aligned}
C_1={}&\{(135,-),(146,-),(236,-),(245,-),\\
       &(123,+),(345,+),(156,+)\},\\
C_2={}&\{(135,-),(146,-),(236,-),(245,-),\\
       &(126,+),(234,+),(456,+)\}.
\end{aligned}
\]

Here, for example, `135` denotes the set `{1,3,5}`. Choose independently
`C_i` equal to `C_1` or `C_2` for each `i=1,2,3`, and put

\[
\omega_i=\{x^{(i)}_{I,\varepsilon,1}:(I,\varepsilon)\in C_i\},
\qquad
\omega=\omega_0\mathbin{\dot\cup}\omega_1\mathbin{\dot\cup}\omega_2\mathbin{\dot\cup}\omega_3.
\]

This is an explicit list of `36+7+7+7=57` vectors in `R^26`.

## Why the check proves equiangularity

The source's inner-product identities (lines 714--739 and 843--862) give

\[
\begin{aligned}
(x_{i_1,i_2,i_3},x_{j_1,j_2,j_3})
 &=\delta_{i_1j_1}+\delta_{i_2j_2}+\delta_{i_3j_3},\\
(x^{(i)}_{I,\varepsilon_1,\varepsilon_2},
 x^{(i)}_{I',\varepsilon'_1,\varepsilon'_2})
 &=|I\cap I'|-\frac32
   +\frac12(\varepsilon_1\varepsilon'_1+\varepsilon_2\varepsilon'_2+1).
\end{aligned}
\]

The Latin property makes the first expression zero for distinct vectors in
`omega_0`; the listed `C_1,C_2` are checked directly to make the second
expression zero or one within each `omega_i`. Direct coordinate arithmetic also
checks every cross-block pair. Consequently

\[
(u,u)=3,\qquad (u,\rho)=1,\qquad (u,v)\in\{0,1\}\quad(u\ne v).
\]

For each vector set

\[
q_u=2u-\rho,\qquad \widetilde u=q_u/\sqrt2.
\]

The checker verifies exactly

\[
(q_u,q_u)=10,
\qquad (q_u,q_v)\in\{-2,+2\},
\qquad (q_u,\rho)=0.
\]

Thus `tilde(u)` has squared norm `5` and distinct normalized inner products
`+1` or `-1`; its unoriented lines have common angle `arccos(1/5)`. Exact row
reduction gives `rank(span{q_u})=18`, so the lines lie in an 18-dimensional
subspace. The checker also confirms that no two `q_u` differ by a sign.

## Reproducibility

From the repository root, run:

```text
uv run --cache-dir /private/tmp/uv-cache python research/equiangular-lines-dimension-18-gpt-5.6/work/verify_57_construction.py
```

The current run checks all eight independent choices
`(C_1,C_2,C_3) in {c_1,c_2}^3` and prints one line per choice:

```text
C=(c1/c1/c1): 57 vectors; affine Gram off-diagonal {0,1}; line-Gram rank 18
C=(c1/c1/c2): 57 vectors; affine Gram off-diagonal {0,1}; line-Gram rank 18
C=(c1/c2/c1): 57 vectors; affine Gram off-diagonal {0,1}; line-Gram rank 18
C=(c1/c2/c2): 57 vectors; affine Gram off-diagonal {0,1}; line-Gram rank 18
C=(c2/c1/c1): 57 vectors; affine Gram off-diagonal {0,1}; line-Gram rank 18
C=(c2/c1/c2): 57 vectors; affine Gram off-diagonal {0,1}; line-Gram rank 18
C=(c2/c2/c1): 57 vectors; affine Gram off-diagonal {0,1}; line-Gram rank 18
C=(c2/c2/c2): 57 vectors; affine Gram off-diagonal {0,1}; line-Gram rank 18
```

The result establishes an explicit 57-line lower bound in dimension 18. It does
not decide whether a 59-line set exists.
