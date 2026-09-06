# Source-235 pair-support obstruction

The prescribed pair of deletion types 338 and 1 excludes source 235. The audited count equations force both types to occur. Three zero projector diagonals then force their switched Seidel entry to equal the weighted cubic projector entry, which is exactly 2. This contradicts the required off-diagonal values \(\{-1,1\}\).

This B24 extension uses the frozen B21 frame certificate and the frozen B23 source-235 cross-factor certificate. It does not change their earlier conclusions or files. The new [production certificate](spectral_number_field_pair_support_extension.json) verifies the arithmetic and inherited coverage; the independent [theory audit](spectral_number_field_pair_support_extension_theory_audit.md) establishes the common-switch and zero-row arguments. The independent [numerical audit](spectral_number_field_pair_support_extension_audit.json) passes using a different reconstruction of the cubic trace.

## Inherited coverage

The [frame extension](spectral_number_field_projection_frame_extension.json) and its [independent audit](spectral_number_field_projection_frame_extension_audit.json) certify complete coverage of the inherited alternatives for source 235. Exactly one leaf survives, with identity

\[
(\text{source},\text{norm class},\text{number-field class})=(235,9,0).
\]

Its inherited rational projection identity is branch 1, support case 2, family `rank_one`, source `spectral_rank_one_odd.json`, and projection joint class 1. The frame audit verifies the full projection source and support-case binding, the complete cubic square-root certificate, and the full frame equations. The [B23 extension](spectral_number_field_cross_factor_extension.json) and its [independent audit](spectral_number_field_cross_factor_extension_audit.json) preserve this sole-leaf coverage and certify its unique nonnegative count vector.

The new production binds the hashes of both B21 frame programs and outputs; all five B23 source-235 files; both rational rank-one programs and outputs; and the original complete ordinary record. Its `input_sha256` contains the complete list. It verifies the retained leaf and union identities directly and checks the bound audit flags. Thus exclusion of this leaf excludes the parent source 235; this argument makes no assertion about any other source.

## Required count

The complete allowed deletion order is

\[
I=(1,9,10,33,82,169,261,338,360,434,519).
\]

There are seven ordinary count equations and six cubic frame equations. The production rebuilds all 13 rows from the original ordinary deck and the frozen frame columns, then verifies the four B23 original-row multiplier identities

\[
\begin{aligned}
n_{169}+n_{360}&=0,\\
n_{82}+2n_{519}&=2,\\
n_{33}-n_{360}+n_{434}&=2,\\
n_{261}+n_{360}-n_{434}-n_{519}&=-3.
\end{aligned}
\]

Half the second identity plus the third and fourth gives

\[
n_{33}+\frac12 n_{82}+n_{261}=0.
\]

Nonnegativity therefore forces \(n_{33}=n_{82}=n_{169}=n_{261}=n_{360}=0\), and the displayed equations give \(n_{519}=1\), \(n_{434}=2\). Adding these forced zeros to the original equations gives coefficient rank 11 and the unique nonnegative solution

\[
n=(10,33,12,0,0,0,0,1,0,2,1).
\]

The new certificate stores every original row and column, each of the four rational row multipliers, the derived nonnegative zero-sum multiplier, and the unique solution. It rechecks every original equation at that solution. In particular, there must be a coordinate \(u\) of type 338 and a distinct coordinate \(v\) of type 1, since

\[
n_{338}=1,\qquad n_1=10.
\]

No integer-count enumeration is needed.

## Spectral normalization

Assume for contradiction that a real symmetric Seidel matrix \(S\) realizes the leaf. Its characteristic and minimal polynomials are

\[
\begin{aligned}
\chi_S(x)&=(x+5)^{41}(x-11)^{11}(x-13)^3(x-15)q(x),\\
m(x)&=(x+5)(x-11)(x-13)(x-15)q(x),\\
q(x)&=x^3-30x^2+283x-838.
\end{aligned}
\]

The producer verifies the original normalized polynomial identity

