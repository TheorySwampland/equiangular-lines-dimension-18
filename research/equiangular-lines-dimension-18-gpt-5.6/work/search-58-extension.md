# Exact search for a 58th line extending the canonical 57

The executable [`scripts/search_58_extension.py`](../scripts/search_58_extension.py)
tests whether the explicit all-C1, cyclic-Latin-square 57-line set can be
extended by one more line. It reads the vectors only through the local
[`scripts/verify_57.py`](../scripts/verify_57.py) implementation and uses exact
`fractions.Fraction` arithmetic.

## Reduction

For each affine vector \(u\), put \(q_u=2u-\rho\). The existing checker proves

\[
 (q_u,q_u)=10,
 \qquad (q_u,q_v)\in\{-2,+2\}\quad(u\ne v),
 \qquad \operatorname{rank}\langle q_u\rangle=18.
\]

Any additional line in this fixed span has a representative \(q'\) satisfying
\((q',q')=10\) and \((q',q_u)=\pm2\) for all 57 existing vectors. The script
selects 18 independent existing vectors \(b_0,\ldots,b_{17}\), writes the first
18 target products as \(2s_i\), \(s_i\in\{-1,+1\}\), and reconstructs

\[
 q'=\sum_{i,k} 2s_i(G^{-1})_{ik}b_k,
 \qquad G_{ik}=(b_i,b_k).
\]

It then exhaustively enumerates all \(2^{18}=262144\) sign patterns and checks
the remaining 39 products and the norm. The transformed product matrix has
entries in \(\frac13\mathbb Z\), so the enumeration is performed after an exact
factor-3 integer scaling; no numerical tolerance is involved.

This is a complete search for an extension of this *particular* 57-vector
configuration. It is not a nonexistence proof for arbitrary 58- or 59-line
sets in dimension 18.

## Reproduction

From the repository root:

```text
uv run --cache-dir /private/tmp/uv-cache python \
  research/equiangular-lines-dimension-18-gpt-5.6/scripts/search_58_extension.py
```

Observed exact output (2026-09-12):

```text
basis_indices=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 18, 24, 36, 40, 43]
sign_patterns=262144
product_transform_scale=3
pairwise_feasible_patterns=36
feasible_norm10_patterns=0
existing_line_duplicates=0
novel_norm10_extensions=0
feasible_norms=[Fraction(8, 1)]
```

Thus 36 sign patterns meet the pairwise \(\pm2\) tests, but every reconstructed
vector has squared norm 8 rather than 10. No 58th line extends the canonical
57-line set. The script exits successfully with an assertion that the number
of novel norm-10 extensions is zero.
