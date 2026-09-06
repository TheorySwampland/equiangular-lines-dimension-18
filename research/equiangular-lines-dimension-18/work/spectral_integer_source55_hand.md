# Source 55: a hand capacity bound for the high coordinate

**In general source 55, corresponding to integer-spectrum ID 24, at most two coordinates can have magnitude 15 in the normalized simple 14-eigenvector.** On the two remaining rank-one branches this gives

\[
\boxed{n_{97}+n_{263}+n_{294}\leq2\quad\text{in branch }0,}
\qquad
\boxed{n_{97}+n_{263}\leq2\quad\text{in branch }2.}
\]

The proof uses the full inherited deletion-type domains, positive semidefinite projectors, and exact hand arithmetic. It introduces no deletion enumeration, count search, LP, field classification, or mathematical program. These inequalities are new necessary conditions; **source 55 is not excluded here**. In particular, this note does not remove a type merely because its count vanishes in a saved witness.

## Frozen scope

The complete [B26 summary](spectral_exclusion_summary_last_quadratic.md) retains source 55 among fifteen unresolved spectra. Its spectrum is

\[
(-5)^{41},\quad7^1,\quad9^2,\quad11^9,\quad13^4,\quad14^1,\quad15^1.
\]

The [complete ordinary record](spectral_deletion_resume_record/1a94997cdc88ae8f48fb5c4bb67dd579adedc89d4e02c2a5d93cfe1820ecb678.json) has 381 deletion types and the full seven-row target

\[
(59,59,-472,-226,1004,116,-432).
\]

The full minimal polynomial, in descending coefficients, is

\[
(1,-64,1615,-19510,96559,156284,-3404415,9459450).
\]

The [general rank-one record](spectral_rank_one_general.json) orders the simple eigenvalues as \((14,7,15)\). Its [independent audit](spectral_rank_one_general_audit.json) certifies twenty stored joint branches, seventeen Farkas certificates, three rationally feasible branches, and thirty-six zero-trace omitted Cartesian alternatives. The [support record](spectral_projection_support.json) and its [independent audit](spectral_projection_support_audit.json) then give the complete remaining branch map:

| Original support case | Old rank-one joint class | Squareclass tuple at \((14,7,15)\) | Status |
| --- | --- | --- | --- |
| 0 | Ordinary full deck | Not applicable | Ordinary necessary condition feasible |
| 1 | 0 | \((1,1,1)\) | Retained; full domain \(I_0\) below |
| 2 | 1 | \((1,1,2)\) | Already excluded: the 15-eigenvector support is forced to be fifteen, below its necessary minimum sixteen |
| 3 | 2 | \((1,1,3)\) | Retained; full domain \(I_2\) below |

Here

\[
\begin{aligned}
I_0&=\{0,6,7,22,25,34,59,68,97,102,148,216,263,294\},\\
I_2&=\{0,6,7,17,25,34,42,53,69,97,113,263,322\}.
\end{aligned}
\]

The count variable \(n_i\) always denotes the number of actual coordinates having original ordinary deletion index \(i\). All indices in the applicable full domain remain available. The proof below applies to every actual matrix in either domain, independently of any choice of count witness.

The prior [remaining-core investigation](spectral_rank_one_core_remaining.md) already found common integer orthogonality witnesses in both branches and left both open. The present argument uses the additional positive semidefinite residual and actual Gram geometry; it does not reinterpret those earlier witnesses as matrices or rerun their enumeration.

## Normalization

Let \(S\) be a putative matrix with this spectrum, and put \(H=S+5I\succeq0\). Its rank is eighteen. If \(Q_i\) is the stored ordinary deletion polynomial, the full-minimal-polynomial normalization is

\[
h_i(x)=64Q_i((x-11)/2),
\qquad
m'(14)=-1995,\quad m'(7)=-32256,\quad m'(15)=7680.
\]

