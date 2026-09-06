# Quadratic field theory audit

This audit proves the exact square certificate rule and the reduced quadratic trace-frame condition proposed for B22, restricted to the authorized `12R2` and `13q2` families. It specifies what an independent arithmetic checker must verify. It does not perform a new square decision on a deletion type, run a solver, certify a producer output, or claim a new exclusion.

The review uses the established [projection-frame theory and schema](spectral_number_field_projection_frame_extension_theory_audit.md) and the [conjugate-sign argument](spectral_number_field_frame_row_theory_audit.md). Input identities, factor metadata, and any numerical outcome remain separate arithmetic obligations. No Sage, internet access, factorization, LP, or new arithmetic square search was used for this review.

## Field convention

Let

\[
q(x)=x^2-tx+p,\qquad D=t^2-4p>0,
\qquad F=\mathbb Q(\theta),\qquad q(\theta)=0,
\]

where \(t,p\in\mathbb Q\) and \(D\) is not a rational square. Fix the identification \(\theta=(t+\sqrt D)/2\). Conjugation sends \(\theta\) to \(t-\theta\), and sends \(\sqrt D\) to \(-\sqrt D\). For a stored element \(z=u+v\theta\), its radical-basis coefficients are

\[
A=u+\frac{vt}{2},\qquad B=\frac v2,
\qquad z=A+B\sqrt D.
\]

All coefficients and tests below are exact rational operations. Neither the sign of an approximate embedding nor a numerical square root is a certificate. Nonsquareness of \(D\), or equivalently irreducibility of this quadratic, must be established by the inherited input chain or an explicit rational nonsquare certificate.

## Square criterion

Put \(M=A^2-DB^2=N_{F/\mathbb Q}(z)\). The following criterion is necessary and sufficient, with \(\mathbb Q^2\) including zero:

\[
z\in F^2
\quad\Longleftrightarrow\quad
\text{there is }\rho\in\mathbb Q\text{ such that }
\rho^2=M,\quad
\frac{A+\rho}{2}\in\mathbb Q^2,\quad
\frac{A-\rho}{2D}\in\mathbb Q^2.
\]

Indeed, writing a prospective root as \(\alpha+\gamma\sqrt D\) gives \(A=\alpha^2+D\gamma^2\), \(B=2\alpha\gamma\), and \(\rho=\alpha^2-D\gamma^2\). Conversely, rational roots of the two displayed quantities can be given signs with \(2\alpha\gamma=B\), since their squared product is \(B^2/4\).

If \(B=0\), the equation \(2\alpha\gamma=0\) gives the exact special case

\[
z=A\in F^2
\quad\Longleftrightarrow\quad
A\in\mathbb Q^2\ \text{or}\ A/D\in\mathbb Q^2.
\]

This case includes \(z=0\), whose root is zero. It must not be decided by checking only \(A\).

If \(B\ne0\), then \(M\ne0\), since \(M=0\) would give \(D=(A/B)^2\). If \(M\) has a rational square root, write its positive root as \(\eta>0\). Test both candidates

\[
s_+=\frac{A+\eta}{2},\qquad s_-=\frac{A-\eta}{2}.
\]

Neither candidate is zero, since \(s_+s_-=DB^2/4>0\). A successful candidate \(s_\pm=\alpha^2\), with \(\alpha\in\mathbb Q\setminus\{0\}\), gives \(\gamma=B/(2\alpha)\). Then

\[
D\gamma^2=\frac{A\mp\eta}{2},\qquad
z=(\alpha+\gamma\sqrt D)^2.
\]

Thus only this one rational-square test per sign is needed. In the stored ascending \((1,\theta)\) basis the root is

\[
\beta=(\alpha-\gamma t)+2\gamma\theta.
\]

The sign search for \(\rho\) is essential. For a nonzero field square, the resulting root is unique up to its overall sign, and its field norm is unaffected by that sign. A zero norm or \(\rho=0\) can occur only for \(z=0\); it is never a negative certificate.

## Rational certificate

Normalize every rational number as \(r=n/d\), where \(n,d\in\mathbb Z\), \(d>0\), and \(\gcd(n,d)=1\). It is a rational square exactly when \(n\ge0\) and both \(n\) and \(d\) are integer squares. Coprimality is essential to that criterion.

A positive rational-square certificate may give a rational root \(c\), checked by \(c^2=r\). A negative rational-square certificate has one of the following forms:

* `negative`: check \(n<0\).
* `numerator_gap`: supply an integer \(k\ge0\), and check \(k^2<n<(k+1)^2\).
* `denominator_gap`: supply an integer \(k\ge0\), and check \(k^2<d<(k+1)^2\).

For a positive nonsquare rational, at least one of its reduced positive numerator and denominator is not an integer square, and the corresponding integer square-root interval supplies such a gap witness. For a negative rational, the sign certificate suffices. Consequently this rule is exhaustive and needs no factorization. The checker can verify a saved gap by integer multiplication and comparison; it need not run its own square-root search. Both inequalities are strict: equality at the lower endpoint identifies an integer square and must fail the negative check.

