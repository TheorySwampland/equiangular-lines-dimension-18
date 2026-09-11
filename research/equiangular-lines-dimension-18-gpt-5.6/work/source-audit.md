# Source audit: the N(18) ≤ 59 argument

This note audits only the designated input source at
research/equiangular-lines-dimension-18-gpt-5.6/input/arxiv-2206.04267v2/source/arXivJV.tex.
Line numbers below refer to nl -ba output for that file. No other research unit or Git history was used.

## Claim and reduction

The paper states the target theorem N(18) ≤ 59 at lines 93–97. Its reduction is:

* For a set of n > d equiangular lines, choose unit spanning vectors, let G be their Gram matrix, and form the Seidel matrix S = (G − I)/α (lines 99–102).
* If 60 lines existed in R¹⁸, S would be a Seidel matrix of order 60. The proof therefore has to exclude every possible characteristic polynomial of such an S.
* The source explicitly says that 44 candidates are enumerated, 43 are eliminated by the earlier methods, and the final candidate is handled by the Jacobi argument (lines 104–107 and 130–137).
* Excluding 60 lines implies the stated bound because any system with at least 60 lines contains a 60-line subsystem (the subset step is implicit), and N(18) is an integer.

The introduction also records the key switching-class reduction for the final candidate: a Seidel matrix with characteristic polynomial

    (x + 5)^42 (x − 11)^15 (x − 15)^3

exists if and only if there is a regular graph with adjacency characteristic polynomial

    (x − 22)(x − 2)^42 (x + 6)^15 (x + 8)^2

(lines 106–110). This equivalence is cited to GG18, rather than proved in this source.

## Exhaustive candidate list

The candidate enumeration starts with the cited eigenvalue-multiplicity lemma: for any Seidel matrix of 60 lines in R¹⁸,

    Char_S(x) = (x + 5)^42 (x − 11)^6 φ(x),

where φ is a monic degree-12 integer polynomial whose zeros exceed −5 (lines 149–157). Newton identities and the trace constraints give the first coefficients b₀ = 1, b₁ = −144, b₂ = 9486 (lines 159–167). The type-2 divisibility condition for φ(x − 1) is stated at lines 169–171, and the polynomial-enumeration algorithm is invoked at lines 172–173.

The resulting Theorem thm:candpols (lines 176–193) partitions the possibilities as follows:

* 39 polynomials listed in the appendix table (part (i));
* four explicit polynomials (part (ii)):

      (x + 5)^42 (x − 9)^3 (x − 11)^6 (x − 13)^9
      (x + 5)^42 (x − 11)^14 (x − 13)^3 (x − 17)
      (x + 5)^42 (x − 9)^2 (x − 11)^9 (x − 13)^6 (x − 15)
      (x + 5)^42 (x − 11)^10 (x − 13)^6 (x² − 22x + 109)

* one final polynomial (part (iii)):

      (x + 5)^42 (x − 11)^15 (x − 15)^3

Thus the count is 39 + 4 + 1 = 44. The theorem is the completeness hinge: the displayed prose does not reproduce the enumeration algorithm or a hand-check of all its branches.

## Elimination ledger

### The 39 table candidates

The source defines the congruence classes Pₙ,ₑ and quotes the cardinality bound for odd n at lines 199–208. For n = 59, e = 7, finding 2048 distinct classes saturates the bound, so the source concludes |P₅₉,₇| = 2048 (lines 210–212). Interlacing characteristic polynomials and their necessary nonnegative integer multiplicities are defined in lines 226–267; the key relation is

    sum over f in Deck(p) of n_f f(x) = p′(x).

The Farkas-lemma certificate criterion appears in Corollary cor:infeasibility (lines 287–298): a vector satisfying the displayed nonnegative/negative coefficient inequalities proves that p cannot be the characteristic polynomial of a Seidel matrix. Lemma firstTable then asserts that each of the 39 appendix entries has such a certificate (lines 304–310). The 39 polynomial/certificate pairs occupy lines 1376–1552 (individual rows are lines 1394–1548).

Therefore these 39 exclusions are valid if the listed tuples and the associated Deck/coefficient computations are trusted. The source does not print the intermediate coefficient matrices or verification logs; the tuples alone are not a self-contained hand verification.

### Candidate 1: (x + 5)^42 (x − 9)^3 (x − 11)^6 (x − 13)^9

Lemma last5_fourint is stated at lines 326–331. Under the contradiction assumption, the Deck consists of the two polynomials f₁ and f₂ displayed at lines 338–342, and the only interlacing configuration is (n_f₁, n_f₂) = (28, 32) (lines 343–344). Select the 28 deleted vertices whose principal deletions have 11-multiplicity 7; the extraction lemma (lines 318–322) gives a principal submatrix T of order 60 − 28 = 32 with 11-multiplicity at least 6. Cauchy interlacing gives an (x + 5)^14 factor, so T’s characteristic polynomial contains (x + 5)^14 (x − 11)^6 (lines 344–347).

Since T is a principal submatrix of a Seidel matrix, tr(T²) = 32 × 31 = 992. The forced eigenvalue factors contribute at least

    14 × (−5)² + 6 × 11² = 350 + 726 = 1076,

contradicting lines 347–348.

### Candidate 2: (x + 5)^42 (x − 11)^14 (x − 13)^3 (x − 17)

