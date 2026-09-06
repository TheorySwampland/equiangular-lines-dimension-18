# Number-field frame symmetry constraint

Source 69's remaining branch survives the aggregate row-symmetry condition. Its unique type-245 row removes 41 of the 88 previously verified row patterns, leaving 47. The exact rational linear program has a witness whose pattern counts happen to be integers. This does not construct a symmetric Seidel matrix and adds no parent-spectrum exclusion.

The scope is only source 69, old joint class 0 and number-field class 0, from the frozen [row result](spectral_number_field_frame_row.json) and its [independent audit](spectral_number_field_frame_row_audit.json). The other source-69 branch remains excluded by the prior row contradiction. Source 256 is outside this test. The [new producer](spectral_number_field_frame_symmetry.py) stores every inherited pattern identity, filter decision, equation, and witness in [the result](spectral_number_field_frame_symmetry.json). Its mathematical justification has a separate [theory audit](spectral_number_field_frame_symmetry_theory_audit.md).

## Anchor restriction

The complete countspace is already known to consist of the single vector

\[
I=(0,15,49,63,95,101,245),
\qquad n=(30,16,5,0,2,5,1).
\]

The unique coordinate of type 245 has the unique row pattern

\[
(30,16,-5,0,2,5,0).
\]

Every nonzero entry here attains the extreme signed sum \(\pm n_i\). Consequently all its entries towards type \(i\) have the same sign. By symmetry, each actual row must therefore satisfy

\[
R_{245}=
\begin{cases}
1,&i\in\{0,15,95,101\},\\
-1,&i=49,\\
0,&i=245.
\end{cases}
\]

The producer retains exactly the old patterns satisfying this equality. This preserves every possible matrix; it does not impose any additional restriction between the nonanchor rows.

| Present type | Occurrence count | Old pattern count | Retained pattern count |
| --- | --- | --- | --- |
| 0 | 30 | 32 | 16 |
| 15 | 16 | 26 | 15 |
| 49 | 5 | 12 | 6 |
| 95 | 2 | 5 | 3 |
| 101 | 5 | 12 | 6 |
| 245 | 1 | 1 | 1 |
| Total | 59 | 88 | 47 |

Type 63 is absent and is never treated as an actual row. Its coordinate remains zero in every retained pattern. The output identifies every retained and rejected pattern by its original index in its own type's frozen list.

## Pattern-count equation

Let \(P_i\) be the complete filtered pattern set for present type \(i\). In an actual matrix, let \(x_{i,p}\) count the rows of type \(i\) using pattern \(p\). Rows of the same type may use different patterns. The six type-count equations are

\[
\sum_{p\in P_i}x_{i,p}=n_i.
\]

For each of the 15 unordered pairs of distinct present types \(i<j\), symmetry of the corresponding rectangular block requires

\[
\sum_{p\in P_i}x_{i,p}p_j
-\sum_{p\in P_j}x_{j,p}p_i=0.
\]

The test relaxes \(x_{i,p}\in\mathbb Z_{\ge0}\) to \(x_{i,p}\in\mathbb Q_{\ge0}\). Infeasibility would exclude the branch; feasibility only satisfies these aggregate necessary conditions. In particular, these equations do not ensure compatible individual edges or the required internal blocks.

The inherited `upper_spectrum.phase_one` routine always omits equation coordinates 1 and 2. The new system safely starts each column with \((1,0,0)\) and the target with \((59,0,0)\), followed by all six type counts and all 15 pair balances. Thus the solver omits only two identities \(0=0\). The complete stored system has 24 rows and 47 columns, and the returned witness is checked against all 24 rows. The leading total count and the five anchor-pair balances are redundant but remain stored and verified.

## Exact witness

The rational simplex calculation returned the following nine positive entries. Every unlisted pattern count is zero. All pattern coordinates below use the frozen order \(I=(0,15,49,63,95,101,245)\).

| Row type | Original pattern index, from zero | Number of rows | Signed-sum pattern |
| --- | --- | --- | --- |
| 0 | 6 | 10 | (3, 0, −1, 0, 0, 1, 1) |
| 0 | 8 | 10 | (5, −2, −1, 0, 2, −1, 1) |
| 0 | 10 | 10 | (5, 2, 1, 0, −2, 1, 1) |
| 15 | 5 | 8 | (−2, 11, −1, 0, 2, 1, 1) |
| 15 | 10 | 8 | (2, 11, 1, 0, 2, −1, 1) |
| 49 | 11 | 5 | (−2, 0, 4, 0, 2, 1, −1) |
| 95 | 1 | 2 | (0, 16, 5, 0, −1, 5, 1) |
| 101 | 0 | 5 | (2, 0, 1, 0, 2, 4, 1) |
| 245 | 0 | 1 | (30, 16, −5, 0, 2, 5, 0) |

These integer weights are an incidental output of the rational program; no integer optimization or follow-on search was run. They establish that the aggregate pattern-count equations admit an integer solution, while leaving individual-edge realization unresolved.

## Verification and cost

The production run used only the Python standard library and the frozen exact `Fraction` simplex routine. It completed one linear program in 74 pivots. No new row enumeration, square-root decision, integer pattern-count search, or graph search was run. The producer binds all seven frozen row files and the inherited solver by SHA-256, and checks the old producer and auditor source bindings before constructing the new system.

The sole production numerical invocation had a three-process-CPU-second budget including imports and output, with a 2.7-second working limit reserving time for serialization. Its checkpoint before output is 0.105275 seconds and its checkpoint after JSON output is 0.105922 seconds. The [execution record](spectral_number_field_frame_symmetry_time.txt) distinguishes these process CPU checkpoints from launcher or complete process-exit measurements.

Independent numerical verification passes in [the auditor](spectral_number_field_frame_symmetry_audit.py) and [its result](spectral_number_field_frame_symmetry_audit.json). It independently verifies every inherited file binding, all 88 keep/reject decisions, all 47 reconstructed columns, every target coordinate, and the full nonnegative witness. It runs no optimizer and imports neither the producer nor the inherited solver. Completeness of the original row lists is inherited through the frozen row audit; the exact anchor filter is reconstructed in full.

The sole independent numerical audit had a two-process-CPU-second budget including imports and output. Its checkpoint before output is 0.063511 seconds and its checkpoint after output is 0.064174 seconds. The production and audit checkpoints after output sum to 0.170096 seconds. The producer's `independent_audit_complete` flag remains false by design; the separate audit records its own completion.

The production JSON SHA-256 is `32b62f95cdfe1edb6cdf7f6d66e3dba82196a1025648f672c22bab52c74abe2d`; the independent audit JSON SHA-256 is `c57207a5d45e15c592a7de21b8593bb93948a97cc2ca0581a8f6646881a2acea`.
