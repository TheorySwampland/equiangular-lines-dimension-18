# Independent audit of the Jacobi-identity upper-bound proof

This report audits only the locked source
`input/arxiv-2206.04267v2/source/arXivJV.tex` in this research unit. The
source is the v2 author submission for arXiv:2206.04267. Source line numbers
below are from `nl -ba` on that file. No other research unit or Git history
was read.

## Scope and logical target

The paper proves `N(18) <= 59` (Theorem `main`, lines 93--97). A hypothetical
system of 60 lines gives a 60 by 60 Seidel matrix. The paper's candidate
enumeration (Theorem `candpols`, lines 149--193) claims 44 exhaustive
characteristic polynomials: 39 in the appendix table, four displayed in
part (ii), and the final polynomial

\[
p_*(x)=(x+5)^{42}(x-11)^{15}(x-15)^3.
\]

The first 43 are eliminated by certificates/interlacing arguments. The
Jacobi section (lines 527--1242) eliminates `p_*`. Thus the paper's
conditional implication is

\[
60\text{ lines}\Rightarrow\text{one of 44 candidates}\Rightarrow\bot,
\]

which gives the stated integer upper bound. The exhaustiveness of the
enumeration and certificate tuples are computational/cited inputs, not
reproved in this source.

## Exact algebra checks

I added `scripts/jacobi_symbolic_check.wl`; it was run with the installed
WolframKernel. The script checks the following identities exactly over the
rationals.

### Regular-graph reduction and resolvent

The source invokes the cited switching-class equivalence (lines 568--575):
`p_*` would yield a regular graph `Gamma` with adjacency spectrum

\[
22^1,\quad 2^{42},\quad(-6)^{15},\quad(-8)^2.
\]

The minimal polynomial is

\[
m(x)=(x-22)(x-2)(x+6)(x+8)
     =x^4-10x^3-244x^2-536x+2112.
\]

From `M=3A^2+12A-36I-28J` and the displayed block relation, the source
states (Lemma `almostsrg`, lines 624--634)

\[
A^2+4A-12I=9J+I_3\otimes J_{20}.
\]

The claimed resolvent (Proposition `cinv`, lines 737--774) is

\[
(xI-A)^{-1}=\frac{(x-22)(x+8)(A+(x+4)I)+(9x+82)J+
(x-22)(I_3\otimes J_{20})}{m(x)}.
\]

To verify it without constructing `A`, decompose into the four invariant
spectral pieces. On the `2` and `-6` eigenspaces both all-ones matrices act
as zero; on the `-8` two-dimensional block-constant space, `J=0` and
`I_3\otimes J_{20}=20`; on the all-ones line, the eigenvalues are
`A=22`, `J=60`, and `I_3\otimes J_{20}=20`. Substitution gives residual zero
in every case. The Wolfram output is:

```
residual lambda=2: 0
residual lambda=-6: 0
residual lambda=-8: 0
residual lambda=22: 0
```

The same run verifies that the scalar (rank-one) part of the Schur complement
in Lemma `5squares` simplifies to the source's numerator

\[
\frac{x^4+6x^3-102x^2-1016x-2604}
 {(x-12)(x+6)(x+8)}.
\]

After multiplying by `(x+6)`, its first term has limit `5` at `x=-6`, as
used in equation (921):

```
omega first-term limit at -6: 5
```

### Equitable partition

The source's PSD/integrality argument (lines 580--620) gives
`M_ij in {-1,2}` and three equivalence classes of size 20. Solving the
3-by-3 quotient equation in Lemma `equiPart` (lines 657--695), together with
regular valency 22, gives exactly

\[
Q=\begin{pmatrix}2&10&10\\10&2&10\\10&10&2\end{pmatrix}.
\]

Thus every class induces a 2-regular graph (a disjoint union of cycles), and
every vertex outside a class has exactly 10 neighbors in it (Corollary
`part210`, lines 698--704).

### Jacobi divisibility and five 4-cycles

The complementary-minor identity is stated as Lemma `Jacobi` (lines
552--559):

\[
\det(xI-A[\bar T])=\det(xI-A)\det((xI-A)^{-1}[T]).
\]

Using the resolvent, the source derives Subgraph condition I (Corollary
`decaen`, lines 776--799). For a class `T`, the determinant factors as in
lines 813--825, with `(x+6)^c` where `c` is the number of cycle components.
Because all other factors have no `x+6` zero (the nontrivial cycle
eigenvalues satisfy `|lambda|<2`), divisibility forces `c>=5`.

For the parity step (lines 836--931), the Schur complement and Jacobi identity
show that `omega(-6)=0`. On each cycle, the mean-value/Cayley--Hamilton
formula implies

\[
\tau_i(-6)=J_{|C_i|}/|C_i|.
\]

Therefore

\[
0=\omega(-6)=5-\sum_i
 \frac{(\mathbf1^T\mathbf u[C_i])^2}{|C_i|}.
\]

