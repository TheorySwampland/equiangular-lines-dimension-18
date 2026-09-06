# Source 120 pair-support obstruction

Source 120's only retained frame branch requires four coordinates of type 71. Positivity of the 11-eigenspace projector forces every pair of those coordinates to have opposite signs in the simple 13-eigenvector. Two signs allow at most two such coordinates, giving a contradiction. This argument does not enumerate sign assignments or construct a graph.

The [independent theory review](spectral_number_field_pair_support_preflight_audit.md) and the [separate independent numerical audit](spectral_number_field_pair_support_preflight_numeric_audit.json) both pass. Together with the complete inherited leaf coverage, they exclude source 120 as a whole. This note records the new certificate; canonical exclusion bookkeeping is maintained separately.

## Frozen branch

The scope is only source 120, `norm_joint_class_index = 0`, `number_field_class_index = 0`. Its inherited identity is compact branch 0, support case 1, family `rank_one`, original source `spectral_rank_one_odd.json`, and projection joint class 0. The [frame extension](spectral_number_field_projection_frame_extension.json) and [its independent audit](spectral_number_field_projection_frame_extension_audit.json) contain exactly one retained source-120 leaf with this identity. Earlier discarded alternatives remain covered by that frozen audit chain.

The complete ordinary-plus-frame system has 12 rows and six original columns. Its coefficient and augmented ranks are six, and its unique count vector is

\[
I=(0,11,26,71,215,295),
\qquad n=(14,29,9,4,3,0).
\]

The preflight reconstructs this full equality system, verifies its exact reduction, and stores a row multiplier \(y\) satisfying \(y^{\mathsf T}A=e_{71}^{\mathsf T}\), \(y^{\mathsf T}b=4\). Thus \(n_{71}=4\) follows from all original allowed columns, before absent type 295 is omitted from the pair test.

The frozen spectral factorization is

\[
\chi_S(x)=(x+5)^{41}(x-11)^{14}(x-13)q(x),
\quad
q(x)=x^3-38x^2+455x-1658.
\]

The prior [cross-factor result](spectral_number_field_cross_factor.json), SHA-256 `d70ed751810d63b4aceed1de5d1a39436235f45dd82b300ee831c0bbaf08072c`, and [its audit](spectral_number_field_cross_factor_audit.json), SHA-256 `1e59e4eecc51ba31e47ddc32dc93126313e3d25fad865eb896018b792612e802`, establish the simple rational-13 projector data and complete countspace. Their cross-factor orthogonality test passes, forcing the relative sign sums \(z_0=z_{71}=0\). The present pair constraint is stronger and does not use those zero sign sums.

## Projector kernel and relative sign

Use the single common coordinate switch from the cubic frame argument. It makes the cubic eigenvector entries \(\beta_{t(v)}\), simultaneously at every real embedding. This switch does not fix the signs of the rational 13-eigenvector. Its coordinate signs \(\sigma_v\in\{\pm1\}\) may differ between vertices of the same type.

