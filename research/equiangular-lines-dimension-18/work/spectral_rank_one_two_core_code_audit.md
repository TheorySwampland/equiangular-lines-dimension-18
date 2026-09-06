# Two-core certificate code audit

This independent audit verifies the finite arithmetic and enumeration in `spectral_rank_one_two_core.py` and its saved JSON. It does not independently prove the geometric lemmas that convert those arithmetic conditions into an exclusion. The audited scope is the three retained joint square classes of integer spectrum 12, corresponding to general source 689.

## Fingerprint

| File | SHA-256 |
| --- | --- |
| `spectral_rank_one_two_core.py` | `1637c602da3640ba4a2d5b9a23400eb9a9a4f154de62455234b405ee5336deda` |
| `spectral_rank_one_two_core.json` | `80db19a9cb7884295ecede37c468a1a3073a79cf858390ad16cf4b56793f8499` |

Every `input_sha256` entry in the saved result matches the corresponding current source file. The source spectrum, integer ID 12, general ID 689, ordered joint classes, and allowed deletion indices agree with the referenced records. The author module was imported without invoking `main`; its pure enumeration function was called for comparison. The Python and JSON fingerprints were identical before and after the audit. No earlier spectral record, production driver, or exclusion list was written.

## Integer configuration

The 19 input deletion polynomials have leading coefficients `[1, 3, -2]`, and the target begins `[59, 177, -118]`. Thus coefficient equations 1 and 2 are redundant, while equation 0 requires every nonnegative integer count to lie in `[0, 59]`. The author's Fraction RREF uses the entire original augmented system. Each assignment of its free variables uniquely determines its pivot variables, so exhaustive free-variable enumeration over `range(60)` cannot omit a nonnegative integer configuration.

An independent calculation used only coefficient rows 0, 3, and 4 and solved for the first three allowed counts by integer Cramer's rule. It enumerated every remaining count from 0 through 59, imposed divisibility and nonnegativity, and then checked all five original coefficient equations. The resulting ordered lists agree both with the saved JSON and with the author's RREF enumeration.

| Joint class | Allowed deletion index | Pivot determinant | Free dimension | Configuration count |
| --- | --- | ---: | ---: | ---: |
| `(3, 1)` | `0, 2, 15` | -9 | 0 | 1 |
| `(3, 3)` | `0, 2, 3, 8, 18` | -3 | 2 | 19 |
| `(3, 6)` | `0, 2, 10, 14` | -6 | 1 | 3 |

The nonzero determinants certify that these three equations determine the pivot counts uniquely. Consequently the independent enumeration is exhaustive, rather than merely a check that the 23 recorded configurations satisfy the equations. The parameter formulas, `h` and `b` values, low-coordinate counts, branch inequalities, and recorded weighted-sum expressions were also recalculated for every configuration.

## Diagonal reconstruction

The five distinct spectral roots are `-5, 7, 10, 11, 15`. For eigenvalue 10, the derivative of the minimal polynomial is 225; for eigenvalue 7, it is -1152. An independent direct polynomial evaluation, without the author's Horner function, reconstructed every entry using

$$
D_{\lambda,j}=\operatorname{sgn}(m'(\lambda))\,2^4q_j\!\left(\frac{\lambda-11}{2}\right).
$$

All 38 entries are nonnegative integers and agree with both the earlier rank-one record and the new JSON. In each of the 23 configurations, exactly two coordinates have $D_{10}=27$, and the weighted diagonal sums are 225 and 1152 respectively.

## Pattern enumeration

The independent three-anchor calculation used the expanded quadratic form $3(x^2+y^2+z^2)+2(xy+xz+yz)$ on all 27 triples in `{-6, -1, 4}^3`. Its numerator histogram is

| Numerator | 15 | 40 | 115 | 140 | 240 | 315 | 540 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Multiplicity | 1 | 3 | 9 | 6 | 4 | 3 | 1 |

The numerators 65 and 90 are absent. The nine recorded numerator-115 triples have minimum coordinate sum -3. The four numerator-60 triples from `{-3, 2}^3` have minimum sum -4. Their saved weighted-sum bound recomputes to 10.

For the two-anchor calculation, the largest squared norm is $14/5$, so the stated coordinate Cauchy bound gives $x^2\leq56/25<9/4$. This bounds every coordinate strictly between $-3/2$ and $3/2$. The two actual residues, $2/5$ and $4/5$, lie between zero and one; therefore the author's checks at shifts -4 and 4 exclude all further omitted shifts. Its finite search interval is complete.

An independent enumeration used the larger grid $a/5$ for every integer $-50\leq a\leq50$, imposed the residue and Cauchy conditions, and tested the exact quadratic inequality $4x^2+2xy+4y^2\leq3\lVert v\rVert^2$. The four tables agree exactly with the saved coordinate sets and ordered pair sets.

| Pattern | Pair count | Minimum pair sum |
| --- | ---: | ---: |
| Low amplitude one | 3 | -2/5 |
| Low amplitude two | 8 | -7/5 |
| Heavy amplitude zero | 4 | -6/5 |
| Heavy amplitude one | 4 | -6/5 |

Although `two_anchor_projection` contains `/ 3`, its actual callers supply Fraction coordinates, so these comparisons remain exact rational computations.

## Scope and result

All arithmetic checks passed in 0.173199 CPU seconds, within the requested five-second limit. The JSON correctly records three joint classes, counts `[1, 19, 3]`, `complete: true`, and the intended singleton exclusion IDs `[12]` and `[689]`.

The program reads and fingerprints `spectral_rank_one_graph_general.json` but does not inspect its contents. Accordingly, prior class coverage and the geometric implications of the obstruction labels remain dependencies on the accompanying mathematical proof and cited earlier records. The saved limitation states this dependency and explicitly leaves integer spectrum 8 unexcluded. The code audit validates the finite ingredients and their completeness within the three supplied retained classes; it does not enlarge that scope.
