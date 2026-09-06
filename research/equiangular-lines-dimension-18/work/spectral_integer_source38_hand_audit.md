# Source-38 branch-7 hand audit

**Independent hand review: PASS.** The complete original joint class has seven types. Its ordinary integer counts first reduce to three possibilities; the actual projection geometry excludes the middle one. The two remaining possibilities force the positive five-clique, five fibers, residual spectra, graph restrictions, and actual lattice roots described in the [main note](spectral_integer_source38_hand.md). This does not exclude either remaining possibility, joint class 7, or source 38.

The final main note was read in full at SHA-256 `53de53f81227d684ba6b6ede7ef5587ad0cdaaec5cff9e2c607b009b9cc76ef3`, after the author incorporated the local cancellation and scope clarifications identified during review. The [research entry](../ENTRY.md), inherited affine-lattice argument, and its independent audit were also read. All new mathematical checking was by hand. Tool use only read files, extracted stored metadata, checked file hashes, and wrote this audit. No mathematical program, enumeration, LP, sign search, graph search, or prior-certificate replay was run.

## Complete original domain

The complete ordinary record has original source ID 38, deck size 186, and target

\[
t=(59,177,-177,-729,-216,288,112)^{\mathsf T}.
\]

The general rank-one record has simple-root order \((10,7,15)\), eleven stored joint classes, and retained original indices \((0,7)\). Its completed independent audit records nine verified infeasible classes, two integral rational witnesses, and twenty-one omitted zero-trace Cartesian alternatives. These old computational conclusions are inherited without replay.

The original joint class 7 has square classes \((1,3,1)\) and the full domain

\[
I=(3,5,28,41,43,101,154).
\]

The projection-support record repeats exactly this domain in support case 2, identifies its source as the general rank-one record and its original joint index as 7, and leaves it retained. The completed support audit verifies the original-index binding, reports two projection branches and no support exclusion for source 38, and records `parent_excluded=false`.

The domain therefore starts with seven types. The five nonzero types at each final count point, and the five geometric fibers, are subsequent deductions. They are not the original domain. In particular, type 28 is not discarded merely because it is absent from the old saved witness.

## Raw polynomial and projector check

Put \(\tau=(x-11)/2\). The polynomial stored as `F_coefficient` in the ordinary record is

\[
\begin{aligned}
R(\tau)=\tau^6(&2\tau^{11}-7\tau^{10}-4\tau^9+40\tau^8-32\tau^7
-50\tau^6+76\tau^5\\
&+4\tau^4-50\tau^3+17\tau^2+8\tau-4).
\end{aligned}
\]

Direct multiplication by hand gives

\[
R(\tau)=\tau^6(2\tau+1)(\tau^2-4)(\tau+1)^2(\tau-1)^6.
\]

Together with the stored eleven-multiplicity 7 and the ordinary normalization, this gives

\[
\chi_S(11+2\tau)=2^{58}(\tau+8)^{41}\tau R(\tau),
\]

and hence exactly the characteristic polynomial stated in the main note. In particular, \(H=5I+S\) is positive semidefinite of rank 18, with positive eigenvalues \(12^1,14^2,15^1,16^7,18^6,20^1\).

For a column

\[
Q(\tau)=\tau^6+3\tau^5-3\tau^4+A\tau^3+B\tau^2+C\tau+D,
\]

the reduced numerator is \(h(x)=64Q((x-11)/2)\). The minimal polynomial is

\[
m(x)=(x+5)(x-7)(x-9)(x-10)(x-11)(x-13)(x-15).
\]

The six derivative products were checked directly:

\[
\begin{array}{c|rrrrrr}
\lambda&7&9&10&11&13&15\\ \hline
m'(\lambda)&-13824&1344&-675&1024&-5184&38400.
\end{array}
\]

