# Source 55: independent audit of the integral-projector exclusion

**Independent full hand review: PASS. General source 55 is excluded.** The [final main proof](spectral_integer_source55_rank_two_projection.md) was read in full and has SHA-256 aeb76c67aef0386499ddd09684699ebee44c278e1ba17ab673d37a4745636e92. The proof excludes the complete original rank-one domains \(I_0\) and \(I_2\), which, together with the inherited exclusion of old joint class 1, cover the parent spectrum.

This audit independently checks the integral-projector argument, both global congruences, the complete rank-two lattice cases, the two full-domain contradictions, and the inherited branch map. All new mathematics was checked by hand. Tools were used only to read frozen records and their stored fields, check file hashes, and write this review. No mathematical program, count search, lattice classification program, LP, or old-certificate replay was run.

## Complete scope

The original source is general source 55, also integer-spectrum ID 24, with spectrum

\[
(-5)^{41},\quad7^1,\quad9^2,\quad11^9,\quad13^4,\quad14^1,\quad15^1.
\]

The complete ordinary record contains 381 deletion types and target

\[
(59,59,-472,-226,1004,116,-432).
\]

The source-55 entry of the frozen general rank-one audit records 1143 reconstructed diagonals, 73 arithmetic class rejections, twenty stored joint branches, thirty-six omitted zero-trace Cartesian alternatives, seventeen verified Farkas certificates, and three rationally feasible branches. These old mathematical certificates are inherited through their completed audit.

The projection-support record and audit identify exactly three inherited projection branches. Old joint class 1, with full domain

\[
(0,6,7,25,34,97,171,244,263),
\]

is already excluded. The two retained domains are exactly

\[
\begin{aligned}
I_0&=(0,6,7,22,25,34,59,68,97,102,148,216,263,294),\\
I_2&=(0,6,7,17,25,34,42,53,69,97,113,263,322).
\end{aligned}
\]

The main proof treats both full domains. The ordinary full-deck support case is an earlier necessary condition, not an additional rank-one alternative left to close. No saved feasible witness supplies an assumed support.

## Raw normalization

The common simple eigenvectors satisfy

\[
Sz=14z,\qquad Sb=7b,\qquad Sc=15c,
\qquad z^2=1995,\quad b^2=504,\quad z\cdot b=z\cdot c=b\cdot c=0.
\]

The full unsigned tables agree with the raw normalization already independently checked in the [capacity audit](spectral_integer_source55_capacity_hand_audit.md). All \(z_i\) are nonzero odd integers, so one common Seidel switching makes \(z>0\). In branch 0 all \(b_i\) are even and \(c^2=30\); in branch 2 \(c^2=40\). In both branches \(c\) is integral. Only this normalization is inherited from the earlier hand work; its later capacity inequalities are not needed here.

Writing the ordinary polynomial as

\[
Q_i(t)=t^6+t^5-8t^4+\alpha_it^3+\beta_it^2+\gamma_it+\eta_i,
\]

the diagonal resolvent identity uses \(h_i(x)=64Q_i((x-11)/2)\) and the full minimal polynomial with seven distinct roots. Direct derivative products give

\[
m'(9)=6720,\qquad m'(11)=-3072,\qquad m'(13)=1728.
\]