\[
F(t)=2t^{10}(t-1)^3(t-2)
\left(t^3+\frac32t^2-\frac72t-3\right),
\qquad t=\frac{x-11}{2},
\]

and verifies that the ordinary square-free polynomial is \(2^{-7}m(11+2t)\). The cubic is irreducible: its reduction modulo 5 has no root. Its discriminant is 17924, so it has three distinct real roots. Each has multiplicity one in \(\chi_S\).

If a coordinate has deletion type \(i\), write \(Q_i(t)\) for its ordinary degree-six deletion polynomial and set

\[
h_i(x)=2^6Q_i\left(\frac{x-11}{2}\right)
=\frac{\chi_{S\setminus i}(x)}{\chi_S(x)/m(x)}.
\]

For every eigenvalue \(\lambda\), its real orthogonal projector \(E_\lambda\) has diagonal

\[
(E_\lambda)_{ii}=\frac{h_i(\lambda)}{m'(\lambda)}.
\]

This formula also holds at the repeated rational eigenvalues because the repeated factors were removed in the definition of \(h_i\).

## One common rational switch

Let \(K=\mathbb Q(\theta)\), where \(q(\theta)=0\). The complete inherited cubic certificate gives elements \(\beta_i\in K\) satisfying

\[
h_i(\theta)=h_1(\theta)\beta_i^2
\quad(i\in I),
\qquad
\beta_1=1,
\qquad
\beta_{338}=\frac{110-19\theta+\theta^2}{12}.
\]

The new production rechecks the two prescribed square identities and that \(h_1\) and \(h_{338}\) are nonzero modulo \(q\); the bound frame audit certifies the complete allowed set.

For precision about signs, put \(B(x)=m(x)(xI-S)^{-1}\). At \(x=\theta\), this is a rank-one symmetric matrix over \(K\), with diagonal \(h_{t(j)}(\theta)\), where \(t(j)\) denotes the deletion type of coordinate \(j\). Choose the actual type-1 coordinate \(v\), and normalize its rank-one vector to have entry 1. Then its entry \(b_j\in K\) satisfies

\[
b_j^2=\frac{h_{t(j)}(\theta)}{h_1(\theta)}=\beta_{t(j)}^2.
\]

For nonzero \(\beta_{t(j)}\), the ratio \(b_j/\beta_{t(j)}\) is a root of \(z^2=1\) in a field, hence is the rational number \(+1\) or \(-1\). For zero \(\beta_{t(j)}\), both sides are zero and a switch sign can be chosen arbitrarily. Consequently one rational diagonal sign matrix \(D\) makes all entries equal to their prescribed \(\beta\) simultaneously. Every embedding of \(K\) fixes the switch signs, so the same \(D\) works at all three cubic roots. Different coordinates of the same type may have had different original signs; that causes no restriction.

Let \(S'=DSD\). It is again a Seidel matrix. With all projectors now referring to \(S'\), put

\[
w=\frac{h_1(\theta)}{m'(\theta)},
\qquad
C=\sum_{q(\lambda)=0}(\lambda+5)E_\lambda.
\]

The common switch yields

\[
C_{jk}=\operatorname{Tr}_{K/\mathbb Q}
\left(w(\theta+5)\beta_{t(j)}\beta_{t(k)}\right).
\]

The production explicitly records both statements: the rational switch is valid for every allowed type, and each coordinate uses the same switch sign at every cubic embedding. These are consequences of the rank-one field argument and the audited square identities; no embeddingwise independent sign choice is assumed.

## Three zero projector diagonal entries

The two needed ordinary deletion polynomials are

\[
\begin{aligned}
Q_{338}(t)&=t^6+t^5-9t^4+18t^2-11t,\\
Q_1(t)&=t^6+t^5-9t^4-4t^3+22t^2-t-6.
\end{aligned}
\]

Exact substitution gives \(Q_{338}(0)=Q_{338}(1)=Q_1(2)=0\), while the nonzero denominators are

\[
m'(11)=-3072,\qquad m'(13)=2304,\qquad m'(15)=5120.
\]

Thus \((E_{11})_{uu}=(E_{13})_{uu}=0\) and \((E_{15})_{vv}=0\). For any real orthogonal projector \(E\),

\[
E_{jj}=(E^2)_{jj}=\sum_k E_{jk}^2.
\]

A zero diagonal therefore makes the entire corresponding row and column zero. This proves

\[
(E_{11})_{uv}=(E_{13})_{uv}=(E_{15})_{uv}=0.
\]

The final zero is also independently present in the frozen rational rank-one data as \(a_1=0\). No sign alignment with the cubic eigenvectors, and no nonzero rational eigenvector normalization, is needed.

Since

\[
S'+5I=C+16E_{11}+18E_{13}+20E_{15},
\]

the off-diagonal entry at the required pair must satisfy \(S'_{uv}=C_{uv}\).

## Exact contradiction

The frozen trace form is the form \((a,b)\mapsto\operatorname{Tr}_{K/\mathbb Q}(wab)\). Its entries, rather than those of its inverse, give

\[
\left(\operatorname{Tr}(w),\operatorname{Tr}(w\theta),
\operatorname{Tr}(w\theta^2),\operatorname{Tr}(w\theta^3)\right)
=\frac1{782}(53,517,5235,55153).
\]

The product for the prescribed pair is

\[
(\theta+5)\beta_{338}\beta_1
=\frac{550+15\theta-14\theta^2+\theta^3}{12}.
\]

Hence

\[
\begin{aligned}
C_{uv}
&=\frac{550\cdot53+15\cdot517-14\cdot5235+55153}{12\cdot782}\\
&=\frac{29150+7755-73290+55153}{9384}
=\frac{18768}{9384}=2.
\end{aligned}
\]

This forces \(S'_{uv}=2\), contradicting \(S'_{uv}\in\{-1,1\}\). It excludes the sole retained leaf and therefore source 235. Changing the chosen cubic square-root representative only changes the relevant switched sign; the impossible absolute value remains 2.

## Certificate and resource account

The fresh independent pure-theory review passed before the mathematical launch. The new [producer](spectral_number_field_pair_support_extension.py) then completed its single authorized launch in **0.060924 process CPU seconds**, including imports and JSON serialization/output, below its one-second hard limit. The JSON additionally records 0.060639 seconds before output. An initial `uv` startup attempt could not access its default cache and exited before launching Python; the mathematical launch used an offline cache in the permitted temporary directory.

The separately written [numerical auditor](spectral_number_field_pair_support_extension_audit.py) passed its single mathematical launch in **0.086407 process CPU seconds**, including imports and full JSON output, below its one-second hard limit. It imports no producer. It reconstructs the inverse of multiplication by \(m'(\theta)\) through a three-dimensional rational coefficient solve, obtains \(w=h_1/m'\), and reduces the trace integrand to

\[
w(\theta+5)\beta_{338}\beta_1
\equiv -\frac{23650}{4481}
+\frac{11217}{8962}\theta
-\frac{529}{8962}\theta^2\pmod{q}.
\]

Newton's identities give \((\operatorname{Tr}(1),\operatorname{Tr}(\theta),\operatorname{Tr}(\theta^2))=(3,30,334)\), so this independent reconstruction yields

\[
\frac{-141900+336510-176686}{8962}
=\frac{17924}{8962}=2.
\]

The audit verifies all 21 bound artifact hashes, all eleven cubic square identities, the independently rebuilt ordinary target and frame rows, all thirteen count equations, the four row multipliers and derived nonnegative zero sum, the unique counts, all three zero projector diagonals, and the complete inherited parent coverage. The common-switch claims are backed by the separately bound fresh theory audit and the full exact square identities.

The total new mathematical process cost is **0.147331 CPU seconds**, comprising one production and one independent audit. A predecessor auditor remained pending initialization and was canceled before any mathematical launch; the initialized replacement performed the sole authorized audit. That orchestration replacement was neither an audit failure nor an additional mathematical run. This extension evaluates exactly one prescribed pair. It performs no linear program, count search, sign-vector enumeration, all-pair search, or graph search, and it reruns no baseline computation.
