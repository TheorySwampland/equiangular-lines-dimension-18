# Quadratic survivor readiness

Metadata inspection of the frozen [B22 frame](spectral_quadratic_field_frame.json) and [complete independent audit](spectral_quadratic_field_audit.json) identifies nine retained parents, each with exactly one retained field leaf. All retained leaves have inherited branch index 0, joint leaf index 0, and field class vector `[0]`. Their complete ordered type lists are recorded below; the total is 77 allowed columns. No parent-union domain is substituted for a branch.

| Source | Support case | Old projection joint class | Complete retained deletion index | Type count | Other B22 field leaf |
| --- | --- | --- | --- | ---: | --- |
| 12 | 1 | 5 | 0, 4, 6, 10, 47 | 5 | Leaf 1: 25, infeasible |
| 13 | 1 | 3 | 1, 2, 7, 11, 13, 19, 27 | 7 | None |
| 16 | 2 | 5 | 1, 5, 7, 10, 25, 31, 35, 73, 82, 91, 100, 130, 147, 193, 212 | 15 | Leaf 1: 71, 151, infeasible |
| 19 | 1 | 0 | 1, 4, 10, 49, 82, 107 | 6 | Leaf 1: 8; leaf 2: 27; both infeasible |
| 25 | 1 | 2 | 0, 3, 26, 35, 78, 80 | 6 | None |
| 334 | 1 | 1 | 0, 2, 3, 16 | 4 | None |
| 891 | 1 | 5 | 0, 3, 12, 15, 17, 27, 38, 54, 60, 73, 88, 89, 102, 103, 129, 142, 152, 164 | 18 | Leaf 1: 31; leaf 2: 134; both infeasible |
| 968 | 1 | 3 | 1, 3, 5, 13, 14, 25, 59, 75 | 8 | Leaf 1: 2, infeasible |
| 1105 | 1 | 5 | 4, 6, 26, 41, 69, 98, 140, 159 | 8 | Leaf 1: 28; leaf 2: 63; both infeasible |

Each inherited identity has family `rank_two` and original source file `spectral_low_rank_projection_screen_record/source-<source>.json`, whose exact digest is bound by the B22 audit. Source 16 additionally inherits rejected support case 1 / old joint class 4; source 19 inherits rejected support case 2 / old joint class 1. The other seven have no support-rejected branch at this stage. Every earlier exclusion remains inherited from the frozen preceding audit chain.

## Selected parent

Sources 334 and 12 were selected for hand inspection because they have the two smallest complete retained type sets, with four and five types. The repeated rational projector ranks of source 12 are (3,7,6) at eigenvalues (9,11,13). Source 334 has ranks (14,2) at (11,15). Both have rank 41 at (-5), and each selected quadratic has simple conjugate roots. A simple root of the minimal polynomial is not treated as evidence of a rank-one projector.

The source-12 hand calculation gives a complete parent exclusion: its full count equations force five type-47 coordinates, but a positive semidefinite residual projector permits at most three. The [independent theory audit](spectral_quadratic_field_no_integer_preflight_theory_audit.md) verifies the derivation and complete two-leaf coverage. Numerical certification is restricted to this parent only.

## Source 334 hand boundary

For source 334 the unique retained ordinary/frame system, in type order ((0,2,3,16)), gives

\[
A=\begin{pmatrix}
1&1&1&1\\
1&1&1&1\\
-8&-8&-8&-8\\
-4&-3&-2&3\\
16&15&12&4\\
4&-1&-14&14
\end{pmatrix},
\qquad
t=(59,59,-472,-192,896,0)^{\mathsf T}.
\]

Writing the fourth count as (d), hand subtraction of the first, fourth and fifth equations gives (c=2-5d/2, b=40-2d, a=17+7d/2). The last equation becomes (65d=0), so the unique real count vector is ((17,40,2,0)).

Here (q=x^2-21x+94), (m=(x+5)(x-11)(x-15)q), and (h_i=16Q_i((x-11)/2)). The frozen amplitudes in the selected order are (1, 7/2-\theta/4, 6-\theta/2, 8-\theta/2). Hand evaluation gives the weighted quadratic diagonal values (1,1/4,2,2). The same residual-projector capacity inequality used for source 12 does not contradict any positive count in ((17,40,2,0)). The rank-two eigenvalue-15 projector is supported on the forty type-2 coordinates; further constraints on its compatibility with the rank-fourteen eigenvalue-11 projector would be needed.

Source 334 is not excluded by this readiness note. No source-334 mathematical program, kernel scan, LP, count enumeration, or sign search is authorized or executed. The source-334 hand calculation has not received the independent numerical review applied to source 12.

## Authorized exact scope

Only source 12 enters the mathematical program: all five allowed columns, all seven ordinary/frame rows, both complete incoming B22 leaf identities, five original deletion transforms, five frozen square identities, fifteen unordered quadratic kernel entries, every allowed type's rational-projector diagonals, the exact count left inverse, and the short capacity certificate. The fixed actual spectrum and full minimal polynomial are reconstructed from metadata. The only coordinate switch is the common switch of both embeddings of its simple quadratic field; no sign parametrization is assumed for the repeated rational projectors.

The production preflight is authorized for one run with a one-second whole-process CPU limit and a 0.75-second working deadline, including imports. One genuinely independent standard-library arithmetic checker is separately authorized for at most one CPU second. There is no LP, new field-square classification, integer or polynomial factorization, count-vector enumeration, sign assignment search, or arithmetic on another parent. Original B22 artifacts remain frozen. Execution status and actual timing belong to the [source-12 certificate record](spectral_quadratic_field_no_integer_preflight.json) and its independent audit, rather than to this prospective selection note.
