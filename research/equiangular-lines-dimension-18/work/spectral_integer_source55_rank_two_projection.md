# Source 55: exclusion by an integral rank-two projector

**General source 55, corresponding to integer-spectrum ID 24, is impossible.** A congruence from the integral projector \(210P_9\) excludes rank-one branch 0 by parity. In branch 2, the associated rank-two lattice forces at least ten coordinates of squared norm eighteen, while the same congruence and the complete ordinary equations force at most six. The remaining rank-one branch was already excluded by the frozen projection-support audit.

This is a hand proof. It uses no deletion enumeration, count search, LP, lattice catalogue, or mathematical program. The short inner-product lists below follow directly from an interval and a congruence. Every type in both inherited domains remains available throughout; zero counts in an old count or orthogonality witness do not restrict either domain.

## Frozen scope

The [complete ordinary record](spectral_deletion_resume_record/1a94997cdc88ae8f48fb5c4bb67dd579adedc89d4e02c2a5d93cfe1820ecb678.json) has 381 deletion types, spectrum

\[
\operatorname{spec}(S)=(-5)^{41},7^1,9^2,11^9,13^4,14^1,15^1,
\]

and complete seven-row target

\[
(59,59,-472,-226,1004,116,-432).
\]

The [general rank-one record](spectral_rank_one_general.json) orders the simple roots as \((14,7,15)\). Its [independent audit](spectral_rank_one_general_audit.json) certifies twenty stored joint branches: seventeen have Farkas certificates and three are rationally feasible. Thirty-six further Cartesian alternatives are omitted with zero-trace certificates. The [projection support record](spectral_projection_support.json) and its [independent audit](spectral_projection_support_audit.json) give the following complete remaining branch map, also recorded in the unchanged [source-55 hand note](spectral_integer_source55_hand.md).

| Original support case | Old joint class | Squareclass tuple at \((14,7,15)\) | Disposition |
| --- | --- | --- | --- |
| 0 | Ordinary full deck | Not applicable | Ordinary necessary condition feasible |
| 1 | 0 | \((1,1,1)\) | Excluded below |
| 2 | 1 | \((1,1,2)\) | Already excluded: 15-eigenvector support forced to fifteen, below its necessary minimum sixteen |
| 3 | 2 | \((1,1,3)\) | Excluded below |

Thus the only new mathematical obligations are the two complete domains

\[
\begin{aligned}
I_0&=\{0,6,7,22,25,34,59,68,97,102,148,216,263,294\},\\
I_2&=\{0,6,7,17,25,34,42,53,69,97,113,263,322\}.
\end{aligned}
\]

For each ordinary index \(i\), let \(n_i\) be the number of actual coordinates of that type. The old branch map supplies exhaustive coverage; the new arguments below do not use the support of any saved feasible point.

## Common normalization

Let \(P_\lambda\) be the orthogonal spectral projector at \(\lambda\), and put \(H=S+5I\). On either retained branch choose integral common eigenvectors \(z,b,c\) satisfying

\[
Sz=14z,\qquad Sb=7b,\qquad Sc=15c,
\qquad
\|z\|^2=1995,\quad \|b\|^2=504.
\]

The vectors are pairwise orthogonal. In branch 0, \(b=2y\) in the normalization of the preceding hand note, so all \(b_i\) are even and \(\|c\|^2=30\). In branch 2, \(\|c\|^2=40\). Switch \(S\) so that all \(z_i>0\). Every \(z_i\) in either domain is odd.

The complete unsigned branch-0 table is

| Type \(i\) | \(z_i\) | \(\lvert b_i\rvert\) | \(\lvert c_i\rvert\) |
| --- | ---: | ---: | ---: |
| 0 | 5 | 2 | 0 |
| 6 | 7 | 0 | 0 |
| 7 | 9 | 2 | 0 |
| 22 | 7 | 0 | 1 |
| 25 | 3 | 4 | 0 |
| 34 | 11 | 4 | 0 |
| 59 | 3 | 4 | 1 |
| 68 | 5 | 2 | 1 |
| 97 | 15 | 6 | 0 |
| 102 | 1 | 6 | 1 |
| 148 | 9 | 2 | 1 |
| 216 | 13 | 6 | 1 |
| 263 | 15 | 8 | 0 |
| 294 | 15 | 6 | 1 |

For a stored ordinary polynomial write

