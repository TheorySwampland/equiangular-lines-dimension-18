# Source 69 spectral projector obstruction

The remaining source-69 branch has a short spectral contradiction. A coordinate of type 49 has zero projection onto the 11-eigenspace, and a coordinate of type 15 has zero projection onto the 13-eigenspace. Their cubic spectral contribution is also zero, forcing their Seidel entry to be zero. Both types must occur, whereas every off-diagonal Seidel entry is \(\pm1\).

The [fresh theory audit](spectral_number_field_frame_block_preflight_audit.md) and the [separate independent numerical audit](spectral_number_field_frame_block_preflight_numeric_audit.json) both pass. The arithmetic checks verify the frozen input, coefficient matrices, zero diagonals, and forbidden cross entry. The earlier row audit excludes source 69's other branch, and the new audit independently rechecks that short contradiction. Both source-69 branches are therefore excluded. Canonical aggregation with other exclusion routes is recorded separately.

## Frozen scope

This proof concerns source 69, `old_joint_class_index = 0`, `number_field_class_index = 0`. The frozen [row result](spectral_number_field_frame_row.json), SHA-256 `7f15f264a8eeb1afb97c60cd19a57ac1970ca8c4687b72e053205633ff46e9e9`, and [row audit](spectral_number_field_frame_row_audit.json), SHA-256 `b47b5d575131b1943a6e8a3ae35425d4857cd59272d5f331d96f2afdaef687d5`, prove that its complete ordinary-plus-frame countspace is the single vector

\[
I=(0,15,49,63,95,101,245),
\qquad n=(30,16,5,0,2,5,1).
\]

They also establish the only other source-69 branch, old joint class 1 and field class 0, has no admissible row for its required type 246. Its unique type-246 coordinate forces \(R_{121}=-10\), beyond the type-121 capacity six. Thus the two branch identities exhaust the prior source-69 frame scope. Source 256 and every other parent are outside the present proof.

The subsequent [symmetry result](spectral_number_field_frame_symmetry.json), SHA-256 `32b62f95cdfe1edb6cdf7f6d66e3dba82196a1025648f672c22bab52c74abe2d`, and [symmetry audit](spectral_number_field_frame_symmetry_audit.json), SHA-256 `c57207a5d45e15c592a7de21b8593bb93948a97cc2ca0581a8f6646881a2acea`, supply the previously surviving 47-pattern integer witness examined in the auxiliary check below. The short contradiction does not depend on that witness or on any unproved uniqueness of its pattern counts.

## Cubic space

After the common rational switching from the frame argument, write \(S\) for the switched Seidel matrix. Its frozen characteristic polynomial is

\[
\chi_S(x)=(x+5)^{41}(x-11)^{10}(x-13)^5q(x),
\qquad q(x)=x^3-30x^2+279x-818.
\]

In the present-type order \((0,15,49,95,101,245)\), the certified field elements are

| Type | Count | \(\beta_i\) |
| --- | ---: | --- |
| 0 | 30 | \(1\) |
| 15 | 16 | \(\theta-9\) |
| 49 | 5 | \((\theta^2-23\theta+120)/2\) |
| 95 | 2 | \((\theta^2-21\theta+104)/2\) |
| 101 | 5 | \((\theta^2-23\theta+124)/2\) |
| 245 | 1 | \(\theta-5\) |

Use the coefficient basis \(g=(\beta_0,\beta_{15},\beta_{49})^{\mathsf T}\). The corresponding type rows are

\[
b_i=(1,0,0),\ (0,1,0),\ (0,0,1),\ (1,1,1),\ (2,0,1),\ (4,1,0).
\]

Let \(U\) repeat row \(b_i\) for each actual coordinate of type \(i\). Multiplication by \(\theta\) satisfies \(\theta g=Tg\), with

\[
T=\begin{pmatrix}9&1&0\\6&14&2\\-2&1&7\end{pmatrix},
\qquad SU=UT.
\]

This is a row-coefficient convention; the action on column coefficient vectors is \(T^{\mathsf T}\). The relation follows by comparing the coefficients of the switched field eigenvector equation. It does not assume that the type partition is equitable. The first three types occur, so \(U\) has rank three. Its invariant column space is the full simple cubic spectral space. Therefore its orthogonal projector is