Thus \((P_\lambda)_{ii}=h(\lambda)/m'(\lambda)\), followed by multiplication by \(\lambda+5\), gives the physical squared projections in the main note. To check every entry, define

\[
\begin{aligned}
N_7&=80+8A-4B+2C-D,&
N_9&=-5-A+B-C+D,\\
N_{10}&=17+8A-16B+32C-64D,&
N_{13}&=1+A+B+C+D,\\
N_{15}&=112+8A+4B+2C+D.
\end{aligned}
\]

Then

\[
(p_7,p_9,p_{10},p_{11},p_{13},p_{15})
=\left(\frac{N_7}{18},\frac{2N_9}{3},\frac{N_{10}}{45},D,
-\frac{2N_{13}}9,\frac{N_{15}}{30}\right).
\]

The seven columns read from the complete ordinary deck give the following hand-evaluated table:

| Type | \((A,B,C,D)\) | \((N_7,N_9,N_{10},D,N_{13},N_{15})\) |
| --- | --- | --- |
| 3 | \((-13,-4,5,2)\) | \((0,1,9,2,-9,4)\) |
| 5 | \((-13,-4,7,3)\) | \((3,0,9,3,-6,9)\) |
| 28 | \((-12,-2,4,0)\) | \((0,1,81,0,-9,16)\) |
| 41 | \((-12,0,9,2)\) | \((0,0,81,2,0,36)\) |
| 43 | \((-11,-5,0,0)\) | \((12,1,9,0,-15,4)\) |
| 101 | \((-10,-1,4,0)\) | \((12,0,81,0,-6,36)\) |
| 154 | \((-9,4,4,0)\) | \((0,4,9,0,0,64)\) |

This independently reproduces all forty-two physical projector values. The simple-root diagonal values and traces also match the general rank-one record on the full seven-type domain.

## Complete integer count reduction

Write the counts in original order as \((a,b,c,d,e,f,g)\). The simple 10-direction has integral absolute coordinates \((1,1,3,3,1,3,1)\) and squared norm 75, so

\[
59+8(c+d+f)=75,
\qquad c+d+f=2.
\]

This equation is already a consequence of the ordinary rows: the projector numerator functional \((-1,2,-4,8,-16,32,-64)\) takes value 675 on the full target, while its seven column values are \((9,9,81,81,9,81,9)\).

Adding thirteen times the total row to the fourth row, and four times the total row to the fifth row, gives respectively

\[
c+d+2e+3f+4g=38,
\qquad 2c+4d-e+3f+8g=20.
\]

Substitution yields \(e+f+2g=18\) and \(d+f+5g=17\), hence \(5g=15+c\). Since \(0\le c\le2\), integrality forces \(c=0\) and \(g=3\). Now \(d=2-f\), \(e=12-f\). The total and last rows give

\[
a+b=42+f,
\qquad 2a+3b=108+2f,
\]

so \(b=24\), \(a=18+f\). The sixth row is also satisfied: its sum is \(90+5f+168+18-9f+4f+12=288\). Thus the full ordinary system has precisely the three nonnegative integral possibilities in the main note, with \(f\in\{0,1,2\}\).

The projection argument below excludes \(f=1\). The two surviving count points meet all seven ordinary rows; their tail sums are checked explicitly here:

| Case | Fourth row | Fifth row | Sixth row | Seventh row |
| --- | --- | --- | --- | --- |
| \(f=0\) | \(-234-312-24-132-27=-729\) | \(-72-96-60+12=-216\) | \(90+168+18+12=288\) | \(36+72+4=112\) |
| \(f=2\) | \(-260-312-110-20-27=-729\) | \(-80-96-50-2+12=-216\) | \(100+168+8+12=288\) | \(40+72=112\) |

Both total rows equal 59, which also gives the second and third rows \(177,-177\). The zero count of type 28 follows from integrality over the original domain; the additional zero type is 101 for \(f=0\) and 41 for \(f=2\).

## Actual projection geometry

Switch all vectors to make their simple 10-coordinates positive. For two type-154 points, equal signs in the simple 15-direction force their original inner product to be 1 and their 9-projection inner product to be \(-4/3\). The other original sign would require \(-10/3\), violating Cauchy–Schwarz. Opposite simple signs force original inner product \(-1\) and 9-projection inner product \(14/15\); the alternative \(44/15\) likewise violates the bound \(8/3\).

With a mixed three-sign pattern, the displayed 9-projection Gram matrix has determinant

\[
\frac{60(20\cdot40-14\cdot28)}{15^3}=\frac{544}{75}>0.
\]

Its rank would be 3, impossible in the two-dimensional 9-space. The three simple signs therefore agree. Choose that common sign positive. The three 9-projections have diagonal \(8/3\), off-diagonal \(-4/3\), and sum zero.

The candidate original inner products between a type-5 point and a type-154 point are \(1,-3/5\); between type 41 or 101 and type 154 they are \(11/5,-1\). This forces the signs stated in the main note. For type 3 or 43, the sum of the three original inner products is \((3+8\varepsilon)/5\). It must be an odd integer, so \(\varepsilon=-1\) and the sum is \(-1\).

Consequently the two common simple projections satisfy \(u^2=1/3\), \(v^2=1/2\), \(u\cdot v=0\). Types 41 and 101 have simple projection \(3u\). Their remaining projections lie in orthogonal physical eigenspaces, so their simultaneous occurrence would give original inner product 3. This excludes \(f=1\).

For every type-3 or type-43 point, exactly one of its three inner products with the type-154 points is positive. At that position the 9-projection inner product is \(4/3\), equal to the Cauchy–Schwarz bound. The projection is therefore exactly \(q_i/2\). The 9-to-10 frame cross term gives \(\sum_i|M_i|q_i=0\). The only dependence among the three \(q_i\) is their sum, so the thirty such points split into three classes of ten.

The two remaining special points have common simple projection \(3u\) and residual squared norm 2. Their inner product forces their residuals to be opposite. Their form is therefore \(3u\pm\sqrt2h\), with \(h^2=1\). Pairing an \(M\) point with both forces its \(h\)-coordinate to vanish. Pairing a type-5 point with both forces its \(h\)-coordinate to be \(\pm1/\sqrt2\). Since \(Fv\) lies in the simple two-dimensional space, its \(h\)-component is zero; the two type-5 classes therefore each have twelve points.

The five displayed axes are mutually orthogonal unit vectors. After changing the signs of the three \(M\) axes and all their points, their sum is \(\chi=2v-3u\). The three original type-154 points and the negatives of the special pair are exactly

\[
c_i=\chi-2x_i.
\]

These are five actual vectors, with squared norms 5 and pairwise inner products 1. Every other point has the claimed form \(x_i+r_j\), with \(r_j\) orthogonal to the axes. Thus the five-clique is an actual subconfiguration, and the five fibers have sizes \((12,12,10,10,10)\).

## Residual zero sums and graphs

The residual inner products are 0 or \(-2\) within a fiber and \(\pm1\) across fibers. Thus its Gram matrix is \(4I-2A_i\succeq0\). As \(A_i\) is a nonnegative symmetric adjacency matrix, \(\rho(A_i)\le2\), so all eigenvalues of \(4I-2A_i\) lie in \([0,8]\). The nonzero eigenvalues agree with those of the residual frame operator \(T_i\), proving \(0\preceq T_i\preceq8I\).

**Complete cancellation of the fiber sums.** The 10-space cross term alone still contains the two \(B\)-fiber sums. The final main note correctly uses the existing vector \(u\) to remove those contributions.

Before the final common sign change of the \(M\) fibers, let \(E\) be the five-axis orthogonal complement and \(R_i=\sum_{k\in M_i}r_k\). The 9-space cross terms imply \(R_1=R_2=R_3\). Since \(u\in E_{10}\oplus E_{15}\) and \(F\) preserves this space,

\[
0=P_EFu=\frac13(R_1+R_2+R_3).
\]

Every \(B\) point has zero pairing with \(u\), every \(M\) point has pairing \(u^2=1/3\), and the five special points have no residual. Therefore each \(R_i=0\). The final common sign change preserves this conclusion. The cancellation uses only assumptions already established in the main note.

Zero sum gives \((4I-2A_i)\mathbf1=0\), so every \(M\) graph is 2-regular. Each cycle component separately has residual sum zero. Pair it with any residual from another nonempty fiber: the resulting sum consists of one \(\pm1\) for each vertex, forcing an even number of vertices. Simple cycles have at least four vertices here. On ten vertices the only possibilities are \(C_{10}\) and \(C_4\sqcup C_6\).

## The two residual spectra

For \(f=0\), the five-axis space is invariant under \(F\); its complement has spectrum

\[
12^1,16^6,18^6.
\]

The trace of the squared operator is \(144+1536+1944=3624\). Directly summing squared residual inner products gives

\[
16\cdot54+\bigl(54^2-2\cdot12^2-3\cdot10^2\bigr)+8m
=3192+8m.
\]

Thus \(m=54\). For each fiber, positivity on \(\mathbf1\) gives \(m_i\le n_i\); the sum reaches equality, so every fiber has zero residual sum and is a union of even cycles. The four listed even-cycle decompositions of twelve vertices are complete.

For \(f=2\), the type-101 special pair gives \(h=(u_7+\sqrt2u_{13})/\sqrt3\). With \(j=(\sqrt2u_7-u_{13})/\sqrt3\), direct calculation gives the full operator block

\[
Fh=16h-2\sqrt2j,
\qquad Fj=-2\sqrt2h+14j.
\]

The residual compression therefore has spectrum

\[
14^1,16^7,18^5.
\]

The vector \(j\) is an eigenvector of this compression, not of the full \(F\). Its cross term with \(h\) is retained in the proof.

The type-3 residual has zero \(j\)-coordinate and squared components \((2,2)\) on \(U_{11}\oplus U'_{13}\). For type 43, its vanishing \(h\)-coordinate and 7-projection norm \(2/3\) give \(j\)-coordinate \(\pm1\), with remaining squared components \((0,3)\). For type 5, solving the two-dimensional coordinate change gives

\[
\langle r,j\rangle=(\sigma-\tau)/2,
\qquad
\langle v_k,u_{13}\rangle=(3\tau-\sigma)/(2\sqrt3).
\]

Subtracting the last squared coordinate from \(4/3\) gives the claimed remaining squared norms: \((3,1)\) when \(\sigma=\tau\), and \((3,0)\) otherwise.

Projecting \(Fh\) into the residual space yields \((R_+-R_-)/\sqrt2=-2\sqrt2j\). Projecting \(Fv\) there gives \(R_++R_-=0\). Hence \(R_+=-2j\), \(R_-=2j\). Since the \(j\)-coordinates in either \(B\) fiber have one fixed nonzero sign, exactly two positions in each fiber have nonzero coordinate.

The row-sum identity \(4-2\deg(r)=r\cdot R_\pm\) now gives degree 1 at those two positions and degree 2 elsewhere. Each \(B\) graph consequently has exactly one path and some cycle components. Each cycle has zero residual sum and even length by the cross-fiber argument. The path has an even number of vertices because the fiber has twelve vertices and all cycle components have even order. No classification of graphs of spectral radius 2 is required.

For an \(M\) fiber, its type-43 count \(k\) is even because the \(j\)-coordinates sum to zero. Also \(k=j^{\mathsf T}T_i j\le8\). If \(k=8\), positivity of \(8I-T_i\) forces \(T_i j=8j\). Its coordinate vector on the cycle graph is then a \(-2\) eigenvector of \(A_i\). Such an eigenvector alternates and is nonzero at every vertex of each active even cycle. Its support is thus a union of complete cycle components. Neither allowed ten-vertex decomposition has a union of components of order 8. Therefore \(k\le6\). With total type-43 count 10, the three sorted possibilities are exactly \((6,4,0),(6,2,2),(4,4,2)\).

## Actual lattice roots and remaining rank

The inherited [affine-lattice proposition](pillar-route.md) and [independent audit](pillar-audit.md) establish that the lattice generated by \(r_0=\sqrt2e_0\) and \(a_k=(v_k+e_0)/\sqrt2\) is integral and has minimum squared norm 2 under the present 59-point hypothesis. A switch changes \(a_k\) to \(r_0-a_k\), so all switches used above preserve this actual lattice. Any lattice vector of squared norm 3 has pairing at most 1 in absolute value with a root: pairing \(\pm2\) would produce a vector of squared norm 1 by subtraction or addition.

Set \(b_i=\sqrt2x_i\), \(w=(\chi+e_0)/\sqrt2\), and \(y_i=(c_i+e_0)/\sqrt2=w-b_i\). Then

\[
\sum_k y_k-r_0=3w,
\qquad 3b_i=\sum_k y_k-r_0-3y_i\in L.
\]

The lift sum over any ten-point \(M\) fiber with zero residual sum is \(5r_0+5b_i\). Thus \(5b_i\in L\), and \(2(3b_i)-5b_i=b_i\in L\). The differences \(y_i-y_k=b_k-b_i\) put all five \(b_k\) in \(L\). Therefore \(r_0,b_1,\ldots,b_5\) are six actual pairwise orthogonal norm-2 roots and generate an \(A_1^6\) root sublattice. This does not assert that they are six irreducible components of the full root system. Also \(w=y_i+b_i\in L\).

A negative edge within fiber \(i\) gives

\[
\alpha_{k\ell}=a_k+a_\ell-r_0-b_i=(r_k+r_\ell)/\sqrt2\in L,
\qquad \alpha_{k\ell}^2=2.
\]

These roots are orthogonal to the six constructed roots. Their integral span \(Q\) therefore has rank at most 13. Its norm-2 vectors form a finite simply-laced root system: reflections \(x\mapsto x-(x\cdot\alpha)\alpha\) preserve the integral lattice and the norm. This does not require rank 13.

For \(z_k=r_k/\sqrt2\), the difference \(a_k-z_k=(r_0+b_i)/2\) is orthogonal to every root of \(Q\). Hence \(z_k\cdot\alpha=a_k\cdot\alpha\in\{-1,0,1\}\). On an irreducible root component, the projection of \(z_k\) is a weight. Move that weight into a dominant chamber. Its nonnegative integral simple-root pairings have weighted sum at most 1 against the highest root, so a nonzero weight is a minuscule fundamental weight. Precisely, the original projection lies in the Weyl orbit of such a weight. There is no assertion that all projections can be made dominant simultaneously, and their components orthogonal to \(Q\) remain present.

Also \(z_k\notin L\): otherwise \(a_k-z_k=(r_0+b_i)/2\) would be a norm-1 lattice vector.

For a single \(C_{2m}\), the normalized residuals \(z_i\) have the same Gram matrix as \(e_i-e_{i+1}\), with indices modulo \(2m\). Its edge roots correspond to \(e_i-e_{i+2}\). The two parity families generate orthogonal \(A_{m-1}\) root lattices, of total rank \(2m-2\). This also covers \(C_4\), where each parity pair consists of opposite roots. The edge families generate the claimed root systems; they need not list every root of those systems.

The cycle residual space has dimension \(2m-1\), with one additional alternating direction. In actual residual coordinates it can be represented by

\[
t=\sum_{i=0}^{2m-1}(-1)^i r_i,
\qquad t^2=16m.
\]

This direction is orthogonal to that cycle's edge-root space. It need not be orthogonal to roots from other fibers in the complete \(Q\), and it is not automatically a lattice root.

Finally, in \(f=2\) the twelve-point lift sums give

\[
\sum_{k\in B_\pm}a_k=6r_0+6b_{B,\pm}\mp\sqrt2j.
\]

Thus \(\sqrt2j\in L\) is another actual norm-2 root. The proof does not automatically place it in the previously defined negative-edge-generated \(Q\).

## Audited boundary and identity

The geometry and lattice sections also received separate independent hand subreviews. The local \(M\)-sum omission found during review is corrected in the final main note, and its root-space qualifications are explicit. The final complete-file review found no remaining gap in the stated conclusions.

Both \(f=0\) and \(f=2\) remain unexcluded. The residual root space need not have full rank, and compatible cross-fiber root and weight data have not been classified or realized. No global prohibition of a negative six-clique is used. The inherited negative-six-clique result gives at least nine occupied pillars under that hypothesis; it does not contradict the hypothesis itself.

The following complete-file hashes were checked:

| Input | SHA-256 |
| --- | --- |
| Final main note as reviewed | `53de53f81227d684ba6b6ede7ef5587ad0cdaaec5cff9e2c607b009b9cc76ef3` |
| Complete ordinary source-38 record | `ca1e87e594f51d044fc02cb7150a4e8c991a753ed266b80292a31fee6ae86bb6` |
| General rank-one record | `81e61946830d3d701c0328512bdc55fa0eae8e313a73f820b21d801e394b2eef` |
| General rank-one independent audit | `0784232fbee6a4dad9382ad1fb031a0ec66aa1231573201a2d78fddcf4d7ac22` |
| Projection-support record | `a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64` |
| Projection-support independent audit | `030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b` |
| Inherited affine-lattice note | `343de1d1429ccdf105a77b5014ed5cd3ddd0a143467e92a8a965767719578aaa` |
| Inherited affine-lattice audit | `5a0837a71b4926c17eb6c5d89f4d1189be7d0201c21a201e8edde60b52dd5d5c` |

This auditor created only this new review file. The main note's author made the corrections bound above; this auditor modified no earlier evidence or canonical summary.
