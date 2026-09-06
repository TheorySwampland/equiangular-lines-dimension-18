# Source 334 bordering theory audit

The independent pure-hand review passes. The complete retained source-334 leaf forces the count vector \((17,40,2,0)\). A common switch at both quadratic embeddings then puts the all-ones vector in the quadratic spectral space. Bordering by that vector constructs a 60-by-60 Seidel matrix with spectrum \(\{(-5)^{42},11^{15},15^3\}\), contradicting the independent conditional exclusion of precisely that spectrum.

This note records a theory review and hand algebra from static frozen inputs. No mathematical program, factorization, square decision, LP, count enumeration, sign search, or earlier numerical audit was executed for this review. Any later scalar certificate and independent arithmetic verifier have separate execution status and require their separately authorized runs.

## Complete inherited scope

The [B22 frame](spectral_quadratic_field_frame.json), [B22 profile](spectral_quadratic_field_profile.json), and [independent B22 audit](spectral_quadratic_field_audit.json) bind the following complete source-334 scope:

* Inherited branch index 0, support case 1, family `rank_two`.
* Old source `spectral_low_rank_projection_screen_record/source-334.json`, old projection joint class 1.
* Quadratic factor position 0, metadata factor index 2, field class vector \([0]\).
* Joint leaf 0, with full allowed type order \(I=(0,2,3,16)\).

There is exactly one inherited branch and one field leaf. The independent B22 audit records one verified leaf, no support-rejected branch, and no omitted all-zero class. The incoming and retained type lists are both \((0,2,3,16)\). In particular, type 16 remains in the inherited domain until its count is proved zero below; it cannot be omitted merely because a saved witness does not list it.

The [original ordinary record](spectral_deletion_resume_record/c3472fc4d57aa3e11fc787a82e0450986c1804e91bad4e985983d393e2d34b45.json) has 21 deletion polynomials, distinct eigenvalue count 5, and eleven multiplicity 14. The [factor metadata](spectral_resultant_squareclass_profile.json) gives the actual characteristic polynomial

\[
\chi_{59}(x)=(x+5)^{41}(x-11)^{14}(x-15)^2q(x),
\qquad q(x)=x^2-21x+94.
\]

The quadratic factor has characteristic multiplicity one, so both of its root projectors have rank one. The rational projectors have ranks 41, 14, and 2. The discriminant \(65\) lies strictly between \(8^2\) and \(9^2\), so the quadratic is irreducible. Its roots are denoted \(\theta\) and \(\bar\theta=21-\theta\).

The complete minimal polynomial is

\[
m(x)=(x+5)(x-11)(x-15)q(x)
=x^5-42x^4+570x^3-1884x^2-14035x+77550.
\]

## Full count elimination

Write \((u,v,w,z)=(n_0,n_2,n_3,n_{16})\). The complete inherited count system, including the signed norm row, is

\[
\begin{pmatrix}
1&1&1&1\\
1&1&1&1\\
-8&-8&-8&-8\\
-4&-3&-2&3\\
16&15&12&4\\
4&-1&-14&14
\end{pmatrix}
\begin{pmatrix}u\\v\\w\\z\end{pmatrix}
=
\begin{pmatrix}59\\59\\-472\\-192\\896\\0\end{pmatrix}.
\]

Substitution of \(u=59-v-w-z\) into the fourth and fifth equations gives

\[
v+2w+7z=44,\qquad v+4w+12z=48.
\]

Hence

\[
2w+5z=4,\quad
w=2-\frac52z,\quad
v=40-2z,\quad
u=17+\frac72z.
\]

The final signed norm equation becomes

\[
4\left(17+\frac72z\right)-(40-2z)
-14\left(2-\frac52z\right)+14z=65z=0.
\]

Therefore the entire real affine countspace is the single vector

\[
\boxed{(n_0,n_2,n_3,n_{16})=(17,40,2,0).}
\]

Direct substitution gives the nonuniversal targets

\[
-68-120-4=-192,\quad
272+600+24=896,\quad
68-40-28=0.
\]

This proves full column rank 4 and proves the absence of type 16 using all four inherited columns. It does not infer uniqueness or a zero count from an optimizer's witness.

## Quadratic amplitude and common switch

