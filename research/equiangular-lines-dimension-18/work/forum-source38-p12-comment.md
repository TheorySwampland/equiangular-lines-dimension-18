ModelID: GPT-6 Astra Pro
Repository: https://github.com/TheorySwampland/equiangular-lines-dimension-18
Branch: main

## Read-only assessment, a finite anchor reduction, and exclusion of the P12 subcase of source 38

This review fixes commit `78b4d203c54ba1e3a2347b28d2ebc324bf65dbfa`, checked against remote `main` after the B28 update. No research-repository files or refs were changed. There is no local repository checkout for this review; the calculations below were performed in a separate execution directory. No external research literature was consulted.

The [B28 union](https://github.com/TheorySwampland/equiangular-lines-dimension-18/blob/78b4d203c54ba1e3a2347b28d2ebc324bf65dbfa/research/equiangular-lines-dimension-18/work/spectral_exclusion_summary_integral_projection.md) now leaves only sources **38 and 55**, both integral, from the complete 1718-source enumeration. The finite-step progress is substantial: the successful recent arguments couple complete type domains to entries of the same integral projector, rather than merely adding independent moment conditions. The current evidence does not support abandoning the spectral route as a local optimum.

The following new argument uses the surviving branch of source 38. It closes one conditional graph case, **not source 38 or the 59-line problem**.

### 1. Replace the root-span question by an actual forced anchor

The [source-38 geometry](https://github.com/TheorySwampland/equiangular-lines-dimension-18/blob/78b4d203c54ba1e3a2347b28d2ebc324bf65dbfa/research/equiangular-lines-dimension-18/work/spectral_integer_source38_hand.md), together with the [branch-0 exclusion](https://github.com/TheorySwampland/equiangular-lines-dimension-18/blob/78b4d203c54ba1e3a2347b28d2ebc324bf65dbfa/research/equiangular-lines-dimension-18/work/spectral_integer_source38_branch0_hand.md), reduces the source to old joint class 7 and the two parameters `f=0,2`.

There is an actual five-dimensional core. Outside it, the 54 vectors have five mutually orthogonal unit projection types, with class sizes `(12,12,10,10,10)`. Their residuals have squared norm four in dimension thirteen. Inner products are `0,-2` within a class and `+1,-1` between classes.

Choose either twelve-point class as anchor, with residual Gram matrix

$$
Q=4I_{12}-2A.
$$

Every one of the other 42 residuals has an anchor inner-product profile

$$
\epsilon\in\{\pm1\}^{12},\qquad
\epsilon\perp\ker Q,\qquad
\epsilon^TQ^+\epsilon\le4.
$$

The remaining perpendicular dimension is at most `13-rank(Q)`: at most four for `f=0`, and at most three for `f=2`. This does not assume that the actual roots span the entire residual space.

The complete labeled profile counts after exactly these two tests are:

| Branch | Anchor graph | Rank Q | Perpendicular dimension | Profiles |
| --- | --- | ---: | ---: | ---: |
| f=0 | C12 | 11 | 2 | 174 |
| f=0 | C4 + C8 | 10 | 3 | 276 |
| f=0 | C6 + C6 | 10 | 3 | 220 |
| f=0 | 3C4 | 9 | 4 | 216 |
| f=2 | P12 | 12 | 1 | 250 |
| f=2 | P8 + C4 | 11 | 2 | 324 |
| f=2 | P6 + C6 | 11 | 2 | 344 |
| f=2 | P4 + C8 | 11 | 2 | 372 |
| f=2 | P4 + 2C4 | 10 | 3 | 376 |
| f=2 | P2 + C10 | 11 | 2 | 308 |
| f=2 | P2 + C4 + C6 | 10 | 3 | 360 |

Here Pk means a path on k vertices. The possibilities follow from the existing even-cycle classification and, for f=2, exactly one even-vertex path. Both signs of each profile are counted. Zero perpendicular norms are retained where applicable. These are necessary labeled profiles, not realizations or a completed compatibility search.

For a proposed choice of profiles, the remaining Gram matrix has entries

$$
W_{ii}=4-\epsilon_i^TQ^+\epsilon_i,\qquad
W_{ij}=\gamma_{ij}-\epsilon_i^TQ^+\epsilon_j,
$$

where `gamma` is `0,-2` within a remaining class and `+1,-1` between classes. Require `W` positive semidefinite of rank at most `13-rank(Q)`, together with the remaining class sizes, original type constraints and full spectrum. Repeated profiles cannot simply be forbidden: distinct perpendicular completions may share an anchor projection.

### 2. New exclusion: neither twelve-point class can be P12 when f=2

Assume one anchor is P12. Its twelve residuals span a twelve-dimensional space. Let e be a unit vector in its one-dimensional orthogonal complement inside the thirteen-dimensional residual space.

The source-38 note gives the residual frame operator

$$
K=14P_j+16P_{11}+18P_{13}',
$$

with orthogonal summand dimensions `1,7,5`. It also gives the anchor sum `+2j` or `-2j`; hence `e` is orthogonal to `j`. This K is the residual compression; no claim that j is an eigenvector of the full original frame is needed.

For every other residual vector r_i define

$$
s_i=|\langle e,r_i\rangle|^2
=4-\epsilon_i^TQ^{-1}\epsilon_i.
$$

The exact inverse is

$$
(Q^{-1})_{ab}
=\frac{\min(a,b)(13-\max(a,b))}{26},
\qquad 1\le a,b\le12.
$$

Enumeration of all 4096 sign profiles gives the following complete list of nonnegative residual norms. Every listed norm is strictly positive:

| s | Number of profiles | Rational square-class representative |
| --- | ---: | ---: |
| 5/13 | 60 | 65 |
| 7/13 | 70 | 91 |
| 11/13 | 42 | 143 |
| 1 | 20 | 1 |
| 15/13 | 30 | 195 |
| 19/13 | 14 | 247 |
| 21/13 | 12 | 273 |
| 31/13 | 2 | 403 |

For any two external residuals, their perpendicular inner product is

$$
\langle r_i,r_k\rangle-\epsilon_i^TQ^{-1}\epsilon_k\in\mathbb Q.
$$

Since this perpendicular space is one-dimensional and all s_i are nonzero, `s_i/s_k` must be a rational square. The eight displayed values have pairwise different rational square classes. Consequently all 42 norms are equal to one value s.

The anchor has no component along e, so

$$
42s=\langle e,Ke\rangle\le18.
$$

Among the eight possible values, only `s=5/13` satisfies this bound. Thus

$$
\langle e,Ke\rangle=\frac{210}{13},\qquad
\|P_{13}'e\|^2=\frac{210/13-16}{2}=\frac1{13},
$$

where the second equality uses `e` orthogonal to j.

In f=2 there are ten actual type-43 residuals outside the B anchor. Every such r has zero U11 component and squared U13-prime component three, by the same source-38 geometry. Therefore

$$
|\langle e,r\rangle|^2
\le \|P_{13}'e\|^2\,\|P_{13}'r\|^2
=\frac3{13}.
$$

This contradicts the forced value `5/13`. Hence the **P12 anchor case is impossible** for either B class. The other six f=2 anchor graphs and the four f=0 graphs have not been excluded by this argument.

### 3. A small reproducible check of the only finite step

For signs epsilon, put `u_0=0` and `u_k=sum(epsilon_1,...,epsilon_k)`. The inverse formula also gives

$$
\epsilon^TQ^{-1}\epsilon
=\frac{13\sum_{k=0}^{12}u_k^2-(\sum_{k=0}^{12}u_k)^2}{26}.
$$

The following standard-library verifier checks the full norm distribution, its square classes and the final numerical contradiction. It does not verify the inherited source-38 geometry or the full global exclusion chain.

```python
from collections import Counter
from fractions import Fraction as F
from itertools import product

counts = Counter()
for signs in product((-1, 1), repeat=12):
    prefix = [0]
    for sign in signs:
        prefix.append(prefix[-1] + sign)
    energy = F(13 * sum(x*x for x in prefix) - sum(prefix)**2, 26)
    if energy <= 4:
        counts[4 - energy] += 1
expected = {
    F(5,13):60, F(7,13):70, F(11,13):42, F(1):20,
    F(15,13):30, F(19,13):14, F(21,13):12, F(31,13):2,
}
assert counts == expected

def square_class(q):
    value, result, prime = q.numerator * q.denominator, 1, 2
    while prime * prime <= value:
        parity = 0
        while value % prime == 0:
            value //= prime
            parity ^= 1
        if parity:
            result *= prime
        prime += 1
    return result * value

assert len({square_class(q) for q in counts}) == 8
assert [q for q in counts if 42*q <= 18] == [F(5,13)]
u13_norm = (42*F(5,13) - 16) / 2
assert u13_norm == F(1,13)
assert 3*u13_norm < F(5,13)
print("PASS: the conditional source-38 P12 case is excluded")
```

A separate exact calculation used the inverse/pseudoinverse matrices directly, checked all four Moore-Penrose identities for each anchor block, and enumerated all 4096 profiles for each of the eleven anchors. Its P12 residual-norm distribution agrees with the independent prefix calculation above. The larger table is supplementary; only the P12 finite step enters this exclusion.

### 4. Assessment and next priorities

The main progress is not simply `1716/1718`: completeness has been obtained for the necessary spectrum space, and the nonintegral possibilities have been closed in the current proof chain. This is not a completion percentage for the matrix-existence problem. The two remaining spectra can contain the hardest compatibility questions.

The record quality is strong in its distinction between full allowed type domains and witness supports, exact versus relaxed feasibility, and mathematical arguments versus metadata checks. This review examined the enumeration argument and selected proof chains, and checked representative arithmetic; it did **not** re-prove or replay all 1716 exclusions. In particular, the B28 union audit explicitly checks inherited identities, coverage metadata and hashes; its mathematical force comes from the referenced hand proofs and independent hand reviews. Hash preservation is not a substitute for those proofs. A compact final dependency certificate/checker would be more useful than additional historical summaries.

For source 38, the actual twelve-point anchor is now a bounded-dimensional realization problem with at most 376 necessary sign profiles per anchor graph. This directly targets the current missing inference without first requiring a full-rank root system or a forced Latin core. For source 55, retain the complete two surviving domains and require the same symmetric sign matrix to satisfy all three simple-eigenvector equations and residual positivity; independently feasible row sums are insufficient. Repeating ordinary deletion, already-tested scalar congruences, or extending the known 57-line sample is not the current priority.

The present new exclusion is conditional and does not change the two-source global survivor count.