Cauchy--Schwarz gives the sum at least `100/20=5`; equality forces
`\mathbf1^T\mathbf u[C_i]=|C_i|/2`. These are integers, so each cycle is
even. A 2-regular graph on 20 vertices with at least five components and all
components even must have exactly five components, each of length 4. Thus
`Gamma[T]=5 C_4`.

### Lemma 21 moment constraints

Subgraph condition II (Lemma `decaenBlock`, lines 935--982) is then applied
to one outside vertex. With `alpha=u^T A[T]^2 u` and `beta=u^T A[T]u`, reducing
the displayed polynomial modulo `(x+6)^2` gives the source equations

\[
16\alpha-4\beta=424,\qquad132\alpha+48\beta=3984.
\]

The exact script obtains the remainder equations (in the local coordinate
`y=x+6`)

```
36*(-40 + alpha + 2*beta) = 0
4*(-106 + 4*alpha - beta) = 0
```

and solves them as `alpha=28, beta=6`. Together with the quotient result
`1^T u=10`, this verifies Lemma `21`:

\[
u^Tu=10,\qquad u^TA[T]u=6,\qquad u^TA[T]^2u=28.
\]

The cycle-by-cycle identity in Corollary `21` then forces exactly three cycles
where the selected two vertices are adjacent and two cycles where they are
opposite, i.e. `Gamma[N(u) cap T]=3K_2+4K_1`. The count
`binom(5,2) 2^2 4^3=2560` is arithmetically correct.

### Lemma 22 pair constraints

For two nonadjacent vertices in the same other class, the source defines
`alpha=u^T v` and `beta=u^T A[T]v`, computes two polynomials `f,g`, and
requires `f g` to be divisible by `(x+6)^2` (lines 1172--1200). Exact
reduction gives

\[
12(-30+4\alpha+\beta)(-190+8\alpha+11\beta)=0,
\]
\[
8(25+\alpha-2\beta)(-30+4\alpha+\beta)=0.
\]

The common factor and the source's subsequent combinatorial restriction imply
`beta+4 alpha=30`, with the only possible integer pairs

\[
(\alpha,\beta)\in\{(4,14),(5,10),(6,6)\}.
\]

This verifies the polynomial reduction. Note that the first factor alone
already shows the asserted linear relation; the remaining three possibilities
come from the explicitly described `5C_4` neighborhood pattern.

## Independent reconstruction of the finite clique certificate

The paper reports (lines 1213--1242) that the compatibility graph `G_u` has
454 vertices and clique number 7, while the graph structure would require a
9-clique. The source does not include the Magma/Mathematica code or an edge
list, so this is the main numerical dependency.

I independently reconstructed the graph in
`scripts/reconstruct_Gu.py` using only the definitions in the source:

* vertices are 10-subsets of a concrete `5C_4` satisfying the three moments
  and one allowed pair with a fixed `u`;
* two vertices are adjacent exactly for the three allowed pairs;
* a bitset branch-and-bound algorithm computes the exact maximum clique.

The fixed representative uses opposite pairs in cycles 0 and 1 and one edge
in cycles 2, 3, 4; this is equivalent under `Aut(5C_4)` to any source choice.
Running with the system Python 3.9 (using `bin(x).count('1')` for popcount)
produced:

```
vertices 454
fixed U satisfies moments True
pair distribution Counter({(5, 10): 424, (6, 6): 15, (4, 14): 15})
edges 18540
clique_number 7
search_nodes 28367
```

The fixed `u`'s neighborhood vector satisfies the three moment conditions,
but is not itself included in `B_u` because the paper's definition also
imposes a pair condition with the chosen `u`, and the self-pair is `(10,6)`,
which is not one of the three allowed pairs. The independently obtained
454-vertex graph and clique number 7 exactly match the source's reported
values. Since `5C_4` has an independent
10-set in each class, selecting one containing `u` leaves nine pairwise
compatible vertices, so the required 9-clique contradiction is valid once the
finite enumeration is accepted.

## Verification status and remaining dependencies

Algebraic identities checked exactly: the graph resolvent, the Schur scalar,
the Lemma 21 congruence/solution, the Lemma 22 modular factorization, and the
`omega(-6)` limit. The final finite graph computation has now been reproduced
independently with a transparent script, including its vertex/edge counts and
an exact branch-and-bound clique certificate.

Still conditional on the source/cited computational inputs:

1. completeness of the 44-polynomial enumeration;
2. correctness of the 39 appendix certificate tuples and the special
   interlacing/warranty/compatibility calculations;
3. the cited Seidel-to-regular-graph switching-class equivalence;
4. the source's initial PSD claim for `M` (which follows spectrally from the
   displayed spectrum but is not expanded in the paper).

Consequently this audit supports the Jacobi-section contradiction strongly,
but does not by itself turn the full `N(18)<=59` theorem into a
source-independent formal proof of every upstream computational step.
