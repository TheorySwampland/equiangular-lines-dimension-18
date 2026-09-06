# Source 25 exclusion

Source 25 is excluded by the hand proof below, conditional on the frozen incoming B22 classification. The independently reviewed proof is recorded in the [root theory audit](spectral_quadratic_field_no_integer_preflight_source25_root_theory_audit.md). The [exact certificate](spectral_quadratic_field_no_integer_preflight_source25.json) and [independent numerical audit](spectral_quadratic_field_no_integer_preflight_source25_numeric_audit.json) both completed successfully, with complete incoming coverage and every saved certificate section verified. Each program ran exactly once within its approved limit; the [execution record](spectral_quadratic_field_no_integer_preflight_source25_execution.md) records the frozen source, output hashes, and timing.

## Input and count

The sole retained source-25 B22 leaf has inherited branch 0, support case 1, old projection joint class 2, field class vector \([0]\), and leaf 0. Its complete type list is \(I=(0,3,26,35,78,80)\), with all six original ordinary/frame rows

\[
A=\begin{pmatrix}
1&1&1&1&1&1\\
2&2&2&2&2&2\\
-7&-7&-7&-7&-7&-7\\
-9&-9&-5&-5&3&4\\
9&12&0&9&0&0\\
3&-4&-6&-27&-66&72
\end{pmatrix},
\qquad
t=(59,118,-413,-502,576,0)^{\mathsf T}.
\]

The original-row multiplier

\[
\lambda=\frac1{873}(261,0,0,45,14,6)
\]

satisfies \(\lambda A=(0,0,0,0,0,1)\) and \(\lambda t=1\). Thus \(n_{80}=1\) already over the real count system. The complete affine solution is

\[
n=(24+3d+8e,\ 30-3d-6e,\ 4-d-3e,\ d,\ e,\ 1),
\]

where nonnegative integer counts require \(e\in\{0,1\}\) and \(0\leq d\leq4-3e\).

The actual spectrum and common quadratic amplitudes are

\[
\chi_S(x)=(x+5)^{41}(x-11)^{12}(x-13)^4q(x),
\qquad q(x)=x^2-21x+86,
\]

\[
\beta=a+\theta b=
\left(1,\frac{-7+\theta}{3},\frac{13-\theta}{3},
\frac{-17+2\theta}{3},-9+\theta,\frac{5+\theta}{3}\right).
\]

Both roots of \(q\) are simple. The common coordinate switch of its two embeddings gives \(Sa=-86b\) and \(Sb=a+21b\). No rank-one parametrization is imposed on the repeated rational projectors.

## Distinguished deletion

Put \(G=S+5I\), and let \(e_r\) denote the unique type-80 coordinate. The vector \(g=a+10b\) has value 1 off \(r\) and value 5 at \(r\). Thus

\[
\|g\|^2=\|Ge_r\|^2=83,\qquad
\langle g,Ge_r\rangle=(Gg)_r
=15\frac53+174\frac13=83.
\]

Hence \(Ge_r=g\), and every off-diagonal entry of row \(r\) is \(+1\).

Deleting it gives a Seidel matrix \(T\) of order 58. Indeed,

\[
Q_{80}(y)=y(y-1)^2(y+4),\qquad
16Q_{80}\left(\frac{x-11}{2}\right)
=(x-11)(x-13)^2(x-3),
\]

so

\[
\chi_T(x)=(x+5)^{40}(x-3)(x-11)^{12}(x-13)^5.
\]

On the remaining types, \(T\mathbf1=5\mathbf1+24b\) and \(Tb=\frac23\mathbf1+11b\). Therefore

\[
w=3b-\mathbf1=\frac{T\mathbf1-13\mathbf1}{8},
\qquad
Tw=3w,\quad \|w\|^2=40,\quad\mathbf1^{\mathsf T}w=-32.
\]

Its five type values are \((-1,0,-2,1,2)\). The adjacency matrix \(K=(J-I-T)/2\) satisfies

\[
K\mathbf1=22\mathbf1-4w,\qquad Kw=-16\mathbf1-2w.
\]

If \(e=1\), the weight-2 vertex has degree 14 and required neighbor-weight sum \(-20\). At most one available vertex has weight \(-2\), and every other weight is at least \(-1\), so the sum is at least \(-15\). This excludes \(e=1\).

## Residual and dyadic obstruction

Henceforth \(e=0\). Write \(A_0,B,C,D\) for types \(0,3,26,35\), of sizes

\[
(a,b,c,d)=(24+3d,30-3d,4-d,d).
\]

