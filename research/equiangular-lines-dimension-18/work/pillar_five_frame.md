# Five-core frame restriction

Status: independently checked partial progress, 2026-09-06. Under the hypothesis that 59 equiangular lines of angle \(1/5\) span at most 18 dimensions and have maximum switching-negative clique size exactly five, **each big pillar has at most 13 vectors**. The entire five-clique branch remains open.

This proof combines a frame trace bound with integer congruences. It does not use the classification of graphs of spectral radius at most two. The finite part is reproduced by [pillar_five_frame.py](pillar_five_frame.py); [pillar_five_frame.json](pillar_five_frame.json) records all nine small-pillar patterns, the integer allocation bounds, and all 549 exceptional count vectors. The geometric argument and the finite enumeration were also reviewed independently without importing the author script.

## Setup

Scale the 59 representatives so that their squared norms are five and their distinct pairings are \(\pm1\). Fix a negative core \(c_0,\ldots,c_4\), whose Gram matrix is

\[
G=6I_5-J_5,\qquad G^{-1}=\frac{I_5+J_5}{6}.
\]

Orient every noncore representative so that the sum of its five core pairings is positive. Maximality of the switching-negative clique excludes an all-positive sign column. Thus the 54 external vectors fall into five small pillars, indexed by singleton negative supports, and ten big pillars, indexed by two-element negative supports \(A=\{a,b\}\).

Write an external vector as \(v=p_v+q_v\), where \(p_v\) lies in the five-dimensional core space \(V\) and \(q_v\in V^\perp\). The residual space has dimension at most 13. For small vectors and big vectors respectively,

\[
\|p_v\|^2=\frac73,\quad \|q_v\|^2=\frac83;
\qquad
\|p_v\|^2=1,\quad \|q_v\|^2=4.
\]

Let \(m_a\) and \(n_A\) be the small and big counts, and put

\[
s=\sum_a m_a,\quad N=\sum_A n_A=54-s,\quad
R=\sum_a m_a^2,\quad S=\sum_A n_A^2,
\]

\[
w_A=m_a+m_b\quad(A=\{a,b\}),\qquad
L=\sum_A w_A n_A,\qquad
M=S+2L+3(s^2+R).
\]

The [small-pillar argument](pillar_five_small.md) establishes \(1\le s\le5\), that all small vectors pair positively, that each \(m_a\le3\), and that two distinct small pillars cannot both have size at least two. Its exact positive semidefiniteness condition is

\[
\sum_a\frac{m_a}{6-m_a}\le1.
\]

Consequently, up to permuting the core labels, the nine possible small patterns are

\[
10000,\quad 20000,\quad 11000,\quad 30000,\quad 21000,
\quad 11100,\quad 21100,\quad 11110,\quad 11111.
\]

In particular, no assumption that each small pillar is a singleton is made. The statement \(s\ge1\) uses the independently proved upper bound excluding sixty lines: if there were no small vector, the core sum would add a compatible sixtieth line. The other small restrictions use the previously established absence of norm-one vectors in the affine integer lattice. These are inputs to the present argument.

## Frame trace

Let the full frame operator be

\[
F=\sum_{v} vv^{\mathsf T}
=\begin{pmatrix}H&C\\ C^{\mathsf T}&T\end{pmatrix}
\quad\text{on }V\oplus V^\perp.
\]

Thus \(C=\sum_{v\text{ external}}p_vq_v^{\mathsf T}\), and the norm \(\|C\|\) below is the Frobenius norm. Directly from the Gram entries,

\[
\operatorname{tr}F=295,\qquad
\operatorname{tr}F^2=59\cdot25+59\cdot58=4897,
\]

\[
\operatorname{tr}H=79+\frac43s,\qquad
\operatorname{tr}T=216-\frac43s.
\]

Let \(P\) be the Gram matrix of the 54 core projections. Its pairings depend only on the pillar labels. For two big labels the pairing is one if they coincide, \(1/3\) if they meet in one point, and \(-1/3\) if disjoint. Two small projection pairings are \(7/3\) on the same label and \(5/3\) on different labels. A small label and a big label have pairing one if incident and \(1/3\) otherwise. Summing their squares gives

