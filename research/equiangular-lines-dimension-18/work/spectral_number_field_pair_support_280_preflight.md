# Source-280 pair support preflight

The full count equations previously recorded for source 280 force \(n_{742}=2\), whereas a residual positive semidefinite projector sum permits at most one coordinate of that type. The normalization and contradiction pass an independent hand review. A new exact numerical certificate for the forced count and frozen sole-leaf coverage has not yet been run in this preflight, so this note records the prospective exclusion and its bounded verification plan rather than a completed new parent audit.

No new mathematical program, LP, count enumeration or sign-assignment enumeration was run for this note. Read-only JSON extraction was used to inspect the frozen source-280 records. All source-256 and other B24 artifacts remain unchanged.

## Exact source and complete leaf

The frozen [frame extension](spectral_number_field_projection_frame_extension.json) retains one complete source-280 leaf, identified by norm class 7 and number-field class 0. Its inherited projection identity is branch 2, support case 6, family `rank_one`, original projection joint class 5. The [frame-extension audit](spectral_number_field_projection_frame_extension_audit.json) verifies complete feasible-class coverage and the binding to the original rational rank-one branch.

The relevant frozen digests are:

| Input | SHA-256 |
| --- | --- |
| Frame extension output | `0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7` |
| Frame extension audit | `e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802` |
| Rational rank-one output | `669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e` |
| Rational rank-one audit | `3c956ae78b189783dba84ca8109ce67d5e0f3718d0e7308eeaf5f606faa8080a` |
| Source-280 ordinary record | `66b9c5e19f945713ab5e8d15560690d195daae5d8d61b16f1c8d89d6a44257cf` |

The last file is [the complete 998-type deletion record](spectral_deletion_resume_record/835ec3731919449f597b38952dd7aad11f8e4aeafd0f55513b1acf0b4b279d21.json). These are the recorded frozen digests; this read-only theoretical preflight does not claim a new hash audit.

The [factor profile](spectral_resultant_squareclass_profile.json) records

\[
\begin{aligned}
q(x)&=x^3-38x^2+463x-1786,\\
m(x)&=(x+5)(x-9)(x-11)(x-15)q(x),\\
\chi(x)&=(x+5)^{41}(x-11)^{13}(x-9)(x-15)q(x).
\end{aligned}
\]

The only repeated eigenvalues are \(-5\) and \(11\), with multiplicities 41 and 13. Eigenvalues 9 and 15 are both simple. The old rank-one record orders them as \((9,15)\), while the factor profile lists the linear factors in the opposite order. Every join must therefore use the eigenvalue itself. The chosen square classes in the rank-one order are \((2,1)\).

## Complete count matrix

The full allowed type order is

\[
I=(0,13,21,24,36,249,393,711,742,874,933).
\]

Write

\[
Q_t(y)=y^6-y^5-10y^4+A_ty^3+B_ty^2+C_ty+D_t.
\]

The certified cubic square roots satisfy \(h_t(\theta)=h_0(\theta)\beta_t^2\), where \(h_t(x)=64Q_t((x-11)/2)\) and \(q(\theta)=0\). Let \(v_t\) be eight times the coefficient vector of \(\beta_t\). The complete ordinary columns and square roots are:

| Type | \((A_t,B_t,C_t,D_t)\) | \(v_t\) |
| --- | --- | --- |
| 0 | \((6,27,-5,-18)\) | \((8,0,0)\) |
| 13 | \((7,26,-9,-18)\) | \((98,-21,1)\) |
| 21 | \((7,28,-9,-22)\) | \((204,-42,2)\) |
| 24 | \((8,20,-4,-8)\) | \((300,-50,2)\) |
| 36 | \((8,22,-10,-8)\) | \((8,0,0)\) |
| 249 | \((9,23,-14,-12)\) | \((204,-42,2)\) |
| 393 | \((10,18,-10,-8)\) | \((406,-71,3)\) |
| 711 | \((11,19,-12,-12)\) | \((512,-92,4)\) |
| 742 | \((12,12,-10,0)\) | \((2,-13,1)\) |
| 874 | \((12,18,-20,0)\) | \((310,-63,3)\) |
| 933 | \((13,14,-17,-2)\) | \((512,-92,4)\) |

