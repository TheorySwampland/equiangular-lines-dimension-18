# A switched base with at least 726 edges

## Result

Every hypothetical configuration of 59 equiangular lines in dimension 18 has a switched base whose graph on the other 58 vertices has at least 726 edges.

This is a complete exclusion of a small coefficient subclass, not a completion of the general spectral enumeration or a proof of nonexistence. The computation reconstructs its search independently of the unfinished main frontier. It uses the established spectral reduction, factor bound, necessary congruences, integer evaluation inequalities, and four previously completed deletion decks.

## Coefficient and edge count

The established reduction associates a real-rooted integer polynomial

\[
F(t)=2t^{17}-7t^{16}-4t^{15}+a_3t^{14}+\cdots.
\]

Its roots are the transformed eigenvalues \(t=(\lambda-11)/2\), after removing the 41 copies of \(-5\) and one copy of \(11\). Put \(\beta_j=\lambda_j-11\) for the remaining 18 eigenvalues, including that distinguished copy of \(11\). Newton's identities give

\[
\sum_j\beta_j=7,\qquad
\sum_j\beta_j^2=65,\qquad
p_3:=\sum_j\beta_j^3=511-12a_3.
\]

Consequently the Seidel matrix satisfies

\[
\operatorname{tr}S^3
=-125\cdot41+1331\cdot18+363\cdot7+33\cdot65+p_3
=23519+p_3.
\]

Switch at vertex \(i\) so that all 58 entries incident to it are positive, and use \(S_{jk}=1-2A_{jk}\) to define its base graph. If this graph has \(m_i\) edges, then

\[
(S^3)_{ii}=2\left(\binom{58}{2}-2m_i\right)=3306-4m_i.
\]

Therefore

\[
\sum_{i=1}^{59}m_i
=\frac{195054-\operatorname{tr}S^3}{4}
=\frac{171535-p_3}{4}
=42756+3a_3.
\tag{1}
\]

It suffices to exclude every possible \(F\) with \(a_3\le6\). Then \(a_3\ge7\), so the sum in (1) is at least \(42777>59\cdot725\).

## Complete low-coefficient search

Write

\[
F(t)=t^z(t-1)^u(t+1)^vR(t),\qquad D=\deg R,
\]

extracting every copy of \(0,1,-1\). The remaining polynomial has integer coefficients, leading coefficient 2, real nonzero roots, and \(R(1)R(-1)\ne0\). Degree zero is impossible because the coefficient \(-7\) of \(F\) is odd. The [factor bound](spectral_factor_bound.md) gives

\[
1\le D\le\min\left(17-z,\left\lfloor\frac{324z+317}{118}\right\rfloor\right).
\]

For every nonnegative \((z,u,v)\) with \(z+u+v+D=17\), the first two residual moments are

\[
S_1=\frac72-u+v,\qquad S_2=\frac{65}{4}-u-v.
\]

The program reconstructs all factor cases from these formulas, the inequality \(S_1^2\le DS_2\), and the requirement that \(F\bmod2\) be a square. There are exactly 377 cases. Their first residual coefficients are \(2,-2S_1,S_1^2-S_2\), with the evident truncation in degree one. No main enumeration output or frontier is used.

Each case is supplied with its complete necessary residual coefficient patterns modulo four, using [the modular pattern construction](spectral-modular-pattern.md). These patterns impose \(F\equiv h^2+2tg^2\pmod4\) and both Euler congruences. The [integer evaluation filter](spectral-evaluation-pattern.md) then applies the two proven auxiliary inequalities. Both shared helpers were previously independently audited; their applicability to this use was reviewed again. They supply necessary conditions for an actual Seidel polynomial, rather than asserting that every retained pattern has a real-rooted lift.

### Cubic prefix bound

Suppose a real-rooted residual polynomial begins

\[
R(t)=2t^D+bt^{D-1}+ct^{D-2}+dt^{D-3}+\cdots,
\qquad D\ge3.
\]

Set

\[
A=(D-1)b^2-4Dc,\qquad
B=(D-2)b\bigl(6Dc-(D-1)b^2\bigr).
\]

Its derivative of order \(D-3\), normalized to leading coefficient 2, is

\[
q_3(t)=2t^3+\frac{3b}{D}t^2
+\frac{6c}{D(D-1)}t
+\frac{6d}{D(D-1)(D-2)}.
\]

This cubic is real-rooted. Its nonnegative discriminant is equivalent to

\[
\bigl(12D^2d-B\bigr)^2
\le\frac{(D-2)^2A^3}{D-1}.
\]

