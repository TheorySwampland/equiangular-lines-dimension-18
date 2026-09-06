# Source-164 pair-support preflight theory audit

The independent pure-theory review passes. Two prescribed pair obstructions exclude the sole surviving source-164 frame leaf, provided that a production certificate and its independent numerical audit verify the stated count identities and input normalizations. The first obstruction forces deletion type 267 to be absent. The second permits at most two coordinates of deletion type 233, whereas the count identities then require at least four. This review uses exact hand arithmetic and read-only inspection of the frozen records; it runs no mathematical program, linear program, count search, sign enumeration, pair enumeration, or graph search.

## Scope and premise

The [B21 frame extension](spectral_number_field_projection_frame_extension.json) records one surviving source-164 leaf, with norm joint class 0 and number-field class 0. Its inherited identity is branch 0, support case 1, and projection joint class 0 of [the odd rank-one record](spectral_rank_one_odd.json). The [independent frame audit](spectral_number_field_projection_frame_extension_audit.json) verifies complete feasible-class coverage, the full projection-source and support-case binding, all square identities, and the frame equations. Thus exclusion of this leaf excludes source 164 when a new certificate binds those audited inputs.

The allowed deletion order is

\[
I=(0,1,11,19,20,28,29,45,74,144,181,233,267).
\]

Let \(n_i\) be the number of actual coordinates of deletion type \(i\). The proposed count certificate must establish the following two identities from the complete ordinary-plus-frame equations:

\[
\begin{aligned}
n_0&=10+2t+4u+2v+2w+2s,\\
n_{29}&=-4-t+w+2s,
\end{aligned}
\qquad
(t,u,v,w,s)=(n_{74},n_{144},n_{181},n_{233},n_{267}).
\]

All counts are nonnegative integers. In particular, \(n_0\ge10\), so an actual type-0 reference coordinate exists. After the first pair obstruction proves \(s=0\), nonnegativity of \(n_{29}\) gives

\[
n_{233}=w\ge4+t\ge4.
\]

These are assertions about every feasible count vector. The displayed rational witness in the frozen frame record alone does not establish them. Their exact row-space certification remains part of the numerical certificate, separate from this pure-theory review.

## Spectral normalization

Assume that a real Seidel matrix \(S\) realizes the leaf. Its characteristic and minimal polynomials are

\[
\begin{aligned}
\chi_S(x)&=(x+5)^{41}(x-7)(x-11)^9(x-13)^5q(x),\\
m(x)&=(x+5)(x-7)(x-11)(x-13)q(x),\\
q(x)&=x^3-34x^2+371x-1306.
\end{aligned}
\]

The cubic roots and eigenvalue 7 are simple. The normalization in the [raw ordinary record](spectral_deletion_resume_record/8491e1205e3ac79f0051d30df8ab7d1a4313e08c0085eb4271213f05597d3cbc.json) is