With \(w=h_0(\theta)/m'(\theta)\), the frozen trace form and inverse are

\[
T=\frac1{6470}
\begin{pmatrix}
503&6543&86333\\
6543&86333&1149603\\
86333&1149603&15398533
\end{pmatrix},
\]

\[
T^{-1}=\frac1{32}
\begin{pmatrix}
1207804&-232446&10582\\
-232446&45143&-2067\\
10582&-2067&95
\end{pmatrix}.
\]

The complete 13-by-11 count system is specified by all seven ordinary rows

\[
\sum_tn_t(1,-1,-10,A_t,B_t,C_t,D_t)
=(59,-59,-590,444,1500,-540,-1040)
\]

and the six upper-triangular entries of

\[
\sum_tn_tv_tv_t^{\mathsf T}=64T^{-1}.
\]

The frozen implementation's frame row scales, applied to products of the unscaled coefficient vectors, are \((16,32,32,64,64,64)\) in upper-triangular order \((00,01,02,11,12,22)\). Its frame target is \((603902,-232446,10582,90286,-4134,190)\). These are the same equations with different row denominators.

The existing [cross-factor preflight](spectral_number_field_cross_factor_preflight.md) records rank 7 and affine dimension 4 for this full system. With \((t,u,v,w)=(n_{249},n_{711},n_{874},n_{933})\), it gives

\[
\begin{aligned}
n_0&=8+t-u+2v,&n_{13}&=14+2u+3v+2w,\\
n_{21}&=26-t-u-3v-w,&n_{24}&=-5+u+w,\\
n_{36}&=4-t-3v-w,&n_{393}&=10-2u-2w,\\
n_{742}&=2.
\end{aligned}
\]

Purely algebraically, nonnegativity of \(n_{24}\) and \(n_{393}\) forces \(u+w=5\), so both those counts vanish. The entire nonnegative count space then has

\[
t,v,w\ge0,\qquad t+3v+w\le4,\qquad u=5-w,
\]

with

\[
\begin{aligned}
n_0&=3+t+w+2v,&n_{13}&=24+3v,\\
n_{21}&=21-t-3v,&n_{24}&=n_{393}=0,\\
n_{36}&=4-t-3v-w,&n_{742}&=2.
\end{aligned}
\]

No count vector has been enumerated. In particular, the occurrence of type 742 is an equality-space consequence, independent of the other free parameters and of the stored witness.

## Two rational eigenspace signs

In the order \(I\), the magnitude vectors normalized by their common factors are

\[
\begin{aligned}
A&=(0,1,0,0,2,2,1,0,1,3,2),&&\text{eigenvalue }9,\\
B&=(0,1,0,0,1,1,1,0,1,0,1),&&\text{eigenvalue }15.
\end{aligned}
\]

Indeed, the old rank-one positive diagonal data are \(128A_t^2\) at 9 and \(256B_t^2\) at 15, while their positive traces are 5376 and 7680. The latter trace is \(-m'(15)\); using the signed derivative without the corresponding signed diagonal would be incorrect.

After the cubic coordinate signs have been switched away, write

\[
a_i=\sigma_iA_{t(i)},\qquad
b_i=\tau_iB_{t(i)},\qquad
\sigma_i,\tau_i\in\{-1,1\}.
\]

The two signs are independent unknowns at every coordinate, including distinct coordinates of the same type. Their projector formulas are

\[
P_9=\frac{aa^{\mathsf T}}{42},\qquad
P_{15}=\frac{bb^{\mathsf T}}{30}.
\]

The ordinary count equations imply \(a^{\mathsf T}a=42\) and \(b^{\mathsf T}b=30\). Orthogonality also requires

\[
\sum_i a_i\beta_{t(i)}=0\quad\text{in }K,
\qquad
\sum_i b_i\beta_{t(i)}=0\quad\text{in }K,
\qquad
\sum_i a_ib_i=0.
\]

These are separate conditions. Treating the two sign-sum vectors independently and omitting their mutual orthogonality would give only a relaxation.

One faithful aggregate description uses joint sign counts \(n_t^{\sigma,\tau}\). Let

\[
z_t^{9}=\sum_{\sigma,\tau}\sigma n_t^{\sigma,\tau},\qquad
z_t^{15}=\sum_{\sigma,\tau}\tau n_t^{\sigma,\tau},\qquad
z_t^{9,15}=\sum_{\sigma,\tau}\sigma\tau n_t^{\sigma,\tau}.
\]

Then the two cubic orthogonality conditions are \(\sum_tA_tz_t^9v_t=0\) and \(\sum_tB_tz_t^{15}v_t=0\), and mutual orthogonality is \(\sum_tA_tB_tz_t^{9,15}=0\). Joint feasibility requires

\[
n_t^{\sigma,\tau}
=\frac{n_t+\sigma z_t^9+\tau z_t^{15}+\sigma\tau z_t^{9,15}}4
\in\mathbb Z_{\ge0}.
\]

Signs on a zero magnitude are irrelevant and may be chosen arbitrarily. This description preserves that freedom; no joint sign counts have been searched here.

## Residual projector and pair test

Define the exact cubic kernel

\[
G_{ij}=g_{t(i),t(j)}
=\operatorname{Tr}_{K/\mathbb Q}
\bigl((\theta+5)w\beta_{t(i)}\beta_{t(j)}\bigr).
\]

The residual identity is

\[
\boxed{S+5I=G+\frac13aa^{\mathsf T}
+\frac23bb^{\mathsf T}+16P_{11}.}
\]

The remaining projector \(P_{11}\) has rank 13 and diagonal

\[
c_t=-\frac{Q_t(0)}{80},
\]

because \(q(11)=40\) and \(m'(11)=16\cdot2\cdot(-4)\cdot40=-5120\). Its zero rows occur precisely at types 742 and 874. In the complete order \(I\),

\[
c=(9/40,9/40,11/40,1/10,1/10,3/20,1/10,3/20,0,0,1/40),
\]

and

\[
(g_{tt})_{t\in I}
=(7/5,2/5,3/5,17/5,7/5,3/5,12/5,13/5,4,2,13/5).
\]

The diagonal formula is \(g_{tt}=5-A_t^2/3-2B_t^2/3-16c_t\). The full kernel can be reconstructed from the three-dimensional weighted trace form

\[
T_5=\frac15
\begin{pmatrix}
7&92&1222\\
92&1222&16342\\
1222&16342&219522
\end{pmatrix},
\qquad
g_{tu}=\frac1{64}v_t^{\mathsf T}T_5v_u.
\]

The displayed \(T_5\) follows by the cubic recurrence from the frozen moments. If \(\mu_k=\operatorname{Tr}(w\theta^k)\), then \((T_5)_{ab}=\mu_{a+b+1}+5\mu_{a+b}\) and \(\mu_5=38\mu_4-463\mu_3+1786\mu_2=207068803/6470\). This hand reconstruction is to be checked independently in the numerical diagnostic.

For a pair of types \(t,u\), let \(r=\sigma_i\sigma_j\), \(z=\tau_i\tau_j\), and \(s=S_{ij}\). The necessary two-by-two projector condition is

\[
\left(s-g_{tu}-\frac{rA_tA_u}{3}
-\frac{2zB_tB_u}{3}\right)^2
\le256c_tc_u.
\]

There are at most eight local choices \((s,r,z)\in\{-1,1\}^3\), fewer effective choices when a magnitude vanishes. These are possible pair products, not independent assignable signs on all edges. A later global realization would also need the sign-product consistency and orthogonality conditions above.

If either type is 742 or 874, the right side is zero, so the pair test becomes an exact equality. This avoids constructing any fictitious off-diagonal kernel for the repeated 11-eigenspace.

## Type-742 contradiction

The ordinary type is

\[
Q_{742}(y)=y^6-y^5-10y^4+12y^3+12y^2-10y.
\]

Its endpoint values are \(Q_{742}(0)=0\), \(Q_{742}(-1)=2\), and \(Q_{742}(2)=-4\). Together with \(m'(9)=5376\), \(m'(15)=-7680\), these give

\[
(P_{11})_{ii}=0,\qquad(P_9)_{ii}=1/42,
\qquad(P_{15})_{ii}=1/30,
\qquad g_{742,742}=4.
\]

For two distinct coordinates of this type, the residual 11-projector entry vanishes, while the two independent rational signs give

\[
S_{ij}=4+\frac{r}{3}+\frac{2z}{3}
\in\{3,11/3,13/3,5\}.
\]

No value is \(\pm1\). Equivalently, without assigning either rational sign, the positive semidefinite matrix

\[
R=14P_9+20P_{15}+16P_{11}=S+5I-G
\]

would have a two-by-two principal block with both diagonals equal to 1 and off-diagonal entry \(-3\) or \(-5\). Its determinant is negative in either case. Thus \(n_{742}\le1\).

The recorded full count-space equality \(n_{742}=2\) contradicts this capacity. There is also a compact certificate using only the six frame rows. If \(\beta=u+v\theta+w\theta^2\), define

\[
f(u,v,w)=\frac12(v+21w)(-u-11v-125w).
\]

On the complete 11-type list, \(f\) is 1 at type 742 and 0 at every other type. One way to verify this by hand is to put \(\ell=v+21w\) and \(k=-u-12v-146w\). The value of \(\ell\) is zero except at types 24, 393, 711, 742 and 933; it is \(-1\) at the first, second, third and fifth of those types and \(+1\) at 742. On all five types, \(k=1\), and \(f=\ell(\ell+k)/2\).

In the frozen scaled frame-row order \((00,01,02,11,12,22)\), the integer multiplier

\[
\boxed{(0,-2,-42,-11,-356,-2625)}
\]

evaluates each type column as \(128f\), and its target value is

\[
-2(-232446)-42(10582)-11(90286)-356(-4134)-2625(190)=256.
\]

Thus the frame identity alone gives \(128n_{742}=256\). This certificate was derived in the independent hand review; it is not a numerical row-reduction result of this preflight.

The contradiction is independent of all four original affine parameters, the two rational-eigenspace sign choices, and the choice of cubic square-root signs. After a separate exact certificate check of the forced equality and complete leaf coverage, it will exclude the parent without an LP or global sign search.

## Bounded diagnostic plan

A single standard-library exact-rational diagnostic can be limited to two process CPU seconds including imports and output, with a 1.5-second computation deadline reserving time for output. It should preserve an explicit incomplete result if the computation deadline is reached.

1. Bind the frozen extension, its audit, the ordinary record, and the rational rank-one records by hash. Verify the sole leaf's full inherited identity, joining roots 9 and 15 by eigenvalue.
2. Reconstruct the full 13-by-11 ordinary/frame matrix, verify the complete four-parameter affine parametrization, and verify the explicit six-row integer multiplier certifying \(n_{742}=2\). Preserve every allowed type and row; a new RREF solve is unnecessary for the short contradiction.
3. Reconstruct \(h_t\), \(m'\), both rational magnitudes and norms, all projector diagonals, and the cubic trace forms. Check all 11 certified square-root identities and the displayed \(T_5\).
4. Reconstruct all 66 unordered kernel entries, including the diagonal, and record all at most eight local \((s,r,z)\) tests per pair. The maximum is 528 fixed local tests. These do not constitute a global sign-assignment search and cannot be treated as independent edge choices.
5. Record the type-742 residual two-by-two certificate and stop. No LP, count-vector enumeration, global sign search or residual-graph classification is needed for the prospective closure.

The numerical result should receive a separate independent audit before the full-source exclusion is recorded as complete. The current independent hand review confirms the spectrum, root ordering, derivative signs, type-742 normalization, and the logical contradiction conditional on the complete exact forced-count certificate.
