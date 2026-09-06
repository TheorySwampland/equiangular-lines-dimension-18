# Source 263 theory audit

Lacia independently checked the new source-263 closure by hand. The count-affine subaudit independently checked all row substitutions and the rank argument. No mathematical program, linear program, graph search, sign enumeration, or count enumeration was executed for this audit. Only frozen records were read and this new note was written.

The new deductions pass, conditional on the exact source/projector interface stated below. Reconstructing that interface from the original minimal polynomial, deletion polynomial, and projector formula belongs to the separately proposed numerical verification; it is not represented as completed here. The frozen B25 audit supplies the prior complete-scope coverage and the exclusions of the other incoming leaves. Those old mathematical certificates were not replayed.

## Frozen input

The frozen input is:

| File | SHA-256 |
|---|---|
| `spectral_quadratic_field_tail_frame.json` | `dff060bbba4c485afddcce068c680e92086a032353f71dccf5d8383fb845f564` |
| `spectral_quadratic_field_tail_profile.json` | `c5a196d02319da6c2e9576309e21a54192300c41c36d7789b76a8c94330fa949` |
| `spectral_quadratic_field_tail_audit.json` | `359f53a87e060a49d745f321d8b7edda756d6928b0640b0c52e5aee3ce2ca229` |

The frame and profile identify source 263, inherited branch 4, support case 5, family `rank_one`, projection joint class 11, field-class vector `[0]`, and joint leaf 0. Its complete allowed type order is

\[
I=(0,1,32,57,75,83,148,229,363,605,696,755,926,1099).
\]

The counts in that order are \((a,b,c,d,e,f,g,h,i,j,k,l,m,n)\). The frozen frame records this as the only rationally feasible incoming leaf for source 263. The frozen audit records source-263 profile and frame audit passes, all 319 incoming joint leaves verified, and this fourteen-type retained union. The closure below treats the whole allowed set, rather than the support of its fractional witness.

## Count system

The full frozen eight-row system is \(Rx=t\), with

\[
\begin{aligned}
R_0&=(1,1,1,1,1,1,1,1,1,1,1,1,1,1),\\
R_1&=(0,0,0,0,0,0,0,0,0,0,0,0,0,0),\\
R_2&=-10R_0,\\
R_3&=(0,1,1,2,2,2,3,3,4,5,5,6,7,9),\\
R_4&=(27,23,27,23,23,24,18,22,18,17,20,12,12,12),\\
R_5&=(0,2,-3,-7,-2,-7,1,-6,-3,-7,-16,0,-6,-12),\\
R_6&=(-12,-8,-16,0,-8,-4,-4,-4,-4,0,0,0,-4,0),\\
R_7&=(5,-2,-5,-1,16,-18,-2,-31,16,-31,20,-4,-5,50),\\
t&=(59,0,-590,78,1508,-152,-768,0)^{\mathsf T}.
\end{aligned}
\]

The complete affine solution has free coordinates \((d,f,g,i,j,k,l,m)\) and

\[
\begin{aligned}
h&=2-d-f-j-k,\\
b&=1+3d+2f+6k-g-3l,\\
e&=29-14d-9f-5g-6i-5j-29k+3l-15m,\\
n&=-3+3d+2f+g+i+j+6k-l+3m,\\
c&=40-d-f-g-i-j-4k-4m,\\
a&=-10+9d+6f+5g+5i+5j+21k+15m.
\end{aligned}
\]

Direct substitution, checked by hand in every free coordinate, gives:

| Row | Constant after substitution | Coefficient vector in the eight free coordinates |
|---|---:|---|
| \(R_0\) | \(59\) | \(0^8\) |
| \(R_3\) | \(78\) | \(0^8\) |
| \(R_4\) | \(1508\) | \(0^8\) |
| \(R_5\) | \(-152\) | \(0^8\) |
| \(R_6\) | \(-768\) | \(0^8\) |
| \(R_7\) | \(0\) | \(0^8\) |

Completeness follows directly from the original rows. The two row multipliers

\[
\lambda=\frac1{82}(-136,0,0,6,8,-3,25/4,-1),
\qquad
\mu=(48,0,0,-4,-2,-1,-1/2,0)
\]

give, in all fourteen columns,

\[
\lambda R=(0,0,0,1,0,1,0,1,0,1,1,0,0,0),
\qquad \lambda t=2,
\]

\[
\mu R=(0,0,1,1,0,1,1,0,1,1,4,0,4,0),
\qquad \mu t=40.
\]

The respective target calculations are

\[
\frac{-8024+468+12064+456-4800}{82}=2,
\qquad
2832-312-3016+152+384=40.
\]

These equations recover \(h\) and \(c\) from the free coordinates. Once they are fixed, the coefficient matrix of \((a,b,e,n)\) in rows \(R_0,R_3,R_5,R_6\) is

\[
\begin{pmatrix}
1&1&1&1\\
0&1&2&9\\
0&2&-2&-12\\
-12&-8&-8&0
\end{pmatrix}.
\]

Adding twelve times the first row to the last reduces its determinant to

