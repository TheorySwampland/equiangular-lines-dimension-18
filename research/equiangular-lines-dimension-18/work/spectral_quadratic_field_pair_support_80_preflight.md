# Source-80 projector capacity preflight

The complete retained source-80 leaf forces five coordinates among types 117, 190 and 379. The projector constraints below allow at most four. Every scalar identity and every step of the capacity argument has passed separate independent hand review, and the sole producer and independent numerical audit both pass. Together with the frozen complete incoming coverage, this excludes the source-80 parent spectrum. This exclusion belongs to B27. The frozen B25 and B26 records remain unchanged; the [closure record](spectral_quadratic_field_pair_support_80_preflight_closure.md) gives the exact execution evidence.

## Complete scope

The frozen [B25 tail frame](spectral_quadratic_field_tail_frame.json), [profile](spectral_quadratic_field_tail_profile.json) and [complete independent audit](spectral_quadratic_field_tail_audit.json) cover 281 source-80 field leaves in four inherited branches of sizes 71, 85, 54 and 71. Exactly one leaf is retained; the other 280 have audited infeasible status. There are no support-rejected branches at this stage. Earlier classification, omission and projection/deletion completeness remain bound to that completed incoming audit.

The retained leaf has inherited branch 2, support case 3, family `rank_one`, original projection joint class 2 in [spectral_rank_one_odd.json](spectral_rank_one_odd.json), joint leaf index 0 and field-class list \([0]\). Its complete type order is

\[
I=(0,7,13,117,123,190,205,379).
\]

All eight columns are retained, including the three zero coordinates in the saved integer witness. No argument below restricts the domain to that witness.

| Frozen input | SHA-256 |
| --- | --- |
| Tail frame | `dff060bbba4c485afddcce068c680e92086a032353f71dccf5d8383fb845f564` |
| Tail profile | `c5a196d02319da6c2e9576309e21a54192300c41c36d7789b76a8c94330fa949` |
| Tail independent audit | `359f53a87e060a49d745f321d8b7edda756d6928b0640b0c52e5aee3ce2ca229` |
| Source-80 ordinary record | `51669dacf88166b31a99332361569e3bc556fff327ceeb017b78044daa2e2ae4` |
| Original rank-one record | `669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e` |
| Factor profile | `23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff` |

The [ordinary source record](spectral_deletion_resume_record/b14ffe92efaa6c27ff7df2c67fc38c10c0d545c6781100a665345ffa87e86d95.json) contains all 409 ordinary deletion types.

## Full count certificate

The actual characteristic and minimal polynomials are

\[
\begin{aligned}
q(x)&=x^2-25x+142,\\
\chi(x)&=(x+5)^{41}(x-7)(x-11)^{11}(x-13)^4q(x),\\
m(x)&=(x+5)(x-7)(x-11)(x-13)q(x).
\end{aligned}
\]

Thus \(\deg m=6\), and the reduced deletion polynomial is

\[
h_t(x)=32Q_t\!\left(\frac{x-11}{2}\right).
\]

The six ordinary count entries are the descending coefficients of the degree-five polynomial \(Q_t\). The seventh entry is twice the field norm. In the full allowed order, the columns are:

| Type | Ordinary column | Scaled norm |
| --- | --- | --- |
| 0 | \((1,2,-7,-15,1,6)\) | 2 |
| 7 | \((1,2,-7,-15,4,12)\) | \(-4\) |
| 13 | \((1,2,-7,-14,0,6)\) | 3 |
| 117 | \((1,2,-7,-12,4,0)\) | 32 |
| 123 | \((1,2,-7,-12,4,6)\) | \(-19\) |
| 190 | \((1,2,-7,-11,6,6)\) | 27 |
| 205 | \((1,2,-7,-11,9,6)\) | \(-42\) |
| 379 | \((1,2,-7,-6,4,0)\) | 14 |

Write the resulting necessary count equations as \(An=b\), with

\[
b=(59,118,-413,-838,168,528,0)^{\mathsf T}.
\]

All occurrence counts \(n_t\) are nonnegative integers. The exact integer row multiplier

\[
\lambda=(45,0,0,3,4,-1,1)
\]

satisfies

\[
\lambda A=(0,0,0,57,0,57,0,57),
\qquad
\lambda b=45(59)+3(-838)+4(168)-528=285.
\]

