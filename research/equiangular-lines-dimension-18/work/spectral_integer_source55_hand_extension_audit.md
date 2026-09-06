# Source-55 extension hand audit

**Independent hand review: PASS.** Every actual source-55 Seidel matrix in original rank-one branch 2 satisfies \(n_{322}\le3\), with arbitrary signs of the simple 7-eigenvector. Both displayed count and common-sign witnesses satisfy the full ordinary target, the three simple-eigenvector norms, pairwise orthogonality, and the applicable capacity bounds. Neither complete branch nor the parent spectrum is excluded.

The [extension](spectral_integer_source55_hand_extension.md) was read in full at SHA-256 `4e2891ede0f5431acdeef0724aad205770c0ca2dfaff463e40ebb221ef6a7050`. All mathematical checking in this audit was by hand. Tools only read files, compare their identities, and write this review; no mathematical program, enumeration, count or sign search, LP, or old-certificate replay was run.

## Inherited domain and normalization

The frozen [preceding note](spectral_integer_source55_hand.md) and its [independent capacity audit](spectral_integer_source55_capacity_hand_audit.md) establish the complete remaining domains

\[
\begin{aligned}
I_0&=(0,6,7,22,25,34,59,68,97,102,148,216,263,294),\\
I_2&=(0,6,7,17,25,34,42,53,69,97,113,263,322).
\end{aligned}
\]

These are the original general rank-one joint classes 0 and 2, retained as support cases 1 and 3. Their full-domain identity and raw normalization were checked in the preceding audit and are inherited without repeating the earlier computational certificates. No type is removed from either domain in this extension.

For \(H=S+5I\), the positive spectrum is

\[
12^1,14^2,16^9,18^4,19^1,20^1.
\]

In branch 2, the simple \(S\)-eigenvectors \(z,b,c\) have eigenvalues \(14,7,15\), squared norms \(1995,504,40\), and pairwise zero inner products. A common coordinate switch makes every \(z_i>0\). The full unsigned table gives \((z_i,|b_i|,|c_i|)=(1,6,2)\) precisely on type 322; every other type in \(I_2\) has \(|c_i|\in\{0,1\}\).

## Arbitrary-sign capacity proof

Put \(r=n_{322}\). The \(c\)-norm gives \(40-4r\) light positions and \(\|c\|_1=40-2r\). If \(r>0\), its eigenvector equation at any heavy position implies

\[
30\le\|c\|_1-2=38-2r,
\]

so \(r\le4\). If \(r=4\), the heavy set \(T\) has four positions, with twenty-four light and thirty-one zero positions outside it. Write \(c_h=2\varepsilon_h\) and \(b_h=6s_h\), where both sign vectors are arbitrary initially.

Equality in the heavy row triangle inequality forces

\[
S_{hk}=\varepsilon_h\operatorname{sgn}(c_k)
\quad(k\ne h,\ c_k\ne0).
\]

This implication concerns only supported edges incident to a heavy position. It makes no claim about light-to-light edges. Therefore

\[
H[T]=4I_4+\varepsilon\varepsilon^{\mathsf T},
\qquad
K=H-\tfrac12cc^{\mathsf T}\succeq0,
\qquad
K[T]=4I_4-\varepsilon\varepsilon^{\mathsf T}.
\]

The coefficient \(1/2=20/40\) removes exactly the simple Gram eigenvalue-20 direction. Extend \(\varepsilon\) by zero off \(T\). Its quadratic form under \(K\) is zero, so positive semidefiniteness makes it a full kernel vector. Since \(Kb=12b\), this gives \(\varepsilon^{\mathsf T}s=0\). No common sign of the four \(b_h\) is assumed.

Choose Gram vectors \(v_i\in\mathbb R^{18}\) for \(H\), and let

\[
g=\frac14\sum_{h\in T}s_hv_h,
\qquad
F=\sum_i v_iv_i^{\mathsf T}.
\]

The heavy block gives

\[
\|g\|^2=\frac{4\|s\|^2+(\varepsilon^{\mathsf T}s)^2}{16}=1,
\qquad
\langle g,v_h\rangle=s_h.
\]

