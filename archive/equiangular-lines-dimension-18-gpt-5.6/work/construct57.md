# Independent check of the 57-line construction

This note records an exact-arithmetic reconstruction of the construction in
arXiv:2606.10421v1, §§3--6 (source file
[`input/arxiv-2606.10421v1/source/arXiv20260609.tex`](../input/arxiv-2606.10421v1/source/arXiv20260609.tex)).  The executable
checks are [`scripts/verify_57.py`](../scripts/verify_57.py) and the broader
eight-choice sweep [`verify_57_construction.py`](verify_57_construction.py);
they use only the Python standard library and `fractions.Fraction`.

## Coordinates

Use the orthogonal direct sum

\[
 V=(\mathbb R^6)^3\oplus(\mathbb R^2)^4\simeq\mathbb R^{26}.
\]

For \(i\in\{1,\ldots,6\}\), the script represents

\[
 \alpha_5^{(i)}=(1/6,\ldots,1/6)-e_i,
 \qquad \alpha_1=(1/2,-1/2),
\]

and, for a 3-subset \(I\subset[6]\),

\[
 \alpha_I=\tfrac12\bigl(\sum_{j\notin I}e_j-\sum_{j\in I}e_j\bigr).
\]

The switching root is

\[
 \rho=(0,0,0,0,0,0,2\alpha_1).
\]

The 36 vectors in the \(\beta_0+\Lambda\) coset are

\[
 x_{i,j,k}=(\alpha_5^{(i)},\alpha_5^{(j)},
 \alpha_5^{(k)},0,0,0,\alpha_1),
\]

where \(k=S_{ij}\) and \(S_{ij}=i+j-1\pmod 6\) (with values in
\([6]\)); this is the cyclic Latin square of order six.

For each of the three \(\beta_i+\Lambda\) cosets, the script uses the same
7-clique representative \(C_1\) from Proposition 5.1:

\[
\begin{split}
 C_1=\{&(\{1,3,5\},-1),(\{1,4,6\},-1),
 (\{2,3,6\},-1),(\{2,4,5\},-1),\\
 &(\{1,2,3\},+1),(\{3,4,5\},+1),(\{1,5,6\},+1)\}.
\end{split}
\]

The corresponding vectors are exactly the paper's
\(x^{(i)}_{I,\varepsilon,1}\) (the three formulas immediately before
Lemma 3.2).  Thus there are \(36+7+7+7=57\) vectors.

## Exact checks

Running

```text
uv run --cache-dir /private/tmp/uv-cache python scripts/verify_57.py
```

produces:

```text
PASS: 57 vectors; norms={3}; (u,rho)={1}; pair products={0,1}
PASS: rank(span(u))=19, rank(span(2u-rho))=18
PASS: Seidel nonzero-coordinate characteristic polynomial =
      (x+5)^8 (x-13)^8 (x-9)^8 (x^2-19x+72)
PASS: all 57 induced lines lie in R^18 and have angle arccos(1/5)
```

All calculations are rational and therefore exact.  In detail, the check
establishes:

* every vector has norm 3 and inner product 1 with \(\rho\);
* every one of the \(\binom{57}{2}=1596\) distinct pairs has inner product
  0 or 1;
* the vectors \(2u-\rho\) have rank 18, while the affine vectors together
  with \(\rho\) have rank 19;
* with \(\widetilde u=(2u-\rho)/\sqrt2\), the coordinate-side matrix
  \(\sum_u\widetilde u^{\mathsf T}\widetilde u-5I_{26}\) has the exact
  characteristic polynomial

  \[
  (x+5)^8(x-13)^8(x-9)^8(x^2-19x+72).
  \]

The 57-by-57 Seidel matrix therefore has the additional null-coordinate
  eigenvalues \(-5\) with multiplicity \(57-26=31\), giving

\[
 (x+5)^{39}(x-13)^8(x-9)^8(x^2-19x+72),
\]

in agreement with Corollary 6.2 of the source.  Since the projected vectors
have squared norm 5 and pairwise inner products \(\pm1\), their unoriented
lines are equiangular with common angle \(\arccos(1/5)\).  Rank 18 proves
that this is a genuine 57-line set in an 18-dimensional subspace.

## Scope and caveat

This is one explicit member of the paper's family (cyclic Latin square and
the clique type represented by \(C_1\)); it independently verifies existence
of 57 lines, not the unresolved question whether 59 lines exist.  The script
does not rely on the paper's computer enumeration of all cliques: the listed
seven vertices are checked directly by the resulting pairwise inner products.

As an additional robustness check, `verify_57_construction.py` repeats the
exact norm, coset-membership, pair-product, antipodality, and rank checks for
all eight independent choices
\((C_1,C_2,C_3)\in\{c_1,c_2\}^3\).  Its output reports rank 18 and affine
off-diagonal products \(\{0,1\}\) in every case.
