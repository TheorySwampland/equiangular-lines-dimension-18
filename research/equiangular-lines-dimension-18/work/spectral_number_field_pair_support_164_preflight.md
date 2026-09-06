# Source-164 pair-support obstruction

Source 164 is excluded by its full count equations and two prescribed type pairs. Type 267 is incompatible with the required type 0, so its count must be zero. The count equations then require at least four type-233 coordinates, while positivity permits at most two. The independent [pure-theory review](spectral_number_field_pair_support_164_preflight_theory_audit.md), exact [production certificate](spectral_number_field_pair_support_164_preflight.json), and independent [arithmetic audit](spectral_number_field_pair_support_164_preflight_audit.json) all pass.

This B25 diagnostic concerns source 164 alone. The six completed B24 source-235 files remain frozen. The new [producer](spectral_number_field_pair_support_164_preflight.py) completed its single launch with a 1.5-second working limit and a hard total limit of two process CPU seconds, including imports and JSON output. It evaluated only the type pairs \((267,0)\) and \((233,233)\); it did not enumerate the 91 possible unordered type pairs.

## Full leaf and count domain

The frozen [frame record](spectral_number_field_projection_frame_extension.json) and its [independent audit](spectral_number_field_projection_frame_extension_audit.json) certify that source 164 has exactly one surviving leaf, with norm class 0, number-field class 0, inherited branch 0, original support case 1, and projection joint class 0 of `spectral_rank_one_odd.json`. Its full allowed order is

\[
I=(0,1,11,19,20,28,29,45,74,144,181,233,267).
\]

The complete ordinary-plus-frame system has 13 columns and 13 rows: seven ordinary coefficient equations and six frame equations. The frozen [cross-factor preflight](spectral_number_field_cross_factor_preflight.md) reports rank 8 and affine dimension 5, with free counts

\[
(t,u,v,w,s)=(n_{74},n_{144},n_{181},n_{233},n_{267}).
\]

The new certificate reconstructs the full matrix, tracks exact row operations, and verifies original-row multiplier certificates for

\[
\begin{aligned}
n_0-2n_{74}-4n_{144}-2n_{181}-2n_{233}-2n_{267}&=10,\\
n_{29}+n_{74}-n_{233}-2n_{267}&=-4.
\end{aligned}
\]

Thus every nonnegative solution has \(n_0\ge10\). If the first pair obstruction forces \(n_{267}=0\), the second identity gives \(n_{233}=4+n_{29}+n_{74}\ge4\). The argument uses the full count domain and does not specialize to the stored witness.

## Spectral and projector data

The spectrum and square-free minimal polynomial are

\[
\begin{aligned}
\chi_S(x)&=(x+5)^{41}(x-7)(x-11)^9(x-13)^5q(x),\\
m(x)&=(x+5)(x-7)(x-11)(x-13)q(x),\\
q(x)&=x^3-34x^2+371x-1306.
\end{aligned}
\]

