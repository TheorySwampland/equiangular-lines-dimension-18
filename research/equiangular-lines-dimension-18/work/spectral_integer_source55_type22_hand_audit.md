# Source-55 type-22 hand audit

**Independent hand review: PASS.** On the complete original source-55 rank-one branch 0, the type-22 coordinates have at most three distinct normalized 9-projection vectors. The sign capacities

\[
n_{22}^{+}\le11,\qquad n_{22}^{-}\le11,
\qquad \min(n_{22}^{+},n_{22}^{-})\le6,
\qquad n_{22}\le17
\]

and the displayed full-domain linear inequality are valid necessary conditions. The earlier displayed branch-0 count point violates that inequality and therefore cannot arise from an actual matrix, for any common signs. This does not exclude the complete branch or source 55.

The [type-22 note](spectral_integer_source55_type22_hand.md) was read in full in its final reviewed form at SHA-256 `002108763064026757267667ec7371fac3d328a8493c85225470c22134809088`. Every mathematical check below was performed by hand. Tools only read files and specified raw entries, checked file identities, and wrote this review. No mathematical program, enumeration, count or sign search, LP, classification, web search, or old-certificate replay was run. The direction, class-capacity, and rank argument also passed a separate independent hand subreview.

## Complete domain and common normalization

The frozen [original note](spectral_integer_source55_hand.md) and its [independent capacity audit](spectral_integer_source55_capacity_hand_audit.md) supply the completed original joint class 0, retained as projection-support case 1, with full domain

\[
I_0=\{0,6,7,22,25,34,59,68,97,102,148,216,263,294\}.
\]

All fourteen types remain available. The inherited completed-domain certification is not rerun here. Counts refer to actual coordinate positions of the original ordinary deletion types, including repeated occurrences of a type.

The full spectrum is

\[
(-5)^{41},7^1,9^2,11^9,13^4,14^1,15^1.
\]

Thus \(S\) has order 59, \(\dim\operatorname{im}P_9=2\), and \(\operatorname{rank}P_{11}=9\). The actual common simple eigenvectors are normalized by

\[
Sz=14z,\qquad Sy=7y,\qquad Sc=15c,
\qquad
\|z\|^2=1995,\quad\|y\|^2=126,\quad\|c\|^2=30.
\]

Distinct eigenvalues give their pairwise orthogonality. One common coordinate switch makes every \(z_i>0\), and all other eigenvectors undergo that same switch. At type 22, \((z_i,|y_i|,|c_i|)=(7,0,1)\). The labels \(+,-\) are the signs of this actual common \(c\); reversing the whole vector only exchanges the two labels. No sign assignment is chosen separately for different equations.

## Raw projector calculation

The complete [ordinary source-55 record](spectral_deletion_resume_record/1a94997cdc88ae8f48fb5c4bb67dd579adedc89d4e02c2a5d93cfe1820ecb678.json) reports `complete=true`, 381 deletion types, and original source ID 55. Its directly read type-22 row is

\[
(1,1,-8,-4,19,1,-10),
\]

which gives exactly the polynomial displayed in the note. With

\[
m(x)=(x+5)(x-7)(x-9)(x-11)(x-13)(x-14)(x-15),
\qquad h_i(x)=64Q_i((x-11)/2),
\]

