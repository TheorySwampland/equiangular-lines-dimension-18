# Source-55 branch-0 closure hand audit

**Independent hand review: PASS for both proofs.** The complete original source-55 rank-one branch 0 is impossible. The integral-projector congruence proof and the full-count/type-0 proof each force one common vector \(z+2\sigma y\) to have 59 odd coordinates divisible by seven, contradicting its squared norm 2499. This audit makes no exclusion claim for the other retained branch or for source 55 as a whole.

The [closure note](spectral_integer_source55_branch0_closure.md) was read in full at SHA-256 `a0fe6bceacfd9237d07f48b593c10507d7f2dafc2a2ca8156105467279905172`. All mathematical checking below was performed by hand. Tools only read documents and specified raw entries, checked file identities, and wrote this review. No mathematical program, enumeration, count or sign search, LP, classification, web search, or old-certificate replay was run. A separate independent hand subreview also passed the integral-projector congruence proof.

## Complete domain and normalization

The frozen [original capacity note](spectral_integer_source55_hand.md) and [capacity audit](spectral_integer_source55_capacity_hand_audit.md) supply the completed original rank-one joint class 0, retained as projection-support case 1. Its full domain is

\[
I_0=\{0,6,7,22,25,34,59,68,97,102,148,216,263,294\}.
\]

The completed-domain certification is inherited without replaying its computational certificates. No type is removed from this domain because it is absent from a saved witness.

The full spectrum is

\[
(-5)^{41},7^1,9^2,11^9,13^4,14^1,15^1,
\]

whose multiplicities sum to 59. The common simple eigenvectors are normalized by

\[
Sz=14z,\qquad Sy=7y,\qquad Sc=15c,
\qquad
\|z\|^2=1995,\quad\|y\|^2=126,\quad\|c\|^2=30.
\]

They are pairwise orthogonal because their eigenvalues are distinct. One common coordinate switch makes \(z>0\) and acts on all the eigenvectors simultaneously.

All fourteen ordinary rows were read directly from the complete [source-55 record](spectral_deletion_resume_record/1a94997cdc88ae8f48fb5c4bb67dd579adedc89d4e02c2a5d93cfe1820ecb678.json). It reports `complete=true`, 381 types, original source ID 55, and the full target \((59,59,-472,-226,1004,116,-432)\). Write each selected polynomial as

\[
Q_i(t)=t^6+t^5-8t^4+A_it^3+B_it^2+C_it+D_i.
\]

The inherited diagonal-resolvent normalization gives the following scalar formulas, checked by hand on these raw rows:

\[
\begin{aligned}
z_i^2&=1377-216A_i-144B_i-96C_i-64D_i,\\
y_i^2&=\frac{96+8A_i-4B_i+2C_i-D_i}{4},\\
c_i^2&=\frac{-32+8A_i+4B_i+2C_i+D_i}{4}.
\end{aligned}
\]

They reproduce the complete table used by the closure:

| Type | Cubic coefficient \(A_i\) | \(z_i>0\) | \(|y_i|\) | \(|c_i|\) |
| --- | ---: | ---: | ---: | ---: |
| 0 | -5 | 5 | 1 | 0 |
| 6 | -4 | 7 | 0 | 0 |
| 7 | -4 | 9 | 1 | 0 |
| 22 | -4 | 7 | 0 | 1 |
| 25 | -3 | 3 | 2 | 0 |
| 34 | -3 | 11 | 2 | 0 |
| 59 | -3 | 3 | 2 | 1 |
| 68 | -3 | 5 | 1 | 1 |
| 97 | -2 | 15 | 3 | 0 |
| 102 | -2 | 1 | 3 | 1 |
| 148 | -2 | 9 | 1 | 1 |
| 216 | -1 | 13 | 3 | 1 |
| 263 | 0 | 15 | 4 | 0 |
| 294 | 0 | 15 | 3 | 1 |

Thus every \(z_i\) is odd and \(y,c\) are integral throughout the complete branch, for their actual common signs.

## Common norm obstruction

For either fixed \(\sigma\in\{\pm1\}\), every coordinate of \(u=z+2\sigma y\) is odd. Orthogonality gives

\[
\|u\|^2=\|z\|^2+4\|y\|^2+4\sigma z^{\mathsf T}y
=1995+504=2499=49\cdot51.
\]

If every \(u_i\) were divisible by seven, oddness would rule out zero and imply \(|u_i|\ge7\) at every one of the 59 positions. Consequently

\[
\|u\|^2\ge49\cdot59=2891>2499.
\]

The obstruction uses the full 59-coordinate vector and one common sign \(\sigma\). It does not select signs separately at different coordinates.

## Integral projector identity

Put \(Z=zz^{\mathsf T}\). For each odd \(\mu\in\{-5,7,11,13,15\}\), all entries of \(S-\mu I\) are odd: its diagonal entries are \(-\mu\), and its off-diagonal entries are Seidel signs. All entries of \(Z\) are also odd. Therefore every factor

