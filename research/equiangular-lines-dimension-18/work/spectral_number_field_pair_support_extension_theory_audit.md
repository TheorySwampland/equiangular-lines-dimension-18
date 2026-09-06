# Pair-support extension theory audit

The independent pure-theory review passes. For the sole surviving source-235 leaf, the frozen data force an off-diagonal Seidel entry to have absolute value two. The argument needs no row-pattern enumeration, linear program, sign enumeration, or graph search. This review read the existing records and performed the displayed elementary arithmetic directly; it ran no mathematical program and changed no earlier file.

## Scope and premise

The reviewed leaf has source 235, norm joint class 9, number-field class 0, original support case 2, and rational projection joint class 1. The [B21 frame extension](spectral_number_field_projection_frame_extension.json) records its cubic roots and trace form, and the [B21 independent audit](spectral_number_field_projection_frame_extension_audit.json) checks the inherited coverage and arithmetic. The [B23 cross-factor extension](spectral_number_field_cross_factor_extension.json) records complete coverage of this single remaining leaf; its [independent audit](spectral_number_field_cross_factor_extension_audit.json) checks that coverage and the unique nonnegative count vector. Their explanatory notes are [the frame extension](spectral_number_field_projection_frame_extension.md) and [the cross-factor extension](spectral_number_field_cross_factor_extension.md).

The frozen allowed order and forced counts are

\[
I=(1,9,10,33,82,169,261,338,360,434,519),
\qquad
n=(10,33,12,0,0,0,0,1,0,2,1).
\]

Consequently a coordinate of type 338 and a distinct coordinate of type 1 must both exist. The proposed source-235 exclusion is conditional on the exact certificate binding these audited B21 and B23 inputs and preserving their full inherited coverage. The theoretical contradiction itself applies to this leaf and does not by itself certify unrelated leaves or parents.

## Common switching

Assume that a Seidel matrix \(S\) realizes the leaf. Its characteristic polynomial is

\[
\chi_S(x)=(x+5)^{41}(x-11)^{11}(x-13)^3(x-15)q(x),
\qquad
q(x)=x^3-30x^2+283x-838.
\]

Write \(m(x)=(x+5)(x-11)(x-13)(x-15)q(x)\), \(K=\mathbb Q(\theta)\), and \(q(\theta)=0\). The cubic is simple in the characteristic polynomial. For

\[
B(x)=m(x)(xI-S)^{-1},
\qquad
h_i(x)=\frac{\chi_i(x)}{\chi_S(x)/m(x)},
\]

the diagonal of \(B(\theta)\) at a coordinate of type \(i\) is \(h_i(\theta)\). The frozen square-root certificates give \(h_i(\theta)=h_1(\theta)\beta_i^2\), including

\[
\beta_1=1,
\qquad
\beta_{338}=\frac{110-19\theta+\theta^2}{12}.
\]

The common-switch justification is the rank-one argument from the [projection-frame derivation](spectral_number_field_projection_frame.md). Choose an actual coordinate \(a\) with nonzero cubic projector diagonal. Rank-one minors imply that, for every nonzero cubic coordinate \(j\),

\[
\varepsilon_j=
\frac{B_{ja}(\theta)}{h_1(\theta)\beta_{t(j)}\beta_{t(a)}}
\quad\text{satisfies}\quad
\varepsilon_j^2=1.
\]

