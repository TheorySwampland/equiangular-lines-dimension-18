# Source 55: pair parity bounds type 322 by two

**Every actual source-55 matrix in the complete rank-one branch 2 satisfies \(n_{322}\leq2\).** More precisely, at most one type-322 coordinate can have each sign of \(b_i c_i\), where \(b,c\) are the common simple eigenvectors for eigenvalues 7 and 15. The proof uses two-coordinate projector bounds and the odd parity of an off-diagonal entry of \((S+5I)^2\).

This strengthens the independently audited [global bound by three](spectral_integer_source55_hand_extension.md). Both preceding hand notes and their audits remain unchanged. No mathematical program, count search, enumeration, LP, or classification was run. A short hand-constructed count and common-sign example below shows that the stronger capacity still does not contradict the previously retained count, norm, and orthogonality conditions. Source 55 remains unexcluded by this note.

## Complete domain and projection data

The source spectrum and complete remaining branch-2 domain are inherited from the [original capacity note](spectral_integer_source55_hand.md):

\[
\operatorname{spec}(S)=(-5)^{41},7^1,9^2,11^9,13^4,14^1,15^1,
\qquad
I_2=\{0,6,7,17,25,34,42,53,69,97,113,263,322\}.
\]

All thirteen types remain available. We use the actual common eigenvectors normalized by

\[
Sz=14z,\qquad Sb=7b,\qquad Sc=15c,
\qquad
\|z\|^2=1995,\quad\|b\|^2=504,\quad\|c\|^2=40.
\]

Initially switch so that \(z_i>0\). At a type-322 coordinate the unsigned entries are \((z_i,|b_i|,|c_i|)=(1,6,2)\). Write \(P_\lambda\) for the orthogonal spectral projector of \(S\) at eigenvalue \(\lambda\), and put \(H=S+5I\).

The complete ordinary coefficient vector of type 322 is

\[
Q_{322}(t)=t^6+t^5-8t^4+14t^2-4t-4.
\]

In the same full-minimal-polynomial normalization as the earlier notes,

