# Source 55: complete closure of rank-one branch 0

**The complete rank-one branch 0 of source 55 is impossible.** Two short hand proofs are recorded below. The first uses an integral rank-two projector and a global congruence. The second uses the full ordinary count identity, the previously audited type-22 capacity, and an integer polynomial row at type 0. Neither proof restricts the complete domain to the support of a count witness.

This note excludes branch 0 only; the other retained branch is a separate task. It changes none of the eight preceding source-55 hand notes and audits. No mathematical program, enumeration, count search, LP, classification, or old-certificate replay was run.

## Complete branch and common norm obstruction

Source 55, also integer-spectrum ID 24, has spectrum

\[
(-5)^{41},\quad7^1,\quad9^2,\quad11^9,\quad13^4,\quad14^1,\quad15^1.
\]

The complete retained original rank-one branch 0 is

\[
I_0=\{0,6,7,22,25,34,59,68,97,102,148,216,263,294\}.
\]

Its raw normalization and complete unsigned coordinate table were established in the [original capacity note](spectral_integer_source55_hand.md) and its [independent audit](spectral_integer_source55_capacity_hand_audit.md). For an actual matrix, the common simple eigenvectors satisfy

\[
Sz=14z,\qquad Sy=7y,\qquad Sc=15c,
\qquad \|z\|^2=1995,\quad\|y\|^2=126,\quad\|c\|^2=30.
\]

They are pairwise orthogonal. Switch so that every \(z_i>0\). On the entire domain \(I_0\), every \(z_i\) is an odd integer, and \(y,c\) are integral. These properties concern the same common coordinate switching.

For either \(\sigma\in\{\pm1\}\), let \(u=z+2\sigma y\). Then all fifty-nine coordinates of \(u\) are odd, and

\[
\|u\|^2=1995+4\cdot126=2499=49\cdot51.
\]

It is therefore impossible for every coordinate of \(u\) to be divisible by seven: an odd multiple of seven is nonzero, which would imply

\[
\|u\|^2\geq49\cdot59=2891>2499.
\]

Both proofs below force exactly this contradiction.

## Global congruence proof

Let \(P_\lambda\) denote the spectral projector of \(S\), and put \(Z=zz^{\mathsf T}\). For each \(\mu\in\{-5,7,11,13,15\}\), the matrix \((S-\mu I-Z)/2\) is integral: all entries of \(S-\mu I\) and of \(Z\) are odd. The five factors commute because \(SZ=ZS=14Z\). Define

\[
W=\prod_{\mu\in\{-5,7,11,13,15\}}\frac{S-\mu I-Z}{2},
\qquad
N=988\cdot994\cdot996\cdot997\cdot998.
\]

On the 9-eigenspace, the five factors have product \(7\cdot1\cdot(-1)\cdot(-2)\cdot(-3)=-42\). On the 14-direction, their product is \((-988)(-994)(-996)(-997)(-998)=-N\). Every other eigenspace is annihilated. Thus

\[
W=-42P_9-NP_{14},
\qquad
G:=210P_9=-5W-\frac{N}{399}Z.
\]

The quotient \(N/399\) is integral: \(399=3\cdot7\cdot19\), and these factors divide \(996,994,988\), respectively. Therefore \(G\) is integral. This establishes the needed projector integrality directly, without a lattice classification or an assumed coordinate anchor.

The integer polynomial matrix

\[
T=(S+5I)(S-11I)(S-13I)
\]

has the spectral expansion

\[
T=112P_9+\frac{16}{7}yy^{\mathsf T}
+\frac1{35}zz^{\mathsf T}+\frac{16}{3}cc^{\mathsf T}.
\]

Multiplying by 105 gives an equality of integral matrices,

\[
105T=56G+240yy^{\mathsf T}+3zz^{\mathsf T}+560cc^{\mathsf T}.
\]

Reduction modulo seven yields

\[
yy^{\mathsf T}\equiv2zz^{\mathsf T}\pmod7.
\]