Therefore, putting \(d=n_{117}\), \(f=n_{190}\) and \(h=n_{379}\), every count vector in the complete leaf satisfies

\[
\boxed{d+f+h=5.}
\]

For completeness, the full rational equality space has rank 5 and dimension 3. With \(g=n_{205}\), it is

\[
n=(6-2d-g+2h,\;29+d+h,\;15+d+2g-2h,\;d,\;4-2g-h,\;5-d-h,\;g,\;h).
\]

Independent substitution checks the constant and all three directions in all seven rows. Completeness follows by elementary row elimination: the displayed multiplier fixes \(f\); the ordinary constant row minus six times the total row fixes \(n_7=29+d+h\); evaluation at \(y=-2\) gives \(n_{13}+n_{123}+f+4h=24\); the \(y^2\) row plus fifteen times the total row gives \(n_{13}+3d+3n_{123}+4f+4g+9h=47\). These determine \(n_{123},n_{13}\), and then the total row determines \(n_0\).

## Projector identity

For a hypothetical Seidel matrix \(S\), write \(P_7,P_{11},P_{13}\) for its orthogonal spectral projectors at the indicated rational eigenvalues. The only simple rational eigenvalue is 7; the eigenspaces at 11 and 13 have dimensions 11 and 4.

The complete-minimal-polynomial derivatives are

\[
m'(7)=4608,\qquad m'(11)=1536,\qquad m'(13)=-3024.
\]

