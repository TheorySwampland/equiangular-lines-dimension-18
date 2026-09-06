# Source 120 pair-support theory audit

The pure-theory audit passes. The forced four vertices of deletion type 71 cannot satisfy positivity of the eigenvalue-11 spectral projector: every pair would require opposite signs in the eigenvalue-13 eigenvector, whereas a set with pairwise opposite signs has at most two vertices. The independent arithmetic condition stated at this theory review's completion has subsequently been discharged, as recorded in the completion addendum below.

This audit reads the frozen [projection-frame extension](spectral_number_field_projection_frame_extension.json) and [cross-factor result note](spectral_number_field_cross_factor.md). It changes no existing artifact. All arithmetic displayed here was checked by hand; this audit ran no numerical program, LP, count enumeration, sign search, or graph search.

## Input and scope

Source 120 has characteristic polynomial

\[
\chi_S(x)=(x+5)^{41}(x-11)^{14}(x-13)q(x),
\qquad q(x)=x^3-38x^2+455x-1658.
\]

Its sole retained branch has norm class 0, number-field class 0, original support case 1, and rational projection class 0. In the allowed deletion-type order

\[
I=(0,11,26,71,215,295),
\]

the complete ordinary-plus-frame count equations force

\[
n=(14,29,9,4,3,0).
\]

The contradiction uses only the required value \(n_{71}=4\), together with the projector data of that type. It imposes no additional count assumption and searches no alternative count or sign assignment.

## Switch and normalization

Work after the single common coordinate switch that makes the cubic eigenvector entries equal to the frozen field elements \(\beta_{t(v)}\). This fixes the cubic data simultaneously across its embeddings. A common coordinate switch preserves the conditions \(S_{vv}=0\) and \(S_{uv}\in\{\pm1\}\) for distinct vertices.

The rational eigenvalue-13 eigenvector retains a separate sign \(\sigma_v\in\{\pm1\}\) at every supported vertex. These signs may differ between vertices of the same deletion type. They are not identified with the signs already removed by the cubic switch.

The old rational rank-one data have diagonal numerator 64 on types 0 and 71, zero on the other allowed types, and total trace 1152. Therefore the actual orthogonal projector \(E_{13}\) has

\[
(E_{13})_{vv}=\frac{64}{1152}=\frac1{18}
\quad\text{for }t(v)\in\{0,71\}.
\]

Consequently, for two vertices supported by this rank-one projector,

\[
(E_{13})_{uv}=\frac{\sigma_u\sigma_v}{18}.
\]

If either vertex is unsupported, the entry is zero. In particular, for a distinct type-71 pair define the still-free relative sign \(\tau=\sigma_u\sigma_v\in\{\pm1\}\). The coefficient in the spectral identity is \(18(E_{13})_{uv}=\tau\), not 64 or \(64/18\).

## Cubic weighted trace form

Let \(Q\) be the sum of the three orthogonal spectral projectors belonging to the roots of \(q\), and set \(C=(S+5I)Q\). In the power basis \((1,\theta,\theta^2)\), the frozen trace form for \(Q\) has moment numerators

\[
(139,1809,24759,348209,4965919)
\]

with common denominator 6260. The relation \(\theta^3=38\theta^2-455\theta+1658\) gives the next numerator

\[
38(4965919)-455(348209)+1658(24759)=71320249.
\]

Multiplying the trace weight by \(\theta+5\) therefore gives the symmetric weighted trace form

\[
H=\frac1{1565}
\begin{pmatrix}
626&8451&118001\\
8451&118001&1676741\\
118001&1676741&24037461
\end{pmatrix}.
\]

Thus \(C_{uv}=b_{t(u)}^{\mathsf T}H b_{t(v)}\), where \(b_i\) is the frozen power-basis coefficient column of \(\beta_i\). For type 71,

\[
\beta_{71}=60-\frac{23}{2}\theta+\frac12\theta^2,
\qquad
b_{71}=\begin{pmatrix}60\\-23/2\\1/2\end{pmatrix}.
\]

Direct multiplication gives

