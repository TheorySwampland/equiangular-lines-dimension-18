# Source25 root theory audit

The complete source25 hand exclusion passes this independent review. A short denominator contradiction excludes every \(e=0,d\le3\) case. For \(e=0,d=4\), an integral root Gram matrix permits exactly two root lattices; each contradicts the exact moment identities of the remaining vectors. Together with the previously reviewed \(e=1\) degree contradiction, this excludes the sole source25 leaf retained by the frozen incoming B22 audit.

This is a new pure-hand audit. The [earlier partial audit](spectral_quadratic_field_no_integer_preflight_source25_theory_audit.md) remains frozen and records the earlier boundary at \(d=3,4\). The present note supplies the missing arguments. No mathematical program, enumeration program, or research code was run or written. The only new artifact is this note. The conclusion concerns source25 within the independently audited incoming spectral classification; it does not settle another source or the global existence question.

## Input and notation

The full source25 B22 identity, six-column count system, and common-conjugate switch are recorded in the [earlier audit](spectral_quadratic_field_no_integer_preflight_source25_theory_audit.md), using the frozen [frame](spectral_quadratic_field_frame.json), [field profile](spectral_quadratic_field_profile.json), and [complete independent audit](spectral_quadratic_field_audit.json). There is exactly one retained inherited branch, with support case 1, old projection joint class 2, field class 0, and joint leaf 0. Its complete count solution is

\[
(n_0,n_3,n_{26},n_{35},n_{78},n_{80})
=(24+3d+8e,30-3d-6e,4-d-3e,d,e,1).
\]

The integer range is \(e\in\{0,1\}\), \(0\le d\le4-3e\). The earlier hand degree argument excludes \(e=1\), so only \(e=0\) is considered below. The corresponding classes \(A_0,B,C,D\), of types \(0,3,26,35\), have sizes

\[
(a,b,c,d)=(24+3d,30-3d,4-d,d).
\]

The unique type80 coordinate is denoted by \(r\). After the common quadratic switch, its off-diagonal Seidel row is entirely \(+1\). Deleting it gives

\[
\operatorname{spec}(T)=(-5)^{40},3,11^{12},13^5.
\]

Let \(K=(J-I-T)/2\) be the graph adjacency matrix. The vector \(w\), with respective values \((-1,0,-2,1)\), satisfies

\[
T\mathbf1=13\mathbf1+8w,\qquad Tw=3w,
\qquad K\mathbf1=22\mathbf1-4w,\qquad Kw=-16\mathbf1-2w.
\]

Write \(Z=16P_{11}(T)\). The residual

\[
R=18\left(P_{13}(T)-\frac{(5\mathbf1+4w)(5\mathbf1+4w)^{\mathsf T}}{810}\right)
\]

is 18 times a rank-four orthogonal projector. It is also the restriction of \(18P_{13}(S)\); that original projector vanishes at coordinate \(r\), and the extra eigenvalue-13 direction in \(T\) is exactly the displayed main direction. Its diagonal on \(A_0,B,C,D\) is

\[
\operatorname{diag}R=(16/9,4/9,4,0).
\]

Use Gram vectors \(p_j\) for \(R\), so \(p_j=0\) on \(D\) and at \(r\).

## Denominator contradiction when \(C\) is nonempty

For a distinct pair with \(i\in C\), the zero row of \(Z\) gives

\[
R_{ij}=T_{ij}+\frac13+\frac23w_j.
\]

In particular, all \(C\)-\(D\) pairs are edges of \(K\). For a \(C\) vertex with \(k_C\) neighbors within \(C\), its degree and weighted degree imply

\[
k_B=18+k_C-2d.
\]

If \(d\le3\), then \(C\) is nonempty and

\[
0<18-2d\le k_B\le21-3d<30-3d=b.
\]

Choose a \(B\) nonneighbor \(s\) and a \(B\) neighbor \(t\) of this \(C\) vertex. The first pair has \(R\) inner product \(4/3\), attaining equality in Cauchy–Schwarz for squared norms 4 and \(4/9\). Hence \(p_s=p_C/3\). The second pair has inner product \(-2/3\), so

\[
R_{st}=\frac13R_{Ct}=-\frac29.
\]

On distinct \(B\) coordinates, the spectral decomposition gives

\[
R_{st}=T_{st}-Z_{st}-\frac59.
\]

Consequently \(Z_{st}=T_{st}-1/3\), which is either \(2/3\) or \(-4/3\). But

\[
Z=-\frac1{16}(T+5I)(T-3I)(T-13I)
\]

has dyadic entries. Neither required value is dyadic. This excludes every \(d=0,1,2,3\) case directly, including the previously open \(d=3\) case.