At every light position the pairing is zero. At a zero position \(j\), the full kernel equation gives \(\sum_h\varepsilon_hS_{jh}=0\). Thus both four-sign vectors \((\varepsilon_hs_h)_h\) and \((\varepsilon_hS_{jh})_h\) are balanced. The Hamming distance between two balanced four-sign vectors is 0, 2, or 4, so their inner product is 4, 0, or \(-4\). It follows that \(\langle g,v_j\rangle\in\{-1,0,1\}\), and hence

\[
E=\langle g,Fg\rangle=\sum_i\langle g,v_i\rangle^2\in\mathbb Z.
\]

The normalized frame coordinates of \(v_i\) in the three simple directions are \(b_i/\sqrt{42}\), \(z_i/\sqrt{105}\), and \(c_i/\sqrt2\). Their squared contributions to \(g\) are respectively

\[
\frac67,\qquad
\tau=\frac{(\sum_hs_h)^2}{1680}\in\left[0,\frac1{105}\right],
\qquad 0.
\]

Here the first contribution is \((6/\sqrt{42})^2\), while the last vanishes by \(\varepsilon^{\mathsf T}s=0\). Since the \(v_i\) span \(\mathbb R^{18}\), the remaining squared norm \(1/7-\tau\) lies entirely in frame eigenspaces of eigenvalues 14, 16, and 18. In particular there is no unaccounted zero-eigenvalue component. Consequently,

\[
\begin{aligned}
E&\ge12\frac67+19\tau+14\left(\frac17-\tau\right)
 =\frac{86}{7}+5\tau,\\
E&\le12\frac67+19\tau+18\left(\frac17-\tau\right)
 =\frac{90}{7}+\tau.
\end{aligned}
\]

Thus

\[
12<\frac{86}{7}\le E\le\frac{90}{7}+\frac1{105}
=\frac{193}{15}<13,
\]

contradicting the integrality of \(E\). Together with \(r\le4\), this proves \(n_{322}\le3\). The arbitrary-sign kernel and weighted-frame argument also passed a separate independent hand subreview.

## Complete ordinary count check

The nonzero entries of the two witnesses are

\[
\begin{aligned}
&(n_0,n_6,n_7,n_{22},n_{59},n_{68},n_{102})
 =(15,11,3,16,2,1,11) &&\text{in branch }0,\\
&(n_0,n_7,n_{17},n_{42},n_{53},n_{69},n_{113},n_{322})
 =(22,6,14,3,2,3,6,3) &&\text{in branch }2.
\end{aligned}
\]

Every unlisted type in the corresponding complete domain has count zero at this point. Both sums are 59. Every ordinary coefficient vector begins with \((1,1,-8)\), so this checks the first three target entries \((59,59,-472)\). The extension's tail coefficients match the complete raw table checked in the preceding audit. Their weighted sums were checked individually by hand:

| Branch | Coefficient | Weighted sum | Result |
| --- | --- | --- | ---: |
| 0 | Cubic | \(-75-44-12-64-6-3-22\) | -226 |
| 0 | Quadratic | \(270+187+51+304+32+17+143\) | 1004 |
| 0 | Linear | \(75+0+3+16+2-2+22\) | 116 |
| 0 | Constant | \(-150-44-18-160-12-4-44\) | -432 |
| 2 | Cubic | \(-110-24-56-9-6-9-12+0\) | -226 |
| 2 | Quadratic | \(396+102+252+45+32+51+84+42\) | 1004 |
| 2 | Linear | \(110+6+14+9-2-3-6-12\) | 116 |
| 2 | Constant | \(-220-36-98-21-6-21-18-12\) | -432 |

Both witnesses therefore meet all seven ordinary rows, including the full target \((59,59,-472,-226,1004,116,-432)\).

## Norm and common-sign check

For branch 0 use \(y=b/2\), as in the preceding note. The complete unsigned coordinate table gives the following direct norm sums:

\[
\begin{aligned}
\|z\|^2&=375+539+243+784+18+25+11=1995,\\
\|y\|^2&=15+0+3+0+8+1+99=126,\\
\|c\|^2&=16+2+1+11=30.
\end{aligned}
\]

In branch 2 the corresponding sums are

\[
\begin{aligned}
\|z\|^2&=550+486+14+75+18+363+486+3=1995,\\
\|b\|^2&=88+24+14+75+18+27+150+108=504,\\
\|c\|^2&=14+3+2+3+6+12=40.
\end{aligned}
\]

