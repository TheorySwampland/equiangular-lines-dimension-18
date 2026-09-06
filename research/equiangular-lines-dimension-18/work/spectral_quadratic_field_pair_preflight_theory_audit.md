# Source 129 quadratic projector theory audit

The pure-theory review passes. The sole retained source-129 leaf forces five vertices of deletion type 7, whereas positivity of the eigenvalue-11 spectral projector permits at most three. The argument allows an independent eigenvalue-17 eigenvector sign at every supported coordinate. Type 7 has zero projection onto that eigenspace, so none of those signs enters the contradiction.

This is an independent theoretical preflight. The displayed arithmetic was checked by hand using static reads of the frozen input. No mathematical program, executable numerical check, LP, count enumeration, sign search, or graph search ran for this review. A separate producer and independent arithmetic audit must certify the new numerical artifact before the new whole-source exclusion is entered in canonical bookkeeping. This note does not claim that either run has occurred.

## Frozen input

The [B23 profile](spectral_quadratic_field_extension_profile.json), [B23 frame result](spectral_quadratic_field_extension_frame.json), and [B23 independent audit](spectral_quadratic_field_extension_audit.json) identify the following complete retained scope:

* `source_id = 129`;
* inherited rank-one branch 0, support case 1, from `spectral_rank_one_odd.json`, rational projection joint class 1;
* quadratic factor position 0, metadata factor index 2, field class 1;
* joint leaf 1, with ordinary deletion indices \(I=(2,7,41,60)\).

The frozen B23 audit verifies all 17 leaves of this inherited branch. Sixteen are infeasible; leaf 1 is the only retained leaf. Its saved configuration is initially a witness only. The next section proves uniqueness using its complete equations.

The consumed data bindings are:

| Input | SHA-256 |
| --- | --- |
| `spectral_quadratic_field_extension_profile.json` | `1afc7ca358bcd83ae3dc73374e45a2d21b17003079f6eedb7a376f504c91ee9f` |
| `spectral_quadratic_field_extension_frame.json` | `75a2a64284b1c0cf9ae843a49cadda540d37d9374cd75bfd22ab6a122a589c27` |
| `spectral_quadratic_field_extension_audit.json` | `c077025c268a466e7c3a3a049b8bceb14b0b1e63cb0c1490f28caaee7b113747` |
| `spectral_rank_one_odd.json` | `669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e` |
| `spectral_deletion_resume_record/e6ebdfce8059b99a601c45a0231f435fea5177de90c1bad5788ee0c44b2b9162.json` | `4f4b54c9b510617469296d5f73cb4b2dcd958b92eb182b95b78a38907ccc3afb` |

The original ordinary record fixes the eleven multiplicity as 15. Together with the inherited spectrum metadata and the simple rational root 17, the full characteristic polynomial is

\[
\chi_S(x)=(x+5)^{41}(x-11)^{15}(x-17)q(x),
\qquad q(x)=x^2-23x+118.
\]

Its minimal polynomial is

\[
m(x)=(x+5)(x-11)(x-17)q(x)
=x^5-46x^4+694x^3-2860x^2-15959x+110330.
\]

The two roots of \(q\) are simple, and its discriminant is 57. Write \(\theta\) for either root and \(\bar\theta=23-\theta\) for the other.

## Count uniqueness

Let \((a,b,c,d)=(n_2,n_7,n_{41},n_{60})\). The complete frozen columns, including the final signed-norm row, are

\[
\begin{pmatrix}
1&1&1&1\\
-1&-1&-1&-1\\
-10&-10&-10&-10\\
5&7&11&14\\
23&15&11&2\\
1&-12&-2&16
\end{pmatrix}
\begin{pmatrix}a\\b\\c\\d\end{pmatrix}
=
\begin{pmatrix}59\\-59\\-590\\332\\1260\\0\end{pmatrix}.
\]

The second and third equations are universal multiples of the first. Subtracting five times the first equation from the fourth, subtracting the fifth from 23 times the first, and subtracting the last from the first give

\[
2b+6c+9d=37,
\qquad 8b+12c+21d=97,
\qquad 13b+3c-15d=59.
\]

The first two imply

\[
4b+3d=23,
\qquad 4c+5d=17.
\]

Substitution into four times the remaining equation yields

\[
13(23-3d)+3(17-5d)-60d=236,
\qquad 350-114d=236.
\]

Thus \(d=1\), \(c=3\), \(b=5\), and \(a=50\). The complete real affine countspace is the single vector

\[
\boxed{(n_2,n_7,n_{41},n_{60})=(50,5,3,1).}
\]

