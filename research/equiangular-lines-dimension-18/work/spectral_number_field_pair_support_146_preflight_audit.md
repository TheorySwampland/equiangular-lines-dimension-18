# Source 146 pair-support theory audit

The symbolic arguments below establish necessary conditions for the complete source-146 norm-3 leaf, conditional on the stated inherited count equations and scalar projector identities. They force \(u=n_{101}=0\), initially give \(n_{132}\le1\) and \(n_{110}\le3\), and then exclude the case \(n_{132}=1\) by cross-factor orthogonality. The remaining countspace has \(u=w=0\), \(1\le t\le2\), and \(4-t\le v\le3\), with integer parameters. These arguments do not exclude the whole leaf or source 146.

This is an independent pure-theory review. The [cross-factor preflight](spectral_number_field_cross_factor_preflight.md), [pair-support producer](spectral_number_field_pair_support_146_preflight.py), and resulting [production record](spectral_number_field_pair_support_146_preflight.json) were read, but no mathematical program was executed by this reviewer. There was no LP, integer-count enumeration, sign-assignment search, or graph search. The producer's reported frozen JSON SHA-256 is `add454d71456650c192b4935311dda9cee30d5e089ca679132df58a98c552b31`. Independent numerical verification of the scalar kernel inputs was pending when this note was finalized; its completion and file binding must be assessed from the separate numerical audit. The production record's `source146_excluded` flag remains false.

## Scope and count input

Only source 146, norm joint class 3, number-field class 0, original support case 2, and original projection class 1 are considered. The complete allowed type order is

\[
I=(0,2,3,10,12,16,25,29,44,101,110,132).
\]

The inherited full ordinary-plus-frame equality system has parameters

\[
(t,u,v,w)=(n_{29},n_{101},n_{110},n_{132})
\]

and remaining coordinates

\[
\begin{aligned}
n_0&=20+u+2v+2w,& n_2&=10+t-v+w,\\
n_3&=2-t-w,& n_{10}&=4-u,\\
n_{12}&=-4+t+u+v+2w,& n_{16}&=16-t-u-2v-2w,\\
n_{25}&=10-t-v-3w,& n_{44}&=1-u.
\end{aligned}
\]

All counts are nonnegative integers. In particular,

\[
t,w\ge0,\qquad t+w\le2,\qquad u\in\{0,1\},\qquad n_{10}\ge3.
\]

Before any new projection argument, the count equations also imply

\[
\max(0,4-t-u-2w)\le v
\le\min\left(\left\lfloor\frac{16-t-u-2w}{2}\right\rfloor,10-t-3w\right).
\]

The omitted bound from \(n_2\ge0\) is redundant here: the displayed upper bound from \(n_{16}\ge0\) gives

\[
n_2\ge2+2w+\left\lceil\frac{3t+u}{2}\right\rceil\ge2.
\]

Writing \(s=t+w\) and \(x=n_{12}\) gives \(n_0=28-2s-u+2x\ge23\). Thus types 0, 2, and 10 already have unavoidable distinct-coordinate selfpairs throughout this countspace.

## Projector input and sign convention

Let \(S\) be a hypothetical Seidel matrix for this leaf. The supplied characteristic factorization is

\[
\chi_S(X)=(X+5)^{41}(X-7)(X-11)^8(X-13)^6q(X),
\qquad q(X)=X^3-32X^2+329X-1094.
\]

Write \(E_7,E_{11},E_{13}\) for the rational spectral projectors. Their ranks are 1, 8, and 6. If \(C\) denotes the weighted cubic projector contribution, then

\[
S+5I=12E_7+16E_{11}+18E_{13}+C.
\]

Use the single coordinate switch supplied by the cubic frame so that \(C_{xy}=c_{ij}\) when vertices \(x,y\) have types \(i,j\). The rational 7-eigenvector still has individual vertex signs \(\sigma_x\in\{\pm1\}\), which may differ within a type. In the allowed order, its normalized amplitudes are

\[
a=(0,1,0,0,0,1,1,1,0,1,2,2),
\qquad
(E_7)_{xy}=\frac{\sigma_x\sigma_y a_i a_j}{36}.
\]

