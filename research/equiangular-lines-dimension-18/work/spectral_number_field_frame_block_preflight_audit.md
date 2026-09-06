# Number-field frame block preflight theory audit

The proposed source-69 branch-0 contradiction passes this fresh independent theory audit. Its three-dimensional coordinate space is the entire cubic spectral subspace, and every stated rational matrix and projector diagonal is correct. A coordinate of type 49 and a coordinate of type 15 would have Seidel entry zero, contradicting the required off-diagonal values \(\pm1\).

This audit uses hand algebra and direct reading of the frozen [row result](spectral_number_field_frame_row.md), [row theory audit](spectral_number_field_frame_row_theory_audit.md), complete [symmetry result](spectral_number_field_frame_symmetry.md), [row data](spectral_number_field_frame_row.json), and [projection-frame theory audit](spectral_number_field_projection_frame_theory_audit.md). It runs no code, numerical experiment, enumeration, optimization, factorization, or internet search. It inherits the previously audited spectral data and exhaustive branch countspace. This theoretical verdict does not certify the new numerical preflight or its independent numerical audit; recording a whole source-69 exclusion requires that separate audit to pass.

## Coordinate space

The characteristic polynomial and the unique branch-0 count vector are

\[
\chi(x)=(x+5)^{41}(x-11)^{10}(x-13)^5q(x),
\qquad q(x)=x^3-30x^2+279x-818,
\]

\[
(n_0,n_{15},n_{49},n_{63},n_{95},n_{101},n_{245})
=(30,16,5,0,2,5,1).
\]

Thus the matrix order is 59, and type 63 is absent. The inherited field-sign argument supplies one rational diagonal switching matrix that works at every embedding. Write \(S\) for the switched Seidel matrix. This preserves symmetry, the spectrum, zero diagonal, and off-diagonal entries in \(\{\pm1\}\).

Take the field basis

\[
g=\begin{pmatrix}
1\\
\theta-9\\
(\theta^2-23\theta+120)/2
\end{pmatrix},
\qquad q(\theta)=0.
\]

Its coefficient matrix in \((1,\theta,\theta^2)\) has determinant \(1/2\), so its entries are linearly independent over \(\mathbb Q\). The frozen normalized beta matrix gives the following rows of \(U\), one row for each actual coordinate of the indicated type:

| Present type | Count | Row of \(U\) |
| --- | --- | --- |
| 0 | 30 | \((1,0,0)\) |
| 15 | 16 | \((0,1,0)\) |
| 49 | 5 | \((0,0,1)\) |
| 95 | 2 | \((1,1,1)\) |
| 101 | 5 | \((2,0,1)\) |
| 245 | 1 | \((4,1,0)\) |

The common switching makes \(Ug\) a \(\theta\)-eigenvector. Reduction using \(\theta^3=30\theta^2-279\theta+818\) gives

\[
\theta g=Tg,
\qquad
T=\begin{pmatrix}
9&1&0\\
6&14&2\\
-2&1&7
\end{pmatrix}.
\]

For example, the third component on both sides is \((7\theta^2-159\theta+818)/2\). Therefore \((SU-UT)g=0\), and independence of the entries of \(g\) over \(\mathbb Q\) implies

\[
SU=UT.
\]

The occurrence of types 0, 15, and 49 proves that \(U\) has rank three. Directly, \(T\) has trace 30, sum of principal two-by-two minors \(120+63+96=279\), and determinant \(9\cdot96-46=818\). Hence its characteristic polynomial is \(q\). The invariant subspace \(\operatorname{col}(U)\) therefore carries precisely the three roots of \(q\); each has multiplicity one in \(\chi\). Consequently this subspace is the full cubic spectral space.

This argument does not assume an equitable partition. It constrains three linear combinations of type row sums through \(SU=UT\), without asserting that every individual type row sum is constant across its class. No selected row pattern or aggregate symmetry witness is used.

## Orthogonal projector

Summing the six count-weighted row outer products gives

\[
M=U^{\mathsf T}U
=\begin{pmatrix}
68&6&12\\
6&19&2\\
12&2&12
\end{pmatrix},
\qquad
M^{-1}=\frac1{1544}
\begin{pmatrix}
28&-6&-27\\
-6&84&-8\\
-27&-8&157
\end{pmatrix}.
\]

Every entry of the product of \(M\) with the displayed integer numerator has been checked by hand: the product is \(1544I_3\). Since \(U\) has full column rank, the orthogonal projector onto the full cubic spectral space is exactly

\[
Q=UM^{-1}U^{\mathsf T}.
\]

There is no missing trace weight or eigenvector normalization in this formula: the inverse Gram matrix supplies the normalization of the chosen rational basis. For every polynomial \(p\), the relation \(SU=UT\) gives

\[
p(S)Q=Up(T)M^{-1}U^{\mathsf T}.
\]

## Spectral identity

Let \(E_{11}\) and \(E_{13}\) denote the orthogonal spectral projectors of the switched matrix. Write \(D\) for the following three-by-three coefficient matrix; it is distinct from the diagonal switching matrix used earlier. Hand multiplication gives

\[
D=(T+5I_3)M^{-1}
=\begin{pmatrix}
1/4&0&-1/4\\
0&1&0\\
-1/4&0&5/4
\end{pmatrix},
\]

