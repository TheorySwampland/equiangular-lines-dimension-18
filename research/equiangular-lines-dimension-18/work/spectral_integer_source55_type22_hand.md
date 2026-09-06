# Source 55: the type-22 projection has at most three directions

**In the complete source-55 rank-one branch 0, \(n_{22}\leq17\).** More precisely, with the normalized 14-eigenvector \(z\) switched positive, let \(n_{22}^{+},n_{22}^{-}\) count type-22 coordinates according to the sign of the common 15-eigenvector \(c\). Then

\[
n_{22}^{+}\leq11,\qquad n_{22}^{-}\leq11,
\qquad \min(n_{22}^{+},n_{22}^{-})\leq6.
\]

The proof uses the two-dimensional 9-eigenspace, parity of entries of \((S+5I)^2\), and the rank-nine 11-eigenspace. It applies to the full inherited branch, without restricting its deletion types to any saved witness. These are new necessary conditions; **branch 0 and source 55 are not excluded here**. No mathematical program, count search, enumeration, LP, classification, or old-certificate replay was run.

## Complete domain and normalization

The [original source-55 hand note](spectral_integer_source55_hand.md) supplies the spectrum, complete ordinary record, and full branch-0 domain

\[
I_0=\{0,6,7,22,25,34,59,68,97,102,148,216,263,294\}.
\]

All fourteen types remain available. Its common eigenvectors satisfy

\[
Sz=14z,\qquad Sy=7y,\qquad Sc=15c,
\qquad \|z\|^2=1995,\quad\|y\|^2=126,\quad\|c\|^2=30,
\]

with pairwise orthogonality. Switch so that every \(z_i>0\). At type 22 the unsigned coordinates are \((z_i,|y_i|,|c_i|)=(7,0,1)\).

Let \(P_\lambda\) denote the orthogonal spectral projector of \(S\), and put \(H=S+5I\). The complete type-22 polynomial is

\[
Q_{22}(t)=t^6+t^5-8t^4-4t^3+19t^2+t-10.
\]