The formula \((P_\lambda)_{ii}=h_i(\lambda)/m'(\lambda)\) remains valid when the characteristic-polynomial multiplicity of \(\lambda\) is greater than one. Hence \(G=210P_9\) has diagonal \(2Q_i(-1)\).

Every one of the thirteen complete raw branch-2 columns was read directly. Hand substitution of

\[
Q_i(-1)=-8-\alpha_i+\beta_i-\gamma_i+\eta_i
\]

gives, in the full \(I_2\) order,

\[
(0,9,6,6,9,6,0,9,6,0,6,0,6).
\]

Thus all nonzero Gram vectors for \(G\) have squared norm twelve or eighteen, with

\[
\begin{aligned}
N_{12}&=n_7+n_{17}+n_{34}+n_{69}+n_{113}+n_{322},\\
N_{18}&=n_6+n_{25}+n_{53},\\
N_0&=n_0+n_{42}+n_{97}+n_{263}.
\end{aligned}
\]

In particular, no type with zero \(G\)-projection is silently removed from the actual 59 coordinates.

## Integral projector and global congruence

Over \(\mathbb Z_{(2)}\), the matrix \(E=zz^{\mathsf T}/1995=P_{14}\) satisfies \(E\equiv J\pmod2\). Consequently \(O=I-E\equiv S\pmod2\). Since \(O^2=O\) and \(O\) commutes with \(S\),

\[
(S-\mu I)O\equiv0\pmod2
\]

for each odd \(\mu\). The divisibility statement concerns the factor restricted by \(O\); it does not assert divisibility of \(S-\mu I\) itself.

For each \(\lambda=9,11,13\), the integral polynomial \(\Pi_\lambda=m'(\lambda)P_\lambda\) contains five odd-root factors and the factor \(S-14I\). The latter kills \(E\), so copies of \(O\) may be inserted into all five odd factors. Their product is divisible by \(2^5\) over \(\mathbb Z_{(2)}\). The entries of \(\Pi_\lambda/32\) also lie in \(\mathbb Z[1/2]\); the intersection of the two rings is \(\mathbb Z\). Therefore

\[
G=210P_9,\qquad M=96P_{11},\qquad N=54P_{13}
\]

are integral. The negative sign of \(m'(11)\) causes no issue for the integrality of \(M\).

The expansion of \(210H\), with \(H=S+5I\), is

\[
210H=14G+35M+70N+2zz^{\mathsf T}+5bb^{\mathsf T}
+\begin{cases}
140cc^{\mathsf T},&I_0,\\
105cc^{\mathsf T},&I_2.
\end{cases}
\]

Its reduction modulo five is exactly \(4G+2zz^{\mathsf T}=0\), or

\[
G\equiv2zz^{\mathsf T}\pmod5.
\]

For \(T=(S+5I)(S-11I)(S-13I)\), direct evaluation at the seven roots gives

\[
T=112P_9+288P_7+57P_{14}+160P_{15}.
\]

The normalizations above therefore give

\[
105T=56G+60bb^{\mathsf T}+3zz^{\mathsf T}
+\begin{cases}
560cc^{\mathsf T},&I_0,\\
420cc^{\mathsf T},&I_2.
\end{cases}
\]

All terms are integral. Reduction modulo seven yields \(4bb^{\mathsf T}+3zz^{\mathsf T}=0\), hence \(bb^{\mathsf T}\equiv zz^{\mathsf T}\). Since \(1995\equiv35\pmod{49}\), some \(z_k\) is nonzero modulo seven. The diagonal and then the whole \(k\)-th row imply \(b\equiv\delta z\) for one global \(\delta\in\{\pm1\}\). The correct choice is

\[
u=z-\delta b\in7\mathbb Z^{59},\qquad
u^2=1995+504=2499=49\cdot51.
\]

In \(I_0\), every coordinate of \(u\) is odd and therefore a nonzero multiple of seven. This would force \(u^2\ge49\cdot59\), a contradiction. The entire branch 0 is excluded, independently of any high-type or type-22 capacity.

## Lattice count in branch 2

The rank-two Gram matrix \(G\) has nonzero eigenvalues \(210,210\), so Gram vectors \(r_i\in\mathbb R^2\) satisfy

\[
\sum_i r_ir_i^{\mathsf T}=210I_2,\qquad
2N_{12}+3N_{18}=70.
\]

The lattice \(L=\sum_i\mathbb Zr_i\) is discrete: relative to any fixed independent pair, all generating coordinates have a common rational denominator dividing that pair's integral Gram determinant. It has rank two, integral pairings, and even norms. A lattice basis with Gram matrix \(B\) and the integer coordinate matrix \(K\) give

\[
KK^{\mathsf T}=210B^{-1},\qquad
\det B\cdot\det(KK^{\mathsf T})=210^2.
\]

Thus \(\Delta=\det B\) divides \(44100\). Every independent pair in \(L\) has determinant \(\Delta\) times an integer square, so its common squarefree part \(D\) uses only primes \(2,3,5,7\).

The temporary sign choices in the lattice part preserve \(L\), every outer product \(r_ir_i^{\mathsf T}\), and all type counts. The corresponding residue is one at norm twelve and two at norm eighteen. The three complete inner-product and determinant-squareclass rows were independently evaluated:

| Squared norms | Inner product | Determinant squareclass |
| --- | --- | --- |
| \(12,12\) | \(-8,-3,2,7,12\) | \(5,15,35,95,0\) |
| \(18,18\) | \(-17,-12,-7,-2,3,8,13,18\) | \(35,5,11,5,35,65,155,0\) |
| \(12,18\) | \(-11,-6,-1,4,9,14\) | \(95,5,215,2,15,5\) |

Here zero denotes a zero determinant. Opposite equal-norm vectors are excluded by the residue congruence, so a zero determinant means the vectors coincide. Mixed pairs are always independent because their integral inner product cannot have square \(216\).

### Nonzero norm families

The trace equation makes \(N_{12}=0\) impossible. If \(N_{18}=0\), there are 35 norm-twelve vectors, and the rank-two condition forces at least two distinct ones. The determinant restriction makes every distinct pair have the same \(k=-8,-3\), or \(2\). Three distinct vectors would have determinant

\[
(12-k)^2(12+2k)\ne0,
\]

contradicting the dimension. There are therefore exactly two distinct directions, with nonzero mutual inner product. Two positive weighted rank-one operators on independent nonorthogonal directions cannot sum to \(210I_2\): in coordinates along the first direction, the second contributes a nonzero off-diagonal term which has nothing to cancel it. This proves \(N_{18}>0\).

The mixed row now leaves only \(D=2,5,15\). For \(D=2\), each equal-norm family has one vector, and their mixed inner product is four; the same two-direction argument excludes this case. For \(D=15\), all norm-eighteen vectors equal \(v\), and each norm-twelve vector has squared parallel and perpendicular components \(9/2,15/2\) relative to \(v\). The two possible perpendicular signs must occur equally. The perpendicular frame equation gives \(N_{12}=28\), while the parallel equation gives \(126+18N_{18}=210\), or \(N_{18}=14/3\). Thus only \(D=5\) remains.

### Norm-two vector or the exceptional pair

For \(D=5\), the mixed pairings are precisely \(-6\) or \(14\). A pairing fourteen supplies \(q=v-a\in L\) with \(q^2=2\). If all mixed pairings are \(-6\) and two distinct norm-twelve vectors \(a,a'\) occur, then \(a\cdot a'=-8\). Solving the two independent pairing equations gives \(v=-3(a+a')/2\), and

\[
q=2a+2a'+v=(a+a')/2\in L,\qquad q^2=2.
\]

This proves membership in the generated lattice, not just the existence of an external vector with the required length.

If instead only one norm-twelve vector occurs, the norm-eighteen vectors have fixed parallel component \(-\sqrt3\) and perpendicular components \(\pm\sqrt{15}\). The perpendicular and off-diagonal frame equations force seven copies of each. The parallel equation is \(12N_{12}+42=210\), giving \((N_{12},N_{18})=(14,14)\). This exceptional case is retained. In fact, its generating Gram pairings are divisible by six, so it need not supply a norm-two vector.

### Complete count from a norm-two vector

The residue map \(\ell:L\to\mathbb F_5\) is well defined: pairing a generating relation with any nonzero generator gives its residue sum zero. A zero generator has residue zero, by the diagonal congruence. Thus

\[
x\cdot y\equiv2\ell(x)\ell(y)\pmod5
\]

holds on all of \(L\). For \(q^2=2\), choose its sign so that \(\ell(q)=1\). The interval and congruence give \(q\cdot a\in\{-3,2\}\) at norm twelve. The first value has determinant fifteen, so only two remains. At norm eighteen the possibilities are \(-6,-1,4\); the middle value has determinant thirty-five and is excluded. The endpoint \(-6\) is a Cauchy--Schwarz equality and must be retained as \(v=-3q\).

Because \(N_{12}>0\), choose \(w\perp q\) with \(w^2=10\) from one norm-twelve vector. The one-dimensional perpendicular space shows that all nonzero generators are

\[
q\pm w,\qquad2q\pm w,\qquad-3q.
\]

Let their multiplicities be \(A_\pm,B_\pm,C\), and put \(A=A_++A_-\), \(B=B_++B_-\). On the unit axes \(q/\sqrt2,w/\sqrt{10}\), the full frame equations are

\[
2A+8B+18C=210,\qquad10(A+B)=210,\qquad
\sqrt{20}\bigl(A_+-A_-+2B_+-2B_-\bigr)=0.
\]

They give \(A+B=21\), \(B+3C=28\), \(N_{12}=3C-7\), and \(N_{18}=28-2C\). Since \(A>0\) and \(B\ge0\), one has \(3\le C\le9\). The off-diagonal equation implies that \(A\) is even, hence \(C\) is odd. Together with the exceptional case, the complete necessary count list is

\[
(N_{12},N_{18})\in\{(2,22),(8,18),(14,14),(20,10)\}.
\]

In particular, every actual branch-2 configuration requires \(N_{18}\ge10\). This argument does not claim an actual Seidel realization of any of these pairs. The norm-two case and its final count equations also passed a separate independent hand subreview.

## Complete ordinary contradiction

The main proof explicitly returns from the auxiliary lattice signs to the original common eigenvectors with \(z>0\). There is still one global sign \(\varepsilon\) for which \(u=z+\varepsilon b\) is divisible by seven. Testing the two permitted signs at each of the thirteen actual types gives, in the full \(I_2\) order,

\[
u_i/7=(1,1,1,0,1,1,0,0,2,3,2,1,1).
\]

Each permitted value is unique, including the zero-\(b\) type 6. No coordinate type is required to occur for this argument.

Writing \(U_0=n_{17}+n_{42}+n_{53}\) and \(U_{14}=n_{69}+n_{113}\), the total count and \(u^2=49\cdot51\) give

\[
59-U_0+3U_{14}+8n_{97}=51.
\]

The complete \(c\)-norm gives \(U_0+U_{14}+4n_{322}=40\). Eliminating \(U_0\) yields

\[
n_{69}+n_{113}+2n_{97}+n_{322}=8.
\]

The thirteen raw ordinary columns were separately checked against the multiplier \((-8,0,0,1,1,1,1)\). In \(I_2\) order the resulting coefficient row is exactly

\[
(0,1,0,0,3,0,0,1,-2,-2,0,0,-2),
\]

and its value at the complete target is

\[
-8\cdot59-226+1004+116-432=-10.
\]

It follows that

\[
\frac{N_{18}}2+n_{25}-n_{69}-n_{97}-n_{322}=-5.
\]

Adding the preceding norm identity gives

\[
\frac{N_{18}}2+n_{25}+n_{113}+n_{97}=3.
\]

Nonnegativity forces \(N_{18}\le6\), contradicting the independently verified lattice bound \(N_{18}\ge10\). This closes the entire domain \(I_2\). The global congruence, all thirteen forced signs, and this ordinary elimination also passed a separate independent hand subreview.

## Audited conclusion and identity

The complete branch 0 is excluded by the global congruence and odd-coordinate norm bound. The complete branch 2 is excluded by incompatible bounds on \(N_{18}\). The old branch 1 and all earlier alternatives are covered by the frozen independent rank-one and support audits. Therefore the full source-55 parent is excluded.

The proof does not rely on the old high-coordinate bound, the type-322 bound, the type-22 capacity, a type-0 anchor, or a saved feasible support. It does not make any claim about another source. The final main file uses “all nonzero coordinate vectors” for the five lattice forms, preserving the zero-projection coordinates.

| Frozen input | SHA-256 |
| --- | --- |
| Final main proof | aeb76c67aef0386499ddd09684699ebee44c278e1ba17ab673d37a4745636e92 |
| Complete ordinary source-55 record | 04b04cfa810fc93af7b14d213e01babcf6f9411f36e167be079b2d06036c1a28 |
| General rank-one record | 81e61946830d3d701c0328512bdc55fa0eae8e313a73f820b21d801e394b2eef |
| General rank-one independent audit | 0784232fbee6a4dad9382ad1fb031a0ec66aa1231573201a2d78fddcf4d7ac22 |
| Projection-support record | a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64 |
| Projection-support independent audit | 030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b |
| Preceding source-55 hand note | 31eb7cb2d6ef9005f13223d8c8791dcd964e5ae02873b8c0e7a4f4df56fc6af5 |
| Preceding capacity audit, used for raw normalization | e85732955904123284f0347ed19fe30977ef819797dc035571e831fb46d34eb6 |

These hashes were checked from the files. This document records the completed independent mathematical hand review; it is not a claim of a new numerical audit execution.
