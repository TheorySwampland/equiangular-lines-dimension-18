# Source 55: types 69 and 322 share a 7-eigenvector sign

**In the complete source-55 branch 2, all coordinates of types 69 and 322 have one common sign in the normalized 7-eigenvector \(b\). Their 9-projections use at most two directions.** In particular,

\[
n_{69}\leq6,\qquad n_{69}^{+}\leq4,\qquad n_{69}^{-}\leq4,
\]

where the superscript records the sign of the common 15-eigenvector \(c\) after switching the 14-eigenvector \(z\) positive. Combined with the independently audited type-322 pair capacity, two type-322 coordinates, if present, have equal \(b\)-signs and opposite \(c\)-signs.

The argument is entirely by hand. It includes the integer-projector identity needed for the pair calculation. No mathematical program, enumeration, count search, LP, classification, or old-certificate replay was run. These remain necessary conditions; source 55 and either complete branch are not excluded here. No frozen preceding hand note or audit is modified.

## Complete domain and projector identity

Use the [original source-55 normalization](spectral_integer_source55_hand.md), with full branch-2 domain

\[
I_2=\{0,6,7,17,25,34,42,53,69,97,113,263,322\}.
\]

All thirteen types remain available. The common simple eigenvectors satisfy

\[
Sz=14z,\qquad Sb=7b,\qquad Sc=15c,
\qquad \|z\|^2=1995,\quad\|b\|^2=504,\quad\|c\|^2=40,
\]

and are pairwise orthogonal. Switch so that \(z>0\); all its coordinates in the complete domain are odd integers. Put \(Z=zz^{\mathsf T}\), and let \(P_\lambda\) denote the spectral projector of \(S\).

For each \(\mu\in\{-5,7,11,13,15\}\), the matrix \((S-\mu I-Z)/2\) is integral. Its diagonal numerator is the difference of two odd integers, and the same is true off the diagonal. These five matrices commute because \(SZ=ZS=14Z\). Define

\[
W=\prod_{\mu\in\{-5,7,11,13,15\}}\frac{S-\mu I-Z}{2},
\qquad N=988\cdot994\cdot996\cdot997\cdot998.
\]

On the 9-eigenspace the product has eigenvalue \(7\cdot1\cdot(-1)\cdot(-2)\cdot(-3)=-42\). On the 14-direction its five factors have eigenvalues \(-988,-994,-996,-997,-998\), giving \(-N\). Every other eigenspace is annihilated by one factor. Thus

\[
W=-42P_9-NP_{14},
\qquad
G:=210P_9=-5W-\frac{N}{399}Z.
\]

Here \(399=3\cdot7\cdot19\) divides \(N\): its three prime factors divide \(996,994,988\), respectively. Therefore \(G\) is an integral positive semidefinite Gram matrix of rank two. For completeness, reducing the same identity modulo five gives \(G\equiv2Z\pmod5\), since \(N/399\equiv3\pmod5\); only integrality is needed below.

## The two coordinate types

Write \(H=S+5I\). The full ordinary polynomials give the following data:

| Type | \(z_i\) | \(|b_i|\) | \(|c_i|\) | \((P_9)_{ii}\) | \((P_{11})_{ii}\) | \((P_{13})_{ii}\) |
| --- | ---: | ---: | ---: | --- | --- | --- |
| 69 | 11 | 3 | 1 | \(2/35\) | \(7/48\) | 0 |
| 322 | 1 | 6 | 2 | \(2/35\) | \(1/12\) | 0 |

For example, their ordinary coefficient vectors are \(Q_{69}=(1,1,-8,-3,17,-1,-7)\) and \(Q_{322}=(1,1,-8,0,14,-4,-4)\). Both have \(Q(-1)=6\) and \(Q(1)=0\). Their constant coefficients are \(-7\) and \(-4\). The diagonal resolvent formula, with \(m'(9)=6720\), \(m'(11)=-3072\), and \(h_i(x)=64Q_i((x-11)/2)\), gives the displayed projector diagonals. The zero \(P_{13}\)-diagonal makes each corresponding full row vanish.

Let \(T\) be the actual set of coordinates having either of these two types. Their \(G\)-vectors all have squared norm twelve. For distinct \(i,j\in T\), set

\[
s=S_{ij},\quad a_i=|b_i|,\quad d_i=|c_i|,
\quad\eta=\operatorname{sgn}(b_i b_j),\quad\theta=\operatorname{sgn}(c_i c_j),
\quad x=14(P_9)_{ij},\quad y=16(P_{11})_{ij}.
\]

The diagonal bound gives \(|x|\leq4/5\). The spectral expansions of \(H\) and \(H^2\), using the vanishing \(P_{13}\)-row, imply