\[
A_\mu=\frac{S-\mu I-Z}{2}
\]

is an integer matrix. Since \(S\) is symmetric and \(Sz=14z\), one has \(SZ=ZS=14Z\); hence the factors commute and preserve the spectral decomposition of \(S\).

The simple 14-eigenspace is spanned by \(z\), where \(Z\) has eigenvalue \(\|z\|^2=1995\). On every other eigenspace \(Z\) is zero. Thus the product \(W=\prod_\mu A_\mu\) acts as follows:

| Eigenspace of \(S\) | Five factor eigenvalues, or vanishing factor | Product |
| --- | --- | --- |
| 9 | \(7,1,-1,-2,-3\) | \(-42\) |
| 14 | \(-988,-994,-996,-997,-998\) | \(-N\) |
| \(-5,7,11,13,15\) | The factor with \(\mu\) equal to that eigenvalue vanishes | \(0\) |

Here \(N=988\cdot994\cdot996\cdot997\cdot998\). This verifies every eigenspace and gives

\[
W=-42P_9-NP_{14}.
\]

The product \(W\) is integral because each factor is integral. Using \(P_{14}=Z/1995\), multiplication by \(-5\) and rearrangement give

\[
G:=210P_9=-5W-\frac{5N}{1995}Z
=-5W-\frac{N}{399}Z.
\]

The coefficient is an integer without any expansion of the large product:

\[
399=3\cdot7\cdot19,\qquad
996=3\cdot332,\quad994=7\cdot142,\quad988=19\cdot52.
\]

In particular \(N/399=52\cdot142\cdot332\cdot997\cdot998\in\mathbb Z\). Therefore \(G\) is an integer matrix. Its integrality has been proved directly; it is not assumed from a lattice model or from the occurrence of any particular deletion type.

## Polynomial congruence and its common sign

The polynomial matrix

\[
T=(S+5I)(S-11I)(S-13I)
\]

is integral. Its scalar polynomial vanishes at \(-5,11,13\), and its values at \(7,9,14,15\) are respectively

\[
12(-4)(-6)=288,\quad14(-2)(-4)=112,\quad19\cdot3\cdot1=57,\quad20\cdot4\cdot2=160.
\]

Using the three simple-vector norms therefore gives

\[
\begin{aligned}
T&=288P_7+112P_9+57P_{14}+160P_{15}\\
&=112P_9+\frac{16}{7}yy^{\mathsf T}
  +\frac1{35}zz^{\mathsf T}+\frac{16}{3}cc^{\mathsf T}.
\end{aligned}
\]

Multiplication by 105, with \(G=210P_9\), yields exactly

\[
105T=56G+240yy^{\mathsf T}+3zz^{\mathsf T}+560cc^{\mathsf T}.
\]

All matrices on the right are integral, which makes entrywise reduction modulo seven legitimate. Since \(240\equiv2\pmod7\), this gives

\[
0\equiv2yy^{\mathsf T}+3zz^{\mathsf T},
\qquad yy^{\mathsf T}\equiv2zz^{\mathsf T}\pmod7.
\]

The last equivalence uses the inverse of 2 in \(\mathbb F_7\). There exists an index \(a\) with \(z_a\not\equiv0\pmod7\), because

\[
1995=49\cdot40+35
\]

is not divisible by 49. If every \(z_i\) were divisible by seven, its squared norm would be divisible by 49.

At this index the diagonal congruence gives \(y_a^2=2z_a^2\) in \(\mathbb F_7\), so \(y_a\ne0\) as well. The ratio \(r=y_a/z_a\) is thus defined and satisfies \(r^2=2\). The two roots are \(3,-3\), so \(r=3\sigma\) for one fixed \(\sigma\in\{\pm1\}\).

For every \(j\), the same row of the matrix congruence gives

\[
y_a y_j=2z_a z_j,
\qquad r y_j=2z_j,
\qquad y_j=\frac2r z_j=r z_j=3\sigma z_j
\quad\text{in }\mathbb F_7.
\]

Every division here is by a proved nonzero element. The equality holds also when \(z_j=0\) in the field, and it uses the same \(r\), hence the same \(\sigma\), for all coordinates. It follows that

\[
z+2\sigma y\equiv(1+6\sigma^2)z=7z\equiv0\pmod7.
\]

The common norm obstruction now excludes the complete branch. This first proof requires neither the ordinary count identity nor the type-22 capacity nor an anchor of any specified deletion type.

## Full count identity and a type-0 coordinate

The second proof may instead use the already independently audited complete-domain bound \(n_{22}\le17\) from the frozen [type-22 note](spectral_integer_source55_type22_hand.md) and [type-22 audit](spectral_integer_source55_type22_hand_audit.md). The complete raw cubic row and the common \(c\)-norm, as displayed in the fourteen-type table above, give

