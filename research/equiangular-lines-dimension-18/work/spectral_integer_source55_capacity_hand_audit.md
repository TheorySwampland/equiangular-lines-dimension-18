# Source-55 capacity hand audit

**Independent hand review: PASS for the two new necessary bounds**

\[
n_{97}+n_{263}+n_{294}\le2\quad\text{in branch 0},
\qquad
n_{97}+n_{263}\le2\quad\text{in branch 2}.
\]

Here branch numbers are the original `joint_class_index` values in the general rank-one record. The [author's main proof](spectral_integer_source55_hand.md) was read in full. The audit below independently checks the new same-sign high-coordinate exclusions and the four-coordinate frame argument on the full original domains. These conclusions do not exclude either complete branch or the source-55 parent spectrum.

All new mathematical checking was performed by hand. Tool use was limited to reading records, checking file hashes, comparing stored metadata and writing this review. No mathematical program, count search, sign assignment search, LP or prior-certificate replay was run. The source-102, source-80 and other frozen evidence remains unchanged.

## Full original domain

The [ordinary record](spectral_deletion_resume_record/1a94997cdc88ae8f48fb5c4bb67dd579adedc89d4e02c2a5d93cfe1820ecb678.json) is complete, has original source ID 55 and contains all 381 deletion types. Its full target is

\[
(59,59,-472,-226,1004,116,-432).
\]

The [general rank-one record](spectral_rank_one_general.json) has simple-root order \((14,7,15)\), twenty stored joint classes and retained indices \((0,1,2)\). Its [completed independent audit](spectral_rank_one_general_audit.json) records seventeen verified infeasible classes, three rational witnesses and thirty-six omitted zero-trace Cartesian alternatives. These earlier conclusions are inherited without recomputation.

The [projection-support record](spectral_projection_support.json) and [completed audit](spectral_projection_support_audit.json) match the original domains exactly. Support cases 1 and 3 retain original joint classes 0 and 2. Case 2 excludes original joint class 1 because its 15-eigenvector support is forced to be fifteen, below sixteen. The source-55 support audit is `pass` and records `parent_excluded=false`.

The two complete domains audited here are

\[
\begin{aligned}
I_0&=(0,6,7,22,25,34,59,68,97,102,148,216,263,294),\\
I_2&=(0,6,7,17,25,34,42,53,69,97,113,263,322).
\end{aligned}
\]

The displayed domains were joined directly between the rank-one and support records. No coordinate type was removed because it was absent from a saved witness. Every count \(n_t\) denotes actual coordinate positions, including repeated occurrences of one type.

## Independent raw normalization

The characteristic and minimal polynomials are

\[
\begin{aligned}
\chi(x)&=(x+5)^{41}(x-7)(x-9)^2(x-11)^9(x-13)^4(x-14)(x-15),\\
m(x)&=(x+5)(x-7)(x-9)(x-11)(x-13)(x-14)(x-15).
\end{aligned}
\]

Thus \(M=S+5I\) is positive semidefinite of rank eighteen. The raw minimal-polynomial coefficients agree between the factor profile and general rank-one record. Direct hand evaluation of the three derivative products gives

\[
\begin{aligned}
m'(14)&=(19)(7)(5)(3)(1)(-1)=-1995,\\
m'(7)&=(12)(-2)(-4)(-6)(-7)(-8)=-32256,\\
m'(15)&=(20)(8)(6)(4)(2)(1)=7680.
\end{aligned}
\]

Put \(\tau=(x-11)/2\). Every retained ordinary polynomial has the form

\[
Q_t(\tau)=\tau^6+\tau^5-8\tau^4+A_t\tau^3+B_t\tau^2+C_t\tau+D_t,
\qquad
h_t(x)=64Q_t\!\left(\frac{x-11}{2}\right).
\]

The diagonal projector identity gives normalized eigenvectors \(z,b\) for eigenvalues 14 and 7 with

\[
\|z\|^2=1995,\qquad\|b\|^2=504,
\qquad z_i^2=-h_{t(i)}(14),\qquad b_i^2=-Q_{t(i)}(-2).
\]

The following exact scalar formulas were evaluated by hand on every distinct type in \(I_0\cup I_2\):

\[
\begin{aligned}
z_i^2&=1377-216A_t-144B_t-96C_t-64D_t,\\
b_i^2&=96+8A_t-4B_t+2C_t-D_t,\\
Q_t(2)&=-32+8A_t+4B_t+2C_t+D_t.
\end{aligned}
\]

They reproduce all corresponding positive diagonal numerators in the frozen rank-one record. The complete hand-check table is:

| Type | \((A_t,B_t,C_t,D_t)\) | \(z_i\) after switching | \(|b_i|\) | \(Q_t(2)\) |
| --- | --- | --- | --- | --- |
| 0 | \((-5,18,5,-10)\) | 5 | 2 | 0 |
| 6 | \((-4,17,0,-4)\) | 7 | 0 | 0 |
| 7 | \((-4,17,1,-6)\) | 9 | 2 | 0 |
| 17 | \((-4,18,1,-7)\) | 1 | 1 | 3 |
| 22 | \((-4,19,1,-10)\) | 7 | 0 | 4 |
| 25 | \((-3,14,0,0)\) | 3 | 4 | 0 |
| 34 | \((-3,15,0,-4)\) | 11 | 4 | 0 |
| 42 | \((-3,15,3,-7)\) | 5 | 5 | 3 |
| 53 | \((-3,16,-1,-3)\) | 3 | 3 | 3 |
| 59 | \((-3,16,1,-6)\) | 3 | 4 | 4 |
| 68 | \((-3,17,-2,-4)\) | 5 | 2 | 4 |
| 69 | \((-3,17,-1,-7)\) | 11 | 3 | 3 |
| 97 | \((-2,13,1,-6)\) | 15 | 6 | 0 |
| 102 | \((-2,13,2,-4)\) | 1 | 6 | 4 |
| 113 | \((-2,14,-1,-3)\) | 9 | 5 | 3 |
| 148 | \((-2,16,-6,0)\) | 9 | 2 | 4 |
| 216 | \((-1,13,-2,-4)\) | 13 | 6 | 4 |
| 263 | \((0,8,0,0)\) | 15 | 8 | 0 |
| 294 | \((0,12,-6,0)\) | 15 | 6 | 4 |
| 322 | \((0,14,-4,-4)\) | 1 | 6 | 12 |

Because every \(z_i\ne0\), one common coordinate switch makes all \(z_i\) positive. The signs of the actual 7- and 15-eigenvectors remain free in this gauge. Put \(y=b/2\); then \(\|y\|^2=126\) and \(z\perp y\). Every \(y_i\) in \(I_0\) is integral, as the table shows. In branch 2 the 15-eigenvector can be normalized as

\[
\|c\|^2=40,\qquad c_i^2=\frac{Q_{t(i)}(2)}3,
\qquad c\perp z,\quad c\perp b.
\]

This follows from \((P_{15})_{ii}=h_t(15)/7680=Q_t(2)/120\). The table gives \(|c|=1\) exactly on types \(17,42,53,69,113\), \(|c|=2\) only on type 322, and zero elsewhere in \(I_2\).

## Every same-sign high pair

Call a coordinate high when \(z_i=15\). The full tables identify precisely types \(97,263,294\) in \(I_0\), and \(97,263\) in \(I_2\). Their \(|y_i|\) values are respectively \(3,4,3\). Removing the simple 14- and 7-directions gives

\[
R=M-\frac{zz^{\mathsf T}}{105}-\frac{2yy^{\mathsf T}}{21}\succeq0.
\]

For two distinct high coordinates with the same \(y\)-sign, the complete scalar cases are:

| \((|y_i|,|y_j|)\) | \((R_{ii},R_{jj})\) | \(R_{ij}\) | Consequence |
| --- | --- | --- | --- |
| \((4,4)\) | \((4/3,4/3)\) | \(S_{ij}-11/3\le-8/3\) | Violates the squared bound \(16/9\) |
| \((3,4)\) | \((2,4/3)\) | \(S_{ij}-23/7\le-16/7\) | \(256/49>8/3\), impossible |
| \((3,3)\) | \((2,2)\) | \(S_{ij}-3\) | Only \(S_{ij}=1\) is allowed, giving \(R_{ij}=-2\) |

For the last case, let \(y_i=y_j=3\sigma\), with one common sign \(\sigma\). Then

\[
(e_i+e_j)^{\mathsf T}R(e_i+e_j)=0.
\]

Positive semidefiniteness implies the full kernel equation \(R(e_i+e_j)=0\). It is not merely a statement about the two-by-two principal block. For every other coordinate \(k\), this gives

\[
z_k+2\sigma y_k=\frac72(S_{ki}+S_{kj})\in\{-7,0,7\}.
\]

Write \(u=z+2\sigma y=z+\sigma b\). The anchors have \(u_i=u_j=21\), while orthogonality gives

\[
\|u\|^2=1995+4\cdot126=2499.
\]

In branch 0 every \(u_k\) is odd, since \(z_k\) is odd and \(y_k\) is integral throughout the full domain. Thus all fifty-seven non-anchor entries have squared value 49. The required norm would be \(2\cdot441+57\cdot49=3675\), contradicting 2499. This excludes the \((3,3)\) case in branch 0.

## Conditional restrictions in branch 2

In branch 2 a \((3,3)\) high pair must consist of two type-97 positions. The alternatives \(z_k\pm|b_k|\) for every type in the full domain give:

| Type | Two unsigned-sign alternatives for \(u_k\) | Allowed value outside the anchors |
| --- | --- | --- |
| 0 | \(3,7\) | 7 |
| 6 | \(7,7\) | 7 |
| 7 | \(7,11\) | 7 |
| 17 | \(0,2\) | 0 |
| 25 | \(-1,7\) | 7 |
| 34 | \(7,15\) | 7 |
| 42 | \(0,10\) | 0 |
| 53 | \(0,6\) | 0 |
| 69 | \(8,14\) | None |
| 97 | \(9,21\) | None |
| 113 | \(4,14\) | None |
| 263 | \(7,23\) | 7 |
| 322 | \(-5,7\) | 7 |

Every conclusion in this section is conditional on the assumed same-sign pair. The original domain remains \(I_2\).

The remaining squared norm is \(2499-882=1617=33\cdot49\). Hence exactly thirty-three outside positions have value 7 and twenty-four have value zero. Therefore

\[
n_{17}+n_{42}+n_{53}=24,
\qquad n_{69}=n_{113}=0,
\qquad n_{97}=2.
\]

The full norm of \(c\) now gives \(40=24+4n_{322}\), so exactly four actual positions have type 322. Let \(T\) be those four positions. Their forced values are

\[
z_h=1,\qquad b_h=6\sigma,\qquad c_h=2\varepsilon_h
\quad(h\in T),
\qquad \varepsilon_h\in\{\pm1\}.
\]

The sign \(\sigma\) is common to all four positions. There are also twenty-four light positions with \(|c|=1\), and thirty-one positions with \(c=0\).

## Four-position frame contradiction

At a heavy position \(h\in T\), the eigenvector equation satisfies

\[
30=\varepsilon_h(Sc)_h
\le\sum_{k\ne h}|c_k|=24+8-2=30.
\]

Equality fixes \(S_{hk}=\varepsilon_h\operatorname{sgn}(c_k)\) for every other supported position \(k\). This statement concerns edges incident to \(T\); it makes no assertion about edges between two light positions. In particular,

\[
M[T]=4I_4+\varepsilon\varepsilon^{\mathsf T}.
\]

The matrix \(K=M-cc^{\mathsf T}/2\) is positive semidefinite because it removes the simple eigenvalue-20 direction of \(M\). Its \(T\)-block is \(4I_4-\varepsilon\varepsilon^{\mathsf T}\), whose kernel contains \(\varepsilon\). Extending \(\varepsilon\) by zero outside \(T\) therefore gives a full kernel vector of \(K\). Since \(Kz=19z\),

\[
0=\sum_{h\in T}\varepsilon_hz_h=\sum_{h\in T}\varepsilon_h.
\]

Thus the four signs consist of two positive and two negative entries.

Choose Gram vectors \(v_k\in\mathbb R^{18}\) for \(M\), and define

\[
g=\frac14\sum_{h\in T}v_h,
\qquad F=\sum_{k=1}^{59}v_kv_k^{\mathsf T}.
\]

Directly from \(M[T]\) and the balanced signs, \(\|g\|^2=1\) and \(\langle g,v_h\rangle=1\) on \(T\). For a light position, the forced incident edges give \(\langle g,v_k\rangle=0\). For a position with \(c_k=0\), the full kernel equation is

\[
\sum_{h\in T}\varepsilon_hS_{kh}=0.
\]

Each group of two signs has the same sum, belonging to \(\{-2,0,2\}\). Hence the total \(\sum_{h\in T}S_{kh}\) is \(-4,0\) or \(4\), and \(\langle g,v_k\rangle\in\{-1,0,1\}\). It follows that

\[
E=\langle g,Fg\rangle=\sum_{k=1}^{59}\langle g,v_k\rangle^2\in\mathbb Z.
\]

For an \(S\)-eigenvector \(w\) of eigenvalue \(\lambda\), its corresponding unit frame direction has

\[
\left\|\operatorname{proj}_{\lambda+5}g\right\|^2
=\frac{(\lambda+5)\left(\sum_{h\in T}w_h\right)^2}{16\|w\|^2}
\]

when that eigenspace is simple. Applying this to \(z,b,c\) gives frame components of squared norms \(1/105,6/7,0\) at eigenvalues \(19,12,20\), respectively. Since \(g\) lies in the span of the Gram vectors, it has no component in a zero frame eigenspace. Its remaining squared norm is

\[
1-\frac1{105}-\frac67=\frac2{15},
\]

and lies in frame eigenspaces with eigenvalues \(14,16,18\). Thus

\[
12<\frac{37}{3}
=\frac{19}{105}+12\frac67+14\frac2{15}
\le E\le
\frac{19}{105}+12\frac67+18\frac2{15}
=\frac{193}{15}<13.
\]

There is no integer in this interval. The same-sign \((3,3)\) high pair is therefore impossible in branch 2 as well. This four-position Gram and frame implication also passed a separate independent hand subreview under the displayed hypotheses.

## Audited conclusion

All possible pairs of high-coordinate magnitudes with the same \(y\)-sign have been excluded in both branches. Every high coordinate has \(|y|=3\) or 4, so there is at most one such coordinate for each of the two signs. This proves the two stated capacity bounds on actual coordinate counts over the full domains.

The conditional conclusions \(n_{69}=n_{113}=0\), \(n_{97}=2\), and \(n_{322}=4\) were used only inside the contradiction from an assumed same-sign pair. They are not unconditional restrictions on branch 2. This audit makes no further claim about the existence of integer count vectors or the exclusion of source 55.

## Frozen input identity

| Input | SHA-256 |
| --- | --- |
| Ordinary source-55 record | `04b04cfa810fc93af7b14d213e01babcf6f9411f36e167be079b2d06036c1a28` |
| General rank-one record | `81e61946830d3d701c0328512bdc55fa0eae8e313a73f820b21d801e394b2eef` |
| General rank-one independent audit | `0784232fbee6a4dad9382ad1fb031a0ec66aa1231573201a2d78fddcf4d7ac22` |
| Projection-support record | `a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64` |
| Projection-support independent audit | `030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b` |
| Factor profile | `23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff` |

All listed hashes were checked from the full files. The scalar arithmetic and geometric argument above were independently verified by hand; no new numerical audit execution is claimed.