## Field certificate

A positive field certificate contains the exact root vector \((a,b)\), representing \(\beta=a+b\theta\). The independent acceptance test is direct multiplication modulo \(q\):

\[
\beta^2=(a^2-pb^2)+(2ab+tb^2)\theta=z.
\]

For a ratio comparison, also verify \(h_r\beta^2=h_i\) in \(F\), with \(h_r\ne0\). This direct identity is sufficient for a positive decision even if the producer also records its norm-root derivation. Zero has the positive root vector \((0,0)\).

A negative field certificate contains exactly one applicable branch:

| Branch | Required exact evidence |
| --- | --- |
| `rational_element` | Verify \(B=0\), and supply negative rational-square certificates for both \(A\) and \(A/D\). |
| `norm_obstruction` | Verify \(B\ne0\), and supply a negative rational-square certificate for \(M=A^2-DB^2\). |
| `two_norm_signs` | Verify \(B\ne0\), supply \(\eta\in\mathbb Q\) with \(\eta>0\) and \(\eta^2=M\), and supply negative rational-square certificates for both \((A+\eta)/2\) and \((A-\eta)/2\). |

The square criterion proves that these three branches are exhaustive for nonsquares under the stated field assumption. Omitting one failure in either two-case branch would not prove nonsquareness. A zero candidate in a nonzero-\(B\) square-norm record contradicts the checked identities; it must not be relabeled as a nonsquare.

Each record should identify its inherited branch, compared deletion type, reference type, ratio in the ascending \((1,\theta)\) basis, decision, and certificate kind. A gap witness needs only its component name and integer \(k\); any saved rational argument is redundant data to compare against a reconstruction. The checker must reconstruct the ratio from the bound source values, then reconstruct \(A,B,M,s_+,s_-\) as applicable. It must not accept those expressions merely because the record supplies them. Normalize fractions independently and reject zero denominators, nonintegral gap witnesses, a mismatched branch tag, or a missing required comparison.

## Squareclass refinement

For the selected simple factor, let \(P_\theta\) be its rank-one eigenprojector and set