\[
Q=UM^{-1}U^{\mathsf T},
\qquad
M=U^{\mathsf T}U=
\begin{pmatrix}68&6&12\\6&19&2\\12&2&12\end{pmatrix},
\]

\[
M^{-1}=\frac1{1544}
\begin{pmatrix}28&-6&-27\\-6&84&-8\\-27&-8&157\end{pmatrix}.
\]

## Zero cross entry

Put \(A=S+5I\) and let \(P_{11},P_{13}\) denote the actual orthogonal spectral projectors. The part of \(A\) orthogonal to the cubic space is

\[
H=A-AQ=16P_{11}+18P_{13}.
\]

Direct rational multiplication gives

\[
AQ=UDU^{\mathsf T},
\qquad
D=(T+5I)M^{-1}
=\begin{pmatrix}1/4&0&-1/4\\0&1&0\\-1/4&0&5/4\end{pmatrix},
\]

\[
A^2Q=UFU^{\mathsf T},
\qquad
F=(T+5I)^2M^{-1}
=\begin{pmatrix}7/2&1&-7/2\\1&19&1\\-7/2&1&31/2\end{pmatrix}.
\]

Every diagonal of \(A\) is five, and every diagonal of \(A^2\) is \(58+25=83\). Since \(H^2=A^2-A^2Q\), a coordinate \(a\) of type 49 satisfies

\[
H_{aa}=5-\frac54=\frac{15}{4},
\qquad
(H^2)_{aa}=83-\frac{31}{2}=\frac{135}{2}=18H_{aa}.
\]

But \(18H-H^2=32P_{11}\), so \((P_{11})_{aa}=0\). A coordinate \(b\) of type 15 similarly satisfies

\[
H_{bb}=5-1=4,
\qquad
(H^2)_{bb}=83-19=64=16H_{bb}.
\]

Because \(H^2-16H=36P_{13}\), this gives \((P_{13})_{bb}=0\). A zero diagonal of a positive semidefinite matrix forces its entire row and column to vanish. Hence

\[
(P_{11})_{ab}=(P_{13})_{ab}=0.
\]

The two types differ and have positive counts five and sixteen. Thus \(a\ne b\), and

\[
S_{ab}=A_{ab}
=(AQ)_{ab}+16(P_{11})_{ab}+18(P_{13})_{ab}
=e_3^{\mathsf T}De_2=0,
\]

contradicting the required \(S_{ab}\in\{-1,1\}\). This excludes the complete remaining count branch, regardless of its row-pattern choices.

The equivalent quadratic-projector computation in the artifacts gives, by present type,

\[
\operatorname{diag}P_{11}=(3/16,1/4,0,3/16,0,0),
\quad
\operatorname{diag}P_{13}=(7/72,0,5/24,0,5/24,0).
\]

Their weighted diagonal sums are respectively ten and five, matching the spectral multiplicities. Type 101 paired with type 15 gives the same forbidden zero cross entry.

## Auxiliary preflight

The authorized tiny check also tested the two signs on every one of the 21 unordered present-type pairs, using the two-by-two principal minors of \((S+5I)(I-Q)\) and \((13I-S)(I-Q)\). The singleton pair \((245,245)\) is explicitly marked as having no two distinct actual coordinates. On the actual pairs, these bounds force only the previously known anchor signs, and all 47 frozen patterns survive. The stronger contradiction above uses the separate spectral projectors.

There is also an exact three-dimensional compression of the pattern-count moments. Let \(N=\operatorname{diag}(30,16,5,2,5,1)\), and let \(M_1=\sum_{i,p}x_{i,p}e_i p^{\mathsf T}\), \(M_2=\sum_{i,p}x_{i,p}pp^{\mathsf T}\). The existing symmetry equations make \(M_1\) symmetric. Set

\[
L=\begin{pmatrix}-1&-2&-4\\-1&0&-1\\-1&-1&0\\1&0&0\\0&1&0\\0&0&1\end{pmatrix},
\qquad C=N^{-1}L.
\]

The type-constant vectors with coefficient columns \(C\) are orthogonal to the cubic space. Their compressed spectral projectors must be positive semidefinite:

\[
K_{11}=\frac{C^{\mathsf T}(8M_1-M_2+65N)C}{32},
\quad
K_{13}=\frac{C^{\mathsf T}(M_2-6M_1-55N)C}{36},
\]

\[
K_{-5}=\frac{C^{\mathsf T}(M_2-24M_1+143N)C}{288}.
\]

These are affine matrix constraints on the 47 pattern counts. The previously displayed integer witness fails them: its \((K_{11})_{11}=-94661/115200\), and its \((K_{13})_{22}=-1544/2025\). This refutes that witness only. The zero cross-entry argument establishes the branch contradiction without another LP, semidefinite optimization, or graph realization.

## Artifact and CPU scope

The [preflight producer](spectral_number_field_frame_block_preflight.py) has SHA-256 `4eefacf3a6ef98cde8ec5ef3c9f05da8f314b66587b0084decc24751c78460d8`; its [complete result](spectral_number_field_frame_block_preflight.json) has SHA-256 `94db494e22f081a32088ed32cb740f7f4fe882a584be415f909489b2030ae357`. The result stores all 15 directly consumed input hashes, every exact matrix, all projector diagonals, all 21 pair checks, and the old-witness compression calculation. The normalized coefficient convenience fields are checked against the frozen power-basis roots and multiplication by \(\theta\).

Exactly one producer process ran under a one-CPU-second limit including imports and output, with a 0.75-second working deadline reserving time for output. It completed in 0.034555 process CPU seconds before output and 0.035297 seconds after output. The external `/usr/bin/time -p` measurement was 0.03 user, 0.00 system, and 0.05 wall seconds, at its coarser precision. The command exited successfully. No LP, new pattern enumeration, square decision, integer search, or graph search ran.

The [independent numerical auditor](spectral_number_field_frame_block_preflight_numeric_audit.py), SHA-256 `47d93e196dfe1a21e6b6e3570cfc9e4704e60417deb1c043def9e147c7b04501`, completed its sole pass successfully. Its [audit result](spectral_number_field_frame_block_preflight_numeric_audit.json), SHA-256 `1866ae691695f498a2c250c07f52f61cd2ff70d3da1675317064419e94a4e541`, records `audit_complete`, `independent_arithmetic_pass`, `all_source69_branches_covered`, and `source69_excluded` as true, with no failure. It verifies 91 file bindings, independently rebuilds the normalized coordinates from the original power-basis roots, checks all proof matrices and projector diagonals, and rechecks the old branch-1 functional value ten against capacity six. It also independently verifies all 21 pair tests, the 47-pattern witness, and its three projector compressions.

This audit uses standard-library rational arithmetic and a cofactor inverse, importing no producer, older executable auditor, Sage, or optimizer. Its one-second CPU budget includes imports and output, with a 0.75-second working deadline. The recorded checkpoint is 0.065160 process CPU seconds before output; external timing reports 0.06 user, 0.01 system, and 0.10 wall seconds. The command returned exit status zero. The approximate external CPU totals are 0.03 seconds for the producer and 0.07 seconds for the auditor; the coarsely rounded sum is 0.10 seconds. The two pre-output checkpoints sum to 0.099715 seconds and have a different measurement scope and precision.

The producer's `independent_numeric_audit_complete` remains false because the separate audit owns that completion claim. There was exactly one preflight run and one independent arithmetic-audit run. The fresh theory audit used hand algebra only. Preparation, hashing, schema reads, and that theoretical review are outside the two numerical-pass budgets.

## General consequence

For a rational eigenvalue \(\lambda\), an off-diagonal entry of \(S-\lambda I\) is the sum of the other spectral contributions. If every contribution outside a known simple irreducible factor \(q\) vanishes because one endpoint has zero projector diagonal, then after the single common switch the entry is \(\operatorname{Tr}_{K/\mathbb Q}((\theta-\lambda)w\beta_i\beta_j)\), and its absolute value must be one. A zero diagonal for an entire irreducible spectral block kills all its constituent projector rows; a rational deletion residue vanishing modulo that irreducible factor vanishes at every conjugate. This is a necessary pair-compatibility condition, and it need not improve every branch. No additional numerical pair search is performed here.