The inherited square class 2 and amplitude normalization do not determine the individual signs. A type label must not be used as a single rational-eigenvector sign.

For distinct vertices, put \(s_{xy}=S_{xy}\in\{\pm1\}\) and keep the split variable raw:

\[
\delta_{xy}:=(E_{11})_{xy},\qquad
16\delta_{xy}+18(E_{13})_{xy}
=s_{xy}-c_{ij}-\frac{\sigma_x\sigma_y a_i a_j}{3}.
\]

The two projector entries obey their separate positive-semidefinite constraints. The right-hand side is an entry of the positive-semidefinite matrix

\[
F:=16E_{11}+18E_{13};
\]

it is not an entry of either unscaled projector in general. Its diagonal at type \(i\) is

\[
D_i=5-c_{ii}-\frac{a_i^2}{3}.
\]

The first scalar projector inputs are:

| Type \(i\) | \(a_i\) | \((E_{11})_{ii}\) | \((E_{13})_{ii}\) | \(c_{ii}\) | \(D_i\) |
| --- | --- | --- | --- | --- | --- |
| 10 | 0 | \(3/16\) | 0 | 2 | 3 |
| 101 | 1 | \(1/16\) | Not needed | Not needed | Not needed |
| 110 | 2 | 0 | \(22/189\) | \(11/7\) | \(44/21\) |
| 132 | 2 | 0 | \(4/189\) | \(23/7\) | \(8/21\) |

In addition, \(c_{10,101}=2\), and the complete type-10 row is

\[
(c_{10,i})_{i\in I}=(0,1,1,2,1,0,1,0,1,2,1,1).
\]

A zero projector diagonal forces its entire row to vanish, by a two-by-two principal minor. Therefore the type-10 calculations below legitimately use \(16E_{11}\) alone: both its \(E_7\) and \(E_{13}\) rows vanish.

## Absence of type 101

Realize \(16E_{11}\) as a Gram matrix, and denote its coordinate vectors by \(p_x\). Each type-10 vector has squared norm 3. For two distinct type-10 vertices,

\[
\langle p_x,p_y\rangle=s_{xy}-2\in\{-3,-1\}.
\]

An inner product of \(-3\) saturates Cauchy and gives \(p_y=-p_x\). A third type-10 vector would have strictly negative inner product with both, which is impossible because those two inner products sum to zero. Since \(n_{10}\ge3\), all distinct type-10 inner products must be \(-1\); equivalently, their Seidel signs are all \(+1\).

Suppose \(u=1\). There are exactly three type-10 vertices and one type-101 vertex. The latter has squared norm 1 in this Gram matrix. Every type-10/type-101 inner product again belongs to \(\{-3,-1\}\), because \(c_{10,101}=2\). Its absolute value cannot exceed \(\sqrt3\), so it must be \(-1\). The resulting principal block is

\[
B=
\begin{pmatrix}
3&-1&-1&-1\\
-1&3&-1&-1\\
-1&-1&3&-1\\
-1&-1&-1&1
\end{pmatrix}.
\]

For \(h=(1,1,1,3)^{\mathsf T}\),

\[
h^{\mathsf T}Bh=3-18+9=-6,
\]

contradicting positive semidefiniteness. Consequently,

\[
u=0,\qquad n_{101}=0,\qquad n_{10}=4,\qquad n_{44}=1.
\]

This excludes one parameter case, not the complete norm-3 leaf.

## Type-10 simplex

The four type-10 vectors have Gram block \(4I_4-J_4\), which has rank 3 and annihilates the all-ones vector. Thus their vector sum is zero. For every outside vertex \(y\) of type \(j\),

\[
0=\sum_{x:\,t(x)=10}\langle p_x,p_y\rangle
=\sum_{x:\,t(x)=10}S_{xy}-4c_{10,j}.
\]

The supplied type-10 row therefore forces the following:

* Every edge from type 10 to any present vertex of type 2, 3, 12, 25, 44, 110, or 132 has Seidel sign \(+1\).
* Each vertex of type 0, 16, or 29 has exactly two \(+1\) and two \(-1\) Seidel entries against the four type-10 vertices.
* Type 101 is absent, so the value \(c_{10,101}=2\) creates no outside column in this case.

For a balanced column \(b\in\{\pm1\}^4\) with \(\mathbf1^{\mathsf T}b=0\), its squared component in the simplex span is

\[
b^{\mathsf T}(4I_4-J_4)^+b=\tfrac14b^{\mathsf T}b=1.
\]

Thus a vertex of type 0, 16, or 29 has residual squared norm \(16(E_{11})_{jj}-1\) after projecting away that span. The residual \(E_{11}\) space has dimension at most 5. This does not assign balanced columns to vertices.

For completeness, define individual sign sums \(z_i=\sum_{x:\,t(x)=i}\sigma_x\), so \(|z_i|\le n_i\) and \(z_i\equiv n_i\pmod2\). Summing the rational 7-eigenvector equation over the four type-10 rows yields the necessary relation

\[
z_2+z_{25}+2z_{110}+2z_{132}=0.
\]

Its immediate parity condition is automatic because \(n_2+n_{25}=20-2(v+w)\). No sign assignment has been constructed or searched.

## Capacity of type 132

For two distinct type-132 vertices, put \(\tau=\sigma_x\sigma_y\). Their \(F\)-entry is

\[
s_{xy}-\frac{23}{7}-\frac{4\tau}{3}
\in\frac1{21}\{-118,-76,-62,-20\}.
\]

Both diagonal entries equal \(8/21\). Every displayed off-diagonal has absolute value greater than \(8/21\), so every possible two-by-two principal block fails positive semidefiniteness. Hence

\[
w=n_{132}\le1.
\]

## Capacity of type 110

At type 110, the diagonal of \(F\) is \(44/21\). For equal individual signs, the off-diagonal is

\[
s_{xy}-\frac{11}{7}-\frac43
\in\frac1{21}\{-82,-40\}.
\]

The value \(-82/21\) violates the two-by-two Cauchy bound, so every equal-sign pair has entry \(-40/21\). A group of \(m\) such vertices has all-ones quadratic value

\[
\frac{m\bigl(44-40(m-1)\bigr)}{21}.
\]

This is negative for \(m\ge3\), so each individual-sign class contains at most two type-110 vertices. The initial consequence is \(n_{110}\le4\).

To rule out four, suppose there are two vertices of each individual sign, as the preceding bound requires. Realize the positive-semidefinite matrix \(21F\) as a Gram matrix. Let \(U\) and \(V\) be the vector sums in the two sign classes. Each sum has squared norm

\[
\|U\|^2=\|V\|^2=44+44-80=8.
\]

For an opposite-sign pair, the corresponding \(21F\)-entry is

\[
21\left(s_{xy}-\frac{11}{7}+\frac43\right)\in\{16,-26\}.
\]

If \(k\) of the four cross-pairs have the latter value, then

\[
\langle U,V\rangle=64-42k,\qquad k\in\mathbb Z.
\]

Cauchy requires \(|64-42k|\le8\). This is impossible: \(64-42k\equiv22\pmod{42}\), whose least possible absolute value is 20. Equivalently, the bound would require \(56\le42k\le72\), an interval containing no integer multiple of 42. This uses the aggregate inner product, without searching assignments of the four cross-pair signs. Therefore

\[
v=n_{110}\le3.
\]

The proof uses the positive-semidefinite sum \(F\), and does not assume that its entries can be assigned independently to \(E_{11}\) or \(E_{13}\).

## Count consequence of the capacity

Combining the two capacities with \(u=0\) and nonnegativity gives

\[
t\ge0,\qquad 0\le w\le1,\qquad t+w\le2,\qquad
0\le v\le3,\qquad t+v+2w\ge4.
\]

All variables are integers. Since \(t+2w\le3\), the last inequality forces \(v\ge1\). The choice \(t+w=0\) would require \(v\ge4\), so

\[
1\le v\le3,\qquad 1\le s:=t+w\le2.
\]