Since this is an equality in the field \(K\), each \(\varepsilon_j\) is the rational number \(+1\) or \(-1\). Every embedding therefore gives the same coordinate switch. The diagonal matrix \(D=\operatorname{diag}(\varepsilon_j)\) makes \(S'=DSD\) a Seidel matrix and removes these signs from all cubic projector entries simultaneously. Signs on zero cubic coordinates are irrelevant. This reasoning allows different original signs at coordinates of the same type and does not assume that a chosen \(\beta_i\) is positive at every embedding.

Set \(w=h_1(\theta)/m'(\theta)\). In the switched matrix, the contribution of the cubic eigenvalues to \(S'+5I\) is

\[
C_{uv}=\operatorname{Tr}_{K/\mathbb Q}
\bigl(w(\theta+5)\beta_{t(u)}\beta_{t(v)}\bigr).
\]

Thus \(C=\sum_{q(\lambda)=0}(\lambda+5)E_\lambda\), where all projectors below refer to \(S'\).

## Vanishing projector row

For any real orthogonal projector \(E\),

\[
E_{uu}=(E^2)_{uu}=\sum_v E_{uv}^2.
\]

Hence \(E_{uu}=0\) forces its entire row and column at \(u\) to vanish. Equivalently, a zero diagonal of any positive semidefinite matrix forces its corresponding row and column to vanish.

The frozen descending ordinary deletion coefficients for type 338 are

\[
Q_{338}=(1,1,-9,0,18,-11,0).
\]

With \(t=(x-11)/2\), these mean \(Q_{338}(t)=t^6+t^5-9t^4+18t^2-11t\). Since \(\deg m=7\), the ordinary normalization is \(h_{338}(x)=2^6Q_{338}((x-11)/2)\). Direct substitution gives

\[
Q_{338}(0)=0,
\qquad
Q_{338}(1)=1+1-9+18-11=0.
\]

At a rational eigenvalue \(\lambda\), the projector diagonal is \(h_{338}(\lambda)/m'(\lambda)\); the denominator is nonzero because \(m\) is square-free. Therefore both \(E_{11}\) and \(E_{13}\) have zero diagonal, and thus zero row, at a coordinate \(u\) of type 338.

The spectral decomposition gives

\[
L=S'+5I-C-20E_{15}=16E_{11}+18E_{13}\succeq0.
\]

It follows that \(L_{uv}=0\) for every \(v\). For any type-1 coordinate \(v\), the frozen rational-eigenvector amplitude \(a_1=0\) means \((E_{15})_{vv}=0\), so \((E_{15})_{uv}=0\) as well. No common choice of signs between the cubic eigenvectors and the eigenvalue-15 eigenvector is required. The value of its nonzero normalization, including the recorded \(\sum_i n_i a_i^2=40\), is unnecessary: a zero projector diagonal is unchanged by switching and already annihilates this entry.

## Exact pair contradiction

The entries of the frozen trace form give

\[
p_k=\operatorname{Tr}_{K/\mathbb Q}(w\theta^k),
\qquad
(p_0,p_1,p_2,p_3)=\frac1{782}(53,517,5235,55153).
\]

These are entries of the trace form itself, rather than its inverse. Expanding the product for the required pair gives

\[
(\theta+5)\beta_{338}\beta_1
=\frac{550+15\theta-14\theta^2+\theta^3}{12}.
\]

Therefore

\[
\begin{aligned}
C_{uv}
&=\frac{550p_0+15p_1-14p_2+p_3}{12}\\
&=\frac{29150+7755-73290+55153}{12\cdot782}\\
&=\frac{18768}{9384}=2.
\end{aligned}
\]

Because \(u\ne v\), the identity matrix contributes zero to this entry. The vanishing terms already established yield

\[
0=L_{uv}=S'_{uv}-2,
\qquad\text{hence}\qquad S'_{uv}=2.
\]

This contradicts the required off-diagonal values \(S'_{uv}\in\{-1,1\}\). Changing a certified cubic square-root representative only changes the corresponding switched signs; the forced absolute value remains two. Thus the contradiction is independent of that representational choice.

## Review conclusion

The pair obstruction is mathematically valid and excludes the reviewed leaf. When the new exact certificate binds the audited single-leaf coverage from B21 and B23, it excludes source 235. The proof uses required type occurrence, common rational switching, exact trace arithmetic, and projector zero rows. It makes no equitability assumption, does not use a row-pattern witness as a construction, and does not identify formal sign-sum vectors with actual Seidel matrices. Independent numerical certificate verification remains a separate task from this pure-theory audit.
