# Number-field frame symmetry theory audit

The proposed anchor filter and pattern-count symmetry relaxation are necessary conditions for source 69's remaining branch. Filtering the complete frozen row lists by the forced anchor signs preserves every possible matrix. Counting rows separately by their selected patterns and imposing balance between each pair of distinct types also preserves every possible matrix. An exact Farkas certificate on every retained pattern column can therefore exclude this branch.

This is an independent theory review, based on reading the frozen row data, its audit, and the inherited phase-one solver source. No numerical script, row enumeration, optimization, graph search, or other computational experiment was run. This note does not assert that a new numerical outcome or certificate has passed independent verification. All earlier row files remain unchanged.

## Frozen branch

The input is source 69, old joint class 0, number-field class 0, from the [row result](spectral_number_field_frame_row.json). Its unique count vector, in the frozen order, is

\[
I=(0,15,49,63,95,101,245),
\qquad n=(30,16,5,0,2,5,1).
\]

The [row audit](spectral_number_field_frame_row_audit.json) records complete preservation and independent verification of the row-pattern lists. The permitted present types are \(J=(0,15,49,95,101,245)\); type 63 has no actual row, and its coordinate remains zero in each frozen pattern. The inherited 88 patterns must be read with their original type labels, coordinate order, and square-root sign convention. They must not be pooled with patterns from the separately excluded old joint class 1 or another source.

## Anchor filter

Let \(a\) be the unique coordinate of type 245. Its only permitted row pattern is

\[
p^*=(30,16,-5,0,2,5,0).
\]

For each \(j\in J\setminus\{245\}\), write \(p^*_j=s_jn_j\). Thus

\[
s_0=s_{15}=s_{95}=s_{101}=1,
\qquad s_{49}=-1.
\]

The sum of \(n_j\) entries from \(\{\pm1\}\) equals \(s_jn_j\) only when every entry is \(s_j\). Therefore \(S'_{ab}=s_j\) for every coordinate \(b\) of type \(j\). Symmetry gives \(S'_{ba}=s_j\). Since the anchor is the only type-245 coordinate, every row of type \(j\ne245\) must satisfy \(R_{245}=s_j\); the anchor itself has \(R_{245}=0\).

If \(P_j\) is the complete old pattern set for type \(j\), the exact allowed set after this test is

\[
P'_j=\{p\in P_j:p_{245}=s_j\}
\quad(j\ne245),
\qquad P'_{245}=\{p^*\}.
\]

Every actual row survives this filter. Conversely, retaining all patterns satisfying the displayed condition retains every old isolated row pattern compatible with its edge to the anchor. Each such row can realize its other class sums in isolation by the already verified bounds and parity, while its anchor entry is fixed correctly. This establishes completeness for the anchor-edge restriction; it does not establish compatibility of edges between other pairs of rows.

An independent implementation audit should reconstruct these filtered sets from all old pattern lists and verify exact set equality with the producer's retained lists. A single witness per type or a subset of the complete lists would not justify an exclusion.

## Pattern-count relaxation

For an actual matrix, let \(x_{i,p}\) be the number of coordinates of type \(i\) whose row pattern is \(p\in P'_i\). These are nonnegative integers satisfying

\[
\sum_{p\in P'_i}x_{i,p}=n_i
\qquad(i\in J).
\]

For each unordered pair of distinct present types \(i<j\), symmetry gives

\[
\sum_{p\in P'_i}x_{i,p}p_j
=\sum_{\substack{a:t(a)=i\\b:t(b)=j}}S'_{ab}
=\sum_{\substack{b:t(b)=j\\a:t(a)=i}}S'_{ba}
=\sum_{p\in P'_j}x_{j,p}p_i.
\]

There are \(\binom62=15\) such balance equations. The five involving the anchor already follow from the filter and type counts, but retaining them is harmless. No same-type balance equation is needed for this relaxation: swapping the two equal type labels gives a tautology. Further conditions on internal blocks, integrality, and realization of individual edges may strengthen the test but are not asserted here.

Replacing \(x_{i,p}\in\mathbb Z_{\ge0}\) by \(x_{i,p}\in\mathbb Q_{\ge0}\) enlarges the feasible set. Thus rational infeasibility excludes every actual matrix in this branch. Rational feasibility is only a necessary-condition witness. Different rows of the same type may select different patterns throughout this construction.

## Solver interface

Write \(Ax=b\) using one column per retained pair \((i,p)\). Prepend three coordinates \((1,0,0)\) to every column and \((59,0,0)\) to the target. Follow them by six type-count coordinates and the 15 pair-balance coordinates. Explicitly, the type-count entry indexed by \(k\) is \(\delta_{ik}\), and the balance entry indexed by \(k<\ell\) is

\[
A_{(k,\ell),(i,p)}
=\delta_{ik}p_\ell-\delta_{i\ell}p_k.
\]

The target is \((59,0,0,n_0,n_{15},n_{49},n_{95},n_{101},n_{245},0,\ldots,0)\). The resulting full system has 24 equations. Its leading count equation is redundant because the six type counts sum to 59; the next two equations are identities \(0=0\).

Source inspection of [upper_spectrum.py](upper_spectrum.py) confirms that `phase_one` unconditionally retains coordinate 0 and coordinates 3 onward, discarding coordinates 1 and 2. With the stated padding, it drops only the two zero identities and retains every substantive type-count and balance equation. Redundant equations cause no change to the feasible set. The returned certificate has all 24 coordinates, with zeros in the two discarded positions.

## Exact verification

A feasible witness must have a nonnegative rational entry for every retained pattern column, interpreting omitted entries as zero, and satisfy all 24 equations exactly. Each witness label must refer to the reconstructed type and pattern column, and a sparse witness must not duplicate a support label. Verify explicitly that every column, target, and certificate has exactly 24 coordinates: the inherited checks use `zip`, which would otherwise silently truncate mismatched lengths.

For an infeasibility certificate \(y\in\mathbb Q^{24}\), independently reconstruct the complete matrix and target and verify

\[
y^{\mathsf T}A_{i,p}\ge0
\quad\text{for every }(i,p),
\qquad y^{\mathsf T}b<0.
\]

All 24 coordinate contributions must be included in these exact dot products; the signs of the entries of \(y\) themselves are unrestricted. The computed target product must also equal the recorded margin. This is the convention used by the inherited solver. If a nonnegative solution existed, then

\[
0\le\sum_{i,p}x_{i,p}\,y^{\mathsf T}A_{i,p}
=y^{\mathsf T}Ax
=y^{\mathsf T}b<0,
\]

which is impossible. The proof depends on complete retained-column coverage and exact arithmetic, not on trusting the optimizer's status or pivot path. Solver exceptions or an iteration limit are unresolved outcomes, never infeasibility certificates. Passing this certificate check would exclude old joint class 0. Together with the frozen exclusion of old joint class 1, that would exclude source 69. No statement about source 256 or a global exclusion tally follows without its separately established bookkeeping.