Put \(q=v+w\). Then \(q\le4\), while \(n_{12}=q+s-4\ge0\) and \(s\le2\) give \(q\ge2\). Thus \(n_0\in\{24,26,28\}\) and \(8\le n_2\le11\). For type 16,

\[
16-t-2v-2w\ge10-t-2w\ge7,
\]

whereas \(v\ge4-t-2w\) gives \(n_{16}\le8+t+2w\le11\). Similarly, \(t+3w\le4\) gives \(3\le n_{25}\le6\), using \(n_{25}+n_{12}=6-w\) for the upper bound. Finally, \(n_{12}=-4+v+t+2w\le2\). These preliminary bounds will be strengthened after the following parameter-case exclusion.

## Positive type-132 case

Assume \(w=1\), and let \(y\) be the unique type-132 vertex. The additional supplied pair entry is \(c_{132,110}=13/7\). For a type-110 vertex \(x\), its \(F\)-entry against \(y\), multiplied by 21, is

\[
21s_{xy}-39-28\sigma_x\sigma_y\in\{-88,-46,-32,10\}.
\]

Its square must not exceed \(44\cdot8=352\), so only the value 10 is allowed. It requires \(s_{xy}=+1\) and \(\sigma_x=-\sigma_y\). Thus all type-110 vertices have the same individual sign. If there were two, their vector sum in the Gram representation of \(21F\) would have squared norm 8, as in the preceding capacity argument. Its inner product with the type-132 vector would be 20, whereas that vector also has squared norm 8. Cauchy would require \(20\le8\), a contradiction. Hence \(v\le1\).

The earlier count bound gives \(v\ge1\), so \(v=1\). Now \(n_{12}=t-1\ge0\) and \(t+w\le2\) force \(t=1\). Therefore \(w=1\) fixes the full parameter and count vectors to

\[
(t,u,v,w)=(1,0,1,1),
\qquad
n=(24,11,0,4,0,11,5,1,1,0,1,1)
\]

in the complete allowed order. This is an algebraic consequence, not an enumeration of parameter tuples.

Two further pair inputs are

\[
c_{132,25}=\frac{11}{7},\qquad c_{132,29}=-\frac{17}{7},
\qquad
18(E_{13})_{25,25}=18(E_{13})_{29,29}=\frac{32}{21}.
\]

The type-132 \(E_{11}\) row is zero, so these cross-pairs use \(18E_{13}\) alone. Its type-132 diagonal is \(8/21\), and the cross-pair Cauchy bound is \(16/21\).

For a type-25 vertex, the possible cross-entry numerators are

\[
21s_{xy}-33-14\sigma_x\sigma_y\in\{-68,-40,-26,2\}.
\]

Only 2 has absolute value at most 16. Thus every type-25 vertex has \(s_{xy}=+1\) and \(\sigma_x=-\sigma_y\).

For the unique type-29 vertex, the possible numerators are

\[
21s_{xy}+51-14\sigma_x\sigma_y\in\{16,44,58,86\}.
\]

Only 16 is allowed, requiring \(s_{xy}=-1\) and \(\sigma_x=\sigma_y\). The positive Cauchy bound is saturated. In a Gram representation of \(18E_{13}\), the type-29 vector is twice the type-132 vector, since their squared norms are respectively \(32/21\) and \(8/21\), and their inner product is \(16/21\).

## Orthogonality obstruction to the positive case

Let \(\theta\) denote the cubic field generator. The required cubic coefficients, read from the production record as scalar input, are

\[
\begin{aligned}
\beta_2&=\frac{51}{2}-\frac{21}{4}\theta+\frac14\theta^2,&
\beta_{16}&=\frac{71}{2}-\frac{25}{4}\theta+\frac14\theta^2,\\
\beta_{25}&=\beta_2+2,& \beta_{29}&=\beta_{16}-2,\\
\beta_{110}&=\theta-9,& \beta_{132}&=\theta-7.
\end{aligned}
\]

The rational 7-eigenvector is orthogonal to each cubic eigenspace. Under the common cubic coordinate switch and with the individual sign sums defined above, this gives