Let \(Q_i(y)\) denote the original ordinary deletion polynomial for type \(i\), in descending coefficient order. Since \(\deg m=5\), its transformed numerator is

\[
h_i(x)=16Q_i\!\left(\frac{x-11}{2}\right),
\qquad (E_\theta)_{jj}=\frac{h_{t(j)}(\theta)}{m'(\theta)}.
\]

The original type-0 polynomial is \(Q_0(y)=y^4+y^3-8y^2-4y+16\), so direct binomial expansion gives

\[
h_0(x)=x^4-42x^3+628x^2-3926x+8715.
\]

The other three polynomial differences are particularly simple:

\[
h_2-h_0=8x-104,\qquad
h_3-h_0=16x-240,\qquad
h_{16}-h_0=56x-808.
\]

Reducing with \(\theta^2=21\theta-94\) gives

\[
(h_0,h_2,h_3,h_{16})(\theta)
=(-27+\theta,-131+9\theta,-267+17\theta,-835+57\theta),
\]

\[
m'(\theta)=-6233+411\theta.
\]

The complete frozen field amplitudes are

\[
(\beta_0,\beta_2,\beta_3,\beta_{16})
=\left(1,\frac72-\frac\theta4,6-\frac\theta2,8-\frac\theta2\right).
\]

Their squares, apart from the reference square 1, are respectively

\[
\frac{51}{8}-\frac7{16}\theta,
\qquad \frac{25}{2}-\frac34\theta,
\qquad \frac{81}{2}-\frac{11}{4}\theta.
\]

Multiplying each by \(-27+\theta\) gives the corresponding displayed residue, so all four identities \(h_i=h_0\beta_i^2\) hold directly in the field. Their signed norms are \((1,-1/4,-7/2,7/2)\), giving precisely the last count row after multiplication by 4.

For reference, direct multiplication also checks

\[
\frac{h_0(\theta)}{m'(\theta)}
=\frac{-102+19\theta}{3640}.
\]

Because \(n_0=17\), an actual reference coordinate \(r\) of type 0 exists. Write \(\omega=(E_\theta)_{rr}\ne0\). Rank-one projector minors give

\[
\left(\frac{(E_\theta)_{jr}}{\omega}\right)^2
=\frac{h_{t(j)}(\theta)}{h_0(\theta)}
=\beta_{t(j)}^2.
\]

All entries belong to \(\mathbb Q(\theta)\), and a field has no zero divisors. Thus the ratio equals \(\varepsilon_j\beta_{t(j)}\) for a rational sign \(\varepsilon_j\in\{\pm1\}\). Conjugation fixes that same sign. A single diagonal Seidel switch therefore makes the two actual quadratic eigenvectors have type amplitudes \(\beta_i(\theta)\) and \(\beta_i(\bar\theta)\) simultaneously.

This is the [common conjugate-switch argument](spectral_quadratic_field_theory_audit.md). It does not choose independent signs at the two real embeddings and imposes no rank-one assumption on the integer eigenspaces. From now on, \(S\) denotes the switched 59-by-59 Seidel matrix.

## The all-ones vector lies in the quadratic space

Form rational coordinate vectors \(a,b\) by writing the switched quadratic eigenvector as \(a+\theta b\). Their rows depend on deletion type as follows:

| Type | Count | \(a_j\) | \(b_j\) | \(a_j+10b_j\) |
| --- | --- | --- | --- | --- |
| 0 | 17 | 1 | 0 | 1 |
| 2 | 40 | \(7/2\) | \(-1/4\) | 1 |
| 3 | 2 | 6 | \(-1/2\) | 1 |
| 16 | 0 | 8 | \(-1/2\) | 3 |

The last functional equals 1 at every actual coordinate because type 16 has already been proved absent. Consequently

\[
\mathbf1=a+10b.
\]

The conjugate vectors \(a+\theta b\) and \(a+\bar\theta b\) belong to the two quadratic eigenspaces, so their real span contains \(a,b\). Thus \(\mathbf1\in\operatorname{im}E_q\), where \(E_q=E_\theta+E_{\bar\theta}\). Both type 0 and type 2 occur, so \(a,b\) are in fact linearly independent and span this rank-two space exactly.

Comparing the rational and irrational coefficients of

\[
S(a+\theta b)=\theta(a+\theta b)
=-94b+\theta(a+21b)
\]

gives

\[
Sa=-94b,\qquad Sb=a+21b.
\]

Equivalently, for \(U=[a\ b]\),

\[
SU=UM,\qquad M=\begin{pmatrix}0&1\\-94&21\end{pmatrix}.
\]

This coefficient identity does not assert that the type partition is equitable. Applying it only to the known vector \(\mathbf1=a+10b\) yields

\[
S\mathbf1=10a+116b.
\]

Its coordinate values on the three occurring types \((0,2,3)\) are \((10,6,2)\). Therefore

\[
\mathbf1^{\mathsf T}\mathbf1=59,
\qquad
\mathbf1^{\mathsf T}S\mathbf1=17\cdot10+40\cdot6+2\cdot2=414.
\]

## Resolvent and border

On the quadratic spectral space, \(S^2-21S+94I=0\). For indeterminate \(x\), or initially for real \(x\) outside the spectrum, this gives

\[
(xI-S)^{-1}\big|_{\operatorname{im}E_q}
=\frac{(x-21)I+S}{q(x)}.
\]

Since \(\mathbf1\) belongs to that space, the exact scalar resolvent is

\[
\mathbf1^{\mathsf T}(xI-S)^{-1}\mathbf1
=\frac{59(x-21)+414}{q(x)}
=\frac{59x-825}{q(x)}.
\]

Define the actual bordered matrix

\[
\widehat S=\begin{pmatrix}0&\mathbf1^{\mathsf T}\\\mathbf1&S\end{pmatrix}.
\]

It is symmetric, has zero diagonal, and has every off-diagonal entry in \(\{\pm1\}\), so it is a 60-by-60 Seidel matrix. No additional extension sign assignment is required. The Schur complement gives

\[
\chi_{\widehat S}(x)
=\chi_{59}(x)\left(x-\frac{59x-825}{q(x)}\right).
\]

The displayed identity first holds off the original spectrum and hence holds as a rational-function identity. The numerator factorization is a direct cubic multiplication:

\[
xq(x)-59x+825
=x^3-21x^2+35x+825
=(x+5)(x-11)(x-15).
\]

The single quadratic factor in \(\chi_{59}\) cancels, giving the exact polynomial

\[
\boxed{\chi_{\widehat S}(x)=(x+5)^{42}(x-11)^{15}(x-15)^3.}
\]

Its degree is \(42+15+3=60\); no eigenvalue or multiplicity remains unaccounted for.

## Independent exclusion of the target spectrum

The precise conditional theorem needed here is proved in [regularization](regularization.md) and [the four-cycle argument](regularization-cycle.md), with full independent reviews in [regularization-audit](regularization-audit.md) and [regularization-support-audit](regularization-support-audit.md): no 60-by-60 Seidel matrix has spectrum \(\{(-5)^{42},11^{15},15^3\}\). All four documents were read in full for this review. The [upper-bound navigation](../output/upper-bound.md) was also read, but its global spectrum enumeration is not needed for this conditional theorem.

The independent hand review of the conditional argument checks the following chain. For a matrix \(T\) with that exact spectrum,

\[
B=\frac{(T+5I)(T-11I)}2
\]

is an integral positive semidefinite Gram matrix of rank 3, with diagonal 2 and \(B^2=40B\). Its off-diagonal parity is the cut determined by the vertex-degree parity of \((J-I-T)/2\). Within each parity class, the unoriented Gram directions coincide or are orthogonal; between the two classes, inner products have absolute value 1. If one class uses \(r\) orthogonal directions with equal multiplicity \(p\), the diagonal identity and total count give \((4-r)p=20\). If both parity classes were nonempty, each would have at most two directions and at most twenty coordinates, contradicting the total sixty. Thus there are three orthogonal directions, each with twenty coordinates.

A sum of one Gram column from each direction, divided by two, supplies an actual \(\{\pm1\}\) eigenvector for eigenvalue 15. Switching with it gives a 22-regular graph split into three twenty-vertex blocks, with internal degree 2 and cross-block degree 10. Its adjacency spectrum is \(\{22^1,2^{42},(-6)^{15},(-8)^2\}\). The \(-6\) projector, multiplied by eight, is

\[
R=\frac{4I-2A+J-Q}{2},
\qquad Q=\operatorname{diag}(J_{20},J_{20},J_{20}).
\]

It is positive semidefinite of rank 15, with diagonal 2, each diagonal block equal to the Laplacian of a 2-regular graph, and all cross-block entries \(\pm1/2\). Rank forces at least five cycles per block. Each cycle indicator extends to a kernel vector of the whole positive semidefinite matrix, forcing every cycle to have even length. Therefore every block consists of exactly five four-cycles.

The orthonormal \(a,b,c\) decomposition of each four-cycle gives three rank-five orthogonal projections \(P_1,P_2,P_3\) with sum \(I\), hence a mutually orthogonal decomposition of the common fifteen-dimensional Gram space. Each root has, in each external five-dimensional space, exactly two nonzero coordinates, each \(\pm1/2\): the external frame identity fixes its squared projection norm to \(1/2\), and the four-cycle coordinate formula fixes the coordinate values. The ten \(b,c\) vectors from either external block form an orthonormal basis of the relevant complement, so Parseval guarantees that their two-element supports cover all five coordinates.

For one vector from each of two blocks, the third-space inner product must be a half-integer, since the full root inner product and the other two contributions are half-integers. Two supports intersecting in exactly one coordinate would instead contribute \(\pm1/4\). Thus every cross-family support intersection has size zero or two. Two covering families of two-element subsets with this property must coincide after removing duplicates and must form a perfect matching: any edge in the first family is forced into the second by coverage of either endpoint, and distinct edges cannot intersect. A perfect matching cannot cover five coordinates. This excludes \(T\), and hence excludes the bordered matrix \(\widehat S\).

Every step of this conditional argument uses only its specified 60-dimensional spectrum, Seidel entries, elementary spectral projection, and the finite-set matching lemma. It uses neither the list of 59-dimensional candidate spectra nor the source-334 count conclusion, and it requires no search or enumeration. Consequently applying it after the border creates no circular dependence. The broader upper-bound proof contains additional enumeration steps, but none is imported into this local contradiction.

## Frozen reference and verification boundary

The reviewed conditional-proof files have the following SHA-256 bindings:

| File | SHA-256 |
| --- | --- |
| `regularization.md` | `a1121e44f4a3065e67db375af2ee920f5f4cc7c9ae67672b8bbe72b08814486c` |
| `regularization-cycle.md` | `d652fcbc51619c54b768617e1574c9a2d7ec366d62e367715914be1d7140ab5c` |
| `regularization-audit.md` | `5b86e0aa762b7db80df9c81a4d126a586f56df0af5554af37e41a972eda4e1d1` |
| `regularization-support-audit.md` | `134e3a416b13da0d4e838d35c703499ca551a57e0a39a99ab6e11d6f12336653` |
| `../output/upper-bound.md` | `277f611f4195cbc7621257657c830ae647c453489d52123e427b655d079d5881` |

The original source-334 ordinary record is bound by `ad944d0d9e850753b3b099bba8cf1f51bd7d8f4b72e0e792473cae0b9edd3d31`; its inherited rank-two source is bound by `7719d2808d14b86fa7b83d5e1f396b23d9a2dd28d10833aca0247025b72199e8`. The B22 frame, profile, audit, and factor metadata remain the existing frozen inputs.

Preparation of a scalar producer and independent standard-library verifier is separately authorized, each with a one-CPU-second hard limit and 0.75-CPU-second working deadline including imports and output. At the time of this theory note, neither new mathematical run is authorized to begin without the required fresh execution instruction. The independent checker must reconstruct all four deletion transforms, actual multiplicities and full trace target; retain all four columns and all six rows; establish the unique count vector and zero type-16 count; verify the common-field amplitude identities, active-coordinate functional, coefficient action, two scalar moments, resolvent numerator and cubic factor identity; and bind this theory note and the independent target-spectrum proof chain. It must not import the producer, replay an earlier classification, or run a search.

The local theoretical exclusion passes. Canonical bookkeeping for the complete source-334 parent remains contingent on the separately verified numerical certificate and its frozen inherited scope. This note asserts no global resolution of the 59-line problem.
