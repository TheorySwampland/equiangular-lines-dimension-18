# Source 146 follow-on theory audit

The remaining source-146 norm-3 countspace has a unique necessary count vector. Its two type-110 vertices must have opposite individual rational-eigenvector signs. This follows from a short projector argument that forbids any same-sign pair of type-110 vertices, followed by the inherited count equations. Source 146 is not excluded: the resulting counts and sign-sum restrictions do not establish a Seidel or Gram realization.

This is a new pure-theory audit following the frozen [pair-support preflight](spectral_number_field_pair_support_146_preflight.md), its [hand review](spectral_number_field_pair_support_146_preflight_audit.md), and its completed [independent numerical audit](spectral_number_field_pair_support_146_preflight_numeric_audit.json). All numerical scalar inputs below come from the frozen [production record](spectral_number_field_pair_support_146_preflight.json). No new mathematical program, LP, count enumeration, sign-assignment search, or graph search was run. All six preflight artifacts remain unchanged; their false source-146 exclusion flag remains appropriate.

## Inherited domain

The complete original allowed order is

\[
I=(0,2,3,10,12,16,25,29,44,101,110,132).
\]

The parameters are \((t,u,v,w)=(n_{29},n_{101},n_{110},n_{132})\). The earlier exclusions and capacities apply to the complete source-146 norm-3 leaf and give

\[
u=w=0,\qquad 1\le t\le2,\qquad 4-t\le v\le3,
\qquad t,v\in\mathbb Z.
\]

In particular, \(2\le v\le3\). The full count equations in this remaining domain are

\[
\begin{aligned}
n_0&=20+2v,& n_2&=10+t-v,\\
n_3&=2-t,& n_{10}&=4,\\
n_{12}&=-4+t+v,& n_{16}&=16-t-2v,\\
n_{25}&=10-t-v,& n_{29}&=t,\\
n_{44}&=1,& n_{101}&=0,\\
n_{110}&=v,& n_{132}&=0.
\end{aligned}
\]

An identity used below is

\[
n_{16}-n_{25}=6-v.
\]

All counts remain nonnegative integers. No free parameter tuple is chosen in the proof.

## Projector and sign input

Retain the single common coordinate switch fixed by the cubic frame. The rational 7-eigenvector has a separate sign \(\sigma_x\in\{\pm1\}\) at each supported vertex, including vertices of the same type. Its amplitudes in the original allowed order are

\[
a=(0,1,0,0,0,1,1,1,0,1,2,2),
\qquad
(P_7)_{xy}=\frac{\sigma_x\sigma_y a_i a_j}{36}.
\]

The spectral identity is

\[
S+5I=C+12P_7+16P_{11}+18P_{13},
\qquad C_{xy}=c_{ij}.
\]

For distinct vertices of types \(i,j\), write \(s_{xy}=S_{xy}\in\{\pm1\}\). The raw split variable remains \(\delta_{xy}=(P_{11})_{xy}\), so

\[
16\delta_{xy}+18(P_{13})_{xy}
=s_{xy}-c_{ij}-\frac{\sigma_x\sigma_y a_i a_j}{3}.
\]

The type-110 \(P_{11}\) diagonal is zero; positive semidefiniteness therefore forces its entire \(P_{11}\) row to vanish. Consequently, any pair involving type 110 uses \(18P_{13}\) alone on the left. The required scalar inputs are

\[
\begin{aligned}
18(P_{13})_{110,110}&=\frac{44}{21},&
18(P_{13})_{16,16}&=\frac83,\\
c_{110,110}&=\frac{11}{7},& c_{16,110}&=-1.
\end{aligned}
\]

Realize the positive-semidefinite matrix \(18P_{13}\) as a Gram matrix, with coordinate vectors \(p_x\). The argument concerns these actual projector vectors; their entries are not independent split variables.

## Full-domain orthogonality row

For each supported type, put \(z_i=\sum_{x:\,t(x)=i}\sigma_x\). Then \(|z_i|\le n_i\) and \(z_i\equiv n_i\pmod2\). Orthogonality of the rational 7-eigenvector to the cubic eigenspaces gives

\[
\sum_{i\in I}a_i z_i\beta_i=0
\]

in the cubic field. Let \(M\) be the three-row coefficient matrix with columns \(a_i\beta_i\), in ascending power-basis order and the full allowed type order. The rational row functional

\[
\ell=\left(\frac12,4,33\right)
\]

gives

\[
\ell M=(0,0,0,0,0,1,1,0,0,-1,-1,1).
\]

Thus the full-domain identity is

\[
z_{16}+z_{25}-z_{101}-z_{110}+z_{132}=0.
\]