The full-minimal-polynomial formula \((P_\lambda)_{ii}=64Q_i((\lambda-11)/2)/m'(\lambda)\), valid by the diagonal resolvent identity, gives

\[
(P_9)_{ii}=\frac4{105},\qquad
(P_{11})_{ii}=\frac5{24},\qquad
(P_{13})_{ii}=0
\quad\text{at every type-22 coordinate.}
\]

Indeed, \(Q_{22}(-1)=4\), \(Q_{22}(0)=-10\), \(Q_{22}(1)=0\), while \(m'(9)=6720\) and \(m'(11)=-3072\). The zero diagonal makes the whole \(P_{13}\)-row vanish. The 7-direction also vanishes at these positions. The simple Gram contributions are \(19P_{14}=zz^{\mathsf T}/105\) and \(20P_{15}=2cc^{\mathsf T}/3\).

## Three possible inner products

Take distinct type-22 positions \(i,j\), and set

\[
s=S_{ij}\in\{\pm1\},\qquad \eta=c_i c_j\in\{\pm1\},
\qquad x=14(P_9)_{ij},\quad y=16(P_{11})_{ij}.
\]

The spectral expansion of \(H\) and the projector diagonal bound give

\[
x+y=s-\frac7{15}-\frac23\eta,
\qquad |x|\leq\frac8{15}.
\]

Consequently,

\[
(H^2)_{ij}
=19\frac7{15}+20\frac23\eta+14x+16y
=16s+\frac75+\frac83\eta-2x.
\]

As in the [type-322 pair argument](spectral_integer_source55_pair_parity_hand.md), \((H^2)_{ij}\) is an odd integer: \((S^2)_{ij}\) is a sum of fifty-seven signs and \(10S_{ij}\) is even.

If \(\eta=1\), the quantity \((H^2)_{ij}-16s\) lies in \([3,77/15]\). Its only possible odd values are three and five. Thus

\[
x\in\left\{\frac8{15},-\frac7{15}\right\}
\quad\text{when }c_i=c_j.
\]

If \(\eta=-1\), the same quantity lies in \([-7/3,-1/5]\), whose only odd integer is minus one. Hence

\[
x=-\frac2{15}\quad\text{when }c_i=-c_j.
\]

Normalize the nonzero 9-projections of the coordinate vectors by

\[
u_i=\frac{P_9e_i}{\sqrt{4/105}}.
\]

These are unit vectors in the two-dimensional 9-eigenspace. Their pairwise inner products satisfy

\[
\langle u_i,u_j\rangle\in\{1,-7/8\}
\quad\text{for equal }c\text{-signs},
\qquad
\langle u_i,u_j\rangle=-1/4
\quad\text{for opposite }c\text{-signs}.
\]

For a fixed \(c\)-sign there can be at most two distinct directions: three distinct directions would have every mutual inner product \(-7/8\), and their sum would have squared norm \(3+6(-7/8)<0\). If one sign uses two distinct directions, they are linearly independent. The requirement that an opposite-sign direction have inner product \(-1/4\) with both therefore determines it uniquely in the two-dimensional space. Thus at least one sign uses at most one direction, and the complete type-22 set uses at most three directions in total.

## Six positions in one direction

Fix a class of type-22 positions with one \(c\)-sign and one 9-projection direction. On this class the combined contribution of the 14-, 15-, and 9-directions to \(H\) is constant:

\[
\frac7{15}+\frac23+\frac8{15}=\frac53.
\]

The only other nonzero Gram contribution is the 11-direction. If the class has size \(q\), its positive semidefinite Gram block \(G=16P_{11}[T]\) has diagonal \(10/3\) and off-diagonal entries \(S_{ij}-5/3\leq-2/3\). Hence

\[
0\leq\boldsymbol1^{\mathsf T}G\boldsymbol1
\leq\frac{10}{3}q-\frac23q(q-1)
=\frac23q(6-q).
\]

Therefore \(q\leq6\). If \(q=6\), equality forces every internal Seidel edge to be positive, and

\[
G=4I_6-\frac23J_6,
\qquad G\boldsymbol1=0.
\]

The padded indicator of this class is then in the kernel of the full positive semidefinite projector \(P_{11}\).

## Two six-position classes cannot share a sign

Suppose one \(c\)-sign had twelve type-22 positions. Its at most two directions, each with capacity six, would both have six positions; call the classes \(A,B\). For positions in different classes, their 9-direction Gram contribution is \(-7/15\). The combined common contribution to \(H\) is now

\[
\frac7{15}+\frac23-\frac7{15}=\frac23.
\]

Thus the cross block of \(16P_{11}\) is \(S[A,B]-2J_6/3\). The full kernel relation from each six-position class makes every cross row and column sum zero. Equivalently, every row and column of \(S[A,B]\) sums to four, and so has exactly one negative entry. There is a permutation matrix \(P\) such that

\[
16P_{11}[A\cup B]
=\begin{pmatrix}
4I_6-\frac23J_6&\frac13J_6-2P\\
\frac13J_6-2P^{\mathsf T}&4I_6-\frac23J_6
\end{pmatrix}.
\]

On the ten-dimensional subspace with zero coordinate sum separately on \(A\) and \(B\), this matrix becomes

\[
\begin{pmatrix}4I&-2P\\-2P^{\mathsf T}&4I\end{pmatrix},
\]

whose eigenvalues are two and six, each with multiplicity five. Its rank is therefore at least ten. This contradicts \(\operatorname{rank}P_{11}=9\). Each sign has at most eleven type-22 positions. At least one sign uses at most one direction and hence has at most six. This proves the three capacities stated at the start, including \(n_{22}\leq17\).

## A full-domain count inequality

The sign-specific capacity also gives a useful necessary linear inequality without retaining sign variables. Since

\[
|n_{22}^{+}-n_{22}^{-}|\geq\max(0,n_{22}-12),
\]

the common orthogonality relation \(z^{\mathsf T}c=0\) and the full branch-0 unsigned table imply

\[
\boxed{7n_{22}-84\leq
3n_{59}+5n_{68}+n_{102}+9n_{148}+13n_{216}+15n_{294}.}
\]

The inequality is automatic when its left side is negative; otherwise it follows by bounding the absolute contribution of every non-type-22 coordinate to \(z^{\mathsf T}c\). All supported types from the complete domain are included on the right.

For example, the earlier displayed branch-0 count point has \(n_{22}=16,n_{59}=2,n_{68}=1,n_{102}=11\) and the other right-hand counts zero. Its left side is twenty-eight and its right side is twenty-two. Thus this particular count point cannot be realized by an actual matrix, with any common signs. This does not restrict the full domain to that point or exclude branch 0; no full-domain contradiction is asserted.

## Artifact boundary

This note adds new hand consequences of the frozen source-55 spectrum and complete ordinary record, whose SHA-256 is `04b04cfa810fc93af7b14d213e01babcf6f9411f36e167be079b2d06036c1a28`. The type-22 coefficient row and all coordinate magnitudes used here are already explicitly recorded in the preceding hand notes. No old evidence, count table, canonical output, or summary is modified.