The cubic is irreducible modulo 5 and has discriminant 7396. The ordinary normalization \(h_i(x)=64Q_i((x-11)/2)\) gives projector diagonals \((E_\lambda)_{ii}=h_i(\lambda)/m'(\lambda)\), with

\[
m'(7)=-9216,\qquad m'(11)=1024,\qquad m'(13)=-6912.
\]

In allowed order,

\[
\begin{aligned}
16\operatorname{diag}(E_{11})&=(3,1,1,4,1,1,0,0,0,0,0,0,0),\\
108\operatorname{diag}(E_{13})&=(10,16,10,0,18,16,16,10,18,10,16,10,0),\\
a&=(1,1,1,0,3,1,2,2,0,2,4,4,0),\\
\operatorname{diag}(E_7)&=a^2/144.
\end{aligned}
\]

The rank-one normalization is checked against the frozen diagonal \(D_i=-h_i(7)=64a_i^2\) and trace 9216. Evaluating the original count target at \(-2\) verifies \(\sum_i n_i a_i^2=144\) for every feasible count vector. The producer verifies the given magnitudes by resquaring; the independent auditor reconstructs the certified integer magnitudes from the raw diagonals. Neither performs a new square-class decision.

The common cubic switching argument in the theory audit gives a Seidel matrix \(S'\) and a cubic contribution

\[
C_{jk}=\operatorname{Tr}_{K/\mathbb Q}
\left(\frac{h_0(\theta)}{m'(\theta)}(\theta+5)
\beta_{t(j)}\beta_{t(k)}\right),
\qquad K=\mathbb Q(\theta),\quad q(\theta)=0.
\]

To justify the signs, normalize the rank-one cubic projector over \(K\) at an actual type-0 coordinate, which exists because \(n_0\ge10\). The certified relation \(h_i(\theta)=h_0(\theta)\beta_i^2\) makes each normalized coordinate \(r_j\) satisfy \(r_j^2=\beta_{t(j)}^2\). Every allowed \(\beta_i\) is nonzero, so \(r_j/\beta_{t(j)}\) is a root of \(z^2=1\) in a field and equals the rational number \(+1\) or \(-1\). Every embedding fixes it. Thus one rational sign per actual coordinate works at all three cubic embeddings and for every allowed type. The eigenvalue-7 vector then retains its own coordinate signs:

\[
(E_7)_{jk}=\sigma_j\sigma_k\frac{a_{t(j)}a_{t(k)}}{144},
\qquad \sigma_j\in\{-1,1\}.
\]

Define

\[
L=S'+5I-C-12E_7=16E_{11}+18E_{13}\succeq0.
\]

Its diagonal and the corresponding cubic diagonal are

\[
\begin{aligned}
d&=(14/3,11/3,8/3,4,4,11/3,8/3,5/3,3,5/3,8/3,5/3,0),\\
\operatorname{diag}(C)&=(1/4,5/4,9/4,1,1/4,5/4,2,3,2,3,1,2,5).
\end{aligned}
\]

For any type and fixed eigenvalue-7 sign, an off-diagonal entry of \(L\) is at most \(d-4\). Positivity on the all-ones vector of a block of size \(k\) gives \(k\le4/(4-d)\) when \(d<4\). Nonzero-amplitude types have two sign classes; zero-amplitude types have one. This yields the following universal capacities, without enumerating any signs or count vectors:

| Type | Residual diagonal \(d\) | Capacity in one sign class | Total type capacity |
| --- | --- | --- | --- |
| 1, 28 | \(11/3\) | 12 | 24 |
| 11, 29, 181 | \(8/3\) | 3 | 6 |
| 45, 144, 233 | \(5/3\) | 1 | 2 |
| 74 | 3 | 4 | 4 |
| 267 | 0 | 1 | 1 |

The formula provides no finite capacity for types 0, 19, or 20. Only the type-233 capacity is needed for the obstruction.

## Two prescribed pairs

The weighted cubic trace form in the basis \((1,\theta,\theta^2)\) is

\[
U=\frac14
\begin{pmatrix}
1&11&125\\
11&125&1475\\
125&1475&18141
\end{pmatrix}.
\]

The diagnostic reconstructs this from the frozen trace moments and the cubic recurrence. With \(\beta_0=1\), \(\beta_{267}=139-24\theta+\theta^2\), and \(\beta_{233}=(128-23\theta+\theta^2)/2\), the only two kernel products needed are

\[
C_{267,0}=0,\qquad C_{233,233}=2.
\]

At type 267, both repeated projector diagonals and the eigenvalue-7 amplitude vanish. Their entire rows vanish, so any type-267/type-0 pair would satisfy \(S'_{267,0}=C_{267,0}=0\). The count inequality \(n_0\ge10\) guarantees the second coordinate exists. Therefore \(n_{267}=0\).

For two distinct type-233 coordinates with the same eigenvalue-7 sign, the known spectral contribution is

\[
C_{233,233}+12(E_7)_{jk}=2+\frac43=\frac{10}3.
\]

Their residual diagonal is \(5/3\), so the Cauchy inequality for \(L\) would require \(S'_{jk}\ge10/3-5/3=5/3>1\), which is impossible. Each sign class therefore has at most one coordinate, and \(n_{233}\le2\). The full count identities require \(n_{233}\ge4\), a contradiction. The exact input and row-certificate verification, together with audited sole-leaf coverage, excludes source 164.

## Certificate and cost

The JSON certificate records `count`, `spectrum`, `rational_root`, `projector`, `cubic`, `zero_pair`, and `same_type_pair`, together with complete inherited leaf identity, all eleven input hashes, producer hash, process budget, and search counters. The count block contains all original columns and targets, the complete augmented RREF, rank and free coordinates, and both length-13 original-row multipliers. The cubic block states both the full common-coordinate switch and its compatibility across every embedding. The rational-root block keeps the eigenvalue-7 signs independent at every coordinate.

Before launch, independent theory and static source reviews both passed. The tracked elimination has eight pivots on 13 rows of width 27, giving at most 2592 multiply-subtract steps in row elimination. The conservative prelaunch estimate was below 10000 rational multiplications and 0.25 process CPU seconds. The one actual production launch used **0.058136 process CPU seconds**, including imports and JSON output; the JSON records 0.057805 seconds before output. Both the 1.5-second working limit and the absolute two-second total limit were respected.

The separately written [independent checker](spectral_number_field_pair_support_164_preflight_audit.py) passed its one authorized launch in **0.060793 process CPU seconds**, including imports and full JSON output. It reconstructs \(h_0/m'\) modulo the cubic by inverting the rational coefficient map for multiplication by \(m'(\theta)\), then evaluates field traces through Newton's identities. The two reduced trace integrands are

\[
\begin{aligned}
\frac{h_0(\theta)}{m'(\theta)}(\theta+5)\beta_{267}\beta_0
&=\frac{318}{43}-\frac{117}{86}\theta+\frac5{86}\theta^2,\\
\frac{h_0(\theta)}{m'(\theta)}(\theta+5)\beta_{233}^2
&=\frac{22}{43}-\frac{11}{86}\theta+\frac1{86}\theta^2.
\end{aligned}
\]

Using \((\operatorname{Tr}(1),\operatorname{Tr}(\theta),\operatorname{Tr}(\theta^2))=(3,34,414)\), this independently yields

\[
C_{267,0}=\frac{1908-3978+2070}{86}=0,
\qquad
C_{233,233}=\frac{132-374+414}{86}=2.
\]

The auditor binds all eleven producer inputs and the producer's program and output. It rebuilds the ordinary target from the spectral multiplicities, reconstructs the complete frame matrix from its independent trace form, checks the full rank-8 count system and both length-13 original-row multipliers, and supplies a further full-row multiplier certificate for the squared norm 144. It verifies all thirteen cubic square identities and projector diagonals, all reported same-type capacities, both common-switch flags, the two prescribed pair contradictions, and complete inherited leaf coverage.

The total new mathematical process cost is **0.118929 CPU seconds**, comprising exactly one producer and one independent auditor. Both respect their 1.5-second working and two-second total limits. Each evaluates exactly two prescribed deletion-type kernel entries. No producer replay, linear program, count or sign-vector enumeration, global pair search, or graph search ran.