Some \(z_a\) is nonzero modulo seven, since otherwise \(49\) would divide \(\|z\|^2=1995\). At its diagonal entry, the congruence implies \((y_a/z_a)^2=2\) in \(\mathbb F_7\). Hence \(y_a=3\sigma z_a\) modulo seven for one \(\sigma\in\{\pm1\}\). The entire row then gives

\[
y_j\equiv3\sigma z_j\pmod7\quad\text{for every }j.
\]

Consequently, \(u=z+2\sigma y\equiv0\pmod7\), contradicting the common norm obstruction above. This proves that the complete branch is impossible, without requiring any particular deletion type to occur.

## Count and type-0 proof

There is also a proof that does not use integrality of the whole projector \(G\). The [type-22 direction argument](spectral_integer_source55_type22_hand.md), with its [independent audit](spectral_integer_source55_type22_hand_audit.md), already establishes the complete-domain bound \(n_{22}\leq17\).

The full ordinary target is \((59,59,-472,-226,1004,116,-432)\). In the order \(I_0\), the cubic coefficients and squared \(c\)-magnitudes are

\[
\begin{aligned}
q_3&=(-5,-4,-4,-4,-3,-3,-3,-3,-2,-2,-2,-1,0,0),\\
|c|^2&=(0,0,0,1,0,0,1,1,0,1,1,1,0,1).
\end{aligned}
\]

The complete count equation, cubic row, and \(c\)-norm give

\[
\sum_{i\in I_0}n_i=59,\qquad
\sum_{i\in I_0}q_{3,i}n_i=-226,\qquad
n_{22}+n_{59}+n_{68}+n_{102}+n_{148}+n_{216}+n_{294}=30.
\]

Adding four times the count equation to the cubic row and eliminating the last displayed support sum yields the exact full-domain identity

\[
\begin{aligned}
n_0+n_{22}
={}&20+n_{25}+n_{34}+2n_{97}+n_{102}+n_{148}\\
&\quad+2n_{216}+4n_{263}+3n_{294}.
\end{aligned}
\]

Every count on the right is nonnegative. Therefore \(n_0+n_{22}\geq20\), and the audited capacity forces \(n_0\geq3\). In particular, an actual type-0 coordinate must occur.

Choose such a coordinate \(a\). Its common entries are \(z_a=5\), \(y_a=\varepsilon\in\{\pm1\}\), and \(c_a=0\). Moreover \(Q_0(-1)=0\), so \((P_9)_{aa}=0\) by the diagonal resolvent formula; positive semidefiniteness makes its entire \(P_9\)-row zero. The same integer polynomial \(T\) therefore has row

\[
T_{aj}=\frac{z_j+16\varepsilon y_j}{7}.
\]

Every entry of this row is integral. As \(16\equiv2\pmod7\), this forces \(z+2\varepsilon y\equiv0\pmod7\), again contradicting the common norm obstruction. Thus the count and type-0 route also excludes the entire branch.

## Scope and artifact identity

All fourteen inherited deletion types are included in each argument. The global proof uses only the complete-branch normalization, spectrum, and parity. The second proof uses the full ordinary cubic row, the full \(c\)-norm support, and the independently audited type-22 bound. Neither substitutes a saved witness support for the allowed domain.

The complete ordinary record has SHA-256 `04b04cfa810fc93af7b14d213e01babcf6f9411f36e167be079b2d06036c1a28`. The unchanged original capacity note has SHA-256 `31eb7cb2d6ef9005f13223d8c8791dcd964e5ae02873b8c0e7a4f4df56fc6af5`. The unchanged type-22 note has SHA-256 `002108763064026757267667ec7371fac3d328a8493c85225470c22134809088`, and its unchanged audit has SHA-256 `be74457a0597b5ab06324532f263489a72da3e74ebdbf518aac48bd1ce471788`.

This closure is a new artifact. It leaves all previously accepted partial results, their witnesses and stated limitations, and every canonical summary unchanged.