Since the left square has integer base, define

\[
L=\left\lfloor\sqrt{\left\lfloor\frac{(D-2)^2A^3}{D-1}\right\rfloor}\right\rfloor.
\]

The exact interval for an integer cubic coefficient is thus

\[
\left\lceil\frac{B-L}{12D^2}\right\rceil
\le d\le
\left\lfloor\frac{B+L}{12D^2}\right\rfloor.
\tag{2}
\]

For \(F\) itself, substituting \((D,b,c)=(17,-7,-4)\) gives \(-1\le a_3\le73\). Hence the desired subclass has exactly eight coefficient targets, \(a_3=-1,0,\ldots,6\). In a fixed factor case, multiplying the known residual prefix by \(t^z(t-1)^u(t+1)^v\) gives a fixed integer offset between \(d\) and \(a_3\). The program applies (2) to that residual coefficient. Cases of degree one or two already specify their full residual polynomial.

### Third-moment product bound

Let \(\rho_1,\ldots,\rho_D\) be the real nonzero roots of \(R\), and write \(S_k=\sum_i\rho_i^k\). For the selected coefficient target,

\[
S_3=\frac{511-12a_3}{8}-u+v.
\]

If \(X=\max_i|\rho_i|\), then

\[
|S_3|\le XS_2,
\qquad X^2\ge s:=\left(\frac{S_3}{S_2}\right)^2.
\]

For \(D\ge2\), the nonzero roots imply \(S_2>0\) and \(X^2<S_2\). AM–GM applied to the other \(D-1\) squared roots gives

\[
|R(0)|^2
\le4X^2\left(\frac{S_2-X^2}{D-1}\right)^{D-1}.
\]

The right side decreases as a function of \(X^2\) on \([S_2/D,S_2)\). Thus \(s\ge S_2\) is impossible, and otherwise

\[
|R(0)|^2\le
\begin{cases}
4(S_2/D)^D,&s<S_2/D,\\
4s\bigl((S_2-s)/(D-1)\bigr)^{D-1},&S_2/D\le s<S_2.
\end{cases}
\tag{3}
\]

Since \(R(0)\) is a nonzero integer, any upper bound strictly below 1 excludes the target. Equality with 1 is retained. In degree one, the separate necessary identity is \(S_3^2=S_2^3\), and the constant square is \(4S_2\). The implementation uses exact rational arithmetic throughout this step.

As an illustration, the previously unfinished factor case \((z,u,v,D)=(8,0,0,9)\) with \(a_3=6\) gives the upper bound

\[
\frac{90867813267044950308907929223319761}
{109819733351520891727539062500000000}<1.
\]

After the cubic and pattern checks there are 98 seeds. The product bound rejects 64, leaving 34 seeds, all of residual degree at most 8.

### Exact completion

The remaining coefficients are enumerated by an independent derivative recursion. For a descending coefficient prefix \((c_0,\ldots,c_k)\) of a degree \(D\) polynomial, use the normalized derivative

\[
q_k(t)=\sum_{j=0}^k
c_j\frac{\binom{k}{j}}{\binom Dj}t^{k-j}.
\]