\[
h_i(x)=64Q_i((x-11)/2),
\qquad
(P_\lambda)_{ii}=\frac{h_i(\lambda)}{m'(\lambda)}.
\]

The diagonal formula follows from the diagonal resolvent identity \(h_i(x)/m(x)=\sum_\lambda(P_\lambda)_{ii}/(x-\lambda)\); it applies also to eigenvalues of multiplicity greater than one. At type 322,

\[
Q_{322}(-1)=6,\qquad Q_{322}(0)=-4,\qquad Q_{322}(1)=0,
\qquad m'(9)=6720,\quad m'(11)=-3072.
\]

Thus the relevant diagonal entries are

\[
(P_9)_{ii}=\frac2{35},\qquad
(P_{11})_{ii}=\frac1{12},\qquad
(P_{13})_{ii}=0.
\]

Positive semidefiniteness of \(P_{13}\) makes its entire row and column zero at every such coordinate. The simple Gram contributions are

\[
12P_7=\frac1{42}bb^{\mathsf T},\qquad
19P_{14}=\frac1{105}zz^{\mathsf T},\qquad
20P_{15}=\frac12cc^{\mathsf T}.
\]

Consequently,

\[
R=H-\frac1{42}bb^{\mathsf T}-\frac1{105}zz^{\mathsf T}-\frac12cc^{\mathsf T}
=14P_9+16P_{11}+18P_{13}\succeq0,
\]

and its diagonal at type 322 is \(4/5+4/3=32/15\).

## A forbidden common product sign

Suppose two distinct type-322 coordinates \(i,j\) have the same sign of \(b_i c_i\). Switch their coordinates, and if necessary reverse the entire vector \(b\), so that

\[
c_i=c_j=2,\qquad b_i=b_j=6,
\qquad z_i,z_j\in\{\pm1\}.
\]

All common eigenvectors undergo the same coordinate switching. Set \(\varepsilon=z_i z_j\in\{\pm1\}\). The residual off-diagonal entry is

\[
R_{ij}=S_{ij}-\frac67-2-\frac{\varepsilon}{105}.
\]

If \(S_{ij}=-1\), its magnitude is at least \(404/105\), exceeding \(R_{ii}=R_{jj}=224/105\). The two-by-two positive semidefinite minor therefore forces \(S_{ij}=1\).

Put

\[
x=14(P_9)_{ij},\qquad y=16(P_{11})_{ij}.
\]

The projector diagonal bounds and the vanishing \(P_{13}\)-row give

\[
|x|\leq\frac45,\qquad |y|\leq\frac43,
\qquad x+y=-\frac{13}{7}-\frac{\varepsilon}{105}.
\]

In particular,

\[
-\frac45\leq x\leq-\frac{11}{21}-\frac{\varepsilon}{105}.
\]

Using the spectral expansion of \(H^2\) and substituting for \(y\), we obtain

\[
\begin{aligned}
(H^2)_{ij}
&=12\frac67+14x+16y+19\frac{\varepsilon}{105}+20\cdot2\\
&=\frac{144}{7}+\frac{\varepsilon}{35}-2x.
\end{aligned}
\]

The preceding interval for \(x\) implies

\[
\frac{454+\varepsilon}{21}
\leq(H^2)_{ij}
\leq\frac{776+\varepsilon}{35},
\qquad\text{hence}\qquad
\frac{151}{7}\leq(H^2)_{ij}\leq\frac{111}{5}.
\]

On the other hand,

\[
(H^2)_{ij}=(S^2)_{ij}+10S_{ij}
=\sum_{k\ne i,j}S_{ik}S_{kj}+10.
\]

There are fifty-seven terms in this sum, all in \(\{\pm1\}\). Therefore \((H^2)_{ij}\) is an odd integer. The displayed interval lies strictly between twenty-one and twenty-three and contains no odd integer. This is a contradiction.

There is thus at most one type-322 coordinate of each product sign \(\operatorname{sgn}(b_i c_i)\). Every such product is nonzero. The pigeonhole principle proves

\[
\boxed{n_{322}\leq2.}
\]

This proof applies throughout the full domain \(I_2\). It does not assume \(n_{322}=3\), a same-sign high-coordinate pair, a special count witness, or an independently chosen sign assignment for different eigenvectors.

## A compatible complete-domain point

The stronger necessary condition still has a hand-constructed count and common-sign point over \(I_2\). Its nonzero counts are

\[
(n_0,n_7,n_{17},n_{34},n_{42},n_{53},n_{69},n_{113},n_{322})
=(20,4,16,1,5,2,4,5,2).
\]

All other counts in \(I_2\) are zero at this point. Their sum is fifty-nine. The ordinary coefficient rows, including \(Q_{34}=(1,1,-8,-3,15,0,-4)\), give the four tail sums

\[
\begin{aligned}
&-100-16-64-3-15-6-12-10+0=-226,\\
&360+68+288+15+75+32+68+70+28=1004,\\
&100+4+16+0+15-2-4-5-8=116,\\
&-200-24-112-4-35-6-28-15-8=-432.
\end{aligned}
\]

Every coefficient row begins with \((1,1,-8)\), so the complete ordinary target is \((59,59,-472,-226,1004,116,-432)\). The three norm checks are

\[
\begin{aligned}
\|z\|^2&=500+324+16+121+125+18+484+405+2=1995,\\
\|b\|^2&=80+16+16+16+125+18+36+125+72=504,\\
\|c\|^2&=16+5+2+4+5+8=40.
\end{aligned}
\]

With \(z>0\), the following single common sign assignment gives pairwise orthogonality. The columns list counts for \((\operatorname{sgn}b,\operatorname{sgn}c)\). Signs assigned to zero coordinates have no effect.

| Type | \((+,+)\) | \((+,-)\) | \((-,+)\) | \((-,-)\) |
| --- | ---: | ---: | ---: | ---: |
| 0 | 7 | 0 | 13 | 0 |
| 7 | 3 | 0 | 1 | 0 |
| 17 | 5 | 3 | 3 | 5 |
| 34 | 1 | 0 | 0 | 0 |
| 42 | 1 | 2 | 1 | 1 |
| 53 | 1 | 0 | 0 | 1 |
| 69 | 1 | 1 | 1 | 1 |
| 113 | 1 | 1 | 2 | 1 |
| 322 | 0 | 1 | 0 | 1 |

The cross products are

\[
z^{\mathsf T}b=-60+36+44+25-45=0,
\qquad z^{\mathsf T}c=-5+9-4=0,
\qquad b^{\mathsf T}c=4-5+6-5=0.
\]

The high-type count \(n_{97}+n_{263}\) is zero. There are two type-322 coordinates, with opposite signs of \(b_i c_i\), so even the sign-specific capacity just proved is met. The preceding branch-0 common-sign witness remains compatible with its own unchanged capacity.

This point proves only feasibility of the explicitly checked count, norm, common-orthogonality, and capacity conditions. It does not assert Seidel eigenvector row equations, residual positive semidefiniteness, or an actual matrix realization. Its zero counts do not prune \(I_2\).

## Artifact boundary

The source, ordinary record, raw normalizations, and complete-domain identities are those frozen in the preceding hand notes and audits. The ordinary record has SHA-256 `04b04cfa810fc93af7b14d213e01babcf6f9411f36e167be079b2d06036c1a28`. The new pair proof uses only its explicitly displayed type-322 polynomial, the full spectrum, and the existing simple-vector normalization. The type-34 coefficient row used in the optional count point was also read directly from that complete raw record.

The preceding extension remains at SHA-256 `4e2891ede0f5431acdeef0724aad205770c0ca2dfaff463e40ebb221ef6a7050`. This new file changes no preceding evidence, count table, canonical output, or summary.