## Root reduction for \(d=4\)

Now \((a,b,c,d)=(36,18,0,4)\). Let \(Q\) denote the contribution of the two quadratic eigenspaces to \(S+5I\), so that on the retained coordinates

\[
S+5I=Z+R+Q.
\]

The frozen quadratic weight is

\[
\omega=\frac{4018-221\theta}{188568},\qquad \theta^2=21\theta-86.
\]

For amplitude pairs \((\alpha_i,\gamma_i)\), its weighted trace form is

\[
Q_{ij}=
\begin{pmatrix}\alpha_i&\gamma_i\end{pmatrix}
\frac19\begin{pmatrix}2&17\\17&185\end{pmatrix}
\begin{pmatrix}\alpha_j\\\gamma_j\end{pmatrix}.
\]

Indeed, \((\theta+5)\omega=(181-8\theta)/873\), whose traces after multiplication by \(1,\theta,\theta^2\) are respectively \(2/9,17/9,185/9\). Substituting the bound amplitude vectors gives the constant blocks

\[
Q_{A_0A_0}=2/9,\quad Q_{A_0B}=1/9,\quad Q_{BB}=5/9,
\quad Q_{DA_0}=0,\quad Q_{DB}=1,\quad Q_{DD}=2.
\]

The full minimal polynomial of \(S\) has \(m_S'(13)=18\cdot2\cdot(-18)=-648\). The projector polynomial therefore gives \(R\in(1/36)\mathbb Z\) entrywise. Independently, the displayed formula for \(Z\) gives \(Z\in(1/16)\mathbb Z\). The equation \(S+5I=Z+R+Q\) gives \(Z\in(1/36)\mathbb Z\) on the relevant blocks. Hence

\[
Z_{ij}\in\frac14\mathbb Z.
\]

Orthogonality to the two quadratic coordinate vectors gives \(R\mathbf1_B=0\) and \(R\mathbf1_{A_0}=0\): the coefficient of \(\theta\) is zero on \(A_0\), is \(1/3\) on \(B\), and the other nonzero coefficients occur only where \(R\) has zero rows. The constant coefficient then gives the second identity.

For distinct \(B\) vertices,

\[
R_{ij}=T_{ij}-Z_{ij}-5/9,\qquad |R_{ij}|\le4/9.
\]

Since \(T_{ij}-Z_{ij}\in(1/4)\mathbb Z\), the only possible values are

\[
R_{ij}\in\{-11/36,-2/36,7/36,16/36\}.
\]

Define

\[
F=4R[B,B]+\frac29J_{18}.
\]

It is positive semidefinite, has rank at most five, diagonal 2, off-diagonal entries in \(\{-1,0,1,2\}\), and \(F\mathbf1=4\mathbf1\). Thus it is the Gram matrix of eighteen roots \(\rho_b\), with repetitions allowed. For their sum \(V\),

\[
\|\rho_b\|^2=2,\qquad \rho_b\cdot V=4,
\qquad \|V\|^2=72.
\]

## Complete root classification

Let \(L\) be the integral lattice generated by the roots \(\rho_b\) in their Euclidean span. Its norm-two vectors form a finite simply laced root system: integrality makes reflection in a root preserve the lattice, and positive definiteness makes the root set finite. The roots generate \(L\). By the finite ADE classification and rank at most five, each irreducible component is \(A_s\) for \(1\le s\le5\), or \(D_4,D_5\).

For a component containing \(N\) of the selected roots, let \(V_L\) be their sum and put \(h=V_L/4\). Because those selected roots generate the component and all pair to 1 with \(h\),

\[
h\in L^*,\qquad 4h\in L,\qquad 4\|h\|^2=N.
\]

Every selected root has height \(\rho\cdot h=1\), so a proposed \(h\) with no height-one root is impossible. The component counts are positive and sum to 18. The following elementary dual-lattice restrictions suffice; no unbounded root search is involved.

* For \(A_1\), the selected roots have one common sign. The equation \(\rho\cdot V_L=4\) forces exactly two copies, so \(N=2\).
* Use \(A_s=\{z\in\mathbb Z^{s+1}:\sum z_i=0\}\), with roots \(e_i-e_j\). Dual coordinates have integral differences. For \(A_2\) or \(A_4\), the conditions \(h\in L^*\) and \(4h\in L\) imply \(h\in L\), because 4 is coprime to 3 or 5. Such a vector has even squared norm. Thus \(N\) is divisible by 8. In \(A_2\), squared norm 4 is absent, so \(N\le18\) forces \(N=8\). Up to a root-system symmetry, \(h=(1,0,-1)\); its two height-one roots each occur four times.
* For \(A_3\), write \(V_L=4h\). Its four integral coordinates are congruent modulo 4 and sum to zero. If they are odd, \(\|V_L\|^2\equiv4\pmod8\), so \(N\) is odd. If they are even, dividing them by 2 shows that \(N\) is divisible by 4. The only component counts needed in a rank-at-most-five decomposition containing \(A_3\) are \(18,16,14,10\), corresponding to the remainder \(0,A_1,2A_1,A_2\). The counts \(18,14,10\) are impossible by the preceding parity condition. For \(N=16\), half-integral \(h\) is ruled out by reduction modulo 8; integral \(h\) has squared norm 4 and must be \((1,1,-1,-1)\) up to permutation and sign. It has no height-one root.
* For \(A_4\), the only possible remainder has rank at most one. Thus the required component count is 18 or 16. The first is impossible. For \(N=16\), \(h\) is integral of squared norm 4 and has the form \((1,1,-1,-1,0)\). Its four height-one roots are \(e_1-e_5,e_2-e_5,e_5-e_3,e_5-e_4\), and \(4h\) forces multiplicity four on each. The remaining component is \(A_1\), with multiplicity two.
* For \(A_5\), all 18 roots would lie in this component. The six coordinates of \(V_L\) are integral, congruent modulo 4, and sum to zero, so they are even. If all are divisible by 4, their squared norm cannot be 72. Otherwise \(V_L/2\) has six odd coordinates, whose squares sum to \(6\pmod8\), contrary to \(72/4=18\equiv2\pmod8\).
* For \(D_s\), the dual consists of vectors with all integral coordinates or all half-integral coordinates. For \(D_4\), \(N=18\) is impossible because the squared norm of a dual vector is integral. The other needed count is \(N=16\), with an \(A_1\) remainder. Then \(\|h\|^2=4\). The half-integral case has odd squared norm by reduction modulo 8; the integral case is either \((\pm2,0,0,0)\) or \((\pm1,\pm1,\pm1,\pm1)\). Every \(D_4\) root \(\pm e_i\pm e_j\) has even height in either case, so height one is impossible.
* For \(D_5\), again \(N=18\) would be required, giving \(\|h\|^2=9/2\). The integral case is impossible. In the half-integral case, \(2h\) has five odd coordinates, whose squares sum to \(5\pmod8\), contrary to \(4\|h\|^2=18\equiv2\pmod8\).

These cases cover every rank partition containing a component of rank at least three. If only \(A_1,A_2\) components occur, let their numbers be \(k,\ell\). Then

\[
2k+8\ell=18,\qquad k+2\ell\le5.
\]

The only solution is \((k,\ell)=(1,2)\). Consequently the complete list is

\[
\boxed{L=A_4\oplus A_1\quad\text{or}\quad L=A_2\oplus A_2\oplus A_1.}
\]

Both have rank five. In each case the five distinct selected roots have multiplicities \((4,4,4,4,2)\). The nonzero eigenvalues of \(R[B,B]\) are, respectively, \((1,1,1,5)\) and \((1,1,3,3)\), consistent with \(F=4R[B,B]+(2/9)J\). The classification concerns the lattice actually generated by the selected roots, not an ambient superlattice.

## Extension moment

The two possible lattices are full rank in a five-dimensional space. Realize the lifted roots explicitly by adjoining a vector \(u\), orthogonal to the four-dimensional \(R\) Gram space, with \(\|u\|^2=2/9\):

\[
\rho_b=2p_b+u,
\qquad V=18u.
\]

For each of the 36 vertices \(a\in A_0\), put

\[
\xi_a=p_a+u,\qquad x_a=2\xi_a.
\]

Then \(\|\xi_a\|^2=2\), \(\|x_a\|^2=8\), and \(x_a\cdot V=8\). Moreover,

\[
x_a\cdot\rho_b=4R_{ab}+\frac49
=4(T_{ab}-Z_{ab})\in\mathbb Z.
\]

Since the \(\rho_b\) generate the full-rank lattice, \(x_a\in L^*\).

Orthogonality already established \(\sum_{a\in A_0}p_a=\sum_{b\in B}p_b=0\), and \(R\) is 18 times a projector. Define \(M_B=\sum_b\rho_b\rho_b^{\mathsf T}\). Direct expansion gives the exact moment identities

\[
\boxed{\sum_a\xi_a=2V,\qquad
\sum_a\xi_a\xi_a^{\mathsf T}
=18I_5-\frac14M_B-\frac18VV^{\mathsf T}.}
\]

For example, \(M_B=4\sum_b p_bp_b^{\mathsf T}+18uu^{\mathsf T}\); replacing the identity on the four-dimensional Gram space by \(I_5-(9/2)uu^{\mathsf T}\) yields the displayed formula. Thus the identity matrix and the final coefficient \(1/8\) use the full five-dimensional lifted space.

## Exclusion of \(A_2\oplus A_2\oplus A_1\)

Choose coordinates with

\[
V=((4,0,-4),(4,0,-4),2r_0),\qquad \|r_0\|^2=2.
\]

Write an extension vector \(x_a\in L^*\) as \((v,v',tr_0/2)\). Its height equation \(x_a\cdot V=8\) forces \(t\) even, because each \(A_2\) component contributes a multiple of 4. Put \(t=2z\).

An \(A_2\) dual vector has coordinates

\[
(k_1,k_2,0)-\frac{k_1+k_2}{3}(1,1,1),
\]

and squared norm \(2Q(k)/3\), where \(Q(k)=k_1^2-k_1k_2+k_2^2\). The norm condition becomes

\[
Q(k)+Q(k')+3z^2=12.
\]

Each \(Q\) is 0 or 1 modulo 3, so both are divisible by 3. Therefore both \(A_2\) components are integral root-lattice vectors. We have

\[
\|v\|^2+\|v'\|^2+2z^2=8,
\qquad (v_1-v_3)+(v'_1-v'_3)+z=2.
\]

The norm bounds give \(|z|\le2\). If \(|z|=2\), both \(A_2\) components vanish, so only \(z=2\) satisfies the height equation. If \(z=1\), the two \(A_2\) norms sum to 6. Norm 4 is absent in \(A_2\), so one component has norm 6 and the other vanishes. A norm-six vector is a permutation of \(\pm(2,-1,-1)\); its height against \((1,0,-1)\) is 0 or \(\pm3\), whereas height 1 would be required. Thus every extension has

\[
z\in\{-1,0,2\}.
\]

On the normalized \(A_1\) axis, \(M_B\) has eigenvalue 4 and the component of \(V\) has squared norm 8. The moment operator therefore has value \(18-4/4-8/8=16\) on this axis. Since \(\xi_a\) has \(A_1\) component \(zr_0/2\), the first and second moments give

\[
\sum_a z=8,\qquad \sum_a z^2=32.
\]

If \(n_-\) and \(n_2\) count \(z=-1\) and \(z=2\), respectively, these equations read

\[
-n_-+2n_2=8,\qquad n_-+4n_2=32.
\]

Adding gives \(6n_2=40\), impossible for an integer count. This excludes the first lattice alternative.

## Exclusion of \(A_4\oplus A_1\)

Use

\[
V=((4,4,-4,-4,0),2r_0),\qquad \|r_0\|^2=2.
\]

The selected \(A_4\) roots are the four star roots listed above, each repeated four times. For \(x_a\in A_4^*\oplus A_1^*\), write its \(A_1\) component as \(tr_0/2\). As before, the height equation forces \(t\) even, say \(t=2z\).

Write its \(A_4\) component as \(k-(K/5)\mathbf1\), where \(k\in\mathbb Z^5\) and \(K=\sum_i k_i\). Its squared norm is

\[
\sum_i k_i^2-\frac{K^2}{5}=8-2z^2\in\mathbb Z.
\]

Hence \(5\mid K^2\), so \(5\mid K\). The \(A_4\) component of every \(x_a=2\xi_a\) is therefore integral.

Let

\[
g=e_5-\frac15\mathbf1\in A_4\otimes\mathbb R,
\qquad \|g\|^2=\frac45.
\]

The four star roots give \(M_Bg=20g\), and \(g\cdot V=0\). Evaluating the moment operator on \(g\) yields

\[
\sum_a(\xi_a\cdot g)^2
=\left(18-\frac{20}{4}\right)\frac45
=\frac{52}{5}.
\]

Since the \(A_4\) component has coordinate sum zero, \(2\xi_a\cdot g=(x_a)_5\) is an integer. Multiplication by 4 would give

\[
\sum_a (x_a)_5^2=\frac{208}{5},
\]

contradicting integrality. This excludes the second lattice alternative.

## Conclusion

The \(e=1\) branch is excluded by the previously reviewed degree argument. The new dyadic-denominator contradiction excludes \(e=0,d\le3\). For \(e=0,d=4\), the complete rank-at-most-five root classification leaves two alternatives, and both violate the independently derived extension moments. Thus every integer count possibility on the sole retained source25 B22 leaf is excluded. Together with the complete frozen incoming branch audit, source25 is excluded.

This note supplies a hand proof and an independent hand review. It is not a numerical execution certificate, and it does not modify an earlier audit or promote a global summary.