The type-101 coefficient is \(-1\); it must not be dropped from the full twelve-column certificate. In the inherited domain, \(n_{101}=n_{132}=0\), hence \(z_{101}=z_{132}=0\), and the required consequence is

\[
z_{25}=z_{110}-z_{16}.
\]

The row calculation can be checked directly from the frozen supported coefficients

\[
\begin{aligned}
\beta_2&=\frac{51}{2}-\frac{21}{4}\theta+\frac14\theta^2,&
\beta_{16}&=\frac{71}{2}-\frac{25}{4}\theta+\frac14\theta^2,\\
\beta_{25}&=\frac{55}{2}-\frac{21}{4}\theta+\frac14\theta^2,&
\beta_{29}&=\frac{67}{2}-\frac{25}{4}\theta+\frac14\theta^2,\\
\beta_{101}&=\frac{31}{2}-\frac{17}{4}\theta+\frac14\theta^2,&
\beta_{110}&=\theta-9,\qquad \beta_{132}=\theta-7.
\end{aligned}
\]

For example, its values at types 16, 25, 29, and 101 are respectively \((71-100+33)/4=1\), \((55-84+33)/4=1\), \((67-100+33)/4=0\), and \((31-68+33)/4=-1\). Types 110 and 132 include the amplitude factor 2, giving \(-1\) and \(+1\).

## Consequence of a same-sign pair

Suppose two type-110 vertices \(x,y\) have the same individual sign \(\varepsilon\). Their projector inner product belongs to

\[
s_{xy}-\frac{11}{7}-\frac43
\in\left\{-\frac{82}{21},-\frac{40}{21}\right\}.
\]

The first value violates Cauchy for two vectors of squared norm \(44/21\). Hence their inner product is \(-40/21\). Define \(U=p_x+p_y\). Then

\[
\|U\|^2=\frac{44+44-80}{21}=\frac8{21}.
\]

Suppose a type-16 vertex \(r\) had sign \(-\varepsilon\). Each of its two inner products with \(p_x,p_y\) would be

\[
s+1+\frac23\in\left\{\frac23,\frac83\right\}.
\]

The individual Cauchy bound has square \((8/3)(44/21)=352/63\), whereas \((8/3)^2=448/63\). Thus both inner products must be \(2/3\). It follows that

\[
\langle U,p_r\rangle=\frac43,
\qquad
\langle U,p_r\rangle^2=\frac{112}{63}
>\frac{64}{63}=\|U\|^2\|p_r\|^2,
\]

again contradicting Cauchy. The corresponding determinant margins are \(-32/21\) for the forbidden individual value and \(-16/21\) for the pair-sum argument.

Therefore every type-16 vertex has sign \(\varepsilon\), giving

\[
z_{16}=n_{16}\varepsilon.
\]

The inherited per-sign capacity of type 110 is two. It also follows directly here: three same-sign vectors would have all-ones Gram quadratic value \((3\cdot44-6\cdot40)/21=-108/21\). Thus all of the other \(v-2\) type-110 vertices have sign \(-\varepsilon\), and

\[
z_{110}=\bigl(2-(v-2)\bigr)\varepsilon=(4-v)\varepsilon.
\]

The orthogonality row now forces

\[
z_{25}=\bigl(4-v-n_{16}\bigr)\varepsilon.
\]

But the full count identity gives

\[
n_{16}-(4-v)=n_{25}+2>0,
\]

so \(|z_{25}|=n_{25}+2\), contradicting \(|z_{25}|\le n_{25}\). This contradiction applies to any same-sign type-110 pair throughout the entire remaining parameter domain. No vertex-sign assignment or parameter tuple has been enumerated.

## Forced count and remaining scope

There can be at most one type-110 vertex of each individual sign. Hence \(v\le2\). The inherited lower bound gives \(v=2\), and the two signs are opposite, so \(z_{110}=0\). The inequalities \(4-t\le v\) and \(t\le2\) then force \(t=2\).

Consequently, the complete necessary count vector is

\[
(t,u,v,w)=(2,0,2,0),
\qquad
n_I=(24,10,0,4,0,10,6,2,1,0,2,0).
\]

The inherited full-domain row from the preflight gives \(z_{29}=z_{25}+z_{110}+3z_{132}\). Combining it with the new row and the quadratic coefficient of the cubic orthogonality relation yields

\[
z_{29}=z_{25}=-z_{16}=-z_2\in\{-2,0,2\}.
\]

The displayed three-value set is just the capacity and parity condition from \(n_{29}=2\). It does not assert realizability of any sign assignment. The complete ordinary, frame, projector, and cross-factor constraints still apply.

This follow-on establishes count uniqueness and the stated sign restrictions. It does not exclude source 146 or its remaining norm-3 configuration, and it does not update any frozen exclusion flag.
