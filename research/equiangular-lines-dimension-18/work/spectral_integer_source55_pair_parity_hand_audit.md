# Source-55 pair parity hand audit

**Independent hand review: PASS.** Every actual source-55 Seidel matrix in the complete original rank-one branch 2 has at most one type-322 coordinate of each sign of \(b_i c_i\), and consequently \(n_{322}\le2\). The displayed complete-domain count and common-sign point satisfies all seven ordinary coefficient equations, the three stated norms, simultaneous pairwise orthogonality, and both applicable capacity bounds. These conclusions do not exclude branch 2 or source 55.

The [pair parity note](spectral_integer_source55_pair_parity_hand.md) was read in full at SHA-256 `8458450c020d9e1760a0a5c1c555375c2bc68126260cc120856c357cff8ba3b5`. All mathematical checking in this review was by hand. Tools were used only to read files and raw coefficient entries, check file hashes, and write this audit. No mathematical program, count or sign search, enumeration, LP, classification, web search, or old-certificate replay was run. A separate hand subreview also checked the count, norm, and common-sign point and agreed with the calculations below.

## Inherited complete domain

The complete branch identity and normalized unsigned coordinate table are inherited from the frozen [capacity note](spectral_integer_source55_hand.md) and its [independent audit](spectral_integer_source55_capacity_hand_audit.md). Branch 2 is original general rank-one joint class 2, retained as projection-support case 3. Its full domain is

\[
I_2=\{0,6,7,17,25,34,42,53,69,97,113,263,322\}.
\]

All thirteen types remain available. The previously completed domain audit is inherited without rerunning its computational certificates. No zero count in the new example is used to remove a type.

The full source spectrum is

\[
(-5)^{41},7^1,9^2,11^9,13^4,14^1,15^1.
\]

Its multiplicities sum to 59. For \(H=S+5I\), the positive eigenvalues are \(12,14,16,18,19,20\), with multiplicities \(1,2,9,4,1,1\). The actual common simple eigenvectors satisfy

\[
Sz=14z,\qquad Sb=7b,\qquad Sc=15c,
\qquad
\|z\|^2=1995,\quad\|b\|^2=504,\quad\|c\|^2=40.
\]

They are pairwise orthogonal because their eigenvalues are distinct. An initial common coordinate switch makes \(z>0\); at type 322 the unsigned entries are \((1,6,2)\). The proof uses no restriction on the other twelve types, no high-coordinate pair, and no count witness.

## Raw polynomial and projector check

The complete [ordinary record](spectral_deletion_resume_record/1a94997cdc88ae8f48fb5c4bb67dd579adedc89d4e02c2a5d93cfe1820ecb678.json) identifies original source 55, reports `complete=true` and 381 deletion types, and stores

\[
Q_{322}(t)=t^6+t^5-8t^4+14t^2-4t-4.
\]

The full minimal polynomial is

\[
m(x)=(x+5)(x-7)(x-9)(x-11)(x-13)(x-14)(x-15).
\]

In the inherited normalization \(h_i(x)=64Q_i((x-11)/2)\), the diagonal resolvent identity is

\[
\frac{h_i(x)}{m(x)}
=\sum_{\lambda}\frac{(P_\lambda)_{ii}}{x-\lambda}.
\]