\[
C_{13}=(T^2-6T-55I_3)M^{-1}
=\begin{pmatrix}
-1/2&1&1/2\\
1&3&1\\
1/2&1&-9/2
\end{pmatrix},
\]

\[
C_{11}=(T^2-8T-65I_3)M^{-1}
=\begin{pmatrix}
-1&1&1\\
1&1&1\\
1&1&-7
\end{pmatrix}.
\]

Intermediate products that independently fix the signs and constants are

\[
T^2=\begin{pmatrix}
87&23&2\\
134&204&42\\
-26&19&51
\end{pmatrix},
\]

\[
T^2-6T-55I_3=
\begin{pmatrix}
-22&17&2\\
98&65&30\\
-14&13&-46
\end{pmatrix},
\qquad
T^2-8T-65I_3=
\begin{pmatrix}
-50&15&2\\
86&27&26\\
-10&11&-70
\end{pmatrix}.
\]

The polynomial \(x+5\) takes values 16 and 18 at 11 and 13. Also, \((x+5)(x-11)\) takes value 36 at 13, while \((x+5)(x-13)\) takes value \(-32\) at 11. All three polynomials vanish at \(-5\). Spectral decomposition consequently gives the exact identities

\[
S+5I_{59}=UDU^{\mathsf T}+16E_{11}+18E_{13},
\]

\[
S^2-6S-55I_{59}=UC_{13}U^{\mathsf T}+36E_{13},
\]

\[
S^2-8S-65I_{59}=UC_{11}U^{\mathsf T}-32E_{11}.
\]

## Projector diagonal

Every Seidel row has 58 off-diagonal entries of square one. Thus \((S^2)_{aa}=58\), and the diagonals of the second and third identities are respectively 3 and \(-7\). For a coordinate with row vector \(u\), this yields

\[
(E_{13})_{aa}=\frac{3-uC_{13}u^{\mathsf T}}{36},
\qquad
(E_{11})_{aa}=\frac{7+uC_{11}u^{\mathsf T}}{32}.
\]

The six quadratic-form evaluations and resulting diagonals are

| Type | \(uC_{11}u^{\mathsf T}\) | \((E_{11})_{aa}\) | \(uC_{13}u^{\mathsf T}\) | \((E_{13})_{aa}\) |
| --- | --- | --- | --- | --- |
| 0 | \(-1\) | \(3/16\) | \(-1/2\) | \(7/72\) |
| 15 | \(1\) | \(1/4\) | \(3\) | \(0\) |
| 49 | \(-7\) | \(0\) | \(-9/2\) | \(5/24\) |
| 95 | \(-1\) | \(3/16\) | \(3\) | \(0\) |
| 101 | \(-7\) | \(0\) | \(-9/2\) | \(5/24\) |
| 245 | \(-7\) | \(0\) | \(3\) | \(0\) |

As additional hand checks, the count-weighted diagonals sum to \(10\) for \(E_{11}\) and \(5\) for \(E_{13}\), matching their spectral multiplicities. They also satisfy the diagonal of the first identity for every type.

## Contradiction and scope

An orthogonal projector is positive semidefinite. If a positive semidefinite matrix \(E\) has \(E_{aa}=0\), then \(|E_{ab}|^2\le E_{aa}E_{bb}=0\) for every \(b\), so its entire row and column at \(a\) vanish.

Choose an actual coordinate \(a\) of type 49 and an actual coordinate \(b\) of type 15. Their respective counts are 5 and 16, so both exist and are distinct. The table proves

\[
(E_{11})_{ab}=0,
\qquad
(E_{13})_{ab}=0.
\]

Their rows in \(U\) are respectively \(e_3^{\mathsf T}\) and \(e_2^{\mathsf T}\), and \(D_{32}=0\). The off-diagonal entry of the first spectral identity is therefore

\[
S_{ab}
=e_3^{\mathsf T}De_2
+16(E_{11})_{ab}+18(E_{13})_{ab}
=0.
\]

This contradicts \(S_{ab}\in\{\pm1\}\) and excludes the complete branch 0 under the inherited input hypotheses. The proof concerns every possible matrix in that branch; it does not rely on realizing the previously displayed aggregate row-symmetry witness.

The other source-69 branch is already excluded by the independently reviewed row contradiction. The new argument therefore completes the theoretical exclusion of both source-69 branches. This theoretical review does not change a global exclusion count or address source 256.

## Numerical completion addendum

After this hand review, the separate [independent numerical audit](spectral_number_field_frame_block_preflight_numeric_audit.json) completed successfully in its sole authorized pass. Its SHA-256 is `1866ae691695f498a2c250c07f52f61cd2ff70d3da1675317064419e94a4e541`; the [auditor source](spectral_number_field_frame_block_preflight_numeric_audit.py) has SHA-256 `47d93e196dfe1a21e6b6e3570cfc9e4704e60417deb1c043def9e147c7b04501`. It records `audit_complete`, `independent_arithmetic_pass`, `all_source69_branches_covered`, and `source69_excluded` as true, with no failure. It binds the frozen source chain, independently reconstructs the arithmetic above, and rechecks the other branch's short contradiction. The two-branch source-69 closure is therefore ready for separate canonical aggregation. This addendum reports the external audit artifact; the fresh theoretical review itself performed no numerical run.