\[
x+y=s-\frac{a_i a_j}{42}\eta-\frac{z_i z_j}{105}-\frac{d_i d_j}{2}\theta,
\]

and therefore

\[
(H^2)_{ij}
=16s-\frac{2a_i a_j}{21}\eta+\frac{z_i z_j}{35}+2d_i d_j\theta-2x.
\]

The entry \((H^2)_{ij}\) is an odd integer, since it is the sum of fifty-seven signs and \(10S_{ij}\). Thus

\[
L=(H^2)_{ij}-16s-2d_i d_j\theta
\]

is also an odd integer. It lies within \(8/5\) of \(z_i z_j/35-2a_i a_j\eta/21\). Checking the odd integers in these six short intervals yields the complete pair table:

| Type pair | Center when \(\eta=1\) | Possible \(G_{ij}=15x\) when \(\eta=1\) | Center when \(\eta=-1\) | Possible \(G_{ij}=15x\) when \(\eta=-1\) |
| --- | --- | --- | --- | --- |
| 69, 69 | \(13/5\) | \(12,-3\) | \(151/35\) | \(69/7,-36/7\) |
| 69, 322 | \(-7/5\) | \(12,-3\) | \(71/35\) | \(54/7,-51/7\) |
| 322, 322 | \(-17/5\) | \(12,-3\) | \(121/35\) | \(24/7,-81/7\) |

Every value in the last column is nonintegral. The integer Gram identity therefore rules out \(\eta=-1\) for every type pair. If \(T\) is nonempty, all its \(b\)-coordinates have one common sign, and every distinct pair satisfies \(G_{ij}\in\{12,-3\}\).

## Direction and type-69 capacity

Two squared-norm-twelve \(G\)-vectors with inner product twelve are equal. Three distinct directions in \(T\) would therefore have mutual inner products minus three, and their Gram matrix would be

\[
15I_3-3J_3.
\]

Its eigenvalues are fifteen, fifteen, and six, contradicting \(\operatorname{rank}G=2\). The complete set \(T\) uses at most two directions.

Fix one direction, and consider only its type-69 coordinates. Reverse the entire eigenvector \(b\), if necessary, to make their common entries positive. They have common \(z=11\), common \(b=3\), and common 9-direction. Their combined 14-, 7-, and 9-direction contribution to \(H\) is

\[
\frac{121}{105}+\frac3{14}+\frac45=\frac{13}{6}.
\]

On a class of size \(q\), the remaining 11-direction Gram block is

\[
16P_{11}[A]=H[A]-\frac{13}{6}J_q-\frac12c_Ac_A^{\mathsf T}\succeq0.
\]

As every off-diagonal Seidel entry is at most one,

\[
0\leq\boldsymbol1^{\mathsf T}(16P_{11}[A])\boldsymbol1
\leq4q-\frac76q^2-\frac12\left(\sum_{i\in A}c_i\right)^2.
\]

In particular \(q\leq3\). Restricting further to a fixed \(c\)-sign, the block has diagonal \(7/3\) and off-diagonal entries at most \(-5/3\), so its size \(p\) satisfies

\[
0\leq\frac73p-\frac53p(p-1)=4p-\frac53p^2,
\qquad p\leq2.
\]

There are at most two directions. Hence \(n_{69}\leq6\), and \(n_{69}^{+},n_{69}^{-}\leq4\).

The independently audited [type-322 pair argument](spectral_integer_source55_pair_parity_hand.md) already proves that each sign of \(b_i c_i\) occurs at most once on type 322. Since the present argument makes its \(b\)-sign common, two type-322 coordinates must have opposite \(c\)-signs. This uses the same actual common eigenvectors throughout.

## A full-domain orthogonality inequality

All \(b\)-contributions from \(T\) have the same sign, while every \(z_i>0\). The full orthogonality equation \(z^{\mathsf T}b=0\) therefore yields

\[
\boxed{33n_{69}+6n_{322}\leq
10n_0+18n_7+n_{17}+12n_{25}+44n_{34}+25n_{42}+9n_{53}
+90n_{97}+45n_{113}+120n_{263}.}
\]

This includes every other type with nonzero \(zb\)-magnitude in \(I_2\); type 6 has \(b=0\). It is a necessary condition over the complete count domain, not a filter restricted to the support of any displayed witness. No new count or sign enumeration is asserted, and no complete-domain contradiction is claimed.

## Artifact boundary

The normalization and complete raw ordinary record are those frozen in the preceding source-55 notes; the ordinary record has SHA-256 `04b04cfa810fc93af7b14d213e01babcf6f9411f36e167be079b2d06036c1a28`. The new integer-projector identity is proved explicitly above. This note adds only new hand consequences and modifies no existing evidence, count table, canonical output, or summary.
