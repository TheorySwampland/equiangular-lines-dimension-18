# Source-217 integer count preflight

The sole retained source-217 field leaf forces \(n_{226}=3/4\). This follows from an explicit integer combination of the seven ordinary count rows and excludes any integer count vector in the leaf. The certificate and complete affine parametrization pass independent hand review. A new numerical verification and its separate independent audit are still required before this preflight is recorded as a completed parent exclusion.

The requested kernel investigation became unnecessary once this count obstruction was found. No new kernel or pair calculation, LP, count enumeration or sign enumeration is proposed. No mathematical program was run in the hand preflight.

## Exact scope

The frozen [quadratic field frame output](spectral_quadratic_field_remaining_frame.json), [profile](spectral_quadratic_field_remaining_profile.json) and [independent audit](spectral_quadratic_field_remaining_audit.json) cover 179 source-217 joint leaves in three inherited branches, with branch sizes 72, 59 and 48. Exactly one leaf remains rationally feasible; the other 178 are already certified infeasible. Three further original rank-one support cases were rejected before these field leaves were formed.

The retained leaf has inherited branch 0, support case 1, original rank-one projection joint class 0, new joint leaf index 4, and field-class list \([4]\). Its complete allowed order is

\[
I=(8,9,20,49,194,211,226,273).
\]

These eight columns must all be retained. The previous witness has six positive entries; that support is not the complete domain.

| Frozen input | SHA-256 |
| --- | --- |
| Quadratic field frame output | `c3f45fc7b2686c22abe4adb4ab3674fc8bca15706337127192eee3b3e4b406da` |
| Quadratic field profile | `4ea8a2ea02deb12f8318ff17571a84e9fcb93616dd6386a66bd35805265e95a8` |
| Independent audit | `e7e32ec0b928366ba5371d7d0e63b6ebeb901d0d12932c71e266a825e4602917` |
| Source-217 ordinary record | `a4e86ca4fa63f9310491db85ba99d5411241004562c8c8aebb99509c587d9194` |

The [ordinary record](spectral_deletion_resume_record/b2079bf244c5bbc373b36b2d1fba43f2264ee24f722a50906a3b912e8e0f6a7e.json) contains all 274 ordinary types. The source and its original rank-one branch are bound to [spectral_rank_one_odd.json](spectral_rank_one_odd.json), SHA-256 `669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e`.

## Spectrum

The [factor profile](spectral_resultant_squareclass_profile.json) gives

\[
\begin{aligned}
q(x)&=x^2-19x+82,\\
m(x)&=(x+5)(x-9)(x-11)(x-13)(x-15)q(x),\\
\chi(x)&=(x+5)^{41}(x-9)(x-11)^{11}(x-13)^2(x-15)^2q(x).
\end{aligned}
\]

The only simple rational eigenvalue is 9. The eigenspaces at 13 and 15 each have dimension two, and the repeated eigenspaces at 11 and \(-5\) have dimensions 11 and 41. A projector argument would have to preserve those dimensions rather than replace the 13- or 15-eigenspaces by coordinate signs. The present count proof does not use a projector realization.