It satisfies \(q_{k+1}'=(k+1)q_k\). The roots of the current \(q_k\) are computed exactly in Sage's real algebraic field, with all multiplicities retained. Alternating signs of \(q_{k+1}\) at these critical points give both closed bounds on its unknown constant; multiplying by \(\binom D{k+1}\) gives a complete integer interval for \(c_{k+1}\). Integer endpoints and repeated critical roots are included. Only prefixes compatible with a complete necessary modulo-four pattern are retained. At a leaf, the program checks \(R(0)R(1)R(-1)\ne0\), ensuring that the factor case was the exact extracted factorization.

The run visited 91 nodes and exhausted its frontier in approximately 0.525 seconds. Its output has `complete: true` and `frontier: []`. The complete resulting list is

\[
\boxed{F(t)=t^{14}(2t^3-7t^2-4t+a_3),\qquad
a_3\in\{0,1,4,5\}.}
\]

The apparent additional zero in the \(a_3=0\) member is accounted for by its own factor case. An independent read-only audit reconstructed the 377 factor cases by direct polynomial division over \(\mathbb F_2\), rebuilt every seed and product bound, and reran the exact algebraic completion in 0.555 seconds. Its 91 nodes, four outputs, empty frontier, and all non-timing JSON fields agree. The recursion, repeated roots, and exact endpoint rounding also passed mathematical review. The implementation is [spectral_dense_base_enum.py](spectral_dense_base_enum.py), and the complete record is [spectral_dense_base_enum.json](spectral_dense_base_enum.json).

## Deletion certificate

The four complete coefficient arrays match four records of the fixed source used by the [general deletion check](spectral-general-deletion.md). This matching does not infer coverage from that source's incomplete global spectral list: the independent search above has already established coverage of the entire \(a_3\le6\) subclass.

For a parent polynomial \(P=\tfrac12(t+8)^{41}tF\), let \(H=P/\operatorname{rad}(P)\). The previously completed deletion deck contains every allowable reduced deletion polynomial \(h\); the required sum over 59 vertex deletions is \(P'/H\). The displayed coefficient vectors use descending powers. Each integer vector \(c\) below has nonnegative dot product with every member of its complete deck and a negative dot product with the required target.

| \(a_3\) | Original record, one-based | Deck size | Integer certificate \(c\) | Target dot product |
| ---: | ---: | ---: | --- | ---: |
| 0 | 30 | 5 | \((4,0,0,1)\) | \(-20\) |
| 1 | 121 | 8 | \((1,0,0,-1,-5)\) | \(-13\) |
| 4 | 122 | 33 | \((4,0,0,0,-1)\) | \(-4\) |
| 5 | 28 | 42 | \((8,0,0,-1,-2)\) | \(-12\) |

Thus no required sum can be formed, and all four parents are impossible. [spectral_dense_base_audit.py](spectral_dense_base_audit.py) checks the exact coefficient matching, completed status, every deck inequality, and every negative target margin using rational arithmetic. Its [record](spectral_dense_base_audit.json) includes hashes of both inputs.

In addition, [spectral_dense_base_deck_audit.py](spectral_dense_base_deck_audit.py) independently re-enumerates all four complete decks using coefficient boxes obtained from spectral measures, without importing the original deletion generator. If \(\xi_j\) are the distinct roots of \(\operatorname{rad}(P)\), then every monic interlacing \(h\) has the representation

\[
h(t)=\sum_j w_j\frac{\operatorname{rad}(P)(t)}{t-\xi_j},
\qquad
w_j\ge0,\quad
\sum_jw_j=1,\quad
\sum_jw_j\xi_j=-\frac{11}{2},\quad
\sum_jw_j\xi_j^2=\frac{179}{4}.
\]

The weight polytope has vertices supported on at most three roots. Its linear coefficient images therefore give complete coordinate bounds by examining every triple, allowing zero weights. The audit visits every integer point in the resulting coefficient box and imposes the exact alternating sign inequalities at the original distinct roots. These inequalities are equivalent to nonnegative weights and include repeated-root boundary cases. This is independent of the derivative recursion used to generate the stored decks.

The four independent decks have sizes 42, 5, 8, and 33 in record order 28, 30, 121, 122, respectively. Every deck agrees exactly with its stored set, and the independently recomputed targets and certificates again exclude all four parents. The [complete audit record](spectral_dense_base_deck_audit.json) stores all 88 polynomials, the coefficient boxes, and input/helper hashes. The audit exhausted all four boxes in 173 recursion nodes and approximately 0.382 seconds. Thus every deletion deck used by this proof has an independent complete enumeration.

Combining this exclusion with (1) proves the asserted 726-edge base. It leaves the rest of the 59-line existence question open.

## Reproduction

Run from the repository root with the available Sage interpreter:

```sh
UV_CACHE_DIR=/private/tmp/lacia-uv-cache DOT_SAGE=/private/tmp/lacia-dense-sage PYTHONDONTWRITEBYTECODE=1 uv run --no-project --python /var/tmp/sage-10.9-current/local/bin/python3 python research/equiangular-lines-dimension-18/work/spectral_dense_base_enum.py --seconds 45 --output research/equiangular-lines-dimension-18/work/spectral_dense_base_enum.json
UV_CACHE_DIR=/private/tmp/lacia-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_dense_base_audit.py
UV_CACHE_DIR=/private/tmp/lacia-uv-cache DOT_SAGE=/private/tmp/lacia-dense-sage PYTHONDONTWRITEBYTECODE=1 uv run --no-project --python /var/tmp/sage-10.9-current/local/bin/python3 python research/equiangular-lines-dimension-18/work/spectral_dense_base_deck_audit.py --seconds 20
```

The seven `spectral_dense_base*` files constitute this batch. No main enumerator, checkpoint, deletion dataset, or previously existing proof file was modified, and no literature search was used.