\[
1565H b_{71}=\begin{pmatrix}-626\\-11581\\-183731\end{pmatrix},
\qquad
b_{71}^{\mathsf T}H b_{71}
=\frac{-37560+266363/2-183731/2}{1565}
=\frac{3756}{1565}
=\frac{12}{5}.
\]

Hence \(C_{uv}=12/5\) for every pair of type-71 vertices, including the diagonal. No rational-projector sign is absorbed into this value.

## Projector pair condition

The spectral decomposition gives

\[
S+5I=16E_{11}+18E_{13}+C.
\]

At a type-71 vertex, its diagonal yields

\[
16(E_{11})_{vv}=5-1-\frac{12}{5}=\frac85,
\qquad (E_{11})_{vv}=\frac1{10}.
\]

These diagonal entries are positive; the argument uses their exact magnitude rather than a zero-diagonal support rule. For distinct type-71 vertices, put \(s=S_{uv}\in\{\pm1\}\). Their off-diagonal identity is

\[
16(E_{11})_{uv}=s-\frac{12}{5}-\tau.
\]

Because \(E_{11}\) is positive semidefinite, its two-by-two principal minor requires

\[
|(E_{11})_{uv}|^2\le(E_{11})_{uu}(E_{11})_{vv}=\frac1{100}.
\]

After clearing positive denominators, the necessary condition is the squared integer certificate

\[
\boxed{(5s-12-5\tau)^2\le64.}
\]

Its four possible local pairs are evaluated exactly below. This is evaluation of a two-entry necessary condition, not enumeration of global vertex signs.

| \(s\) | \(\tau\) | \(5s-12-5\tau\) | Square | Satisfies the bound |
| --- | --- | --- | --- | --- |
| \(+1\) | \(+1\) | \(-12\) | 144 | No |
| \(-1\) | \(+1\) | \(-22\) | 484 | No |
| \(+1\) | \(-1\) | \(-2\) | 4 | Yes |
| \(-1\) | \(-1\) | \(-12\) | 144 | No |

Thus every distinct type-71 pair necessarily has \(s=+1\) and \(\sigma_u\sigma_v=-1\).

## Capacity contradiction

Partition the type-71 vertices according to their individual signs \(\sigma_v=+1\) and \(\sigma_v=-1\). Each part contains at most one vertex, because two vertices in the same part would have \(\sigma_u\sigma_v=+1\), forbidden by the pair condition. Therefore

\[
n_{71}\le2.
\]

The complete frozen count system instead requires \(n_{71}=4\). This is a contradiction for the entire retained source-120 branch. The previously certified orthogonality relation \(z_{71}=0\) is consistent with the input but is not needed for this proof.

## Audit status

The switch convention, rank-one normalization, weighted trace computation, projector identity, positive-semidefinite pair condition, four local cases, and pigeonhole conclusion pass the independent pure-theory review. A successful independent arithmetic audit of the frozen source-120 input and these identities is still required before completing the whole-source exclusion bookkeeping. No conclusion or artifact for source 69, B21, or B22 is modified by this note.

## Completion addendum

After the hand review, the separately authored [independent numerical audit](spectral_number_field_pair_support_preflight_numeric_audit.json) completed its sole authorized run with `audit_complete`, `independent_arithmetic_pass`, and `source120_whole_parent_contradiction` true. It independently verified the full six-column count system and uniqueness, complete retained-leaf coverage, the minimal-derivative and Newton-trace reconstruction, normalized rational projector diagonals, all 15 actual type pairs and 36 local sign cases, and the type-71 four-case certificate. Its SHA-256 is `75c077cde0cadcce2286c50e1846e16408c14778c3722b0c59de4ed329af0aa4`; the auditor's SHA-256 is `19fa213aef50a37c135a8cd3d3f81c22b6576105d13f6f6d452880f9f20c43c0`.

The arithmetic condition in the original audit status is therefore satisfied. Source 120 is excluded as a whole by the complete inherited coverage and the contradiction above. This addendum records the later audit result without attributing its program execution to the hand reviewer.