\[
w_i=(P_\theta)_{ii}=\frac{h_i(\theta)}{m'(\theta)}.
\]

For any actual nonzero reference coordinate \(r\), vanishing rank-one minors give

\[
\frac{h_i(\theta)}{h_r(\theta)}
=\frac{w_i}{w_r}
=\left(\frac{(P_\theta)_{ir}}{w_r}\right)^2.
\]

Hence all occurring nonzero types must lie in one field squareclass. The norm map on squareclasses can lose information: a nonzero rational \(c\) has rational-square field norm \(c^2\), whereas \(c\) is a field square only if \(c\in\mathbb Q^2\cup D\mathbb Q^2\). Rational norm equality alone therefore does not certify a field-square ratio.

The prior rank-two area identity has the same interpretation. For the rational projector \(E_q=P_\theta+P_{t-\theta}\), use the inherited scaling \(R=NE_q\), and write \(A_i=R_{ii}\), \(B_i=(SR)_{ii}\). Then

\[
C_i=tA_iB_i-B_i^2-pA_i^2
=N^2D\,N_{F/\mathbb Q}(w_i).
\]

For nonzero reference and comparison values this gives

\[
\frac{C_i}{C_r}
=N_{F/\mathbb Q}\!\left(\frac{h_i}{h_r}\right)
=N_{F/\mathbb Q}(\beta_i)^2
\]

whenever \(h_i/h_r=\beta_i^2\). Thus the field condition refines the rational common-area-squareclass condition. Any separately inherited divisor requirement on that squareclass remains part of the input branch.

Zero field values form a separate zero list. Positive root identities for every nonzero class member and negative comparisons between every pair of distinct class references suffice to certify a complete partition, provided every inherited allowed type occurs exactly once in a nonzero class or in the zero list. One may use an equivalent exhaustive comparison transcript, but an omitted negative comparison must not be interpreted as a proved separation. Each admissible field leaf consists of one nonzero class together with the inherited zero types; different field classes must not be combined into one count domain. Alternatives from different inherited branches must also remain separate.

## Reduced frame condition

Let one permitted field class have nonzero reference \(h_r\), write

\[
w=\frac{h_r(\theta)}{m'(\theta)},\qquad
h_i(\theta)=h_r(\theta)\beta_i^2,\qquad
\beta_i=a_i+b_i\theta,\qquad v_i=(a_i,b_i)^{\mathsf T}.
\]

Use \(\beta_i=0\) for a zero type. The class reference need not have positive count: any occurring nonzero coordinate supplies an actual eigenvector anchor, from which the same field-sign argument follows. An actual rank-one projector has such an anchor because its trace is one. There are coordinate signs \(\varepsilon_j\in\{\pm1\}\subset\mathbb Q\) such that the projector is \(wxx^{\mathsf T}\), with \(x_j=\varepsilon_j\beta_{t(j)}\).

The same signs apply after conjugation. Projector normalization and orthogonality of the two distinct eigenspaces yield

\[
\sum_i n_i\beta_i^2=\frac1w,
\qquad
\sum_i n_i\beta_i\overline{\beta_i}=0.
\]

Since

\[
N_{F/\mathbb Q}(a_i+b_i\theta)=a_i^2+ta_ib_i+pb_i^2,
\]

the additional rational equation is

\[
\boxed{\sum_i n_i\bigl(a_i^2+ta_ib_i+pb_i^2\bigr)=0.}
\]

Its coefficient is a signed field norm, not its absolute value. Replacing a certified root by its negative changes neither this coefficient nor \(v_iv_i^{\mathsf T}\). Choosing independent signs at the two embeddings could change the norm and is invalid.

For comparison with the full trace-frame equation, put

\[
T=\begin{pmatrix}
\operatorname{Tr}(w)&\operatorname{Tr}(w\theta)\\
\operatorname{Tr}(w\theta)&\operatorname{Tr}(w\theta^2)
\end{pmatrix},\qquad
V=\begin{pmatrix}1&\theta\\1&\overline\theta\end{pmatrix}.
\]

Then \(T=V^{\mathsf T}\operatorname{diag}(w,\overline w)V\). The two residue equations and the signed norm equation are equivalent to

\[
V\left(\sum_i n_i v_iv_i^{\mathsf T}\right)V^{\mathsf T}
=\operatorname{diag}(1/w,1/\overline w),
\]

and hence to all three independent matrix-entry equations in

\[
\sum_i n_i v_iv_i^{\mathsf T}=T^{-1}.
\]

Actual projectors make \(w\) positive at both embeddings, so \(T\) is positive definite and \(\det T=D\,N(w)>0\). This also follows for an unused class reference from any occurring nonzero type and its field-square ratio. If \(\tau_0=\operatorname{Tr}(w)\), \(\tau_1=\operatorname{Tr}(w\theta)\), and \(\tau_2=\operatorname{Tr}(w\theta^2)=t\tau_1-p\tau_0\), the three frame targets are \(\tau_2/\det T\), \(-\tau_1/\det T\), and \(\tau_0/\det T\) for the rows \(a_i^2\), \(a_ib_i\), and \(b_i^2\), respectively. There is no factor of two in the off-diagonal matrix-entry row.

The equivalence concerns the two ordinary residue equations plus the signed norm equation. The full inherited ordinary coefficient system must still be retained. It implies the residue identity \(\sum_i n_i h_i(\theta)=m'(\theta)\), which becomes \(\sum_i n_i\beta_i^2=1/w\). Thus adjoining just the signed norm row to that full ordinary system is equivalent to adjoining all three frame rows. Whether the added row actually increases rank on a particular permitted leaf is a separate exact rank question; the derivation does not assume that it does.

## Verification boundary

The following assumptions must remain explicit in a production certificate and its independent audit.

* The selected factor has characteristic-polynomial multiplicity one. A simple root of the square-free minimal polynomial does not by itself establish a rank-one eigenprojector. Higher multiplicity invalidates the diagonal-ratio argument and this two-coordinate frame specialization.
* The polynomial \(m\) is the entire square-free minimal polynomial, including \(x+5\) and every distinct metadata factor. Its derivative, not the derivative of \(q\) alone, supplies the projector normalization. The deletion transform is reconstructed with \(e=\deg m\) as \(h_i(x)=2^{e-1}Q_i((x-11)/2)\), in the inherited coefficient convention.
* Every division uses a nonzero field denominator. A nonzero \(h_r\) and square-free \(m\) ensure the required reference and derivative inverses. An alleged zero norm of a nonzero field element is an invalid input or arithmetic result, not an alternative branch.
* Source identity, permitted type order, original deletion index, inherited branch identity, and input digests bind each decision to its own domain. Cardinality agreement alone does not prove complete coverage. Zero types, complete field-class membership, and separation certificates must be checked explicitly.
* The independent checker should reconstruct rational arithmetic and certificate identities without importing producer helpers, Sage, a field package, an old executable auditor, or an LP solver. Direct certificate verification must precede acceptance of any resulting partition or count certificate. The bounded pilot and the separately authorized checker run are execution steps outside this theory audit.
* Field-square and frame feasibility are necessary conditions. They do not construct coordinate signs, verify Seidel entries, or establish existence of a matrix. No parent exclusion follows until every relevant inherited alternative has an independently verified contradiction; an incomplete leaf remains incomplete.

The proposed positive-root formula, exhaustive negative certificate scheme, and reduced signed-norm frame row are mathematically sound under these assumptions.