\[
h_i(x)=64Q_i\!\left(\frac{x-11}{2}\right),
\qquad
(E_\lambda)_{aa}=\frac{h_{t(a)}(\lambda)}{m'(\lambda)},
\]

where \(t(a)\) denotes the deletion type of coordinate \(a\). Direct substitution gives

\[
q(11)=-8,\qquad q(13)=q(7)=-32,
\]

and hence

\[
m'(11)=1024,\qquad m'(13)=-6912,\qquad m'(7)=-9216.
\]

Consequently

\[
16(E_{11})_{aa}=Q_{t(a)}(0),
\qquad
18(E_{13})_{aa}=-\frac{Q_{t(a)}(1)}6.
\]

The frozen nonnegative eigenvalue-7 amplitudes in allowed order are

\[
(a_i)_{i\in I}=(1,1,1,0,3,1,2,2,0,2,4,4,0).
\]

The positive rank-one diagonal is \(D_i=-h_i(7)=64a_i^2\), with trace \(9216\). Therefore

\[
(E_7)_{aa}=\frac{D_{t(a)}}{9216}=\frac{a_{t(a)}^2}{144}.
\]

In particular, type 267 has zero eigenvalue-7 projector diagonal, while type 233 has projector diagonal \(16/144=1/9\). The negative sign of \(m'(7)\) is already accounted for by \(D_i=-h_i(7)\).

## Common cubic switching

Write \(K=\mathbb Q(\theta)\), where \(q(\theta)=0\), and let

\[
B(x)=m(x)(xI-S)^{-1}.
\]

The matrix \(B(\theta)\) has rank one over \(K\). The frozen square certificates give

\[
h_i(\theta)=h_0(\theta)\beta_i^2,
\qquad
\beta_0=1,
\qquad
h_0(\theta)\ne0,
\]

with nonzero certified \(\beta_i\) for every allowed type. Choose an actual type-0 coordinate \(b\). Rank-one minors show that

\[
r_a=\frac{B_{ab}(\theta)}{h_0(\theta)}
\quad\text{satisfies}\quad
r_a^2=\beta_{t(a)}^2.
\]

Thus \(\varepsilon_a=r_a/\beta_{t(a)}\) satisfies \(\varepsilon_a^2=1\) in the field \(K\), and therefore equals the rational number \(+1\) or \(-1\). Every embedding of \(K\) fixes this same sign. The rational diagonal matrix \(D=\operatorname{diag}(\varepsilon_a)\) simultaneously removes the coordinate signs from all three cubic projectors. The switched matrix \(S'=DSD\) remains a Seidel matrix.

Put \(\omega=h_0(\theta)/m'(\theta)\). In this common cubic switch, define

\[
C=\sum_{q(\lambda)=0}(\lambda+5)E_\lambda,
\qquad
C_{ab}=\operatorname{Tr}_{K/\mathbb Q}
\bigl(\omega(\theta+5)\beta_{t(a)}\beta_{t(b)}\bigr).
\]

All projectors hereafter refer to \(S'\). This formula makes \(C_{ab}\) depend only on the two deletion types. In particular, its value on a same-type pair equals its diagonal value for that type. It does not assume that vertices of one type had equal signs before switching, or that a certified \(\beta_i\) is positive at every embedding.

The common cubic switch does not align the eigenvalue-7 signs. Since \(E_7\) is a real rank-one orthogonal projector, its normalized eigenvector has the form

\[
z_a=\sigma_a\frac{a_{t(a)}}{12},
\qquad
\sigma_a\in\{-1,1\},
\]

at each nonzero coordinate, with an arbitrary choice of sign at a zero coordinate. Thus

\[
(E_7)_{ab}=\sigma_a\sigma_b\frac{a_{t(a)}a_{t(b)}}{144}.
\]

The signs \(\sigma_a\) are independent vertex signs after the cubic switch. The proof below uses only that each has one of two values.

## Weighted cubic form

The frozen trace moments \(p_k=\operatorname{Tr}_{K/\mathbb Q}(\omega\theta^k)\) are

\[
(p_0,p_1,p_2,p_3,p_4)
=\frac1{8272}(131,1413,15683,180085,2149875).
\]

The identity \(q(\theta)=0\) gives \(p_5=34p_4-371p_3+1306p_2\). Therefore the weighted trace matrix on the basis \((1,\theta,\theta^2)\) is

\[
U_{ij}=p_{i+j+1}+5p_{i+j},
\qquad
U=\frac14
\begin{pmatrix}
1&11&125\\
11&125&1475\\
125&1475&18141
\end{pmatrix},
\qquad 0\le i,j\le2.
\]

For the two prescribed type pairs, the needed cubic square roots are

\[
\beta_{267}=139-24\theta+\theta^2,
\qquad
\beta_{233}=\frac{128-23\theta+\theta^2}{2}.
\]

The type-267/type-0 cubic entry is

\[
C_{267,0}=\frac{139-24\cdot11+125}{4}=0.
\]

Equivalently, reduction modulo \(q\) gives

\[
(\theta+5)\beta_{267}=2001-352\theta+15\theta^2,
\]

whose trace is \((262131-497376+235245)/8272=0\).

For type 233, let \(M=4U\) and \(v=(128,-23,1)^{\mathsf T}\). Hand multiplication gives

\[
Mv=(0,8,216)^{\mathsf T},
\qquad
C_{233,233}=\frac{v^{\mathsf T}Mv}{16}
=\frac{-184+216}{16}=2.
\]

This confirms the same-type cubic value without any eigenvalue-7 sign choice.

## First pair obstruction

The spectral decomposition yields the positive semidefinite matrix

\[
L=S'+5I-C-12E_7=16E_{11}+18E_{13}\succeq0.
\]

For a real orthogonal projector \(E\),

\[
E_{aa}=(E^2)_{aa}=\sum_b E_{ab}^2.
\]

Thus a zero projector diagonal forces the entire corresponding row and column to vanish. A zero diagonal of a positive semidefinite matrix has the same consequence.

The frozen type-267 polynomial is

\[
Q_{267}(t)=t^6+3t^5-4t^4-11t^3+5t^2+6t.
\]

It satisfies \(Q_{267}(0)=Q_{267}(1)=0\). Therefore any actual type-267 coordinate \(a\) has zero rows in both \(E_{11}\) and \(E_{13}\), and hence in \(L\). Its eigenvalue-7 amplitude is also zero, so its row in \(E_7\) vanishes.

An actual type-0 coordinate \(b\) exists because \(n_0\ge10\). Since the types differ, \(a\ne b\). The \((a,b)\) entry of the defining identity for \(L\) then gives

\[
0=L_{ab}=S'_{ab}-C_{267,0}=S'_{ab}.
\]

This contradicts \(S'_{ab}\in\{-1,1\}\). Hence

\[
n_{267}=s=0.
\]

## Second pair obstruction

The frozen type-233 polynomial is

\[
Q_{233}(t)=t^6+3t^5-4t^4-11t^3-t^2+2t.
\]

It satisfies \(Q_{233}(0)=0\) and \(Q_{233}(1)=-10\). Therefore each actual type-233 coordinate \(c\) satisfies

\[
L_{cc}=\frac53,
\qquad
12(E_7)_{cc}=\frac43,
\qquad
C_{cc}=5-\frac53-\frac43=2.
\]

The last value agrees with the direct weighted trace calculation. Common cubic switching consequently gives \(C_{cd}=2\) for every pair of type-233 coordinates.

If there are at least three such coordinates, two distinct ones, say \(c,d\), have the same eigenvalue-7 sign. Since \(a_{233}=4\), they satisfy

\[
12(E_7)_{cd}=12\frac{4\cdot4}{144}=\frac43.
\]

It follows that

\[
L_{cd}=S'_{cd}-2-\frac43
\in\left\{-\frac73,-\frac{13}3\right\}.
\]

Every positive semidefinite matrix satisfies

\[
|L_{cd}|^2\le L_{cc}L_{dd}=\frac{25}{9}.
\]

Here \(|L_{cd}|^2\ge49/9\), a contradiction. Thus the second pair obstruction establishes the universal bound

\[
n_{233}\le2.
\]

After the first obstruction, the count identity instead requires \(n_{233}\ge4+n_{74}\ge4\). Hence no Seidel matrix realizes the leaf.

## Review conclusion

The two-pair argument is mathematically valid. It uses a zero projector row for types 267 and 0, followed by a two-sign pigeonhole argument and a positive semidefinite principal minor for two distinct type-233 coordinates. It does not require a common sign alignment between the cubic eigenspaces and eigenvalue 7. The rank-one property is used for the simple cubic eigenvalues and eigenvalue 7; the matrix \(L\) needs only positivity, without any further rank bound or equitability assumption.

A production certificate and independent numerical audit must still bind the frozen source-164 inputs, verify the two count identities against all thirteen ordinary-plus-frame rows, reconstruct the spectral and projector normalizations and weighted cubic entries, and preserve the audited complete single-leaf coverage. Under those exact certificate checks, this proof excludes source 164 alone. It makes no claim about another source or the global equiangular-line bound. The earlier source-235 pair-support artifacts are unchanged.