Write \(D_{\lambda,i}=\operatorname{sgn}(m'(\lambda))h_i(\lambda)\) for the positive rank-one diagonal numerator. The frozen diagonal data give vectors \(z,y\) satisfying

\[
Sz=14z,\qquad Sy=7y,\qquad
\|z\|^2=1995,\quad\|y\|^2=126,\quad z^{\mathsf T}y=0,
\]

with \(z_i^2=D_{14,i}\) and \(y_i^2=D_{7,i}/256\). Switch the matrix so that every coordinate of \(z\) is positive. Every such coordinate in both full domains is an odd integer. All other eigenvectors undergo this same switching.

In branch 0, \(y\) is integral. In branch 2, write \(b=2y\), so \(b\) is integral and \(\|b\|^2=504\). A 15-eigenvector \(c\) can be normalized to have squared norm thirty in branch 0 and forty in branch 2. Its coordinates satisfy \(c_i^2=D_{15,i}/256\) in branch 0 and \(c_i^2=D_{15,i}/192\) in branch 2.

The full unsigned coordinate table for branch 0 is

| Type \(i\) | \(z_i\) | \(|y_i|\) | \(|c_i|\) |
| --- | ---: | ---: | ---: |
| 0 | 5 | 1 | 0 |
| 6 | 7 | 0 | 0 |
| 7 | 9 | 1 | 0 |
| 22 | 7 | 0 | 1 |
| 25 | 3 | 2 | 0 |
| 34 | 11 | 2 | 0 |
| 59 | 3 | 2 | 1 |
| 68 | 5 | 1 | 1 |
| 97 | 15 | 3 | 0 |
| 102 | 1 | 3 | 1 |
| 148 | 9 | 1 | 1 |
| 216 | 13 | 3 | 1 |
| 263 | 15 | 4 | 0 |
| 294 | 15 | 3 | 1 |

The full unsigned coordinate table for branch 2 is

| Type \(i\) | \(z_i\) | \(|b_i|=2|y_i|\) | \(|c_i|\) |
| --- | ---: | ---: | ---: |
| 0 | 5 | 2 | 0 |
| 6 | 7 | 0 | 0 |
| 7 | 9 | 2 | 0 |
| 17 | 1 | 1 | 1 |
| 25 | 3 | 4 | 0 |
| 34 | 11 | 4 | 0 |
| 42 | 5 | 5 | 1 |
| 53 | 3 | 3 | 1 |
| 69 | 11 | 3 | 1 |
| 97 | 15 | 6 | 0 |
| 113 | 9 | 5 | 1 |
| 263 | 15 | 8 | 0 |
| 322 | 1 | 6 | 2 |

Each table retains every allowed type. The signs of \(y,b,c\) are signs of actual common eigenvectors, not independently chosen signs for different inner-product equations.

Removing the two simple directions gives the positive semidefinite matrix

\[
R=H-\frac1{105}zz^{\mathsf T}-\frac2{21}yy^{\mathsf T}\succeq0.
\]

The coefficients are \(19/1995=1/105\) and \(12/126=2/21\), corresponding to the eigenvalues of \(H\) on the 14- and 7-eigendirections of \(S\).

## Same-sign high pair

Call an actual coordinate high when \(z_i=15\). Its \(|y_i|\) is either three or four. Suppose two distinct high coordinates have the same \(y\)-sign.

For a pair with \((|y_i|,|y_j|)=(4,4)\), the residual diagonals are \(4/3\), while

\[
R_{ij}=S_{ij}-\frac{11}{3}\leq-\frac83.
\]

This violates \(|R_{ij}|^2\leq R_{ii}R_{jj}\). For a pair with magnitudes three and four, the diagonals are \(2,4/3\), while \(R_{ij}\leq-16/7\). Again the two-by-two positive semidefinite minor is impossible, since \(256/49>8/3\).

It remains to exclude a pair with

\[
z_i=z_j=15,\qquad y_i=y_j=3\sigma,
\qquad \sigma\in\{\pm1\}.
\]

Here \(R_{ii}=R_{jj}=2\) and \(R_{ij}=S_{ij}-3\). Positive semidefiniteness forces \(S_{ij}=1\), \(R_{ij}=-2\), and therefore

\[
R(e_i+e_j)=0.
\]

For every other coordinate \(k\), the corresponding zero row sum gives

\[
S_{ki}+S_{kj}=\frac27z_k+\frac47\sigma y_k.
\]

Consequently, for \(u=z+2\sigma y\),

\[
u_i=u_j=21,\qquad
u_k\in\{-7,0,7\}\quad(k\ne i,j),
\qquad
\|u\|^2=1995+4\cdot126=2499.
\]

The two branch arguments below exclude this remaining possibility.

## Branch 0

Every \(z_k\) is odd and every \(y_k\) is integral, so every \(u_k=z_k+2\sigma y_k\) is odd. In particular, the fifty-seven non-anchor coordinates cannot have \(u_k=0\). They must all have squared value forty-nine. This would give

\[
\|u\|^2=2\cdot21^2+57\cdot7^2=3675,
\]

contradicting \(\|u\|^2=2499\). No same-sign high pair exists in branch 0.

## Branch 2

Here \(u=z+\sigma b\). Both anchors must be type 97. The full branch-2 table, together with \(u_k\in\{-7,0,7\}\), gives the following conditional restrictions on every other coordinate:

| Type | Permitted value of \(u_k\) under the pair hypothesis |
| --- | ---: |
| 0, 6, 7, 25, 34, 263, 322 | 7 |
| 17, 42, 53 | 0 |
| 69, 113, or a further 97 | None |

These restrictions follow from checking \(z_k\pm|b_k|\) against \(\{-7,0,7\}\). They are conditional consequences of the assumed pair; types 69 and 113 have not been removed from the original branch.

After the two anchor contributions, the remaining squared norm is

\[
2499-2\cdot441=1617=33\cdot49.
\]

Thus exactly thirty-three other coordinates have \(u_k=7\), and exactly twenty-four have \(u_k=0\). In particular,

\[
n_{17}+n_{42}+n_{53}=24,
\qquad n_{69}=n_{113}=0,
\qquad n_{97}=2.
\]

The 15-eigenvector has \(|c|=1\) exactly on types \(17,42,53,69,113\), and \(|c|=2\) only on type 322. Hence its full norm equation becomes

\[
40=\|c\|^2=24+4n_{322},
\]

so \(n_{322}=4\). Write \(T\) for these four actual type-322 coordinates. At each of them, the condition \(u_h=7\) forces

\[
z_h=1,\qquad b_h=6\sigma,\qquad c_h=2\varepsilon_h,
\qquad\varepsilon_h\in\{\pm1\}.
\]

There are twenty-four other coordinates with \(|c|=1\), and thirty-one with \(c=0\). The next argument excludes this forced configuration without choosing or enumerating their signs.

## Integral frame energy

For \(h\in T\), the eigenvector equation \(Sc=15c\) gives

\[
30=\varepsilon_h(Sc)_h
\leq\sum_{k\ne h}|c_k|
=32-2=30.
\]

Equality forces \(S_{hk}=\varepsilon_h\operatorname{sgn}(c_k)\) whenever \(c_k\ne0\) and \(k\ne h\). In particular,

\[
H[T]=4I_4+\varepsilon\varepsilon^{\mathsf T}.
\]

Remove the simple 15-direction:

\[
K=H-\frac12cc^{\mathsf T}\succeq0.
\]

Its principal block on \(T\) is \(4I_4-\varepsilon\varepsilon^{\mathsf T}\), with kernel vector \(\varepsilon\). Therefore the extension of \(\varepsilon\) by zero outside \(T\) lies in the full kernel of \(K\). Since \(c^{\mathsf T}z=0\), one has \(Kz=19z\); pairing with this kernel vector yields

\[
0=\sum_{h\in T}\varepsilon_hz_h
=\sum_{h\in T}\varepsilon_h.
\]

Thus \(\varepsilon\) has two positive and two negative entries.

Choose actual Gram vectors \(v_k\in\mathbb R^{18}\) with \(\langle v_j,v_k\rangle=H_{jk}\), and define

\[
g=\frac14\sum_{h\in T}v_h,
\qquad
F=\sum_{k=1}^{59}v_kv_k^{\mathsf T}.
\]

The principal block just found and \(\sum_h\varepsilon_h=0\) imply \(\|g\|^2=1\) and \(\langle g,v_h\rangle=1\) for each \(h\in T\). For every light coordinate with \(|c_k|=1\), the support-edge equality gives \(S_{kh}=c_k\varepsilon_h\), so \(\langle g,v_k\rangle=0\).

For a coordinate with \(c_k=0\), the full kernel equation for \(K\) gives

\[
\sum_{h\in T}\varepsilon_hS_{kh}=0.
\]

Because \(\varepsilon\) has two signs of each kind and all four \(S_{kh}\) belong to \(\{\pm1\}\), their unweighted sum is \(-4,0\), or \(4\). Hence \(\langle g,v_k\rangle\in\{-1,0,1\}\). It follows that

\[
\langle g,Fg\rangle
=\sum_{k=1}^{59}\langle g,v_k\rangle^2
\quad\text{is an integer.}
\]

The nonzero spectrum of \(F\) is

\[
12^1,\quad14^2,\quad16^9,\quad18^4,\quad19^1,\quad20^1.
\]

Let the simple unit directions corresponding to the 14-, 7-, and 15-eigenvectors of \(S\) be denoted by \(e_{14},e_7,e_{15}\). The Gram realization has coordinate components

\[
\langle v_k,e_{14}\rangle=\frac{z_k}{\sqrt{105}},\qquad
\langle v_k,e_7\rangle=\frac{b_k}{\sqrt{42}},\qquad
\langle v_k,e_{15}\rangle=\frac{c_k}{\sqrt2}.
\]

On the four coordinates of \(T\), all \(z_h=1\) and all \(b_h=6\sigma\), while \(\sum_hc_h=0\). Thus

\[
|\langle g,e_{14}\rangle|^2=\frac1{105},\qquad
|\langle g,e_7\rangle|^2=\frac67,\qquad
\langle g,e_{15}\rangle=0.
\]

The remaining squared norm is \(1-1/105-6/7=2/15\), and lies entirely in the \(F\)-eigenspaces with eigenvalues fourteen, sixteen, and eighteen. Consequently,

\[
\frac{37}{3}
=\frac{19}{105}+12\frac67+14\frac2{15}
\leq\langle g,Fg\rangle
\leq\frac{19}{105}+12\frac67+18\frac2{15}
=\frac{193}{15}.
\]

This entire interval lies strictly between twelve and thirteen, contradicting the integrality of \(\langle g,Fg\rangle\). The assumed same-sign \((3,3)\) high pair cannot occur in branch 2.

## Capacity and boundary

All same-sign high pairs are now excluded: the \((4,4)\) and \((3,4)\) pairs by a two-by-two positive semidefinite minor, and the \((3,3)\) pairs by the preceding branch arguments. Every high coordinate has nonzero \(y\)-coordinate. There can therefore be at most one high coordinate of each sign, proving the two stated count inequalities over the complete domains \(I_0,I_2\).

This strengthens the earlier three-point capacity obtained from the 14-direction alone. It does not prove that the new bound contradicts the complete remaining count systems. No old count table has been filtered or recounted here, and neither remaining branch nor source 55 is declared excluded. Any subsequent computational application to the full count space is a separate scoped task.

## Input identity

The following raw inputs are bound by the frozen B26 input manifest; their bytes were checked by file hashing during this hand investigation.

| Input | SHA-256 |
| --- | --- |
| Ordinary source-55 record linked above | `04b04cfa810fc93af7b14d213e01babcf6f9411f36e167be079b2d06036c1a28` |
| [General rank-one record](spectral_rank_one_general.json) | `81e61946830d3d701c0328512bdc55fa0eae8e313a73f820b21d801e394b2eef` |
| [General rank-one audit](spectral_rank_one_general_audit.json) | `0784232fbee6a4dad9382ad1fb031a0ec66aa1231573201a2d78fddcf4d7ac22` |
| [Projection support](spectral_projection_support.json) | `a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64` |
| [Projection support audit](spectral_projection_support_audit.json) | `030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b` |

The current [B26 summary JSON](spectral_exclusion_summary_last_quadratic.json) has SHA-256 `d5bd2dca05d671608ce7e7983419a16c25a232bc516a4be1e782d1fb788b50e3`. The branch tables can also be read from the earlier [remaining-core data](spectral_rank_one_core_remaining.json); the normalization above ties the present proof directly to the raw rank-one diagonals and ordinary source record. This note changes none of these inputs or any canonical summary.