Lemma last5_ev17 is stated at lines 350–355. Its three Deck polynomials are listed at lines 362–367. The middle Deck polynomial f₂ is itself ruled out by a displayed infeasibility certificate (lines 368–369), and the only remaining configuration is (33, 0, 27) (line 370). Deleting the 33 vertices corresponding to f₁, the extraction lemma yields a principal T of order 27 with 13-multiplicity at least 3; Cauchy interlacing supplies an (x + 5)^9 factor (lines 370–374). The Seidel trace-square identity gives 27 × 26 = 702, while the forced factors contribute

    9 × (−5)² + 3 × 13² = 225 + 507 = 732,

the contradiction recorded at lines 373–375.

### Candidate 3: (x + 5)^42 (x − 9)^2 (x − 11)^9 (x − 13)^6 (x − 15)

Lemma last5_fiveint and its candidate are at lines 408–413. The seven Deck polynomials are displayed at lines 420–429. The source gives a warranty certificate proving f₁ is Char_S-warranted and an infeasibility certificate for f₁ itself (lines 430–434). The logical bridge is Lemma warranted (lines 399–403): a warranted Deck polynomial must occur as a principal deletion characteristic polynomial. Hence existence of S would force a Seidel matrix with the infeasible characteristic polynomial f₁, proving the contradiction (lines 415–435).

Both certificates are computational assertions: the source gives their tuples but not the full Deck matrix or a standalone checker.

### Candidate 4: (x + 5)^42 (x − 11)^10 (x − 13)^6 (x² − 22x + 109)

Lemma last5_quad109 is stated at lines 492–497, with 11 Deck polynomials listed at lines 500–517. The first is warranted by the certificate at line 518. Compatibility is defined in lines 442–469, and Lemma compatible explains why every principal deletion must be compatible with a warranted deletion (lines 471–488). The source then reports that only f₁, f₃, f₈ are compatible with f₁, and that the coefficient equation has the unique solution

    n = (207/4, 6, 9/4)

(lines 519–520). The entries sum to 60 but are not all integers, contradicting the required nonnegative integer interlacing configuration (lines 520–522). This eliminates the fourth part-(ii) candidate.

## Final Jacobi-identity elimination

Theorem last5_3ev (lines 527–538) rules out the remaining candidate. The proof assumes it exists (lines 568–572), invokes the cited Seidel/regular-graph equivalence, and fixes a regular graph Γ with adjacency spectrum

    {[22]^1, [2]^42, [−6]^15, [−8]^2}

(lines 573–575).

The algebraic chain is:

1. Define M = 3A² + 12A − 36I − 28J. The source states that M is positive semidefinite with diagonal 2, hence its entries lie in [−2, 2]; integrality of A² + 4A forces off-diagonal Mᵢⱼ ∈ {−1, 2} (lines 580–585).
2. The relation Mᵢⱼ = 2 is shown to be an equivalence relation; MJ = 0 and the two entry values force three equivalence classes of size 20 (lines 587–607). The resulting partition Ω is equitable with quotient matrix having diagonal 2 and off-diagonal 10 (Lemma equiPart, lines 636–696). Consequently each outside vertex has exactly 10 neighbors in a class and each class induces a disjoint union of cycles (Corollary part210, lines 698–704).
3. Jacobi’s complementary-minor identity is stated at lines 552–559. Using the graph spectrum, the partition, and an explicit resolvent formula (Proposition cinv, lines 735–774), the source obtains a determinant divisibility condition for induced subgraphs (Corollary decaen, lines 776–799).
4. That condition first forces every class-induced graph to have at least five cycles (Lemma 40failfrom49, lines 802–826), then forces all cycles to be even; with 20 vertices this gives exactly five 4-cycles, 5C₄ (Lemma 5squares, lines 828–932).
5. Applying the second determinant condition (Lemma decaenBlock, lines 935–982) to a vertex u outside a class yields the three quadratic constraints

      uᵀu = 10,   uᵀ A[T] u = 6,   uᵀ A[T]² u = 28

   (Lemma 21, lines 984–1015). They imply that N(u) ∩ T induces 3K₂ + 4K₁ (Corollary 21, lines 1132–1151).
6. For fixed u, the source defines the finite vector set Bᵤ by these three constraints plus the allowed pair

      (uᵀv, uᵀ A[T]v) ∈ {(4, 14), (5, 10), (6, 6)}

   (lines 1213–1229), and defines Gᵤ by the same pair condition. It reports |V(Gᵤ)| = 454 (lines 1231–1236).
7. Another class is 5C₄, so it contains an independent 10-set including u. The other nine vertices give a 9-clique in Gᵤ (lines 1238–1240). Magma and, independently, Mathematica are reported to find that the largest clique in Gᵤ has size 7 (lines 1241–1242). This contradicts the required 9-clique and completes the final elimination.

The Jacobi identity itself and the determinant manipulations are stated algebraically in the source. The last two finite computations (exact enumeration of 454 vectors and the maximum-clique value 7) are not accompanied by data or code in this research unit; the bibliography points to an external companion repository at line 1302. Thus the final contradiction is reproducible from the definitions in principle, but its numerical certificate is an external/computational dependency of this source.

## Audit verdict and assumptions

Conditional on the cited eigenvalue lemma, the exhaustive 44-polynomial enumeration, the 39 certificate checks, the four special-candidate computations, the Seidel-to-regular-graph equivalence, and the final Gᵤ clique computation, the implication is complete:

    60 equiangular lines in R¹⁸ → one of 44 candidates → contradiction.

The two arithmetic trace-square contradictions are internally checkable (992 < 1076 and 702 < 732). The main verification risks are not algebraic gaps in those steps but dependence on computations and cited results whose implementation, intermediate matrices, and logs are not included in the designated input source. No claim stronger than this conditional audit is supported by arXivJV.tex alone.
