# Candidate characteristic-polynomial audit

This note records an independent, standard-library-only audit of the 44
candidate characteristic polynomials in arXiv:2206.04267v2.  The executable
checker is [`scripts/audit_candidate_polynomials.py`](../scripts/audit_candidate_polynomials.py).

## Scope and locked inputs

The research-unit entry point is [`ENTRY.md`](../ENTRY.md).  The candidate
polynomials are extracted only from the version-locked gzip source listed in
[`input/README.md`](../input/README.md):

* `input/arxiv-2206.04267v2/source.tex.gz`
  * SHA-256: `13be0006e252e1635b287c291990b315b8ec3d436ceba9ece489285bfe7d03e7`
  * theorem candidates: source lines 185--188 and 191 (after decompression)
  * table candidates: source lines 1394--1546 (after decompression)
* `input/arxiv-2606.10421v1/source.tar.gz`
  * SHA-256: `9f8e343b4469c985bcd6d2bbbf5a62fabfb9446a74b5416f094025d56735a52e`
  * This second locked input is the construction source and is not needed to
    parse the candidate list; it is recorded here to make the input boundary
    explicit.

The checker verifies the first archive's digest before parsing by default.
`--allow-different-source` exists only for parser development and should not
be used for the reported result.

## Checks

For every parsed candidate \(p(x)\), represented exactly over
\(\mathbb Z[x]\), the checker verifies:

1. There are five candidates in `thm:candpols`, 39 numbered table entries, and
   44 distinct expanded polynomials in total.
2. \(p\) is monic of degree 60.
3. Newton's first two power sums agree with a Seidel matrix of order 60:
   \(\operatorname{tr}S=0\) and
   \(\operatorname{tr}(S^2)=60\cdot59=3540\).
4. \((x+5)^{42}(x-11)^6\) divides \(p(x)\), leaving a degree-12 factor
   \(\phi(x)\).
5. The leading three coefficients of \(\phi\) are
   \((1,-144,9486)\), and those of \(\phi(x-1)\) are
   \((1,-156,11136)\).
6. If \(\phi(x-1)=\sum_{i=0}^{12}a_i x^{12-i}\), then \(2^i\mid a_i\) for
   every \(i\) (the type-2 condition).

All arithmetic, polynomial expansion, division, and substitution are carried
out by the script's small integer-polynomial implementation; no Sage,
SymPy, internet access, or external package is required.

## Reproduction

From the repository root:

```text
python3 research/equiangular-lines-dimension-18-gpt-5.6/scripts/audit_candidate_polynomials.py
```

Observed result on 2026-09-12:

```text
theorem candidates: 5
table candidates: 39
distinct candidates: 44
Checks (all candidates): PASS
  degree = 60
  trace = 0
  trace-square = 3540
  fixed divisors: (x+5)^42 and (x-11)^6
  phi degree = 12, top coefficients = (1, -144, 9486)
  phi(x-1) top coefficients = (1, -156, 11136)
  phi(x-1) type-2 divisibility: 2^i | a_i for every i
Result: PASS — 44 distinct candidates were parsed and all elementary
enumeration constraints hold.
```

This is an audit of the candidate enumeration and its elementary necessary
conditions.  It is not a replacement for the paper's 39 infeasibility
certificates or its Jacobi-identity argument against the final surviving
candidate.