For completeness, in the allowed order \(I\), the rational 9-eigenvector magnitudes can be normalized as \((0,1,0,0,1,0,2,0)\), with independent signs per nonzero coordinate and projector normalization 21. The frozen class is 1, its positive rank-one diagonals are 256 times the squares of these magnitudes, and \(m'(9)=5376=256\cdot21\). No signs are assigned or searched.

## Complete count matrix

The seven ordinary entries are the descending coefficients of \(Q_t(y)\), where

\[
h_t(x)=64Q_t\!\left(\frac{x-11}{2}\right).
\]

The final row is the frozen scaled field norm. The full eight-row columns are:

| Type | Ordinary column | Scaled norm |
| --- | --- | --- |
| 8 | \((1,2,-6,-9,8,7,-3)\) | 8 |
| 9 | \((1,2,-6,-9,9,4,-3)\) | \(-1\) |
| 20 | \((1,2,-6,-9,11,7,-6)\) | \(-1\) |
| 49 | \((1,2,-6,-8,8,6,-3)\) | \(-9\) |
| 194 | \((1,2,-6,-5,6,0,0)\) | 6 |
| 211 | \((1,2,-6,-5,8,3,-3)\) | 6 |
| 226 | \((1,2,-6,-5,13,-5,0)\) | \(-1\) |
| 273 | \((1,2,-6,0,5,-2,0)\) | \(-4\) |

The complete target is

\[
b=(59,118,-354,-490,583,312,-264,0).
\]

The field norm is computed in \(K=\mathbb Q(\theta)\), \(\theta^2-19\theta+82=0\). The certified square roots, in the same order, have coefficient vectors

\[
(1,0),\quad(5/4,-1/8),\quad(5/4,-1/8),\quad
(15/4,-3/8),\quad(7/2,-1/4),\quad(7/2,-1/4),\quad
(5/4,-1/8),\quad(6,-1/2).
\]

For \(\beta=u+v\theta\), its norm is \(u^2+19uv+82v^2\). Multiplication by 8 gives exactly the final column entries in the table. The norm target is zero. The proof below assigns multiplier zero to this row, but it remains part of the complete recorded count system.

## Exact obstruction

The integer multiplier on the seven ordinary rows is

\[
\boxed{\lambda=(-13,0,0,1,3,1,3).}
\]

Its values on all eight allowed columns are

\[
(0,0,0,0,0,0,16,0).
\]

Its target value is

\[
-13(59)-490+3(583)+312+3(-264)=12.
\]

Every count vector satisfying the full leaf equations therefore satisfies

\[
16n_{226}=12,
\qquad\text{hence}\qquad
\boxed{n_{226}=\frac34.}
\]

An occurrence count is an integer, so this is impossible. Nonnegativity, a particular feasible witness, and any unknown eigenvector signs are unnecessary for the contradiction.

## Complete affine space

The same hand calculation recovers the full rational equality space. Let \(f=n_{211}\) and \(h=n_{273}\). Then

\[
\begin{aligned}
n_8&=1/4+h,& n_9&=35/4+f+2h,\\
n_{20}&=39-f-h,& n_{49}&=1-h,\\
n_{194}&=37/4-f-2h,&n_{211}&=f,\\
n_{226}&=3/4,&n_{273}&=h.
\end{aligned}
\]

The full nonnegative region is

\[
0\le h\le1,
\qquad0\le f\le\frac{37}{4}-2h.
\]

The other coordinate inequalities follow from these bounds. The frozen witness is the point \(f=h=0\), which explains its six positive coordinates. The fractional value of \(n_{226}\) persists everywhere in the equality space.

## Bounded verification plan

The authorized producer is one exact-rational process with a 0.75-second working deadline and a one-second total process CPU limit, including imports and output. A separate independent verifier will have the same budget and will not replay the producer implementation.

The producer should bind the complete source-217 frame/profile/audit input chain, check all 179 old leaf identities and statuses, and identify the sole retained leaf without mixing domains. It should reconstruct the full characteristic and minimal polynomials, the original \(h_t\) values and ordinary target, all eight allowed columns and all eight count rows, and verify the displayed integer multiplier against every column and the target. The affine parametrization can be verified directly, with a small exact rank certificate if needed.

Expected output fields include `source_id`, `assessment_complete`, the complete retained leaf identity, all 179 inherited status records, the full eight-row matrix and target, the original polynomial reconstruction, the seven-row multiplier and all eight column products, and the forced numerator/denominator \((3,4)\). The producer must retain an explicit pending-independent-audit status. Exceptions must clear its completion flags, and output should be written atomically with time reserved for serialization.

The separate auditor should reconstruct the ordinary coefficient certificate from the raw frozen polynomials and verify the complete surviving domain. A completed source exclusion is recorded only after numerical PASS and final review. No kernel or pair test, LP, count-vector enumeration or sign enumeration is needed.