This conclusion does not rely on an optimizer returning one particular witness. Direct substitution gives the ordinary nontrivial targets \(332\) and \(1260\), and the norm sum \(50-60-6+16=0\).

## Common quadratic switch

The frozen field class uses type 2 as reference and certifies

\[
(\beta_2,\beta_7,\beta_{41},\beta_{60})
=(1,13-\theta,15-\theta,17-\theta).
\]

Let \(E_\theta\) denote the actual rank-one spectral projector. A reference coordinate of type 2 exists because \(n_2=50\). For that coordinate \(r\), the field element \((E_\theta)_{vr}/(E_\theta)_{rr}\) has square \(\beta_{t(v)}^2\). It therefore equals \(\varepsilon_v\beta_{t(v)}\), where \(\varepsilon_v\in\{\pm1\}\). The sign is rational and fixed by conjugation. A single coordinate switch by the diagonal matrix with entries \(\varepsilon_v\) consequently makes both conjugate eigenvectors have the corresponding frozen type amplitudes simultaneously. The switch preserves zero Seidel diagonals and off-diagonal entries in \(\{\pm1\}\).

This is the common-switch argument of the frozen [quadratic field theory](spectral_quadratic_field_theory_audit.md). It does not require separately selected signs at the two real embeddings. From this point, \(S\) denotes the switched matrix.

The eigenvalue-17 eigenvector retains its own sign \(\sigma_v\in\{\pm1\}\) at every supported coordinate. These signs may differ between vertices of the same deletion type and are not absorbed into the quadratic switch. The original rational rank-one diagonal numerators are \((32,0,128,128)\), with trace 2112. Hence, on putting

\[
(\alpha_2,\alpha_7,\alpha_{41},\alpha_{60})=(1,0,2,2),
\qquad v_v=\sigma_v\alpha_{t(v)},
\]

the actual orthogonal projector is

\[
E_{17}=\frac{vv^{\mathsf T}}{66},
\qquad (E_{17})_{uv}
=\frac{\sigma_u\sigma_v\alpha_{t(u)}\alpha_{t(v)}}{66}.
\]

The normalization follows from \(32/2112=1/66\) and \(\sum_v v_v^2=50+4\cdot3+4\cdot1=66\). Signs at zero coordinates are immaterial.

## Quadratic projector

Set \(z=13-\theta\), so \(z^2=3z+12\), and use \(g=(1,z)^{\mathsf T}\). In type order \(I\), the coefficient rows are

\[
b_2=(1,0),\quad b_7=(0,1),\quad
b_{41}=(2,1),\quad b_{60}=(4,1).
\]

Let \(U\) repeat row \(b_{t(v)}\) for each coordinate. Multiplication by \(\theta\) satisfies

\[
\theta g=Tg,
\qquad T=\begin{pmatrix}13&-1\\-12&10\end{pmatrix},
\qquad SU=UT.
\]

This is a row-coefficient convention: comparing coefficients in \(S(Ug)=\theta Ug=UTg\) gives the displayed equation. It does not assert that the type partition is equitable. Both basis types occur, so \(U\) has rank two and spans exactly the simple quadratic spectral space. Its orthogonal projector is

\[
Q=E_\theta+E_{\bar\theta}=UM^{-1}U^{\mathsf T},
\qquad
M=U^{\mathsf T}U=\begin{pmatrix}78&10\\10&9\end{pmatrix},
\qquad
M^{-1}=\frac1{602}\begin{pmatrix}9&-10\\-10&78\end{pmatrix}.
\]

For actual coordinate pairs of types \(i,j\), the complete type kernel of \(Q\) is

\[
Q_{uv}=\frac1{602}
\begin{pmatrix}
9&-10&8&26\\
-10&78&58&38\\
8&58&74&90\\
26&38&90&142
\end{pmatrix}_{ij}.
\]

The weighted quadratic contribution \(C=(S+5I)Q\) is

\[
C=UDU^{\mathsf T},
\qquad
D=(T+5I)M^{-1}
=\frac17\begin{pmatrix}2&-3\\-3&15\end{pmatrix}.
\]

Thus its complete type kernel is

\[
C_{uv}=\frac17
\begin{pmatrix}
2&-3&1&5\\
-3&15&9&3\\
1&9&11&13\\
5&3&13&23
\end{pmatrix}_{ij}.
\]

The only kernel entry needed for the contradiction has an independent short check directly from the frozen field weight. The profile stores

\[
w_7=(E_\theta)_{vv}=\frac{359+\theta}{5719}
\quad\text{for type 7}.
\]