Each four-entry sign row in the extension is a nonnegative integral partition of its type count. For sign counts \((a_{++},a_{+-},a_{-+},a_{--})\), define

\[
\begin{aligned}
\Delta_1&=a_{++}+a_{+-}-a_{-+}-a_{--},\\
\Delta_2&=a_{++}+a_{-+}-a_{+-}-a_{--},\\
\Delta_{12}&=a_{++}+a_{--}-a_{+-}-a_{-+}.
\end{aligned}
\]

The first sign belongs to \(w=y\) in branch 0 and \(w=b\) in branch 2. With \(z>0\), a type's contributions to \((z^{\mathsf T}w,z^{\mathsf T}c,w^{\mathsf T}c)\) are \((z|w|\Delta_1,z|c|\Delta_2,|w||c|\Delta_{12})\). Computing these directly from every sign row gives:

| Branch | Type | \((\Delta_1,\Delta_2,\Delta_{12})\) | Cross-product contributions |
| --- | --- | --- | --- |
| 0 | 0 | \((-5,15,-5)\) | \((-25,0,0)\) |
| 0 | 6 | \((11,11,11)\) | \((0,0,0)\) |
| 0 | 7 | \((3,3,3)\) | \((27,0,0)\) |
| 0 | 22 | \((16,2,2)\) | \((0,14,0)\) |
| 0 | 59 | \((0,0,-2)\) | \((0,0,-4)\) |
| 0 | 68 | \((-1,-1,1)\) | \((-5,-5,1)\) |
| 0 | 102 | \((1,-9,1)\) | \((3,-9,3)\) |
| 2 | 0 | \((-10,22,-10)\) | \((-100,0,0)\) |
| 2 | 7 | \((2,6,2)\) | \((36,0,0)\) |
| 2 | 17 | \((0,-10,4)\) | \((0,-10,4)\) |
| 2 | 42 | \((1,1,-1)\) | \((25,5,-5)\) |
| 2 | 53 | \((0,0,2)\) | \((0,0,6)\) |
| 2 | 69 | \((1,1,-1)\) | \((33,11,-3)\) |
| 2 | 113 | \((0,0,2)\) | \((0,0,10)\) |
| 2 | 322 | \((1,-3,-1)\) | \((6,-6,-12)\) |

Each of the three cross-product columns sums to zero in each branch. This verifies simultaneous pairwise orthogonality with one common sign assignment, rather than separate sign choices for different pairs. Signs attached to zero coordinates have no effect.

The branch-0 counts and four-sign partitions match the original branch-0 group in the saved [core witness](spectral_rank_one_core_remaining_witness.json) exactly, after ordering by ordinary type. The extension's branch-2 point differs from the old group with \(n_{322}=4\); only the new point is being asserted to satisfy the new capacity.

## Audited conclusion and identity

Both displayed points have zero high-type count, so they satisfy the preceding capacity bounds. The new branch-2 point has \(n_{322}=3\), \(n_{69}=3\), and \(n_{113}=6\). In particular, the proof does not turn the preceding conditional restrictions on types 69 and 113 into a global pruning of \(I_2\).

The count, norm, common-orthogonality, and capacity conditions remain feasible over both complete domains. These witnesses make no claim about eigenvector row equations, residual positive semidefiniteness, Gram realizations, or Seidel matrices. Source 55 remains unexcluded by these arguments.

The following complete-file identities were checked while preparing this audit:

| File | SHA-256 |
| --- | --- |
| Extension as reviewed | `4e2891ede0f5431acdeef0724aad205770c0ca2dfaff463e40ebb221ef6a7050` |
| Frozen preceding note | `31eb7cb2d6ef9005f13223d8c8791dcd964e5ae02873b8c0e7a4f4df56fc6af5` |
| Frozen capacity audit | `e85732955904123284f0347ed19fe30977ef819797dc035571e831fb46d34eb6` |
| Saved core witness | `84c4a12d1f822e9f9ebb89a2f54479de531545bd53ec2102c4b33455ae2071e9` |

The six raw-input hashes and earlier completed-domain audit are inherited from the frozen preceding capacity audit. This review adds only this new audit file and changes no earlier evidence.
