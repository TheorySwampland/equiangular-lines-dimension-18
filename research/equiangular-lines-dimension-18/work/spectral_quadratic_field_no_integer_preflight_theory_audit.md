# Source 12 quadratic projector theory audit

The independent pure-hand review passes: the sole retained source-12 leaf forces five coordinates of deletion type 47, while positivity of the remaining weighted spectral projector permits at most three. The integer eigenspaces have their actual ranks 3, 7, and 6; the proof does not replace them by rank-one projectors or assume that the deletion-type partition is equitable.

This note records theory and a hand check of static frozen input. No mathematical program, numerical verifier, LP, factorization, square decision, count enumeration, or sign search was executed to prepare it. A separately authorized producer and independent arithmetic verifier own the execution status of the associated new numerical artifacts. This note does not update canonical exclusion bookkeeping.

## Frozen input

The [B22 frame](spectral_quadratic_field_frame.json), [B22 profile](spectral_quadratic_field_profile.json), and [independent B22 audit](spectral_quadratic_field_audit.json) specify source 12 with one inherited branch: inherited branch index 0, support case 1, family `rank_two`, source `spectral_low_rank_projection_screen_record/source-12.json`, and old projection joint class 5. The complete incoming type list is \((0,4,6,10,25,47)\); there is no omitted all-zero class or support-rejected branch at this stage.

There are exactly two field leaves. Joint leaf 0 uses field class vector \([0]\) and permitted type order

\[
I=(0,4,6,10,47).
\]

Joint leaf 1 uses field class vector \([1]\) and the singleton type list \((25)\). Its first count equation is \(n_{25}=59\), while its signed norm equation is \(n_{25}=0\), so it is infeasible. The B22 independent audit explicitly verifies both complete leaf identities and statuses. Thus closing joint leaf 0 closes the entire inherited source-12 scope, conditional on the frozen preceding audit chain.

The [factor metadata](spectral_resultant_squareclass_profile.json) fixes the integer multiplicities and the simple quadratic factor; the [ordinary record](spectral_deletion_resume_record/e4bcd85fdfe2396a2d3d853ed55081a422dad962f5bed38aa263245692838e57.json) independently records eleven multiplicity 7 and distinct eigenvalue count 6. The actual characteristic and minimal polynomials are

\[
\chi_S(x)=(x+5)^{41}(x-9)^3(x-11)^7(x-13)^6q(x),
\qquad q(x)=x^2-23x+118,
\]

\[
m(x)=(x+5)(x-9)(x-11)(x-13)q(x)
=x^6-51x^5+956x^4-7258x^3+4773x^2+207949x-759330.
\]

The discriminant of \(q\) is 57, lying strictly between \(7^2\) and \(8^2\), so it is irreducible over \(\mathbb Q\). Both roots have characteristic multiplicity one. Write \(\theta\) and \(\bar\theta=23-\theta\) for them. The projector ranks are respectively \(41,3,7,6,1,1\), whose sum is 59.

## Count uniqueness

Put \((a,b,c,d,e)=(n_0,n_4,n_6,n_{10},n_{47})\). The complete frozen count system, including the signed norm row, is

\[
\begin{pmatrix}
1&1&1&1&1\\
2&2&2&2&2\\
-5&-5&-5&-5&-5\\
-10&-9&-9&-8&-7\\
2&2&2&0&4\\
6&3&5&0&5\\
4&-3&-14&7&36
\end{pmatrix}
\begin{pmatrix}a\\b\\c\\d\\e\end{pmatrix}
=
\begin{pmatrix}59\\118\\-295\\-518\\116\\196\\0\end{pmatrix}.
\]

The fifth equation divided by two gives \(a+b+c+2e=58\). Subtracting the first gives \(d=e+1\). Adding nine times the first equation to the fourth gives \(-a+d+2e=13\), hence \(a=3e-12\). Substituting these into the first and sixth equations gives

\[
b+c=70-5e,\qquad 8e+138+2c=196,
\]

\[
c=29-4e,\qquad b=41-e.
\]

Finally the signed norm equation becomes

\[
4(3e-12)-3(41-e)-14(29-4e)+7(e+1)+36e
=114e-570=0.
\]

Thus the entire real affine countspace is the single vector

\[
\boxed{(a,b,c,d,e)=(3,36,9,6,5).}
\]

This proves full column rank 5 without treating a saved feasibility witness as a uniqueness certificate. Direct substitution gives the nonuniversal targets \(-518,116,196,0\). A numerical certificate may additionally store a left inverse of this complete \(7\)-by-\(5\) matrix, or an exact row multiplier that extracts \(e\); acceptance requires multiplying such a certificate against the independently reconstructed matrix and target.

## Simultaneous conjugate switch

The [quadratic field theory](spectral_quadratic_field_theory_audit.md) applies because each root of \(q\) has actual multiplicity one. For a coordinate of type \(i\), let its ordinary deletion polynomial be \(Q_i(y)\), in the frozen descending coefficient convention, and define

\[
h_i(x)=32Q_i\!\left(\frac{x-11}{2}\right).
\]

The diagonal of any spectral projector, including those of rank greater than one, is