\[
\det\begin{pmatrix}1&2&9\\2&-2&-12\\4&4&12\end{pmatrix}
=24-144+144=24\ne0.
\]

Thus the six dependent counts are uniquely recovered. The full row rank is at least six, and is at most six because \(R_1=0\) and \(R_2=-10R_0\). This proves rank six and the complete eight-dimensional affine description without any additional projector normalization assumption.

## Projector interface and sign freedom

The source interface is a hypothetical Seidel matrix \(S\) of order 59 with

\[
G=S+5I=12P_7+16P_{11}+18P_{13}+20P_{15}+C\succeq0.
\]

Here \(P_7,P_{15}\) have rank one, \(P_{11}\) has rank 12, and \(P_{13}\) has rank two. The two latter projectors remain arbitrary projectors of those ranks. The quadratic spectral contribution \(C\) comes from \(q(X)=X^2-25X+146\). After the one common vertex switching allowed by the frozen quadratic field class, write

\[
b_\theta=\frac{13-\theta}{5},\qquad
\beta_i=x_i+y_i b_\theta,
\qquad
B=\frac15\begin{pmatrix}2&1\\1&1\end{pmatrix},
\qquad C_{uv}=r_iBr_j^{\mathsf T},
\]

where vertex \(u\) has type \(i\), vertex \(v\) has type \(j\), and \(r_i=(x_i,y_i)\). The complete data are:

| Type | \(r_i\) | \(a_{7,i}\) |
|---:|---|---:|
| 0 | \((1,0)\) | 0 |
| 1 | \((0,1)\) | 2 |
| 32 | \((1,-2)\) | 1 |
| 57 | \((1,2)\) | 1 |
| 75 | \((2,-1)\) | 2 |
| 83 | \((0,3)\) | 1 |
| 148 | \((0,1)\) | 3 |
| 229 | \((1,-4)\) | 2 |
| 363 | \((2,-1)\) | 3 |
| 605 | \((1,-4)\) | 3 |
| 696 | \((2,1)\) | 2 |
| 755 | \((2,-3)\) | 4 |
| 926 | \((1,-2)\) | 4 |
| 1099 | \((4,-3)\) | 4 |

The conversion of every \(r_i\) to \(\beta_i\) agrees by hand with the ascending coefficients in the frozen leaf. The rank-one diagonal interface is

\[
(P_7)_{uu}=\frac{a_{7,i}^2}{120},\qquad
12(P_7)_{uv}=\frac{a_{7,i}a_{7,j}}{10}\sigma_u\sigma_v,
\qquad \sigma_u\in\{\pm1\}.
\]

Each vertex retains its own \(P_7\) sign. The \(P_{15}\) signs are independently arbitrary. No additional switching is used to normalize either rational rank-one projector.

The two critical weighted diagonal rows are:

| Type | \(C_{uu}\) | \(12(P_7)_{uu}\) | \(16(P_{11})_{uu}\) | \(18(P_{13})_{uu}\) | \(20(P_{15})_{uu}\) |
|---:|---:|---:|---:|---:|---:|
| 32 | \(2/5\) | \(1/10\) | \(4\) | \(0\) | \(1/2\) |
| 1099 | \(17/5\) | \(8/5\) | \(0\) | \(0\) | \(0\) |

Both rows sum to 5. The displayed \(C\) and \(P_7\) entries follow directly from \(r_i,B,a_{7,i}\). The remaining rational projector entries are part of the numerical interface awaiting reconstruction.

The matrix \(B\) is positive definite, with determinant \(1/25\). Orthogonality of the quadratic contribution to \(P_7\) therefore implies the two rational-coordinate identities

\[
\sum_u a_{7,i(u)}\sigma_u x_{i(u)}=0,
\qquad
\sum_u a_{7,i(u)}\sigma_u y_{i(u)}=0.
\]

Indeed, if \(R_*\) has rows \(r_{i(u)}\) and \(p_u=a_{7,i(u)}\sigma_u\), then \(p^{\mathsf T}Cp=0\) and \(C=R_*BR_*^{\mathsf T}\) give \(R_*^{\mathsf T}p=0\). This argument leaves all vertex signs free until an actual pair constraint forces them.

## Type 1099 is absent

A zero diagonal in a positive semidefinite matrix forces its entire corresponding row and column to vanish. Consequently a type-1099 vertex has no \(P_{11},P_{13},P_{15}\) contribution in any pair. Two distinct type-1099 vertices would have

\[
S_{uv}=\frac{17}{5}\pm\frac85\in\{5,9/5\},
\]

contrary to \(S_{uv}\in\{\pm1\}\). Thus \(n\le1\).

Suppose \(n=1\), and let \(\varepsilon\) be the \(P_7\) sign of that vertex. Since

\[
B(4,-3)^{\mathsf T}=(1,1/5)^{\mathsf T},
\]

the complete cross table is:

| Other type | \(C_{u,1099}\) | \(S_{u,1099}\) if \(\sigma_u=\varepsilon\) | \(S_{u,1099}\) if \(\sigma_u=-\varepsilon\) | Consequence |
|---:|---:|---:|---:|---|
| 0 | \(1\) | \(1\) | \(1\) | No sign restriction |
| 1 | \(1/5\) | \(1\) | \(-3/5\) | Same sign |
| 32 | \(3/5\) | \(1\) | \(1/5\) | Same sign |
| 57 | \(7/5\) | \(9/5\) | \(1\) | Opposite sign |
| 75 | \(9/5\) | \(13/5\) | \(1\) | Opposite sign |
| 83 | \(3/5\) | \(1\) | \(1/5\) | Same sign |
| 148 | \(1/5\) | \(7/5\) | \(-1\) | Opposite sign |
| 229 | \(1/5\) | \(1\) | \(-3/5\) | Same sign |
| 363 | \(9/5\) | \(3\) | \(3/5\) | Absent |
| 605 | \(1/5\) | \(7/5\) | \(-1\) | Opposite sign |
| 696 | \(11/5\) | \(3\) | \(7/5\) | Absent |
| 755 | \(7/5\) | \(3\) | \(-1/5\) | Absent |
| 926 | \(3/5\) | \(11/5\) | \(-1\) | Opposite sign |
| 1099 | \(17/5\) | \(5\) | \(9/5\) | No second vertex |

Every entry uses \(S_{u,1099}=C_{u,1099}+(2a_{7,i}/5)\varepsilon\sigma_u\). Therefore \(i=k=l=0\), while all existing vertices of each other nonzero-\(P_7\) type have the indicated sign.

The first quadratic/\(P_7\) orthogonality coordinate, divided by \(\varepsilon\), becomes

\[
c-d-4e+2h-3j-4m+16=0.
\]

The constant 16 is the contribution of the single type-1099 vertex. Substituting the complete affine formulas with \(i=k=l=0\) gives

\[
52d+33f+19g+14j+52m=56.
\]

The count equation \(n=1\) gives

\[
3d+2f+g+j+3m=4.
\]

Subtracting fourteen times the latter equation from the former yields

\[
5(2d+f+g+2m)=0.
\]

Nonnegativity forces \(d=f=g=m=0\); then \(j=4\) and \(h=2-j=-2\), a contradiction. Hence \(n=0\).

## Remaining count split

Setting \(n=0\) in the affine system gives

\[
l=-3+3d+2f+g+i+j+6k+3m,
\]

and then

\[
b=10-6d-4f-4g-3i-3j-12k-9m\ge0.
\]

All counts are nonnegative integers, so \(k=0\) and \(m\le1\). This is an analytic consequence of the complete system, with no enumeration of count vectors.

If \(m=0\), set \(M=d+f+g+i+j\). Every coefficient in the subtracted expression for \(b\) is at least three, hence \(3M\le10\), so \(M\le3\). Therefore

\[
c=40-M\ge37.
\]

On the \(c\) vertices of type 32, the principal submatrix of \(C\) is \((2/5)J_c\), of rank one. The \(P_{13}\) restriction is zero by its zero diagonal. The other three contributions have ranks at most \(1,12,1\), respectively. Thus the principal matrix \(G_c\) is positive semidefinite of rank at most 15, regardless of the repeated-eigenspace projectors and both rank-one sign choices. Its diagonal entries are 5 and its off-diagonal entries are \(\pm1\), so

\[
\operatorname{tr}G_c=5c,
\qquad
\operatorname{tr}(G_c^2)=25c+c(c-1)=c(c+24).
\]

The Cauchy inequality on its nonzero eigenvalues gives

\[
25c^2\le15c(c+24).
\]

Since \(c>0\), this is \(c\le36\), contradicting \(c\ge37\).

If \(m=1\), the inequality for \(b\) is

\[
6d+4f+4g+3i+3j\le1.
\]

It forces \(d=f=g=i=j=0\). The complete affine formulas then give exactly

\[
(a,b,c,d,e,f,g,h,i,j,k,l,m,n)
=(5,1,36,0,14,0,0,2,0,0,0,0,1,0).
\]

For each occupied type \(t\), let \(z_t\) be the sum of its independently chosen \(P_7\) vertex signs. In count-variable notation, the two quadratic/\(P_7\) orthogonality coordinates are

\[
z_c+4z_e+2z_h+4z_m=0,
\]

\[
2z_b-2z_c-2z_e-8z_h-8z_m=0.
\]

Twice the first equation plus the second, divided by two, gives

\[
z_b+3z_e-2z_h=0.
\]

But \(z_b\equiv b=1\pmod2\), while \(z_e\equiv e=14\equiv0\pmod2\) and \(z_h\equiv h=2\equiv0\pmod2\). The displayed left side is odd. This is a contradiction for every vertex-sign assignment.

## Audit conclusion

The whole fourteen-type incoming leaf is impossible under the stated source/projector interface: type 1099 is first excluded, and both values \(m=0,1\) remaining under the complete affine count system lead to contradictions. Together with the frozen complete B25 coverage and prior leaf exclusions, this closes source 263 once the stated interface has received its separate exact numerical reconstruction check.

No new graph, sign, or count search is needed. The only outstanding verification is the proposed finite exact reconstruction of the original polynomial/projector interface and the displayed fixed identities, subject to its separate readiness and execution authorization.
