# Source 146 pair-support restriction

Source 146's norm-class-3 leaf has a four-dimensional rational count space. Projector positivity and cross-factor orthogonality force \(n_{101}=n_{132}=0\), and a sign-capacity argument gives \(n_{110}\le3\). The remaining integer count parameters satisfy

\[
u=w=0,\qquad 1\le t\le2,\qquad 4-t\le v\le3,
\]

where \((t,u,v,w)=(n_{29},n_{101},n_{110},n_{132})\). **This is a partial restriction, not a whole-parent exclusion.** The branch with \(w=0\) remains. The original norm-class-0 alternative was already excluded by the frozen [cross-factor certificate](spectral_number_field_cross_factor.md); it is not recalculated here.

The [independent hand review](spectral_number_field_pair_support_146_preflight_audit.md) and the [separate independent arithmetic audit](spectral_number_field_pair_support_146_preflight_numeric_audit.json) both pass. The audit verifies every potential local pair case, all saved capacity certificates, and the later hand consequence excluding \(w=1\). The producer and its original output remain frozen, including `source146_excluded = false`.

## Frozen scope

The only newly examined leaf has source 146, norm class 3, and number-field class 0. Its complete inherited identity is compact branch 1, support case 2, family `rank_one`, source `spectral_rank_one_odd.json`, and projection joint class 1. The source file has SHA-256 `669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e`. The [frame extension](spectral_number_field_projection_frame_extension.json) has SHA-256 `0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7`; [its independent audit](spectral_number_field_projection_frame_extension_audit.json) has SHA-256 `e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802`.

The full original allowed order is

\[
I=(0,2,3,10,12,16,25,29,44,101,110,132).
\]

The diagnostic rebuilds all seven ordinary rows and six frame rows, with all twelve allowed columns. The coefficient and augmented ranks are eight. It verifies the full affine parametrization from the earlier [count preflight](spectral_number_field_cross_factor_preflight.md):

\[
\begin{aligned}
n_0&=20+u+2v+2w,& n_2&=10+t-v+w,\\
n_3&=2-t-w,& n_{10}&=4-u,\\
n_{12}&=-4+t+u+v+2w,& n_{16}&=16-t-u-2v-2w,\\
n_{25}&=10-t-v-3w,& n_{29}&=t,\\
n_{44}&=1-u,& n_{101}&=u,\\
n_{110}&=v,& n_{132}&=w.
\end{aligned}
\]

These equations describe the complete rational affine space. All subsequent occurrence bounds additionally use nonnegative integer counts. In particular, \(u\in\{0,1\}\), \(t+w\le2\), and \(n_{10}\ge3\).

## Projector data

The characteristic polynomial and selected cubic are

\[
\chi_S(x)=(x+5)^{41}(x-7)(x-11)^8(x-13)^6q(x),
\qquad q(x)=x^3-32x^2+329x-1094.
\]

Write \(P_7,P_{11},P_{13}\) for the rational spectral projectors and \(Q\) for the sum of the cubic projectors. A single common coordinate switch makes the cubic eigenvector coordinates equal to the stored field elements \(\beta_{t(v)}\) at every embedding. After this switch, retain a separate sign \(\sigma_v\in\{\pm1\}\) at every vertex supported by \(P_7\), including different vertices of the same deletion type.

The normalized rational-7 magnitude vector in allowed order is

\[
a=(0,1,0,0,0,1,1,1,0,1,2,2),
\qquad
(P_7)_{uv}=\frac{\sigma_u\sigma_v a_{t(u)}a_{t(v)}}{36}.
\]

The old positive projector numerator is \(128a_i^2\), with positive trace 4608. The complete minimal polynomial has derivatives

\[
m'(7)=-4608,\qquad m'(11)=2048,\qquad m'(13)=-6048.
\]

