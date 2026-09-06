# Source-968 integer count preflight

Three exact integer combinations of the complete count equations force the type-75 count \(h=n_{75}\) to be a multiple of 3 strictly between 3 and 6. The complete retained leaf therefore has no nonnegative integer count vector. The three certificates, their 24 column products and three target products, and the full affine solution passed independent hand review and then one bounded producer execution and one separate independent audit. Both numerical runs passed. The [completed closure record](spectral_quadratic_field_no_integer_source968_preflight_closure.md) records the exact output hashes, commands and timing; the original verification plan below is retained for provenance.

## Complete scope

The frozen [B22 frame](spectral_quadratic_field_frame.json), [profile](spectral_quadratic_field_profile.json) and [complete independent audit](spectral_quadratic_field_audit.json) cover two source-968 field leaves. Both belong to inherited branch 0, support case 1, family `rank_two`, original projection joint class 3 in [the low-rank source record](spectral_low_rank_projection_screen_record/source-968.json). Leaf 0, field-class list \([0]\), is the sole retained leaf. Its complete allowed order is

\[
I=(1,3,5,13,14,25,59,75).
\]

Leaf 1 has field-class list \([1]\), the sole type 2, and audited infeasible status. There are no omitted all-zero leaves or support-rejected branches at this stage. Earlier projection and deletion completeness remain inherited from the frozen completed audit chain. The new argument retains all eight columns, including the two zero coordinates in the saved feasible witness.

| Frozen input | SHA-256 |
| --- | --- |
| B22 frame | `a4ebd099284b8c711ff8c1a39360dfb738f5ee9f4a5a41b366cd9968469f61c0` |
| B22 profile | `8b9d54ec4ce517de4e17906bd9e2e545db8510792d2c68fc6da64ed094743ce4` |
| B22 independent audit | `9f4465bbdd6f21a3b14cc1ca485846180f8d5aebbb49e8ecd79f6cf6d2ef4158` |
| Factor profile | `23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff` |
| Source-968 low-rank record | `538f97fcef49e1ff1e32783498408ba80c7a46a9a2bad1473183e1619c2ffac8` |
| Source-968 ordinary record | `31c9be06c23114be685b1db2e27390c14bc500e828d8b99f750eddc8b9cbaecc` |

The [ordinary record](spectral_deletion_resume_record/2189805234164641a8a94b203602a6ae765294bf5e35f10e890343d1616768f3.json) has all 103 deletion types. Its spectrum key is the SHA-256 of the compact JSON encoding of its 18 descending `F_coefficient` entries.

## Spectrum and count matrix

The [factor metadata](spectral_resultant_squareclass_profile.json) gives

\[
\begin{aligned}
q(x)&=x^2-21x+94,\\
r(x)&=x^2-24x+139,\\
\chi(x)&=(x+5)^{41}(x-11)^{10}(x-13)^2q(x)r(x)^2,\\
m(x)&=(x+5)(x-11)(x-13)q(x)r(x).
\end{aligned}
\]

The \(q\)-roots are simple; the \(r\)-roots each have multiplicity two. The proof uses ordinary counts and the existing \(q\)-norm equation, without constructing any projector realization.

Write \(y=(x-11)/2\) and \(h_t(x)=64Q_t(y)\). The seven ordinary entries below are the descending coefficients of \(Q_t\); the last entry is the scaled quadratic norm.

| Type | Ordinary column | Scaled norm |
| --- | --- | --- |
| 1 | \((1,1,-8,-3,18,-3,-4)\) | 2 |
| 3 | \((1,1,-8,-3,19,-3,-7)\) | \(-5\) |
| 5 | \((1,1,-8,-2,14,1,-4)\) | 18 |
| 13 | \((1,1,-8,-2,17,-2,-7)\) | \(-45\) |
| 14 | \((1,1,-8,-2,18,-8,0)\) | \(-8\) |
| 25 | \((1,1,-8,-1,15,-6,0)\) | \(-28\) |
| 59 | \((1,1,-8,1,8,0,0)\) | \(-32\) |
| 75 | \((1,1,-8,1,13,-8,0)\) | 80 |

The full eight-row target is

\[
b=(59,59,-472,-139,1018,-160,-320,0)^{\mathsf T}.
\]

In \(K=\mathbb Q(\theta)\), \(q(\theta)=0\), the frozen square-root coefficients \(\beta_t=u_t+v_t\theta\), in order \(I\), are

\[
(u_t,v_t)=(1,0),\;(-4,1/2),\;(3,0),\;(-12,3/2),\;(-7,1),\;(-9,1),\;(11,-1),\;(-3,1).
\]