\[
\sum_{i\in I_0}n_i=59,\qquad
\sum_{i\in I_0}A_i n_i=-226,
\]

\[
n_{22}+n_{59}+n_{68}+n_{102}+n_{148}+n_{216}+n_{294}=30.
\]

The seven terms in the last equation are exactly all nonzero \(c\)-types in the complete domain. Four times the count equation plus the cubic equation is

\[
\begin{aligned}
10={}&-n_0+n_{25}+n_{34}+n_{59}+n_{68}
+2n_{97}+2n_{102}+2n_{148}\\
&\quad+3n_{216}+4n_{263}+4n_{294}.
\end{aligned}
\]

Types 6, 7, and 22 have zero coefficient in this equation; they have not been removed from the domain. Substituting

\[
n_{59}+n_{68}+n_{102}+n_{148}+n_{216}+n_{294}=30-n_{22}
\]

and collecting every remaining term gives

\[
\begin{aligned}
n_0+n_{22}
={}&20+n_{25}+n_{34}+2n_{97}+n_{102}+n_{148}\\
&\quad+2n_{216}+4n_{263}+3n_{294}.
\end{aligned}
\]

This is exactly the closure note's full-domain identity. Nonnegative counts imply \(n_0+n_{22}\ge20\). Combining it with \(n_{22}\le17\) gives \(n_0\ge3\), so at least one actual type-0 coordinate exists.

## Integer row at type 0

Choose such a coordinate \(a\). The complete normalized table gives

\[
z_a=5,\qquad y_a=\varepsilon\in\{\pm1\},\qquad c_a=0.
\]

The directly read raw polynomial is

\[
Q_0(t)=t^6+t^5-8t^4-5t^3+18t^2+5t-10,
\]

and hand substitution yields

\[
Q_0(-1)=1-1-8+5+18-5-10=0.
\]

The diagonal resolvent formula, with \(m'(9)=6720\ne0\), gives \((P_9)_{aa}=0\). A positive semidefinite matrix with a zero diagonal entry has its full corresponding row zero. Thus \((P_9)_{aj}=0\) for every \(j\).

In the already checked spectral expansion of \(T\), both the \(P_9\) and \(c\) terms vanish on row \(a\). Therefore every entry in that row is

\[
T_{aj}=\frac{16\varepsilon}{7}y_j+\frac5{35}z_j
=\frac{z_j+16\varepsilon y_j}{7}.
\]

The integrality of \(T\) implies \(z_j+16\varepsilon y_j\equiv0\pmod7\). Since \(16\equiv2\pmod7\), this is

\[
z+2\varepsilon y\equiv0\pmod7.
\]

Here \(\varepsilon\) is the one actual sign of \(y_a\); it is fixed for the entire row. The common norm obstruction excludes the branch again. This second proof does not use the integrality of \(G\).

## Audited scope and artifact identity

Both arguments exclude every actual matrix in the full inherited branch 0. The first uses its common integral normalization and all-odd \(z\); the second uses the full raw cubic row and \(c\)-support, together with the already audited type-22 capacity. Neither replaces the allowed domain by a witness support or replays a previous computational exclusion.

The result concerns branch 0. The other retained branch, source 55 as a whole, and any canonical status update are separate from this audit. The earlier partial results and their witnesses retain their stated scope as records of the weaker conditions then checked.

The following identities were checked during this review:

| File | SHA-256 |
| --- | --- |
| Branch-0 closure note as reviewed | `a0fe6bceacfd9237d07f48b593c10507d7f2dafc2a2ca8156105467279905172` |
| Complete ordinary source-55 record | `04b04cfa810fc93af7b14d213e01babcf6f9411f36e167be079b2d06036c1a28` |
| Frozen original capacity note | `31eb7cb2d6ef9005f13223d8c8791dcd964e5ae02873b8c0e7a4f4df56fc6af5` |
| Frozen original capacity audit | `e85732955904123284f0347ed19fe30977ef819797dc035571e831fb46d34eb6` |
| Frozen extension note | `4e2891ede0f5431acdeef0724aad205770c0ca2dfaff463e40ebb221ef6a7050` |
| Frozen extension audit | `882abbabcb84756f3c29d401aa652a8a91e2b63d2813485d520f55ab9db8c215` |
| Frozen type-322 pair note | `8458450c020d9e1760a0a5c1c555375c2bc68126260cc120856c357cff8ba3b5` |
| Frozen type-322 pair audit | `54a2f61953c30d9e537684619ad6125467f2e06bb215f09e4fe6a90667a8ca8b` |
| Frozen type-22 note | `002108763064026757267667ec7371fac3d328a8493c85225470c22134809088` |
| Frozen type-22 audit | `be74457a0597b5ab06324532f263489a72da3e74ebdbf518aac48bd1ce471788` |

This review adds only this audit file. The closure note, all eight preceding source-55 notes and audits, raw evidence, count tables, canonical output, and summaries are unchanged by this review.