Let \(Q\) be the entire cubic spectral projector, let \(P_{11},P_{13}\) be the rational spectral projectors, and put \(w=h_0(\theta)/m'(\theta)\), where \(m=(x+5)(x-11)(x-13)q\) is the entire minimal polynomial. If \(b_i\) is the ascending power-basis coefficient vector of \(\beta_i\), define

\[
\Gamma_{ab}=\operatorname{Tr}_{K/\mathbb Q}
\left((\theta+5)w\theta^{a+b}\right),
\qquad
c_{ij}=b_i^{\mathsf T}\Gamma b_j.
\]

Then \(((S+5I)Q)_{uv}=c_{t(u),t(v)}\). The exact weighted trace matrix is

\[
\Gamma=\frac1{1565}
\begin{pmatrix}
626&8451&118001\\
8451&118001&1676741\\
118001&1676741&24037461
\end{pmatrix}.
\]

The preflight rebuilds it from the frozen trace form and multiplication by \(\theta+5\), verifying the frame Gram-inverse identity. In present-type order \((0,11,26,71,215)\), the weighted cubic kernel is

\[
(c_{ij})=\frac15
\begin{pmatrix}
2&1&-3&-2&1\\
1&3&1&-1&3\\
-3&1&7&3&1\\
-2&-1&3&12&9\\
1&3&1&9&13
\end{pmatrix}.
\]

The old rank-one record has positive trace 1152 and unnormalized diagonals \((64,0,0,64,0,0)\) in the full allowed order. The actual projector diagonals are therefore

\[
\operatorname{diag}_{\rm type}P_{13}=(1/18,0,0,1/18,0)
\]

on the five present types. Consequently, for distinct vertices supported by \(P_{13}\),

\[
18(P_{13})_{uv}=\sigma_u\sigma_v;
\]

if either endpoint has zero diagonal, the entry is zero. Both relative products \(\pm1\) must initially remain available; they are not assumed coherent by type.

The spectral decomposition

\[
S+5I=(S+5I)Q+16P_{11}+18P_{13}
\]

gives the exact diagonal formula

\[
(P_{11})_{vv}
=\frac{5-c_{ii}-18(P_{13})_{vv}}{16},
\qquad i=t(v).
\]

The resulting present-type diagonals are

\[
\operatorname{diag}_{\rm type}P_{11}
=(9/40,11/40,9/40,1/10,3/20).
\]

They are all positive. Thus the source-69 zero-diagonal mechanism alone does not give this obstruction; the two-by-two principal minor is needed. The count-weighted traces are 14 for \(P_{11}\), one for \(P_{13}\), and 53 for \((S+5I)Q\), as required.

## Capacity contradiction

For type 71,

\[
\beta_{71}=60-\frac{23}{2}\theta+\frac12\theta^2,
\qquad c_{71,71}=\frac{12}{5},
\qquad (P_{13})_{vv}=\frac1{18},
\qquad (P_{11})_{vv}=\frac1{10}.
\]

For two distinct type-71 coordinates, write \(s=S_{uv}\in\{\pm1\}\) and \(\tau=\sigma_u\sigma_v\in\{\pm1\}\). The decomposition implies

\[
16(P_{11})_{uv}=s-\frac{12}{5}-\tau.
\]

Positivity of its two-by-two principal minor requires

\[
\left|s-\frac{12}{5}-\tau\right|\le\frac85,
\qquad
\boxed{(5s-12-5\tau)^2\le64.}
\]

| \(s\) | \(\tau\) | \((5s-12-5\tau)^2\) | Permitted |
| ---: | ---: | ---: | --- |
| \(-1\) | \(-1\) | 144 | No |
| \(1\) | \(-1\) | 4 | Yes |
| \(-1\) | \(1\) | 484 | No |
| \(1\) | \(1\) | 144 | No |

Every distinct type-71 pair must therefore have \(\tau=-1\): its two vertices have opposite rational-eigenvector signs. Among any three vertices, two of the signs agree. Equivalently, the three pair products have product one, whereas three required minus signs would have product minus one. Hence

\[
n_{71}\le2,
\]

contradicting the forced count four. No sign assignment search is involved. This is a contradiction for the complete retained leaf, not just for the earlier aggregate orthogonality witness.

## Complete local pair check

All five present types have at least two occurrences. The preflight therefore checks all 15 unordered type pairs, including each same-type pair as two distinct coordinates. Type 295 is absent and is not tested. The pairs \((0,0),(0,71),(71,71)\) each have four local \((s,\tau)\) cases; the other twelve pairs have two \(s\) cases because their rational-13 cross entry is zero. All 36 cases are stored.

Besides the decisive \((71,71)\) domain above, the test forces Seidel sign \(+1\) on \((71,215)\) and \((215,215)\). Every other pair retains both Seidel signs, and all relative products remain allowed where applicable. These additional forced signs are unnecessary for the capacity contradiction. No compatibility search across pairs is run; the only collective step is the proved two-sign capacity bound.

## Verification and cost

The [producer](spectral_number_field_pair_support_preflight.py) has SHA-256 `9b8bbf72c2350b9f46c0ca986a8f66f6abed080b8fe520f8a4f8002a231adb12`; its [complete output](spectral_number_field_pair_support_preflight.json) has SHA-256 `1302c5eba091dd3ac9806ee9a07f291a9231d0e313663feb3f6cab05c6647221`. Its manifest binds 171 inherited files. It verifies the original six-column count system and type-71 count certificate, all leaf identities, rational-13 normalization, cubic trace matrices, both projector diagonal lists, all 15 pair domains, and the integer capacity certificate. It does no arithmetic on another parent.

Exactly one preflight process ran under a one-CPU-second budget including imports and output, with a 0.75-second working deadline reserving time for output. It completed in 0.156915 process CPU seconds before output and 0.157788 after output. External timing reports 0.13 user, 0.04 system, and 0.26 wall seconds; the command exited successfully. No LP, new square decision, factorization, sign assignment enumeration, integer-count search, or graph search was run.

The [independent numerical auditor](spectral_number_field_pair_support_preflight_numeric_audit.py), SHA-256 `19fa213aef50a37c135a8cd3d3f81c22b6576105d13f6f6d452880f9f20c43c0`, was authored separately and does not import the producer, an earlier auditor, Sage, or a solver. It reconstructs the cubic weight using polynomial Euclid for the full minimal derivative and Newton power sums, rebuilds all ordinary and frame count rows, and verifies count uniqueness by integer elimination. It also recomputes the rational-13 diagonal from the original deletion polynomial divided by the full minimal derivative at 13, all 15 type pairs and 36 sign cases, and the complete source-120 leaf identity. Its [output](spectral_number_field_pair_support_preflight_numeric_audit.json) has SHA-256 `75c077cde0cadcce2286c50e1846e16408c14778c3722b0c59de4ed329af0aa4`.

Exactly one independent audit process ran under the separate one-CPU-second budget including imports and output, with the same 0.75-second working deadline. It completed with `audit_complete`, `independent_arithmetic_pass`, `source120_whole_parent_contradiction`, and all six specific coverage and reconstruction flags true, and `failure = null`. Internal process CPU before output was 0.123261 seconds. External timing, including output, reports 0.10 user, 0.03 system, and 0.18 wall seconds; the command exited successfully. Neither numerical process was replayed.

The fresh theory audit used hand algebra only. Preparation, read-only hashing and schema inspection, and theoretical review are outside the numerical-pass budgets. The previous source-69 and cross-factor artifacts remain frozen. The exclusion proved here concerns source 120 only.