They satisfy \(h_t(\theta)=\beta_t^2h_1(\theta)\), where \(h_1(\theta)=-595+41\theta\ne0\). Twice the norm \(u_t^2+21u_tv_t+94v_t^2\) gives the final column entry. The corresponding target is zero.

## Three direct certificates

Let \(A\) be the complete eight-row matrix in the table, with columns ordered by \(I\). Use the three integer row multipliers

\[
\begin{aligned}
\lambda_D&=(-1496,0,0,248,152,94,53,-1),\\
\lambda_L&=(-3374,0,0,774,349,164,59,6),\\
\lambda_U&=(-1948,0,0,388,203,98,63,2).
\end{aligned}
\]

Their exact column products and target products are

\[
\begin{array}{c|rrrrrrrr|r}
&1&3&5&13&14&25&59&75&\lambda b\\\hline
\lambda_D A&0&0&0&78&0&0&0&-104&0\\
\lambda_L A&-130&0&0&0&0&-65&0&1105&3510\\
\lambda_U A&0&0&0&0&130&65&0&455&1950.
\end{array}
\]

Dividing the first equation by 26 and the other two by 65 gives

\[
\boxed{
3n_{13}=4h,\qquad
17h=54+2n_1+n_{25},\qquad
7h=30-2n_{14}-n_{25},\qquad h=n_{75}.
}
\]

If all counts are nonnegative integers, the first equality implies \(3\mid h\). The remaining two imply

\[
\frac{54}{17}\le h\le\frac{30}{7}.
\]

Since \(54>3\cdot17\) and \(30<6\cdot7\), this puts \(h\) strictly between the consecutive multiples 3 and 6. The contradiction excludes the entire retained leaf. No count-vector enumeration or sign choice is involved.

## Complete affine solution

The full rational equality space has rank 6 and dimension 2. With \(f=n_{25}\), \(g=n_{59}\), and \(h=f+2g\), it is

\[
n=\left(
-27+8f+17g,\;
48-4f-8g,\;
23-\frac{10f+23g}{3},\;
\frac{4f+8g}{3},\;
15-4f-7g,\;
f,\;g,\;f+2g
\right).
\]

Independent hand substitution checks the constant and both directions in all eight rows. For completeness, the auxiliary integer multipliers

\[
\begin{aligned}
\mu_1&=(272,0,0,-90,-30,-10,1,-1),\\
\mu_{14}&=(-3962,0,0,712,402,212,127,3),\\
\mu_h&=(-2014,0,0,324,199,114,64,1)
\end{aligned}
\]

give, respectively,

\[
26(n_1-8h-g)=-702,\quad
130(n_{14}+4h-g)=1950,\quad
65(h-f-2g)=0.
\]

Together with \(\lambda_D\), these fix \(n_1,n_{13},n_{14},h\) in terms of \(f,g\). The total-count and ordinary constant-coefficient rows then uniquely determine \(n_3,n_5\): their coefficient matrix is \(\left(\begin{smallmatrix}1&1\\7&4\end{smallmatrix}\right)\), with determinant \(-3\). Thus the displayed affine solution is complete. The main contradiction needs only the three direct certificates.

## Original bounded verification plan

All new artifacts will have prefix `spectral_quadratic_field_no_integer_source968`. The proposal is one standard-library exact-rational producer with a 0.75-second working deadline and a one-second total process CPU limit, including imports and output, followed by one genuinely independent checker with the same limits. The separate checker will be written from the raw frozen records without reading, importing or replaying the producer implementation. Each program will receive static review before its sole authorized launch.

The producer will bind the six raw input hashes above and the completed B22 incoming audit; verify both complete leaf identities, their domains and inherited branch; reconstruct \(\chi,m,h_t\) and the ordinary target from the raw \(F\)-polynomial and factor data; verify every frozen square identity and norm; retain all 64 count-matrix entries and all eight target entries; and check the three direct certificates, exact divisibility and interval arithmetic, coefficient/augmented rank 6 and the complete affine solution. Earlier infeasibility proofs remain frozen audit premises.

Expected output fields include `source_id=968`, producer completion flags, a pending-independent-audit flag, exact input digests, both incoming leaf identities and statuses, the complete retained type order, all polynomial/count data, all three multipliers with their 24 column products and three target products, the three normalized count identities, the exact interval bounds, the multiple-of-three contradiction, and full affine/rank certificates. Output will be atomic and completion flags will be cleared on an exception. One-second total CPU enforcement will remain active through output.

There will be no kernel or pair calculation, LP, integer or polynomial factorization, new field-square classification, count-vector enumeration, sign enumeration, previous-proof replay or arithmetic on another source. A completed source exclusion will be recorded only after numerical PASS, separate independent audit PASS and final review.