the diagonal resolvent identity gives \((P_\lambda)_{ii}=h_i(\lambda)/m'(\lambda)\). Its use at repeated characteristic eigenvalues is valid: the roots of the minimal polynomial \(m\) are simple, and the residues are the full orthogonal spectral-projector diagonals.

Direct hand evaluation gives

\[
\begin{aligned}
&Q_{22}(-1)=4,\qquad Q_{22}(0)=-10,\qquad Q_{22}(1)=0,\\
&m'(9)=(14)(2)(-2)(-4)(-5)(-6)=6720,\\
&m'(11)=(16)(4)(2)(-2)(-3)(-4)=-3072.
\end{aligned}
\]

Therefore

\[
(P_9)_{ii}=\frac{256}{6720}=\frac4{105},\qquad
(P_{11})_{ii}=\frac{-640}{-3072}=\frac5{24},\qquad
(P_{13})_{ii}=0.
\]

The raw polynomial also gives \(Q_{22}(-2)=0\), \(64Q_{22}(3/2)=-49\), and \(Q_{22}(2)=4\). In the inherited branch-0 formulas \(y_i^2=-Q_i(-2)/4\), \(z_i^2=-64Q_i(3/2)\), and \(c_i^2=Q_i(2)/4\), these reproduce \((z_i,|y_i|,|c_i|)=(7,0,1)\).

Positive semidefiniteness makes the entire \(P_{13}\)-row zero at such a coordinate, and \(y_i=0\) makes its \(P_7\)-row zero as well. The remaining simple contributions to \(H=S+5I\) are

\[
19P_{14}=\frac{zz^{\mathsf T}}{105},\qquad
20P_{15}=\frac23cc^{\mathsf T}.
\]

These coefficients are \(19/1995=1/105\) and \(20/30=2/3\).

## Odd parity and the three inner products

For distinct type-22 positions let

\[
s=S_{ij},\qquad\eta=c_ic_j,\qquad
x=14(P_9)_{ij},\qquad y=16(P_{11})_{ij}.
\]

Here \(s,\eta\in\{\pm1\}\). The type-22 14-direction contribution is \(z_i z_j/105=49/105=7/15\). The spectral decomposition and the projector minor bound consequently give

\[
x+y=s-\frac7{15}-\frac23\eta,
\qquad |x|\le14\frac4{105}=\frac8{15}.
\]

Each term in \(H\) gains one factor of its \(H\)-eigenvalue in \(H^2\), so eliminating \(y\) gives

\[
\begin{aligned}
(H^2)_{ij}
&=19\frac7{15}+20\frac23\eta+14x+16y\\
&=16s+(19-16)\frac7{15}+(20-16)\frac23\eta-2x\\
&=16s+\frac75+\frac83\eta-2x.
\end{aligned}
\]

For every such pair,

\[
(H^2)_{ij}=(S^2)_{ij}+10S_{ij}
=\sum_{k\ne i,j}S_{ik}S_{kj}+10s.
\]

The 57 summands are all signs, making this an odd integer. Subtracting \(16s\) preserves odd parity. The exact possibilities are:

| \(\eta\) | Interval for \((H^2)_{ij}-16s\) | Odd values in the interval | Corresponding \(x\) |
| --- | --- | --- | --- |
| \(1\) | \([61/15-16/15,61/15+16/15]=[3,77/15]\) | \(3,5\) | \(8/15,-7/15\) |
| \(-1\) | \([-19/15-16/15,-19/15+16/15]=[-7/3,-1/5]\) | \(-1\) | \(-2/15\) |

The diagonal \((P_9)_{ii}=4/105\) is positive. Thus

\[
u_i=\frac{P_9e_i}{\sqrt{4/105}}
\]

is a well-defined unit vector in \(\operatorname{im}P_9\). Because \(P_9\) is an orthogonal projector,

\[
\langle u_i,u_j\rangle
=\frac{(P_9)_{ij}}{4/105}
=\frac{15}{8}x.
\]

This produces exactly \(1,-7/8\) for equal \(c\)-signs and \(-1/4\) for opposite signs. These are constraints on the actual fixed projections, not independently selectable directions.

## Direction and class capacity

For a fixed sign, inner product 1 means two unit vectors coincide. Three distinct vectors of that sign would therefore have all three mutual inner products \(-7/8\), and

\[
\|u_1+u_2+u_3\|^2=3+6\left(-\frac78\right)=-\frac94<0.
\]

There are at most two distinct vectors for each sign. If a sign has two, their Gram determinant is \(1-49/64=15/64>0\), so they form a basis of the two-dimensional 9-eigenspace. An opposite-sign vector must have inner product \(-1/4\) with both basis vectors and is consequently unique if it exists. Thus at least one sign has at most one direction, and the total has at most three. The statement includes an absent sign and the empty type-22 set.

Fix one sign and one projection vector, and let its class have size \(q>0\). The combined 14-, 15-, and 9-direction contribution on this whole class is

\[
\frac7{15}+\frac23+\frac8{15}=\frac53.
\]

Consequently \(G=16P_{11}[T]\) is positive semidefinite, has diagonal \(5-5/3=10/3\), and has off-diagonal entries \(S_{ij}-5/3\le-2/3\). Hence

\[
0\le\boldsymbol1^{\mathsf T}G\boldsymbol1
\le\frac{10q}{3}-\frac{2q(q-1)}3
=\frac23q(6-q).
\]

This proves \(q\le6\). If \(q=6\), both inequalities are equalities. An internal edge with \(S_{ij}=-1\) would make the upper estimate strict, so all internal edges must equal 1. Therefore

\[
G=4I_6-\frac23J_6,
\qquad \boldsymbol1^{\mathsf T}G\boldsymbol1=0.
\]

For the indicator \(\mathbf1_T\) padded by zero outside the class, \(\mathbf1_T^{\mathsf T}P_{11}\mathbf1_T=0\). Positive semidefiniteness gives the full kernel equation \(P_{11}\mathbf1_T=0\), including rows outside the class. This full extension is needed in the next step and is valid.

## Rank obstruction to twelve positions of one sign

The previous bounds already give at most \(2\cdot6=12\) positions of either sign. If a sign has twelve, it must have precisely two direction classes \(A,B\), each of size six. Between the two classes the 9-direction contribution is

\[
\frac8{15}\left(-\frac78\right)=-\frac7{15}.
\]

Together with \(7/15\) from the 14-direction and \(2/3\) from the common 15-sign, the total outside the 11-direction is \(2/3\). Thus its cross block is

\[
16P_{11}[A,B]=S[A,B]-\frac23J_6.
\]

The full kernel equations for \(\mathbf1_A\) and \(\mathbf1_B\) force every row and every column of this cross block to sum to zero. Each row and column of the six-by-six sign matrix \(S[A,B]\) must therefore sum to 4. For six signs this is equivalent to exactly one negative entry. The locations of those entries form a permutation matrix \(P\), giving

\[
16P_{11}[A\cup B]=
\begin{pmatrix}
4I_6-\frac23J_6&\frac13J_6-2P\\
\frac13J_6-2P^{\mathsf T}&4I_6-\frac23J_6
\end{pmatrix}.
\]

The subspace \(W\) of vectors with zero sum separately on \(A\) and \(B\) has dimension ten. Permutations preserve zero sums, so this subspace is invariant and all \(J_6\) terms vanish on it. For any \(a\in\mathbb R^6\) with \(\boldsymbol1^{\mathsf T}a=0\), direct multiplication gives eigenvalue 2 on \((a,P^{\mathsf T}a)\) and eigenvalue 6 on \((a,-P^{\mathsf T}a)\). Each family is five-dimensional, and together they span \(W\).

The principal block therefore has rank at least ten. A principal submatrix has rank at most that of the full matrix, whereas \(\operatorname{rank}(16P_{11})=9\). This contradiction excludes twelve positions of either sign, proving \(n_{22}^{\pm}\le11\). At least one sign has at most one direction, so it has at most six positions. The empty-sign case also satisfies this conclusion. Thus

\[
\min(n_{22}^{+},n_{22}^{-})\le6,
\qquad n_{22}=n_{22}^{+}+n_{22}^{-}\le11+6=17.
\]

## Full-domain linear inequality

Write \(a=n_{22}^{+}\), \(b=n_{22}^{-}\), and \(n=a+b\). The proved minimum bound gives

\[
|a-b|=n-2\min(a,b)\ge n-12,
\qquad |a-b|\ge\max(0,n-12).
\]

In the positive-\(z\) gauge, the type-22 contribution to \(z^{\mathsf T}c\) is \(7(a-b)\). The complete inherited branch-0 table gives the following absolute contributions per coordinate:

| Type | \(|c_i|\) | \(z_i|c_i|\) |
| --- | ---: | ---: |
| 0, 6, 7, 25, 34, 97, 263 | 0 | 0 |
| 22 | 1 | 7 |
| 59 | 1 | 3 |
| 68 | 1 | 5 |
| 102 | 1 | 1 |
| 148 | 1 | 9 |
| 216 | 1 | 13 |
| 294 | 1 | 15 |

This table includes every type in \(I_0\). Orthogonality and the triangle inequality imply

\[
7|a-b|
\le3n_{59}+5n_{68}+n_{102}+9n_{148}+13n_{216}+15n_{294}.
\]

Combining the two bounds proves the stronger form with left side \(7\max(0,n_{22}-12)\), and hence the note's necessary linear inequality

\[
7n_{22}-84
\le3n_{59}+5n_{68}+n_{102}+9n_{148}+13n_{216}+15n_{294}.
\]

When the left side is negative the inequality follows automatically from nonnegative counts. No supported type has been omitted, and no cancellation or sign choice beyond the actual common orthogonality relation is assumed.

The branch-0 point in the frozen [extension](spectral_integer_source55_hand_extension.md) has \(n_{22}=16\), \(n_{59}=2\), \(n_{68}=1\), \(n_{102}=11\), and zero counts on the other right-hand types. Its two sides are

\[
7\cdot16-84=28,\qquad 3\cdot2+5\cdot1+11=22.
\]

It violates the new necessary condition. This excludes realization of that particular count vector for every common sign assignment. Its previous feasibility for weaker count, norm, and orthogonality conditions is unaffected as a historical statement. The present proof neither searches the other complete-domain count vectors nor establishes that all of them fail.

## Audited boundary and identity

All new restrictions apply to actual matrices over the full original branch. The local projection and rank contradictions do not prune any other deletion type. Failure of one retained count point does not exclude branch 0, branch 2, or source 55.

The following file identities were checked during this review:

| File | SHA-256 |
| --- | --- |
| Type-22 note as reviewed | `002108763064026757267667ec7371fac3d328a8493c85225470c22134809088` |
| Complete ordinary source-55 record | `04b04cfa810fc93af7b14d213e01babcf6f9411f36e167be079b2d06036c1a28` |
| Frozen original capacity note | `31eb7cb2d6ef9005f13223d8c8791dcd964e5ae02873b8c0e7a4f4df56fc6af5` |
| Frozen original capacity audit | `e85732955904123284f0347ed19fe30977ef819797dc035571e831fb46d34eb6` |
| Frozen extension note | `4e2891ede0f5431acdeef0724aad205770c0ca2dfaff463e40ebb221ef6a7050` |
| Frozen extension audit | `882abbabcb84756f3c29d401aa652a8a91e2b63d2813485d520f55ab9db8c215` |
| Frozen type-322 pair note | `8458450c020d9e1760a0a5c1c555375c2bc68126260cc120856c357cff8ba3b5` |
| Frozen type-322 pair audit | `54a2f61953c30d9e537684619ad6125467f2e06bb215f09e4fe6a90667a8ca8b` |

This review adds only this audit file. It modifies no preceding proof, audit, raw evidence, count table, canonical output, or summary.