\[
\operatorname{tr}P^2=\frac{2916+8M}{9}.
\]

The square of the five-vector core frame has trace 145. The core/external contribution is \(2\cdot54\cdot5=540\), since every external vector has five core pairings of absolute value one. Therefore

\[
\operatorname{tr}H^2=145+540+\operatorname{tr}P^2
=1009+\frac89M.
\]

The residual rank bound gives

\[
\operatorname{tr}T^2\ge\frac{(216-4s/3)^2}{13}.
\]

These formulas remain valid if the actual residual rank is less than 13, by adjoining zero directions.

## Integer refinement

Let \(X\) be the Gram matrix of the 54 original external representatives, and set \(U=3P\). All entries of \(U\) are odd integers; its diagonal entries are three in big pillars and seven in small pillars. The entries of \(X\) are odd integers, with diagonal five. Since the residual Gram matrix is \(X-P\),

\[
9\|C\|^2=3\operatorname{tr}(UX)-\operatorname{tr}U^2
=3\operatorname{tr}(UX)-2916-8M.
\]

Modulo four the diagonal contribution to \(\operatorname{tr}(UX)\) is \(54\cdot3\equiv2\), and each unordered off-diagonal pair contributes two modulo four. There are \(\binom{54}{2}=1431\) such pairs, so

\[
\operatorname{tr}(UX)\equiv0\pmod4.
\]

It follows that

\[
\|C\|^2=\frac49k,\qquad k\in\mathbb Z_{\ge0}.
\]

Reducing the preceding identity modulo three further gives

\[
k\equiv M\pmod3.
\]

There is one additional restriction when \(k=0\). In this case \(C=0\), so \(H\) is an invariant block of \(F\). The nonzero eigenvalues of \(F\) are eigenvalues of the integral 59-vector Gram matrix; hence every eigenvalue of \(H\), including any zero eigenvalue, is an algebraic integer. The matrix of \(H\) in the core basis is rational, so \(\operatorname{tr}H^2\) is a rational algebraic integer and therefore an integer. The formula for this trace implies

\[
k=0\quad\Longrightarrow\quad9\mid M.
\]

Combining the frame trace and rank inequalities yields the exact rational bound

\[
M+k\le B_s:=\frac{4374+648s-2s^2}{13}.
\]

For later use, note the square-sum identity

\[
\boxed{\quad M=\sum_A(n_A+w_A)^2+2s^2.\quad}
\]

Indeed, \(\sum_Aw_A^2=3R+s^2\). Also \(\sum_Aw_A=4s\), so

\[
\sum_A(n_A+w_A)=54+3s,\qquad M\equiv s\pmod2.
\]

For fixed \(M\), the least permitted \(k\) is its residue in \(\{1,2\}\) modulo three, zero if \(9\mid M\), and three if \(3\mid M\) but \(9\nmid M\). Applying this rule, the parity condition, and \(M+k\le B_s\) gives:

| Small total \(s\) | \(B_s\) | Integer upper bound on \(M\) |
| --- | --- | --- |
| 1 | \(5020/13\) | 385 |
| 2 | \(5662/13\) | 432 |
| 3 | \(6300/13\) | 481 |
| 4 | \(6934/13\) | 532 |
| 5 | \(7564/13\) | 577 |

The scalar upper bounds on \(M\) are necessary conditions only; a smaller \(M\) need not itself satisfy every congruence.

## Integer allocation

For each of the nine fixed patterns \(m\), the square-sum formula minimizes \(M\) exactly under prescribed lower bounds on the nonnegative integer counts \(n_A\). Starting from those lower bounds, assign the remaining count units to a coordinate having the least next increment

\[
(n_A+1+w_A)^2-(n_A+w_A)^2=2(n_A+w_A)+1.
\]