Taking residues gives \((P_\lambda)_{ii}=h_i(\lambda)/m'(\lambda)\). The denominator here is the minimal polynomial, whose roots are distinct; the identity therefore remains valid at the eigenvalues 9, 11, and 13 despite their larger characteristic multiplicities.

Direct hand substitution gives

\[
Q_{322}(-1)=6,\qquad Q_{322}(0)=-4,\qquad Q_{322}(1)=0.
\]

The derivative products are

\[
\begin{aligned}
m'(9)&=(14)(2)(-2)(-4)(-5)(-6)=6720,\\
m'(11)&=(16)(4)(2)(-2)(-3)(-4)=-3072,\\
m'(13)&=(18)(6)(4)(2)(-1)(-2)=1728.
\end{aligned}
\]

Hence at either type-322 coordinate,

\[
(P_9)_{ii}=\frac{384}{6720}=\frac2{35},\qquad
(P_{11})_{ii}=\frac{-256}{-3072}=\frac1{12},\qquad
(P_{13})_{ii}=0.
\]

For completeness, the same raw polynomial gives \(Q_{322}(-2)=-36\), \(64Q_{322}(3/2)=-1\), and \(Q_{322}(2)=12\). The inherited simple-vector formulas \(b_i^2=-Q_i(-2)\), \(z_i^2=-64Q_i(3/2)\), and \(c_i^2=Q_i(2)/3\) therefore independently reproduce \((|z_i|,|b_i|,|c_i|)=(1,6,2)\).

A positive semidefinite matrix with a zero diagonal entry has the corresponding row and column zero, by its two-by-two principal minors. Thus the entire \(P_{13}\)-row vanishes at type 322. The simple spectral contributions have coefficients

\[
\frac{12}{504}=\frac1{42},\qquad
\frac{19}{1995}=\frac1{105},\qquad
\frac{20}{40}=\frac12.
\]

Consequently the note's residual is exactly

\[
R=H-\frac{bb^{\mathsf T}}{42}-\frac{zz^{\mathsf T}}{105}-\frac{cc^{\mathsf T}}2
=14P_9+16P_{11}+18P_{13}\succeq0.
\]

Its type-322 diagonal agrees by both calculations:

\[
R_{ii}=5-\frac67-\frac1{105}-2
=\frac{224}{105}=\frac{32}{15}
=14\frac2{35}+16\frac1{12}.
\]

## Common switching and odd interval

Suppose distinct type-322 coordinates \(i,j\) have the same sign of \(b_i c_i\). Switching each of these coordinates by its \(c\)-sign makes \(c_i=c_j=2\). The switched \(b_i,b_j\) then have the same sign, so a reversal of the entire vector \(b\), if needed, makes both equal to 6. This is a legal gauge change: every coordinate switch acts simultaneously on \(S,z,b,c\), preserves the deletion types, and preserves each product sign \(\operatorname{sgn}(b_i c_i)\). A whole-vector reversal only relabels the two product-sign classes. The switched \(z_i,z_j\) are allowed to be either sign; set \(\varepsilon=z_i z_j\in\{\pm1\}\).

The off-diagonal residual is

\[
R_{ij}=S_{ij}-\frac67-2-\frac{\varepsilon}{105}.
\]

For \(S_{ij}=-1\), this equals \(-(405+\varepsilon)/105\), whose magnitude is at least \(404/105>224/105\). Since \(R_{ii}=R_{jj}=224/105\), positive semidefiniteness excludes this case. Thus \(S_{ij}=1\).

Writing \(x=14(P_9)_{ij}\) and \(y=16(P_{11})_{ij}\), the individual projector minors give

\[
|x|\le\frac45,\qquad |y|\le\frac43,
\qquad x+y=-\frac{13}{7}-\frac{\varepsilon}{105}.
\]

In particular \(y\ge-4/3\) gives the upper bound on \(x\), while its lower bound is the projector bound:

\[
-\frac45\le x\le-\frac{13}{7}+\frac43-\frac{\varepsilon}{105}
=-\frac{11}{21}-\frac{\varepsilon}{105}.
\]

Each spectral contribution to \(H\) is multiplied by its corresponding eigenvalue of \(H\) when computing \(H^2\). There is no \(P_{13}\) contribution at this pair. Therefore

\[
\begin{aligned}
(H^2)_{ij}
&=12\frac67+14x+16y+19\frac{\varepsilon}{105}+20\cdot2\\
&=\frac{72}{7}+16\left(-\frac{13}{7}-\frac{\varepsilon}{105}\right)-2x
  +19\frac{\varepsilon}{105}+40\\
&=\frac{144}{7}+\frac{\varepsilon}{35}-2x.
\end{aligned}
\]

Because the coefficient of \(x\) is negative, substituting its upper and lower bounds in the correct order yields

\[
\frac{454+\varepsilon}{21}
\le(H^2)_{ij}\le
\frac{776+\varepsilon}{35}.
\]

Taking a containing interval valid for both signs gives

\[
21<\frac{151}{7}\le(H^2)_{ij}\le\frac{111}{5}<23.
\]

The switched matrix is still a Seidel matrix. Since \(i\ne j\) and \(S_{ij}=1\),

\[
(H^2)_{ij}=(S^2)_{ij}+10S_{ij}
=\sum_{k\ne i,j}S_{ik}S_{kj}+10.
\]

The sum has exactly \(59-2=57\) terms in \(\{\pm1\}\), so it is odd, and adding 10 preserves odd parity. No odd integer lies strictly between 21 and 23. The contradiction excludes every same-product-sign pair.

Every type-322 product is nonzero. Partitioning its actual coordinates into the two product-sign classes therefore gives at most one coordinate in each class and proves \(n_{322}\le2\). The argument applies on the complete \(I_2\) without an assumption on \(n_{322}\), the counts of other types, or independently selectable signs for separate inner products.

## Complete ordinary count check

The nine nonzero counts sum by hand to

\[
20+4+16+1+5+2+4+5+2=59.
\]

Every other type in \(I_2\) has count zero at this point. The corresponding entries were read directly from the complete raw ordinary record:

| Type | Count | Cubic | Quadratic | Linear | Constant |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 20 | -5 | 18 | 5 | -10 |
| 7 | 4 | -4 | 17 | 1 | -6 |
| 17 | 16 | -4 | 18 | 1 | -7 |
| 34 | 1 | -3 | 15 | 0 | -4 |
| 42 | 5 | -3 | 15 | 3 | -7 |
| 53 | 2 | -3 | 16 | -1 | -3 |
| 69 | 4 | -3 | 17 | -1 | -7 |
| 113 | 5 | -2 | 14 | -1 | -3 |
| 322 | 2 | 0 | 14 | -4 | -4 |

All these coefficient rows begin with \((1,1,-8)\), which gives the first three target entries \((59,59,-472)\). The four remaining weighted sums are

\[
\begin{aligned}
&-100-16-64-3-15-6-12-10=-226,\\
&360+68+288+15+75+32+68+70+28=1004,\\
&100+4+16+0+15-2-4-5-8=116,\\
&-200-24-112-4-35-6-28-15-8=-432.
\end{aligned}
\]

Thus all seven equations meet the complete target \((59,59,-472,-226,1004,116,-432)\), including the new type-34 contribution.

## Norm and common-sign check

Using the full inherited unsigned table, the three norm sums are

\[
\begin{aligned}
\|z\|^2&=500+324+16+121+125+18+484+405+2=1995,\\
\|b\|^2&=80+16+16+16+125+18+36+125+72=504,\\
\|c\|^2&=16+5+2+4+5+8=40.
\end{aligned}
\]

Each four-entry row of the note's common sign table is nonnegative and integral and sums to the corresponding count. For a row \((a_{++},a_{+-},a_{-+},a_{--})\), define

\[
\begin{aligned}
\Delta_b&=a_{++}+a_{+-}-a_{-+}-a_{--},\\
\Delta_c&=a_{++}+a_{-+}-a_{+-}-a_{--},\\
\Delta_{bc}&=a_{++}+a_{--}-a_{+-}-a_{-+}.
\end{aligned}
\]

With \(z>0\), the type's three cross-product contributions are

\[
(z|b|\Delta_b,\ z|c|\Delta_c,\ |b||c|\Delta_{bc}).
\]

Directly from every row of the same sign table:

| Type | \((\Delta_b,\Delta_c,\Delta_{bc})\) | Contribution to \((z^{\mathsf T}b,z^{\mathsf T}c,b^{\mathsf T}c)\) |
| --- | --- | --- |
| 0 | \((-6,20,-6)\) | \((-60,0,0)\) |
| 7 | \((2,4,2)\) | \((36,0,0)\) |
| 17 | \((0,0,4)\) | \((0,0,4)\) |
| 34 | \((1,1,1)\) | \((44,0,0)\) |
| 42 | \((1,-1,-1)\) | \((25,-5,-5)\) |
| 53 | \((0,0,2)\) | \((0,0,6)\) |
| 69 | \((0,0,0)\) | \((0,0,0)\) |
| 113 | \((-1,1,-1)\) | \((-45,9,-5)\) |
| 322 | \((0,-2,0)\) | \((0,-4,0)\) |

The three column sums are exactly

\[
z^{\mathsf T}b=-60+36+44+25-45=0,\qquad
z^{\mathsf T}c=-5+9-4=0,\qquad
b^{\mathsf T}c=4-5+6-5=0.
\]

Thus all three orthogonality conditions hold simultaneously for one common sign assignment. Arbitrary signs attached to zero coordinates do not affect any product.

The two type-322 coordinates have sign pairs \((+,-)\) and \((-,-)\). Their \(bc\) signs are respectively negative and positive, so the example satisfies the stronger sign-specific capacity as well as \(n_{322}=2\). It also has \(n_{97}+n_{263}=0\), satisfying the preceding high-coordinate capacity. The unchanged branch-0 example is outside this new branch-2 restriction and retains its preceding audited status.

## Audited boundary and identity

The example establishes feasibility only for the explicitly checked ordinary count, norm, common-orthogonality, and capacity conditions. It does not establish eigenvector row equations, residual positive semidefiniteness, or a Seidel realization. Its zero counts do not prune the complete domain. Neither the new pair contradiction nor this example excludes source 55.

The following identities were checked during this review:

| File | SHA-256 |
| --- | --- |
| Pair parity note as reviewed | `8458450c020d9e1760a0a5c1c555375c2bc68126260cc120856c357cff8ba3b5` |
| Complete ordinary source-55 record | `04b04cfa810fc93af7b14d213e01babcf6f9411f36e167be079b2d06036c1a28` |
| Frozen capacity note | `31eb7cb2d6ef9005f13223d8c8791dcd964e5ae02873b8c0e7a4f4df56fc6af5` |
| Frozen capacity audit | `e85732955904123284f0347ed19fe30977ef819797dc035571e831fb46d34eb6` |
| Frozen extension note | `4e2891ede0f5431acdeef0724aad205770c0ca2dfaff463e40ebb221ef6a7050` |
| Frozen extension audit | `882abbabcb84756f3c29d401aa652a8a91e2b63d2813485d520f55ab9db8c215` |

The inherited completed-domain certificate identities remain those recorded in the frozen capacity audit. This review adds only this audit file and changes no preceding proof, raw evidence, count table, canonical output, or summary.