\[
(E_\lambda)_{vv}=\frac{h_{t(v)}(\lambda)}{m'(\lambda)}.
\]

The complete square-free minimal polynomial is required in this denominator. The characteristic multiplicities enter the trace target, not a replacement derivative of an individual factor.

The frozen quadratic field class, with type 0 as reference, supplies

\[
(\beta_0,\beta_4,\beta_6,\beta_{10},\beta_{47})
=\left(1,-\frac52+\frac\theta4,6-\frac\theta2,\frac92-\frac\theta4,3\right),
\qquad h_i(\theta)=h_0(\theta)\beta_i^2.
\]

In particular, the stored residues \(h_0=-39+7\theta\) and \(h_{47}=-351+63\theta\) satisfy \(h_{47}=9h_0\) directly. These residues and all five square identities must be reconstructed in the independent arithmetic check; no new square search is needed.

Since \(a=3\), choose an actual type-0 reference coordinate \(r\), and put \(w=(E_\theta)_{rr}\ne0\). Rank-one minors give

\[
\left(\frac{(E_\theta)_{vr}}{w}\right)^2=\beta_{t(v)}^2.
\]

Both sides lie in \(\mathbb Q(\theta)\), so the ratio equals \(\varepsilon_v\beta_{t(v)}\) with \(\varepsilon_v\in\{\pm1\}\). Conjugation fixes this rational sign. Switching coordinate \(v\) by \(\varepsilon_v\) simultaneously makes

\[
(E_\theta)_{uv}=w\beta_{t(u)}\beta_{t(v)},
\qquad
(E_{\bar\theta})_{uv}=\bar w\bar\beta_{t(u)}\bar\beta_{t(v)}.
\]

The switch preserves zero Seidel diagonal and off-diagonal entries in \(\{\pm1\}\). It neither makes the other projectors type-constant nor restricts unspecified signs in their eigenspaces.

## Weighted quadratic contribution

Put \(E_q=E_\theta+E_{\bar\theta}\) and \(G=(S+5I)E_q\), using the switched matrix. For an actual pair of types \(i,j\), its kernel is

\[
G_{uv}=\operatorname{Tr}_{\mathbb Q(\theta)/\mathbb Q}
\bigl((\theta+5)w\beta_i\beta_j\bigr).
\]

This expression gives all 15 unordered type-pair values directly. For independent arithmetic reconstruction, multiplication uses \(\theta^2=23\theta-118\), and \(\operatorname{Tr}(a+b\theta)=2a+23b\). Inversion of \(a+b\theta\) is the inverse of its rational two-by-two multiplication matrix, so no field package or producer helper is required.

The type-47 ordinary polynomial is

\[
Q_{47}(y)=y^5+2y^4-5y^3-7y^2+4y+5.
\]

Direct hand evaluation gives \(Q_{47}(-1)=Q_{47}(1)=0\) and \(Q_{47}(0)=5\). Consequently

\[
(E_9)_{vv}=(E_{13})_{vv}=0,
\qquad
(E_{11})_{vv}=\frac{160}{m'(11)}
=\frac{160}{16\cdot2\cdot(-2)\cdot(-14)}
=\frac5{28}.
\]

The spectral identity

\[
S+5I=14E_9+16E_{11}+18E_{13}+G
\]

then gives the type-47 diagonal \(G_{vv}=5-16(5/28)=15/7\). Every type-47 amplitude equals 3 at both embeddings after the common switch, so its entire quadratic block, including every off-diagonal entry, equals \(15/7\).

## Type capacity

The matrix

\[
R=14E_9+16E_{11}+18E_{13}=S+5I-G
\]

is positive semidefinite. On a type-47 block of size \(k\), it has diagonal \(20/7\), while for distinct coordinates

\[
R_{uv}=S_{uv}-\frac{15}{7}\le-\frac87.
\]

Therefore

\[
0\le\mathbf1^{\mathsf T}R[47]\mathbf1
\le\frac{20k-8k(k-1)}7
=\frac{4k(7-2k)}7.
\]

For positive integral \(k\) this implies \(k\le3\). The unique count solution instead gives \(k=5\), producing

\[
\boxed{\mathbf1^{\mathsf T}R[47]\mathbf1\le-\frac{60}{7}<0.}
\]

This contradiction is uniform over all unspecified Seidel signs and all freedom in the higher-rank integer eigenspaces. The zero diagonals also force zero rows in \(E_9\) and \(E_{13}\), by positive semidefiniteness, but that stronger statement is not needed for the displayed capacity bound.

## Verification boundary

The numerical producer is authorized for exactly one source-12 preflight with a one-CPU-second hard limit, including imports and output, and a 0.75-CPU-second working deadline. A subsequent independent standard-library-only verifier is separately limited to one CPU second. This note authorizes no additional run, retry, factorization, LP, square decision, or enumeration.

The independent verifier must bind the consumed input hashes and complete identities of both B22 leaves; reconstruct the actual spectrum, minimal polynomial, full ordinary target, all five deletion transforms and all five field-square identities; verify all 15 weighted quadratic type-pair values and each type's projector diagonals; reconstruct the entire count matrix and establish rank 5; validate the saved left inverse or extracting multiplier by direct multiplication; and check the unique counts and negative capacity certificate. It must neither import nor replay the producer or old executable auditor. Arithmetic acceptance remains separate from this theory review.

The source-12 exclusion follows once these arithmetic obligations pass, with prior spectrum completeness, deletion completeness, and preceding branch exclusions inherited through their frozen audit chain. This is a local source exclusion, not a resolution of the global 59-line question.