\[
Q_i(t)=t^6+t^5-8t^4+\alpha_it^3+\beta_it^2+\gamma_it+\eta_i,
\qquad h_i(x)=64Q_i((x-11)/2).
\]

With \(m\) the full minimal polynomial, the diagonal resolvent identity gives

\[
(P_\lambda)_{ii}=\frac{h_i(\lambda)}{m'(\lambda)},
\qquad
m'(9)=6720,\quad m'(11)=-3072,\quad m'(13)=1728.
\]

This identity applies at multiple eigenvalues as well as simple ones. In particular, for \(G=210P_9\), one has \(G_{ii}=2Q_i(-1)\). The complete branch-2 table is

| Type \(i\) | \(z_i\) | \(\lvert b_i\rvert\) | \(\lvert c_i\rvert\) | \(Q_i(-1)\) | \(G_{ii}\) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 5 | 2 | 0 | 0 | 0 |
| 6 | 7 | 0 | 0 | 9 | 18 |
| 7 | 9 | 2 | 0 | 6 | 12 |
| 17 | 1 | 1 | 1 | 6 | 12 |
| 25 | 3 | 4 | 0 | 9 | 18 |
| 34 | 11 | 4 | 0 | 6 | 12 |
| 42 | 5 | 5 | 1 | 0 | 0 |
| 53 | 3 | 3 | 1 | 9 | 18 |
| 69 | 11 | 3 | 1 | 6 | 12 |
| 97 | 15 | 6 | 0 | 0 | 0 |
| 113 | 9 | 5 | 1 | 6 | 12 |
| 263 | 15 | 8 | 0 | 0 | 0 |
| 322 | 1 | 6 | 2 | 6 | 12 |

## Integral projector

Work temporarily in \(\mathbb Z_{(2)}\), the rational numbers with odd denominator. Put

\[
E=P_{14}=\frac{zz^{\mathsf T}}{1995},
\qquad O=I-E.
\]

All \(z_i\) are odd, so \(E\equiv J\pmod2\). Since \(S\) is a Seidel matrix, \(S\equiv J-I\equiv O\pmod2\). The projector \(O\) is idempotent and commutes with \(S\). Therefore, for every odd integer \(\mu\),

\[
(S-\mu I)O\equiv0\pmod2.
\]

For \(\lambda\in\{9,11,13\}\), consider the integral polynomial matrix

\[
\Pi_\lambda=
\prod_{\mu\in\{-5,7,9,11,13,14,15\}\setminus\{\lambda\}}(S-\mu I)
=m'(\lambda)P_\lambda.
\]

It has five odd-root factors. Its factor \(S-14I\) annihilates \(E\), so \(\Pi_\lambda=\Pi_\lambda O\), and each of the five odd factors on \(O\) contributes a factor two. Thus \(\Pi_\lambda/32\) has entries in \(\mathbb Z_{(2)}\). As an integral polynomial matrix divided by \(32\), it also has entries in \(\mathbb Z[1/2]\). These two rings intersect in \(\mathbb Z\), proving

\[
\boxed{G=210P_9,\qquad M=96P_{11},\qquad N=54P_{13}
\quad\text{are integral matrices}.}
\tag{1}
\]

The spectral expansion of \(H\) is

\[
H=\frac{G}{15}+\frac{M}{6}+\frac{N}{3}
+\frac{zz^{\mathsf T}}{105}+\frac{bb^{\mathsf T}}{42}
+\kappa cc^{\mathsf T},
\]

where \(\kappa=2/3\) in branch 0 and \(\kappa=1/2\) in branch 2. Multiplication by \(210\) and reduction modulo five give, in both branches,

\[
0\equiv4G+2zz^{\mathsf T}\pmod5,
\qquad
\boxed{G\equiv2zz^{\mathsf T}\pmod5.}
\tag{2}
\]

## Global congruence and branch 0

The integral polynomial matrix

\[
T=(S+5I)(S-11I)(S-13I)
\]

has spectral expansion

\[
T=112P_9+288P_7+57P_{14}+160P_{15}.
\]

Consequently,

\[
105T=56G+60bb^{\mathsf T}+3zz^{\mathsf T}
+\begin{cases}
560cc^{\mathsf T},&\text{branch }0,\\
420cc^{\mathsf T},&\text{branch }2.
\end{cases}
\]

Reducing modulo seven and using (1) yields

\[
\boxed{bb^{\mathsf T}\equiv zz^{\mathsf T}\pmod7.}
\tag{3}
\]

At least one \(z_k\) is nonzero modulo seven, since \(49\) does not divide \(\|z\|^2=1995\). The diagonal part of (3) gives \(b_k\equiv\delta z_k\) for some \(\delta\in\{\pm1\}\). Its \(k\)-th row then gives \(b\equiv\delta z\pmod7\) on every coordinate. Choose the global sign \(\varepsilon=-\delta\) and set

\[
u=z+\varepsilon b\in7\mathbb Z^{59},
\qquad
\|u\|^2=1995+504=2499=49\cdot51.
\tag{4}
\]

In branch 0 every \(z_i\) is odd and every \(b_i\) is even. All fifty-nine entries of \(u\) are therefore odd and nonzero. Their divisibility by seven forces

\[
\|u\|^2\ge49\cdot59>49\cdot51,
\]

contradicting (4). This excludes the entire domain \(I_0\).

The rest of the proof excludes \(I_2\), where some entries of \(u\) can vanish.

## Branch-2 count and ordinary data

Define, over the complete thirteen-type domain,

\[
\begin{aligned}
N_{12}&=n_7+n_{17}+n_{34}+n_{69}+n_{113}+n_{322},\\
N_{18}&=n_6+n_{25}+n_{53},\\
N_0&=n_0+n_{42}+n_{97}+n_{263}.
\end{aligned}
\]

The projector \(G\) has rank two and both nonzero eigenvalues equal \(210\). Its complete diagonal table therefore gives

\[
2N_{12}+3N_{18}=70,\qquad
N_0=59-N_{12}-N_{18}=24+\frac{N_{18}}2.
\tag{5}
\]

The full branch-2 ordinary tail table is

| Type \(i\) | \(\alpha_i\) | \(\beta_i\) | \(\gamma_i\) | \(\eta_i\) | \(-8+\alpha_i+\beta_i+\gamma_i+\eta_i\) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | -5 | 18 | 5 | -10 | 0 |
| 6 | -4 | 17 | 0 | -4 | 1 |
| 7 | -4 | 17 | 1 | -6 | 0 |
| 17 | -4 | 18 | 1 | -7 | 0 |
| 25 | -3 | 14 | 0 | 0 | 3 |
| 34 | -3 | 15 | 0 | -4 | 0 |
| 42 | -3 | 15 | 3 | -7 | 0 |
| 53 | -3 | 16 | -1 | -3 | 1 |
| 69 | -3 | 17 | -1 | -7 | -2 |
| 97 | -2 | 13 | 1 | -6 | -2 |
| 113 | -2 | 14 | -1 | -3 | 0 |
| 263 | 0 | 8 | 0 | 0 | 0 |
| 322 | 0 | 14 | -4 | -4 | -2 |

Every polynomial begins with the same coefficient triple \((1,1,-8)\). The last column is a displayed linear combination of the complete ordinary equations, not a replacement for them.

## Rank-two lattice

Choose actual Gram vectors \(r_i\in\mathbb R^2\) for \(G\). They span the plane and satisfy

\[
\langle r_i,r_j\rangle=G_{ij},
\qquad
\sum_{i=1}^{59}r_ir_i^{\mathsf T}=210I_2.
\tag{6}
\]

The group \(L=\sum_i\mathbb Zr_i\) is a discrete rank-two integral lattice. Indeed, relative to two independent \(r_i\), the coordinates of every other vector are rational with denominator dividing that pair's integral Gram determinant. All its norms are even, since the generating norms are even and all pairings are integral.

Take a \(\mathbb Z\)-basis of \(L\) with Gram matrix \(B\), and put \(\Delta=\det B\). The integer coordinate columns of the \(r_i\) form a matrix \(K\). Equation (6) gives

\[
KK^{\mathsf T}=210B^{-1},
\qquad
\det(KK^{\mathsf T})=\frac{210^2}{\Delta}\in\mathbb Z.
\]

Thus \(\Delta\mid210^2\). Every independent pair in \(L\) has Gram determinant equal to \(\Delta\) times an integer square. If \(D\) is the positive squarefree part of \(\Delta\), all such determinants have squareclass \(D\), and every prime in \(D\) belongs to

\[
\{2,3,5,7\}.
\tag{7}
\]

For this lattice argument only, independently replace any \(r_i\) by its negative and apply the same sign to its residue \(z_i\bmod5\). The lattice and frame operator are unchanged. Equation (2) lets us normalize the residue to one for every norm-twelve vector and to two for every norm-eighteen vector.

The Cauchy--Schwarz bound and (2) give every possible pairing in the next table. The last entry in each equal-norm row is the coincident-vector case.

| Squared norms | Possible inner product | Squareclass of determinant, in the same order |
| --- | --- | --- |
| \(12,12\) | \(-8,-3,2,7,12\) | \(5,15,35,95,\text{zero}\) |
| \(18,18\) | \(-17,-12,-7,-2,3,8,13,18\) | \(35,5,11,5,35,65,155,\text{zero}\) |
| \(12,18\) | \(-11,-6,-1,4,9,14\) | \(95,5,215,2,15,5\) |

For example, a mixed pairing is congruent to four modulo five and has absolute value at most \(\sqrt{216}\). Its Gram determinant is \(216\) minus its square. Every mixed pair is independent because \(216\) is not a square.

## Necessary count pair

We prove the necessary restriction

\[
\boxed{(N_{12},N_{18})\in\{(2,22),(8,18),(14,14),(20,10)\}.}
\tag{8}
\]

In particular \(N_{18}\ge10\). These are necessary pairs for the integral tight frame; no Seidel realization of any pair is asserted.

Equation (5) gives \(N_{12}>0\). If \(N_{18}=0\), then \(N_{12}=35\). By (7) and the equal-norm pairing table, all distinct vectors have one common pairing \(k\in\{-8,-3,2\}\). Three distinct vectors would have Gram matrix \((12-k)I_3+kJ_3\), of rank three for all these values. Hence there are at most two distinct vectors. They are nonorthogonal, and a positive sum of the corresponding two rank-one operators cannot be a scalar operator on their plane. This contradicts (6). Thus both norm families occur.

The mixed row of the table and (7) leave \(D\in\{2,5,15\}\). If \(D=2\), the equal-norm rows force each family to consist of one vector. These two vectors have inner product four and are nonorthogonal, again contradicting (6).

If \(D=15\), all norm-eighteen vectors coincide with one vector \(v\), while every norm-twelve vector \(a\) has \(\langle a,v\rangle=9\). Its squared components parallel and perpendicular to \(v\) are \(9/2\) and \(15/2\). There are at most two choices, with opposite perpendicular components. The off-diagonal frame equation makes their multiplicities equal. The perpendicular equation gives \(N_{12}=28\); the parallel equation then gives

\[
\frac92\cdot28+18N_{18}=210,
\qquad N_{18}=\frac{14}{3},
\]

which is impossible. Therefore \(D=5\).

Every mixed inner product is now either \(-6\) or \(14\). If a norm-twelve vector \(a\) and a norm-eighteen vector \(v\) have inner product fourteen, then

\[
q=v-a\in L,\qquad \|q\|^2=2.
\]

Suppose instead that all mixed inner products are \(-6\). If there are two distinct norm-twelve vectors \(a,a'\), then their inner product is \(-8\), and every norm-eighteen vector equals \(v=-3(a+a')/2\). It follows that