This greedy rule is exact: each coordinate supplies an increasing sequence of increments, so choosing the smallest available increment at each step selects an initial segment in each sequence and minimizes their total. Equivalently, if an allocation has an unchosen increment smaller than a chosen final increment of another coordinate, transferring one unit decreases its objective. This also handles a prescribed support by allowing increments only in that support and fixing all other counts to zero.

The script applies this complete integer minimization to all nine patterns and all ten target positions. For a target pillar it tries the lower bound \(n_A\ge t\), with \(t\) decreasing from \(54-s\) to zero, and records the largest \(t\) for which the minimum \(M\) is below the relevant upper bound. No big-pillar cap is assumed in this calculation.

Use pair order \(01,02,03,04,12,13,14,23,24,34\). The resulting coordinate bounds are:

| Small pattern | Maximum count in the ten big pillars from the scalar bound |
| --- | --- |
| \(10000\) | \(11,11,11,11,12,12,12,12,12,12\) |
| \(20000\) | \(11,11,11,11,13,13,13,13,13,13\) |
| \(11000\) | \(11,12,12,12,12,12,12,13,13,13\) |
| \(30000\) | \(10,10,10,10,13,13,13,13,13,13\) |
| \(21000\) | \(10,11,11,11,12,12,12,13,13,13\) |
| \(11100\) | \(11,11,12,12,11,12,12,12,12,13\) |
| \(21100\) | \(11,11,12,12,12,13,13,13,13,14\) |
| \(11110\) | \(12,12,12,13,12,12,13,12,13,13\) |
| \(11111\) | \(11,11,11,11,11,11,11,11,11,11\) |

Thus every pillar has at most 14 vectors. The only possible 14-pillar has

\[
m=(2,1,1,0,0),\qquad n_{34}=14.
\]

Every bound above is an upper bound within a scalar relaxation, not an existence claim. The certificate includes a minimizing count vector for each entry and checks all supports for additional necessary support bounds.

## Exceptional count list

Assume this remaining case. The weights in the chosen pair order are

\[
w=(3,3,2,2,2,1,1,1,1,0).
\]

Put \(z_A=n_A+w_A\) for the first nine pairs, excluding \(34\). Then

\[
\sum_{A\ne34}z_A=52,\qquad
M=\sum_{A\ne34}z_A^2+228\le532.
\]

For any one of these nine coordinates, Cauchy–Schwarz on the other eight gives

\[
z^2+\frac{(52-z)^2}{8}\le304,
\qquad 9z^2-104z+272\le0.
\]

Therefore every coordinate is an integer in \(\{4,5,6,7\}\). This box contains only \(4^9\) tuples; imposing sum 52 and square sum at most 304 leaves exactly 549. Since every weight is at most three, all nine corresponding big counts are positive; the tenth big count is 14. Thus **all ten big pillars are nonempty** in this exceptional case.

There are 36 tuples with \(M=530\), for which the frame bound and congruence force \(k=2\), and 513 with \(M=532\), for which they force \(k=1\). No other \(M\) occurs. The following congruence excludes both cases.

## Six-vector congruence

Introduce the auxiliary core vector

\[
c_5=-\sum_{a=0}^4c_a.
\]

The six core vectors have Gram matrix \(6I_6-J_6\), sum zero, and frame operator \(6I_V\). The auxiliary vector is used only inside the core space; it is not asserted to be a compatible additional line.

For an external vector \(v\), let \(\xi_v=((v,c_a))_{a=0}^5\). A big-pillar vector has its usual five signs with exactly two minus signs, followed by \(-1\). A small-pillar vector has five signs with one minus sign, followed by \(-3\). Every entry is odd, and \(\sum_a\xi_{v,a}=0\). Define the integer matrix

\[
W=\sum_{v\text{ external}}\xi_v\xi_v^{\mathsf T}.
\]

It depends only on \(m\) and \(n\); explicitly,

\[
W=\sum_A n_A\xi_A\xi_A^{\mathsf T}
+\sum_a m_a\xi_a\xi_a^{\mathsf T}.
\]