Let \(Z=16P_{11}(T)\) and \(u=5\mathbf1+4w\). The inherited projector diagonal, using \(m_S'(11)=768\), is \(\operatorname{diag}Z=(3,4,0,3)\). Also

\[
Z=\frac{16(T+5I)(T-3I)(T-13I)}{-256},
\]

so every entry of \(Z\) is dyadic. Define

\[
R=18\left(P_{13}(T)-\frac{uu^{\mathsf T}}{810}\right)
=T+5I-Z-\frac{ww^{\mathsf T}}5-\frac{uu^{\mathsf T}}{45}.
\]

This is 18 times a rank-four orthogonal projector. Its diagonal on \(A_0,B,C,D\) is \((16/9,4/9,4,0)\). Write \(r_i\) for its Gram vectors. All \(D\) vectors vanish. For \(i\in C\) and \(j\ne i\),

\[
R_{ij}=T_{ij}+\frac13+\frac23w_j.
\]

Thus every \(C\)-\(D\) pair is an edge of \(K\). A \(C\) vertex with \(k_C\) neighbors inside \(C\) has

\[
k_B=18+k_C-2d,\qquad 0\leq k_C\leq3-d.
\]

For every \(d\leq3\), this degree lies strictly between 0 and \(b=30-3d\). Choose a \(B\) nonneighbor \(p\) and a \(B\) neighbor \(q\) of this \(C\) vertex. The value \(R_{Cp}=4/3\) attains equality in Cauchy--Schwarz, giving \(r_p=r_C/3\). Consequently

\[
R_{pq}=\frac13R_{Cq}=-\frac29.
\]

But on two distinct \(B\) vertices, \(R_{pq}=T_{pq}-Z_{pq}-5/9\). Hence \(Z_{pq}=T_{pq}-1/3\), contradicting its dyadic denominator. This excludes all \(d=0,1,2,3\).

## Root lattice for \(d=4\)

Only \((a,b,c,d)=(36,18,0,4)\) remains. Here \(R\) is the restriction of \(18P_{13}(S)\), whose polynomial formula has denominator 36 because \(m_S'(13)=-648\). The weighted quadratic kernel \(Q=G-Z-R\) has denominator dividing 9; on \(A_0,B,D\) it is

\[
Q=
\begin{pmatrix}
2/9&1/9&0\\
1/9&5/9&1\\
0&1&2
\end{pmatrix}.
\]

Thus \(Z\) has entries in both \(\frac1{36}\mathbb Z\) and \(\frac1{16}\mathbb Z\), and therefore in \(\frac14\mathbb Z\).

Orthogonality to the quadratic coefficient vectors, together with the zero \(D\) and type-80 rows, gives

\[
\sum_{i\in B}r_i=0,\qquad \sum_{i\in A_0}r_i=0.
\]

The matrix

\[
F=4R_{BB}+\frac29J_{18}
\]

is positive semidefinite of rank at most 5, has diagonal 2 and row sum 4, and has off-diagonal entries

\[
F_{ij}=4T_{ij}-4Z_{ij}-2\in\{-1,0,1,2\}.
\]

It is an integral root Gram matrix. Repeated roots are permitted. Its 18 roots generate a positive definite ADE root lattice \(L\) of rank at most 5. Their sum \(V\) satisfies

\[
\|V\|^2=72,\qquad \langle V,x\rangle=4
\]

for every selected root.

The complete height-four classification gives exactly two possibilities:

* \(A_4+A_1\), with four selected \(A_4\) roots of multiplicity 4 and one \(A_1\) root of multiplicity 2.
* \(A_2+A_2+A_1\), with two selected roots of multiplicity 4 in each \(A_2\) component and one \(A_1\) root of multiplicity 2.

Here is the exhaustion argument. In each irreducible component, \(h=V_L/4\) belongs to \(L^*\), \(4h\in L\), and its root multiplicity total is \(N_L=4\|h\|^2\). An \(A_1\) component has \(N_L=2\). An \(A_2\) component has \(N_L=8\) for \(N_L\leq18\): coprimality of 4 with its discriminant 3 forces \(h\in A_2\), and squared norm 4 does not occur in \(A_2\). An \(A_3\) component has \(N_L\equiv0\) or \(3\pmod4\); the totals needed in a rank-at-most-five decomposition are \(18,16,14,10\), and the sole congruent case 16 has \(h=(1,1,-1,-1)\), with no height-one root. An \(A_4\) component can only have the needed total 16, giving \(h=(1,1,0,-1,-1)\) and the four stated roots, each of multiplicity 4. A \(D_4\) component cannot have either needed total 16 or 18: the dual lattice parity condition rules out 18 and the half-integral case, while integral norm-four vectors have no height-one roots. The irreducible rank-five cases \(A_5,D_5\) cannot have \(h^2=9/2\): their allowed integer or half-integer coordinates contradict integrality or the sum of odd squares modulo 8. Finally, a decomposition containing only \(A_1,A_2\) components satisfies \(2k+8l=18\), \(k+2l\leq5\), forcing \(k=1,l=2\). The independent audit gives the component details.

## Moment identity

Choose a vector \(v\) orthogonal to the four-dimensional \(R\) Gram space, with \(\|v\|^2=2/9\). Realize the \(B\) roots and corresponding \(A_0\) vectors by

\[
x_B=2r_B+v,\qquad x_A=r_A+v.
\]

Both have squared norm 2 and height 4 against \(V=18v\). Both classified root lattices span this full five-dimensional space. Since

\[
\langle x_A,x_B\rangle
=2R_{AB}+\frac29
=2T_{AB}-2Z_{AB}\in\frac12\mathbb Z,
\]

every \(x=2x_A\) belongs to \(L^*\), has squared norm 8, and satisfies \(\langle x,V\rangle=8\).

Put \(M_B=\sum_Bx_Bx_B^{\mathsf T}\). The zero sums and \(R=18P\) give the exact moment identities

\[
\sum_Ax_A=2V,\qquad
\sum_Ax_Ax_A^{\mathsf T}
=18I_5-\frac14M_B-\frac18VV^{\mathsf T}.
\]

## Exclusion of \(A_2+A_2+A_1\)

Use the standard coordinate model

\[
V=((4,0,-4),(4,0,-4),2r_0),\qquad \|r_0\|^2=2.
\]

For \(x=2x_A\in L^*\), the height equation forces its \(A_1\) component to be \(zr_0\) with integer \(z\). Writing the two \(A_2\) dual components in integer coordinates gives

\[
Q(k)+Q(l)+3z^2=12,\qquad
Q(s,t)=s^2-st+t^2.
\]

Modulo 3 each \(Q\) is 0 or 1, so both are divisible by 3. Both \(A_2\) components are therefore integral root-lattice vectors. Their total squared norm is \(8-2z^2\), and their total height against \((1,0,-1)\) is \(2-z\).

The value \(z=-2\) is impossible because the two components would vanish. The value \(z=1\) would require total norm 6 and height 1. Since \(A_2\) has no vector of squared norm 4, one component would have norm 6 and the other would vanish; norm-six vectors have height only \(0,3,-3\). Thus

\[
z\in\{-1,0,2\}.
\]

On the \(A_1\) unit axis, \(M_B\) has eigenvalue 4 and the squared component of \(V\) is 8. The moment identities give

\[
\sum_Az=8,\qquad \sum_Az^2=32.
\]

If \(n_-,n_2\) count the values \(-1,2\), then \(-n_-+2n_2=8\) and \(n_-+4n_2=32\). Hence \(6n_2=40\), contradicting integrality.

## Exclusion of \(A_4+A_1\)

Use \(A_4=\{y\in\mathbb Z^5:\sum y_i=0\}\), with selected roots

\[
e_1-e_5,\quad e_2-e_5,\quad e_5-e_3,\quad e_5-e_4,
\]

each of multiplicity 4, and \(V_{A_4}=(4,4,-4,-4,0)\). The \(A_1\) component is again \(2r_0\).

For \(x=2x_A\in L^*\), its \(A_4\) height is a multiple of 4. The height equation forces its \(A_1\) dual coefficient to be integral. Therefore its \(A_4\) squared norm is integral. An \(A_4\) dual vector has the form

\[
y_i=k_i-\frac15\sum_jk_j,\qquad
\|y\|^2=\sum_i k_i^2-\frac15\left(\sum_i k_i\right)^2.
\]

Its integral squared norm forces \(\sum_i k_i\equiv0\pmod5\). Hence all five \(A_4\) coordinates of \(x\) are integers.

Let \(g=e_5-\frac15\mathbf1\) in the \(A_4\) coordinate hyperplane. Then \(\|g\|^2=4/5\), \(g\perp V\), and the four repeated star roots give \(M_Bg=20g\). The moment identity yields

\[
\sum_A\langle x_A,g\rangle^2
=\left(18-\frac{20}{4}\right)\frac45
=\frac{52}{5}.
\]

But \(x=2x_A\) has integral fifth coordinate and \(\langle x,g\rangle=x_5\). Thus the sum of their integer squares would be \(208/5\), a contradiction.

Both root-lattice cases are impossible. Together with the earlier count and dyadic obstructions, this excludes the sole retained source-25 leaf and hence the full source-25 parent within the frozen incoming classification.