\[
q=2a+2a'+v=\frac12(a+a')\in L,\qquad \|q\|^2=2.
\]

The remaining case has just one norm-twelve vector \(a\). Each norm-eighteen vector has squared parallel component three and squared perpendicular component fifteen relative to \(a\). There are at most two choices. The perpendicular and off-diagonal frame equations force seven copies of each; the parallel equation then gives

\[
(N_{12},N_{18})=(14,14).
\]

This pair is already in (8). It remains to treat \(D=5\) when \(L\) contains \(q\) of squared norm two. Its existence has just been established in every other case; \(q\) is not assumed to be an actual coordinate vector.

The normalized residues give a well-defined homomorphism \(\ell:L\to\mathbb F_5\). To verify this, pair any integer relation \(\sum_i d_ir_i=0\) with a nonzero \(r_j\). Equation (2) gives \(0\equiv2z_j\sum_i d_iz_i\pmod5\), and \(z_j\) is one or two modulo five. Thus the proposed residue of every relation vanishes. Bilinear extension gives

\[
\langle x,y\rangle\equiv2\ell(x)\ell(y)\pmod5
\qquad(x,y\in L).
\]

The norm of \(q\) implies \(\ell(q)=\pm1\); reverse \(q\) so that \(\ell(q)=1\). For a norm-twelve coordinate vector \(a\), the bound and congruence leave