For the original descending deletion polynomial \(d_i(t)\), direct evaluation of \(h_i(x)=64d_i((x-11)/2)\) gives \((P_r)_{vv}=h_i(r)/m'(r)\). Consequently,

\[
\operatorname{diag}_{I}P_{11}
=\left(\frac3{16},\frac18,0,\frac3{16},0,\frac1{16},\frac18,\frac1{16},0,\frac1{16},0,0\right),
\]

\[
\operatorname{diag}_{I}P_{13}
=\left(\frac2{21},\frac{22}{189},\frac{10}{63},0,\frac4{21},\frac4{27},\frac{16}{189},\frac{16}{189},\frac{10}{63},\frac4{189},\frac{22}{189},\frac4{189}\right).
\]

Set \(C=(S+5I)Q\). Its type kernel is \(c_{ij}=b_i^{\mathsf T}\Gamma b_j\), where \(b_i\) is the ascending power-basis column of \(\beta_i\) and

\[
\Gamma=\frac1{1603}
\begin{pmatrix}
458&4351&43739\\
4351&43739&469221\\
43739&469221&5384935
\end{pmatrix}.
\]

The [diagnostic output](spectral_number_field_pair_support_146_preflight.json) stores the full twelve-by-twelve kernel. Its diagonal is

\[
\operatorname{diag}_{I}C
=\left(\frac27,\frac47,\frac{15}7,2,\frac{11}7,1,\frac87,\frac{15}7,\frac{15}7,\frac{23}7,\frac{11}7,\frac{23}7\right).
\]

The spectral identity is

\[
S+5I=C+12P_7+16P_{11}+18P_{13}.
\]

## Complete local check

All 78 unordered pairs of allowed types are checked, including each self-pair as two distinct coordinates. A distinct-type result applies when both types occur; a self-pair result applies when the type occurs at least twice. The check does not assert that all twelve types occur simultaneously. Seven types support \(P_7\), so 28 pairs have four \((s,\tau)\) cases and the other 50 have two \(s\) cases, giving 212 local cases.

For a possible pair, let

\[
R=s-c_{ij}-\frac{\tau a_i a_j}{3},
\qquad s\in\{\pm1\},\quad \tau=\sigma_u\sigma_v.
\]

The rational term is zero if either endpoint is unsupported. The diagnostic checks the two-by-two principal-minor condition for \(F=16P_{11}+18P_{13}\), and also the stronger separate Cauchy bound

\[
|R|\le16\sqrt{(P_{11})_{uu}(P_{11})_{vv}}
+18\sqrt{(P_{13})_{uu}(P_{13})_{vv}}.
\]

This inequality is evaluated exactly by squaring nonnegative rational quantities with the sign of the isolated term checked first. If either repeated projector has a zero diagonal at an endpoint, its whole row vanishes. The other projector entry is then fixed by the spectral identity, and both individual positivity conditions are verified. No free rational-root signs are identified by type.

The only forbidden distinct-type pair is \((44,101)\). Since \(n_{44}=1-u\) and \(n_{101}=u\), this pair alone does not improve the existing integer alternatives. Self-pair bounds give \(n_{132}\le1\), \(n_{101}\le1\), and at most two type-110 vertices of each individual sign. The following small principal-block and sum-vector arguments strengthen the local constraints without searching global assignments.

## Type-101 absence and type-10 simplex

For type 10, \(P_7=P_{13}=0\) on its row, \(16(P_{11})_{vv}=3\), and \(c_{10,10}=2\). Thus a distinct type-10 pair has scaled projector entry

\[
16(P_{11})_{uv}=s-2\in\{-3,-1\}.
\]

An entry \(-3\) would make the two vectors opposite. Any third type-10 vector would have negative inner product with both, contradicting their sum being zero. Since \(n_{10}\ge3\), all type-10 pairs therefore have \(s=+1\).

If \(u=1\), there are three type-10 vertices and one type-101 vertex. Here \(c_{10,101}=2\) and \(16(P_{11})_{101,101}=1\). Cauchy forces each cross entry to be \(-1\). The required principal block of \(16P_{11}\) is

\[
\begin{pmatrix}
3&-1&-1&-1\\
-1&3&-1&-1\\
-1&-1&3&-1\\
-1&-1&-1&1
\end{pmatrix}.
\]

Its quadratic value on \((1,1,1,3)\) is \(-6\), a contradiction. Hence

\[
u=0,\qquad n_{10}=4,\qquad n_{44}=1.
\]

The four type-10 projector vectors have Gram matrix \(4I-J\), so they sum to zero and span three dimensions. Since \(\Gamma b_{10}=(0,1,25)^{\mathsf T}\), the type-10 cubic row in allowed order is

\[
c_{10,I}=(0,1,1,2,1,0,1,0,1,2,1,1).
\]

Every outside vertex therefore satisfies \(\sum_{x:\,t(x)=10}S_{xv}=4c_{10,t(v)}\). An outside vertex of type \(2,3,12,25,44,110,132\) has four positive signs against the four type-10 vertices; one of type \(0,16,29\) has two signs of each kind. The absent type 101 requires no further case. For the balanced types, the squared projection onto this three-dimensional simplex is one in the \(16P_{11}\) scaling. Types 16 and 29 have no remaining \(P_{11}\) component; type 0 has remaining squared norm two in dimension at most five. These are necessary geometric data, not a classification of the remaining configurations.

## Type-110 capacity

For type 110, \(F_{vv}=44/21\). Two vertices with the same individual rational-root sign must have \(s=+1\) and \(F_{uv}=-40/21\). The all-ones quadratic form permits at most two vertices of either sign.

If four type-110 vertices existed, there would be two of each sign. In the scaling \(21F\), let \(U,V\) be the sums of the two same-sign pairs. Their squared norms are both

\[
44+44-2(40)=8.
\]

An opposite-sign cross entry is either \(16\) or \(-26\), so

\[
(U,V)=64-42k
\]

for an integer \(k\). Cauchy requires \(|64-42k|\le8\), whereas this congruence class has absolute value at least 20. Therefore

\[
v=n_{110}\le3.
\]

This uses a congruence bound for any integer \(k\), with no enumeration of its values or of vertex signs. Together with \(w\le1\), \(u=0\), and the full count equations, it gives \(v\ge1\), \(1\le t+w\le2\), and \(t+v+2w\ge4\).

## Exclusion of the branch with one type-132 vertex

Suppose \(w=1\), and let the sole type-132 sign be \(\varepsilon\). Both types 110 and 132 have zero \(P_{11}\) diagonal. For their pair, \(c_{110,132}=13/7\); the only permitted case is

\[
s=+1,\qquad \sigma_{110}=-\varepsilon,\qquad F_{110,132}=10/21.
\]

If two type-110 vertices existed, their sum would have squared norm \(8/21\), while its inner product with the type-132 vector would be \(20/21\). The type-132 squared norm is \(8/21\), so this violates Cauchy. Hence \(v\le1\). Since \(v\ge1\), \(t+w\le2\), and \(n_{12}\ge0\), the count parameters are forced algebraically to

\[
(t,u,v,w)=(1,0,1,1),\qquad
n_I=(24,11,0,4,0,11,5,1,1,0,1,1).
\]

The following exact pair domains fix the individual signs needed for a cross-factor contradiction:

| Pair | Cubic entry | Permitted Seidel sign | Permitted relative sign |
| --- | --- | --- | --- |
| \((25,132)\) | \(11/7\) | \(+1\) | \(-1\) |
| \((29,132)\) | \(-17/7\) | \(-1\) | \(+1\) |
| \((110,132)\) | \(13/7\) | \(+1\) | \(-1\) |

For each supported type define its individual-sign sum \(z_i=\sum_{x:\,t(x)=i}\sigma_x\). Orthogonality of the rational-7 eigenvector to the cubic eigenvectors gives

\[
\sum_i a_i z_i\beta_i=0\quad\text{in }\mathbb Q[\theta]/(q).
\]

Taking the linear combination \((-1/2,-5,-54)\) of its constant, linear, and quadratic coefficient rows gives the exact full-domain identity

\[
\boxed{z_{29}=z_{25}+z_{110}+3z_{132}.}
\]

All twelve original columns are included in this row certificate; the multiplier evaluates to zero except at the four displayed types. The forced counts and pair domains instead give

\[
z_{25}=-5\varepsilon,\quad z_{110}=-\varepsilon,
\quad z_{29}=z_{132}=\varepsilon.
\]

The boxed identity would require \(\varepsilon=-3\varepsilon\), impossible for \(\varepsilon\in\{\pm1\}\). Thus \(w=1\) is excluded. This later hand consequence is recorded separately from the original diagnostic output; that output's parent-exclusion flag stays false.

## Remaining scope and cost

The only remaining count regime of this leaf has \(u=w=0\), \(1\le t\le2\), and \(4-t\le v\le3\), with integer parameters. No claim is made that these counts have a Seidel or Gram realization. No remaining count tuple, graph, or vertex-sign assignment has been enumerated.

The [producer](spectral_number_field_pair_support_146_preflight.py) is frozen at SHA-256 `83e916180af5e9eca89c683da8cd079f1e8641840d88b33f764e74e53110e7e5`; its [output](spectral_number_field_pair_support_146_preflight.json) is frozen at SHA-256 `add454d71456650c192b4935311dda9cee30d5e089ca679132df58a98c552b31`. Exactly one process ran with a two-CPU-second limit including imports and output and a 1.5-second working deadline. It used 0.130389 process CPU seconds before output and 0.133320 after output. External timing reports 0.11 user, 0.02 system, and 0.16 wall seconds; exit status was zero. `preflight_complete = true`, `failure = null`, and `source146_excluded = false`.

The separately authored [independent auditor](spectral_number_field_pair_support_146_preflight_numeric_audit.py) is frozen at SHA-256 `fc14f98c5d25f1c5786e3d62bb5342448eb549bed9d42197d3592e7f57566941`; its [audit result](spectral_number_field_pair_support_146_preflight_numeric_audit.json) is frozen at SHA-256 `231fba96790114e1e48d3326f924f95607b66afee098fe6b64bdef5ef5f07bb0`. It imports neither the producer nor an earlier auditor or solver. It reconstructs the full minimal-derivative inverse and trace weight by polynomial Euclid and Newton sums, rebuilds all thirteen count rows and their rank by integer elimination, verifies the entire four-parameter count space, recomputes all rational projector diagonals and 212 local cases, and checks the saved and later scalar certificates. The count bounds receive explicit positive linear-combination certificates; the cross-factor functional is checked on all twelve columns.

Exactly one independent audit process ran under its own two-CPU-second limit, including imports and output, with a 1.5-second working deadline. Internal process CPU before output was 0.112960 seconds. External timing, including output, reports 0.10 user, 0.02 system, and 0.13 wall seconds; exit status was zero. `audit_complete`, `independent_arithmetic_pass`, all six coverage and reconstruction flags, `type101_absence_u_zero_verified`, and `later_w1_branch_excluded` are true. `w0_retained` is true and `source146_whole_parent_excluded` is false. The field `type132_occurrence_upper_bound = 1` records the saved first-stage capacity; the separately verified exclusion of \(w=1\) strengthens the final bound to \(n_{132}=0\). Neither numerical process was replayed.

The hand-review file remains unchanged at SHA-256 `27a7ecb09cab91f1955722b053f7fe340eebcbd41f2cfd1299ecfd252af07a83`; its statement that numerical verification was pending when it was finalized is historical. This final main note supplies the subsequent successful audit binding. Existing source-146 norm-0, source-120, and frame-extension artifacts remain frozen. These six new files record a partial source-146 restriction and add no whole-parent exclusion.