\[
z_2\beta_2+z_{16}\beta_{16}+z_{25}\beta_{25}+z_{29}\beta_{29}
+2z_{110}\beta_{110}+2z_{132}\beta_{132}=0
\]

in the cubic field. Put \(Z_A=z_2+z_{25}\) and \(Z_B=z_{16}+z_{29}\). The power-basis coefficients first give

\[
\frac{Z_A+Z_B}{4}=0,
\qquad
-\frac{21}{4}Z_A-\frac{25}{4}Z_B+2z_{110}+2z_{132}=0.
\]

Thus \(Z_B=-Z_A\) and \(Z_A=-2z_{110}-2z_{132}\). Substituting these into the constant coefficient reduces it to

\[
2\bigl(z_{25}-z_{29}+z_{110}+3z_{132}\bigr)=0,
\qquad
z_{29}=z_{25}+z_{110}+3z_{132}.
\]

Every realizable sign-sum vector throughout the \(u=0\) countspace must satisfy this identity. It also gives

\[
z_2=-z_{25}-2z_{110}-2z_{132},
\qquad z_{16}=-z_{25}+z_{110}-z_{132}.
\]

In the forced \(w=1\) count case, put \(\varepsilon=\sigma_y\in\{\pm1\}\). The pair constraints just proved force

\[
z_{25}=-5\varepsilon,\qquad z_{110}=-\varepsilon,
\qquad z_{132}=\varepsilon,\qquad z_{29}=\varepsilon.
\]

The orthogonality identity would then require

\[
\varepsilon=-5\varepsilon-\varepsilon+3\varepsilon=-3\varepsilon,
\]

or \(4\varepsilon=0\), which is impossible. Therefore \(w=1\) is excluded. Together with \(0\le w\le1\), this proves \(w=0\). No global sign assignment was enumerated: the contradiction applies to either value of the single sign \(\varepsilon\).

## Remaining countspace

The remaining norm-3 countspace has the necessary parameter constraints

\[
u=w=0,\qquad 1\le t\le2,\qquad 4-t\le v\le3,
\qquad t,v\in\mathbb Z.
\]

The lower bound on \(t\) follows from \(t+v\ge4\) and \(v\le3\). These constraints imply the following bounds on every allowed count:

| Type | Necessary count bound |
| --- | --- |
| 0 | \(n_0\in\{24,26\}\) |
| 2 | \(8\le n_2\le10\) |
| 3 | \(0\le n_3\le1\) |
| 10 | \(n_{10}=4\) |
| 12 | \(0\le n_{12}\le1\) |
| 16 | \(8\le n_{16}\le10\) |
| 25 | \(5\le n_{25}\le6\) |
| 29 | \(1\le n_{29}\le2\) |
| 44 | \(n_{44}=1\) |
| 101 | \(n_{101}=0\) |
| 110 | \(2\le n_{110}\le3\) |
| 132 | \(n_{132}=0\) |

Indeed, \(2\le v\le3\), \(4\le t+v\le5\), and \(1\le t\le2\). These give the bounds for \(n_0,n_2,n_3,n_{12},n_{25}\) directly. For \(n_{16}=16-t-2v\), the lower bound is \(16-2-6=8\), while \(v\ge4-t\) gives the upper bound \(8+t\le10\).

The full affine equations remain in force; the table does not replace them by an independent box. Useful exact relations include

\[
\begin{aligned}
n_0+n_{16}+t&=36,& n_0+n_2+n_{25}&=40,\\
n_2+n_{110}&=10+t+w,& n_2-n_{25}&=2t+4w,\\
n_{25}+n_{12}&=6-w,& n_2+n_{25}&=4+n_{16}+t.
\end{aligned}
\]

In particular, types 0, 2, 10, 16, 25, and 110 all require distinct-coordinate selfpairs. Any later geometrically established capacity below the corresponding lower bound would contradict the complete remaining countspace. None is asserted here.

The conclusions concern necessary conditions on the whole norm-3 leaf. No whole-leaf exclusion, canonical exclusion update, feasible realization, or exhaustive sign result follows from this audit alone.