\[
\langle q,a\rangle\in\{-3,2\}.
\]

The value \(-3\) gives determinant fifteen, incompatible with \(D=5\), so the pairing is two. For a norm-eighteen vector \(v\), the possibilities are

\[
\langle q,v\rangle\in\{-6,-1,4\}.
\]

The value \(-1\) gives determinant thirty-five and is impossible. The value \(-6\) is the allowed collinear case \(v=-3q\); the value four has determinant twenty.

Choose one norm-twelve vector and write it \(q+w\), where \(q\perp w\) and \(\|w\|^2=10\). All nonzero coordinate vectors now have the following forms:

\[
\begin{array}{c|c|c}
\text{squared norm}&\text{vector}&\text{multiplicity}\\ \hline
12&q+w,\ q-w&A_+,A_-\\
18&2q+w,\ 2q-w&B_+,B_-\\
18&-3q&C.
\end{array}
\]

Put \(A=A_++A_-=N_{12}\) and \(B=B_++B_-\), so \(N_{18}=B+C\). The two diagonal and one off-diagonal frame equations are

\[
A+B=21,\qquad B+3C=28,\qquad
A_+-A_-+2(B_+-B_-)=0.
\]

Consequently,

\[
N_{12}=3C-7,\qquad N_{18}=28-2C.
\]