All entries of \(W\) are even, because there are 54 odd summands, and every row sums to zero. Define six residual vectors

\[
w_a=C^{\mathsf T}c_a
=\sum_{v\text{ external}}\xi_{v,a}q_v.
\]

Their squared norms sum to

\[
\sum_{a=0}^5\|w_a\|^2=6\|C\|^2=\frac83k.
\]

Each squared norm is an integer multiple of \(4/3\). To prove this, write

\[
Z_a=\sum_v\xi_{v,a}v,
\]

so that \(w_a\) is its residual part. For any integer coefficients \(t_v\), the original Gram entries imply

\[
\left\|\sum_vt_vv\right\|^2\equiv\left(\sum_vt_v\right)^2\pmod4:
\]

the diagonal entries are one modulo four, and twice any off-diagonal entry is two modulo four. Here the coefficient sum is even, so \(\|Z_a\|^2\in4\mathbb Z\). Its six core pairings form row \(a\) of \(W\). By the tight core frame, its core-projection norm is

\[
\|\operatorname{proj}_V Z_a\|^2=\frac16\sum_bW_{ab}^2.
\]

Write this even row as \(2u\). Its row sum is zero, so \(\sum_bu_b^2\) is even. Consequently the displayed projection norm belongs to \((4/3)\mathbb Z\), and so does

\[
\|w_a\|^2=\|Z_a\|^2-\|\operatorname{proj}_V Z_a\|^2
\in\frac43\mathbb Z_{\ge0}.
\]

At most \(2k\) of the six \(w_a\) can therefore be nonzero. There must be at least \(6-2k\) zero vectors.

If \(w_a=0\), then \(Z_a\in V\). Pairing it with a representative of any nonempty big pillar gives an integer and also equals

\[
(Z_a,v)=\frac16\sum_bW_{ab}\xi_{v,b}.
\]

Hence row \(a\) of \(W\), reduced modulo three, is orthogonal to the sign vector of every nonempty big pillar. All ten big pillars are present here. Their ten six-coordinate sign vectors span the five-dimensional sum-zero space over \(\mathbb F_3\); direct row reduction in the script verifies rank five. Its orthogonal complement consists exactly of the constant vectors. It follows that every zero \(w_a\) requires a row of \(W\) whose six entries are equal modulo three.

The complete 549-tuple enumeration gives:

| \(M\) | Forced \(k\) | Required zero vectors | Number of constant rows modulo three | Number of count tuples |
| --- | --- | --- | --- | --- |
| 530 | 2 | at least 2 | 0 | 36 |
| 532 | 1 | at least 4 | 0 | 477 |
| 532 | 1 | at least 4 | 1 | 24 |
| 532 | 1 | at least 4 | 2 | 12 |

Every tuple fails the necessary number of constant rows. Thus the exceptional 14-pillar is impossible, completing the conditional bound of 13 for every big pillar.

## Reproduction and remaining gap

From the repository root:

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run research/equiangular-lines-dimension-18/work/pillar_five_frame.py --write
```

The script uses only standard-library integer and rational arithmetic. It verifies the projection quadratic identity coefficient by coefficient, computes the five integer moment bounds, minimizes the convex count objective over the prescribed integer domains, checks all 549 exceptional tuples, and performs independent modular row reduction. Without `--write` it only prints the certificate. The JSON includes source hashes and the measured single-process CPU time.

Independent review separately rederived the trace identities, the two congruences for \(k\), the \(k=0\) restriction, the exact allocation reduction, the 549-tuple list and its histogram, and the residual norm divisibility. Both derivations agree. No search over possible graphs on 59 vertices is claimed.

The scalar restrictions still allow count allocations among the ten big pillars. They do not settle the residual Gram realization, all pairwise signs, or compatibility with changes of the chosen core. Excluding or constructing such a realization is the remaining five-clique gap. The component restrictions in [pillar_five_component.md](pillar_five_component.md) and the roots and core changes in [pillar_five_small.md](pillar_five_small.md) provide additional independent constraints.