The diagonal resolvent identity \((P_\lambda)_{ii}=h_{t(i)}(\lambda)/m'(\lambda)\) gives, in the full type order \(I\),

\[
\begin{aligned}
\operatorname{diag}P_7&=(0,0,1/24,0,1/24,1/24,0,1/6),\\
\operatorname{diag}P_{11}&=(1/8,1/4,1/8,0,1/8,1/8,1/8,0),\\
\operatorname{diag}P_{13}&=\frac1{63}(8,2,8,8,4,2,0,4).
\end{aligned}
\]

Because \(P_7\) has rank one, it can be written

\[
P_7=\frac1{24}uu^{\mathsf T},
\qquad
u_i=\varepsilon_i\alpha_{t(i)},
\qquad
\alpha=(0,0,1,0,1,1,0,2),
\]

where the signs \(\varepsilon_i\in\{\pm1\}\) of nonzero coordinates remain free.

Let \(q(\theta)=0\). The frozen square roots \(\beta_t=a_t+b_t\theta\), in order \(I\), have coefficient vectors

\[
(a_t,b_t)=(1,0),\;(-9,1),\;(-4,1/2),\;(-7,1),\;(-14,3/2),\;(-12,3/2),\;(-19,2),\;(-17,2).
\]

They satisfy \(h_t(\theta)=\beta_t^2h_0(\theta)\), where

\[
h_0(\theta)=-203+13\theta,\qquad
m'(\theta)=-33489+3639\theta.
\]

One coordinate switch fixes the signs of both conjugate \(q\)-eigenvectors together. To see this, take a nonzero eigenvector over \(K=\mathbb Q(\theta)\). Relative to any nonzero coordinate, its squared coordinate ratios are \(h_t(\theta)/h_s(\theta)=(\beta_t/\beta_s)^2\). Thus the ratios equal \(\pm\beta_t/\beta_s\) in \(K\). A real diagonal switch by those rational signs makes its coordinates proportional to \(\beta_{t(i)}\), and conjugation gives the same switch for the other root. This works even if type 0 does not occur, since any actual nonzero coordinate can serve as the normalization coordinate. The free signs in \(u\) are retained after this switch.

In these switched coordinates, the weighted quadratic projector has entries

\[
G_{ij}=G_{t(i),t(j)}
=\operatorname{Tr}_{K/\mathbb Q}\!\left(w(\theta)\beta_{t(i)}\beta_{t(j)}\right),
\qquad
w(\theta)=\frac{(\theta+5)h_0(\theta)}{m'(\theta)}.
\]

Direct field division and trace give

\[
w(\theta)=\frac{605-37\theta}{399},\qquad
\operatorname{Tr}(w)=\frac57,\quad
\operatorname{Tr}(w\theta)=\frac{44}7,\quad
\operatorname{Tr}(w\theta^2)=\frac{390}7.
\]

Consequently the entire type kernel is

\[
\boxed{
G_{t,s}=\frac17
\begin{pmatrix}a_t&b_t\end{pmatrix}
\begin{pmatrix}5&44\\44&390\end{pmatrix}
\begin{pmatrix}a_s\\b_s\end{pmatrix}.
}
\]

This calculation uses the raw resolvent data and does not use a count witness. Its complete diagonal is

\[
(5/7,\;3/7,\;3/14,\;19/7,\;19/14,\;27/14,\;3,\;13/7).
\]

Spectral decomposition now gives the exact identity

\[
\boxed{S+5I=G+\frac12uu^{\mathsf T}+16P_{11}+18P_{13}.}
\]

The projectors \(P_{11}\) and \(P_{13}\) remain full positive semidefinite projectors throughout the proof. Their zero diagonal entries imply zero rows and columns.

## Three global capacities

First consider the \(d\) coordinates of type 117. Both \(P_7\) and \(P_{11}\) vanish on these rows, while \(G_{117,117}=19/7\). A pair with Seidel entry \(-1\) would have weighted \(P_{13}\) entry \(-26/7\), whose magnitude exceeds its diagonal \(16/7\). Hence every distinct pair has Seidel entry \(+1\), and the principal block is

\[
18P_{13}[117]=4I_d-\frac{12}{7}J_d\succeq0.
\]

Its all-ones quadratic form gives \(d\le7/3\), so

\[
d\le2.
\]

For type 190, restrict to any one of its two \(P_7\)-sign classes, of size \(k\). Here \(G_{190,190}=27/14\) and \(u_i u_j/2=1/2\), so the residual \(16P_{11}+18P_{13}\) has diagonal \(18/7\). A Seidel entry \(-1\) would give residual \(-24/7\), which is impossible by Cauchy--Schwarz. Therefore its block is

\[
(16P_{11}+18P_{13})[190,\varepsilon]=4I_k-\frac{10}{7}J_k\succeq0.
\]

Thus \(k\le14/5\), so each sign class has at most two coordinates and

\[
f\le4.
\]

For type 379, \(P_{11}\) vanishes, \(G_{379,379}=13/7\), and the weighted \(P_{13}\) diagonal is \(8/7\). Two coordinates with the same \(P_7\) sign would have \(G_{ij}+u_i u_j/2=27/7\), so either Seidel sign would give a residual of magnitude at least \(20/7\), exceeding \(8/7\). There is at most one coordinate in each sign class, hence

\[
h\le2.
\]

## Coexistence of types 379 and 190

The kernel gives \(G_{379,190}=12/7\). Since the type-379 row of \(P_{11}\) vanishes, the pair equation is

\[
S_{ij}=\frac{12}{7}+\varepsilon_i\varepsilon_j+18(P_{13})_{ij}.
\]

The squared bound on the last term is

\[
18^2\frac4{63}\frac2{63}=\frac{32}{49}.
\]

If the two \(P_7\) signs agree, the first two terms sum to \(19/7\), and even the closer Seidel value \(+1\) has squared residual \(144/49>32/49\). If they disagree, the sum is \(5/7\); only the Seidel value \(+1\) passes the bound. Therefore every such pair has opposite \(P_7\) signs.

If \(h,f>0\), all type-379 coordinates must share one sign and all type-190 coordinates must share the opposite sign. The global sign-class capacities just proved then give

\[
h\le1,\qquad f\le2.
\]

## Coexistence of types 117 and 190

Here \(G_{117,190}=15/7\), and both the \(P_7\) and \(P_{11}\) entries vanish because their type-117 rows vanish. Cauchy--Schwarz gives

\[
\left|18(P_{13})_{ij}\right|
\le18\sqrt{\frac8{63}\frac2{63}}=\frac87.
\]

Only the Seidel value \(+1\) is possible; it gives equality at the negative endpoint,

\[
(P_{13})_{ij}=-\frac4{63}.
\]

Represent \(P_{13}\) as a Gram matrix with row vectors \(v_i\). Equality in Cauchy--Schwarz implies

\[
v_j=-\frac12v_i
\]

for every type-117/type-190 pair. If both types occur, all type-117 vectors coincide. Two distinct type-117 coordinates would instead have inner product \(-6/63\), whereas their common squared norm is \(8/63\). Thus

\[
d,f>0\quad\Longrightarrow\quad d\le1.
\]

Under the same coexistence assumption, all type-190 \(P_{13}\)-vectors also coincide, so their pairwise \(P_{13}\) entries equal \(2/63\). For two type-190 coordinates the remaining equation becomes

\[
16(P_{11})_{ij}=S_{ij}-\frac52-\frac12\varepsilon_i\varepsilon_j.
\]

The weighted \(P_{11}\) diagonal is 2. If \(S_{ij}=-1\), the right side is \(-4\) or \(-3\), both impossible. Hence every pair has Seidel entry \(+1\), and the whole type-190 block is

\[
16P_{11}[190]
=4I_f-\frac32J_f-\frac12\varepsilon\varepsilon^{\mathsf T}\succeq0.
\]

Its all-ones quadratic form satisfies

\[
0\le4f-\frac32f^2-\frac12\left(\sum_i\varepsilon_i\right)^2.
\]

This is negative for every integer \(f\ge3\). Therefore

\[
d,f>0\quad\Longrightarrow\quad d\le1,\qquad f\le2.
\]

## Contradiction on the whole domain

The preceding bounds cover every possible pattern of occurrence:

* If \(f=0\), then \(d+f+h\le2+0+2=4\).
* If \(f,h>0\), then \(d\le1\), \(f\le2\), \(h\le1\), so \(d+f+h\le4\).
* If \(f>0\) and \(d=h=0\), then \(d+f+h=f\le4\).
* If \(d,f>0\) and \(h=0\), then \(d+f+h\le1+2+0=3\).

Thus every realization would satisfy \(d+f+h\le4\), contradicting the complete count certificate \(d+f+h=5\). This excludes every Seidel realization in the entire retained leaf, including all eight types regardless of their occurrence in the saved integer witness. The completed independent numerical audit verifies this contradiction. Together with the frozen incoming coverage, it completes the source-80 parent-spectrum exclusion within the inherited spectral/deletion framework.

## Raw polynomial check and execution status

The independent hand review also reconstructs the ordinary source directly. For \(y=(x-11)/2\), put \(q_Y=y^2-3y/2-3\) and \(K=y(y+8)(y+2)(y-1)\). Then the raw polynomial has the fixed product

\[
F(y)=2y^{10}(y+2)(y-1)^4q_Y(y),
\]

whose eight leading coefficients are \((2,-7,-4,34,-26,-23,36,-12)\), followed by ten zeros. The ordinary target is independently given by

\[
T(y)=(57y^3+187y^2+40y-176)q_Y(y)+K(y)q_Y'(y),
\]

with descending coefficients \((59,118,-413,-838,168,528)\). For an ordinary type \(Q_t=y^5+2y^4-7y^3+ay^2+by+c\), reduction gives

\[
h_t(\theta)=(-2739-168a-176b+32c)+(357+24a+16b)\theta.
\]

Every retained raw residue, frozen square identity and norm, every displayed rational-projector diagonal, the field division and trace, all eight count-multiplier products and its target, the full affine solution, and each capacity/saturation step have been independently checked by hand. The initial preflight used read-only metadata access and manual mathematics. After complete static review and explicit launch authorization, the producer and independent checker were each executed exactly once and both exited 0.

The [producer JSON](spectral_quadratic_field_pair_support_80_preflight.json), SHA-256 `b80ac2cca7ccc04266e04597cdff0d8a3758c4788c403368ce75872169df3c0d`, records both producer completion flags as true. The [independent audit JSON](spectral_quadratic_field_pair_support_80_preflight_audit.json), SHA-256 `b3d514b57fa217a1d25ec8dcb941cc2d2d26eb018f10fc497115829455521015`, records `audit_complete=true`, `assessment_complete=true`, `parent_excluded=true` and no failure. The independent arithmetic core was frozen before the producer ran, and its reviewer never read, imported or replayed the producer implementation. After the producer run, only its data comparator and output-hash binding were added before a separate complete static review and audit launch authorization.

The final producer and auditor process-CPU checkpoints were 0.165315 and 0.225823 seconds, respectively, including imports, JSON writing and output hashing. Their sum is 0.391138 seconds; final completion-line printing, interpreter teardown and launcher overhead are outside these checkpoints. Each process had a 1.5-second working deadline and a two-second total CPU limit through output. Actual `time -p` records, commands and the final audit details appear in the closure record and the two frozen run logs. No LP, full type-pair scan, count-vector enumeration, global sign assignment search, new field-square classification, factorization or prior-certificate replay was performed.