Nonnegativity gives \(3\le C\le9\). The off-diagonal equation makes \(A\) even, hence \(C\) odd. The values \(C=3,5,7,9\) prove (8).

## Branch-2 contradiction

Return to the original common eigenvectors with \(z>0\). The temporary independent signs used for the lattice leave (8) unchanged. Equation (4) gives one global sign \(\varepsilon\) for which \(u=z+\varepsilon b\) is divisible by seven. The complete unsigned table forces the following values:

| Type \(i\) | \(z_i\) | Forced \(\varepsilon b_i\) | \(u_i/7\) |
| --- | ---: | ---: | ---: |
| 0 | 5 | 2 | 1 |
| 6 | 7 | 0 | 1 |
| 7 | 9 | -2 | 1 |
| 17 | 1 | -1 | 0 |
| 25 | 3 | 4 | 1 |
| 34 | 11 | -4 | 1 |
| 42 | 5 | -5 | 0 |
| 53 | 3 | -3 | 0 |
| 69 | 11 | 3 | 2 |
| 97 | 15 | 6 | 3 |
| 113 | 9 | 5 | 2 |
| 263 | 15 | -8 | 1 |
| 322 | 1 | 6 | 1 |

This constrains one actual common vector \(b\); signs have not been selected separately for different equations. No special type is assumed to occur.

Put \(U_0=n_{17}+n_{42}+n_{53}\) and \(U_{14}=n_{69}+n_{113}\). From \(\|u\|^2=49\cdot51\), the complete table, and total count fifty-nine,

\[
U_0-3U_{14}-8n_{97}=8.
\]

The full norm equation of \(c\) is

\[
U_0+U_{14}+4n_{322}=40.
\]

Their difference gives

\[
n_{69}+n_{113}+2n_{97}+n_{322}=8.
\tag{9}
\]

Apply the multiplier \((-8,0,0,1,1,1,1)\) to the full seven ordinary equations. On the target its value is

\[
-8\cdot59-226+1004+116-432=-10.
\]

The last column of the complete ordinary table therefore gives

\[
n_6+3n_{25}+n_{53}-2n_{69}-2n_{97}-2n_{322}=-10,
\]

equivalently,

\[
\frac{N_{18}}2+n_{25}-n_{69}-n_{97}-n_{322}=-5.
\]

Adding (9) yields

\[
\boxed{\frac{N_{18}}2+n_{25}+n_{113}+n_{97}=3.}
\tag{10}
\]

All counts are nonnegative, so (10) implies \(N_{18}\le6\), contradicting \(N_{18}\ge10\) from (8). This excludes the full domain \(I_2\). Together with branch 0 and the inherited exhaustive branch map, it excludes source 55.

## Artifact boundary

The ordinary record linked above has previously frozen SHA-256 04b04cfa810fc93af7b14d213e01babcf6f9411f36e167be079b2d06036c1a28. The full-domain identities, simple-vector normalization, and input bindings are inherited from the unchanged preceding hand note and the linked raw records and audits.

The new proof uses the integral projector, its congruences, and the rank-two frame. It does not depend on the older high-coordinate capacity, the type-322 capacity, or any saved feasible point. No existing evidence, count table, source-3 artifact, or canonical summary is modified by this file. No mathematical program was run.