Since \(\theta^2=23\theta-118\) and \(\operatorname{Tr}(\theta)=23\),

\[
\operatorname{Tr}\bigl((\theta+5)w_7\bigr)
=\frac{\operatorname{Tr}(1677+387\theta)}{5719}
=\frac{3354+8901}{5719}
=\frac{12255}{5719}
=\frac{15}{7}.
\]

After the common switch, every type-7 pair has the same quadratic amplitudes at both embeddings. The last identity therefore gives \(C_{uv}=15/7\) on the whole type-7 block, including its diagonal. This check does not derive that value from the count witness.

## Remaining projector

All spectral projectors are accounted for by

\[
S+5I=16E_{11}+22E_{17}+C,
\]

\[
E_{11}=\frac{S+5I-C-22E_{17}}{16},
\qquad E_{-5}=I-Q-E_{17}-E_{11}.
\]

Both are actual orthogonal spectral projectors and hence positive semidefinite. These identities keep the arbitrary signs in \(E_{17}\); the unknown off-diagonal entries of \(S\) are not replaced by a type-constant assumption. Their type diagonals are

| Type | \(Q_{vv}\) | \((E_{17})_{vv}\) | \((E_{11})_{vv}\) | \((E_{-5})_{vv}\) |
| --- | --- | --- | --- | --- |
| 2 | \(9/602\) | \(1/66\) | \(23/84\) | \(1317/1892\) |
| 7 | \(39/301\) | \(0\) | \(5/28\) | \(119/172\) |
| 41 | \(37/301\) | \(2/33\) | \(11/84\) | \(1297/1892\) |
| 60 | \(71/301\) | \(2/33\) | \(1/42\) | \(643/946\) |

Weighting these columns by \((50,5,3,1)\) gives traces \(2,1,15,41\), respectively. No type has a zero diagonal in \(E_{11}\) or \(E_{-5}\). The zero diagonal used below is specifically that of \(E_{17}\) on type 7.

## Type capacity

A zero diagonal of a positive semidefinite matrix forces its row and column to vanish, by the two-by-two principal minor inequality. Therefore every type-7 coordinate has zero row in \(E_{17}\), independently of all \(\sigma_v\).

For two distinct type-7 vertices, put \(s=S_{uv}\in\{\pm1\}\). Their eigenvalue-11 projector entries satisfy

\[
(E_{11})_{vv}=\frac{5-15/7}{16}=\frac5{28},
\qquad
16(E_{11})_{uv}=s-\frac{15}{7}.
\]

The two-by-two principal minor of \(E_{11}\) requires

\[
\left|s-\frac{15}{7}\right|\le\frac{20}{7},
\qquad\text{equivalently}\qquad |7s-15|\le20.
\]

For \(s=-1\), the left side is 22, which is impossible. For \(s=+1\), it is 8. Thus every within-type Seidel entry is necessarily \(+1\), and every corresponding off-diagonal projector entry is \(-1/14\).

If this type contains \(k\) vertices, its entire principal projector block is consequently

\[
E_{11}[7]=\frac14I_k-\frac1{14}J_k.
\]

Positivity on the all-ones vector gives

\[
0\le\mathbf1^{\mathsf T}E_{11}[7]\mathbf1
=\frac{k}{4}-\frac{k^2}{14}
=\frac{k(7-2k)}{28}.
\]

For positive integer \(k\), this requires \(k\le3\). The forced value \(k=n_7=5\) instead gives

\[
\boxed{\mathbf1^{\mathsf T}E_{11}[7]\mathbf1=-\frac{15}{28}<0.}
\]

The same capacity can be obtained without first forcing each pair sign. The bound \(S_{uv}\le1\) gives \(16(E_{11})_{uv}\le-8/7\), so

\[
0\le\mathbf1^{\mathsf T}(16E_{11})[7]\mathbf1
\le\frac{20k-8k(k-1)}7
=\frac{4k(7-2k)}7.
\]

This proves the same contradiction uniformly over all within-type Seidel signs as well as all independent rational eigenvector signs.

## Audit conclusion

The complete count elimination, common switch at both quadratic embeddings, rational projector normalization with independent coordinate signs, both remaining projector identities, zero-row implication, pair condition, and type capacity all pass the independent pure-theory review. The input coverage ensures that a separately certified arithmetic realization of this proof closes the only retained source-129 leaf and therefore the complete source-129 scope.

This note is frozen as a theory artifact. It makes no new numerical execution claim and does not update any earlier B23 file, source-102 result, other pending quadratic classification, or global exclusion tally. The new producer and its independent arithmetic audit own their execution status and cost records separately.
