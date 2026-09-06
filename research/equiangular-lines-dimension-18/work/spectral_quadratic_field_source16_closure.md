# Source 16 integral-projector closure

## Result

There is no order-$59$ Seidel matrix with characteristic polynomial

\[
\chi_S(x)=(x+5)^{41}(x-9)^2(x-11)^9(x-13)^5q(x),
\qquad q(x)=x^2-23x+114.
\]

This closes the entire source-16 parent. The inherited coverage rejects one incoming support case and one of the two quadratic-field leaves in the other case. The sole remaining leaf was reduced, by the frozen hand proof and its independent audit, to the integral lattice $2A_2$ for $84E_9$. The new argument below excludes all of that lattice case at once.

The closing contradiction is

\[
18=(H^2)_{aa}=n_5+n_7+n_{73}+n_{193}=6+8n_{212},
\qquad H=18E_{13},
\]

at any actual type-$5$ coordinate $a$. Its proof uses integrality, row parity, and the projector identity. It does not use the type-$31$ root-graph classification or the later $s=2,3$ case arguments in the earlier partial record.

All new work is exact hand reasoning. No new mathematical program, enumeration, linear program, factorization, or numerical verification run was performed. The new independent full-text audit is [spectral_quadratic_field_source16_closure_audit.md](spectral_quadratic_field_source16_closure_audit.md).

## Frozen input and coverage

The following files are unchanged inputs. Paths are relative to the work directory.

| File | SHA-256 |
| --- | --- |
| spectral_quadratic_field_frame.py | d6d6d8c717d4277b404b7ea5c76403595bc680f0c5627d16e1e11aa073181d01 |
| spectral_quadratic_field_frame.json | a4ebd099284b8c711ff8c1a39360dfb738f5ee9f4a5a41b366cd9968469f61c0 |
| spectral_quadratic_field_profile.py | 776cb4c6daa9b6bf7f3a59c773d1fb360b612b8ce210045bb82ea684079a6554 |
| spectral_quadratic_field_profile.json | 8b9d54ec4ce517de4e17906bd9e2e545db8510792d2c68fc6da64ed094743ce4 |
| spectral_quadratic_field_audit.py | a09c9285bfe5e4c80c3b2a9b265361a144e18eaed133ca7308304391f47a78ca |
| spectral_quadratic_field_audit.json | 9f4465bbdd6f21a3b14cc1ca485846180f8d5aebbb49e8ecd79f6cf6d2ef4158 |
| spectral_low_rank_projection_screen_record/source-16.json | 43a7b060ca0c16ef4a18aa51103ba0e34ba951fb9f9a60043c4c90abb449d507 |
| spectral_deletion_resume_record/25d87a1bdb010844a8e3787776f209d12d02524807057b5ef1f28acee23401d5.json | 62c5231fd5661479b88ea4899848879a171beab02cd84db7d379ec3c7ed5cd05 |
| spectral_quadratic_field_source16_hand.md | ebcfa589319826c8515248f5235007e40a9146bc02b22eff74d543d8b1ee04dd |
| spectral_quadratic_field_source16_hand_audit.md | 8e353c959ff5c881dc5335a533852bbfc59ec15a65891a16868c63a21f253789 |

The last two files are frozen partial results. Their statement that source 16 remained open accurately records their earlier boundary; the present new proof closes that boundary without altering those files.

The complete inherited scope is:

| Inherited item | Disposition |
| --- | --- |
| Support case $1$, projection joint class $4$ | Rejected in the frozen low-rank support audit |
| Support case $2$, projection joint class $5$, inherited branch $0$, quadratic-field leaf $1$ | Its only types are $71,151$; the full original seven-row multiplier $(23,0,0,2,-1,-2,-2)$ is zero on both columns and has target $-776$ |
| Support case $2$, projection joint class $5$, inherited branch $0$, quadratic-field leaf $0$, field class $0$ | The fifteen-type leaf treated below; its entire remaining $2A_2$ case is excluded |

The retained leaf has ordered type set

\[
I=(1,5,7,10,25,31,35,73,82,91,100,130,147,193,212).
\]

The earlier hand audit independently checked that this inherited list is complete, together with the frozen input binding and the multiplier for leaf $1$. No unlisted support case or field leaf is dropped in passing from the local contradiction to parent exclusion.

## Inherited lattice reduction

The reduction used here is the proved statement in the sections “Integral projector” and “Binary lattice” of the frozen [hand proof](spectral_quadratic_field_source16_hand.md), independently verified in the frozen [hand audit](spectral_quadratic_field_source16_hand_audit.md). The complete reduction is recalled to specify exactly which results are being used.

For

\[
m(x)=(x+5)(x-9)(x-11)(x-13)q(x),
\qquad
G=-\frac1{16}\left(\frac{m(x)}{x-9}\right)(S)=84E_9,
\]

the quotient is a polynomial. The matrix $G$ is integral and positive semidefinite, with rank $2$ and $G^2=84G$. Its possible nonzero Gram norms are $4,6,10,12,16$. If the actual Gram vectors generate the even integral lattice $L$, tightness gives

\[
B_LZZ^{\mathsf T}=84I_2,\qquad
\det B_L\mid84^2.
\]

Thus the common squarefree part of nonzero pair determinants belongs to

\[
\delta\in\{1,2,3,6,7,14,21,42\}.
\]

This is the squareclass of the $9$-projector lattice, distinct from the frozen quadratic-projector squareclass $762$. The frozen proof covers all eight possibilities:

| Case | Complete audited reduction |
| --- | --- |
| $\delta=2,6,14,42$ | The even binary Gram determinant forces the number $N_6+N_{10}$ to be $2\bmod4$, whereas the full count rows give $0\bmod4$ |
| Any support contained in $\{6,12\}$ | The count equations imply $6n_{31}+12n_{130}+24n_{193}+3n_{91}=16$ |
| $\delta=21$ | Only norms $10,12$ can occur; the trace gives at least $43$ zero Gram vectors, and the ordinary $C$-row is at least $338>324$ |
| $\delta=7$ | Apart from the already rejected $\{6,12\}$ support, the support is $\{4,16\}$ with lattice determinant $7,28$, or $63$; all three fail the exact tight-frame and count conditions |
| $\delta=1$ | Apart from $\{6,12\}$, the support is $\{4,10,16\}$ in integral square coordinates; the count multiplier and quadratic-coordinate orthogonality give opposite parities for $n_{100}-(n_{10}+n_{100})/4$ |
| $\delta=3$, no norm $4$ | The complete compatible supports are norm $6$ alone, norm $10$ alone, or $\{12,16\}$; each fails tightness or an ordinary count row |
| $\delta=3$, norm $4$ present | The only even lattices are $2A_2$ and $\operatorname{diag}(4,12)$; in the latter, tightness and quadratic-coordinate orthogonality force $N_{12}$ both even and odd |

Here $N_r$ counts actual Gram vectors of squared norm $r$. For the norm-$6,12$ row, the intermediate identities are

\[
2e+4a+4k+7j=64,\qquad e-a+2k+6f-j=-12,
\]

with $(e,a,k,f,j)=(n_{31},n_{25},n_{130},n_{193},n_{91})$. Adding four times the second to the first gives the displayed contradiction. These symbols are local to this recalled calculation.

The surviving lattice therefore has a basis with Gram matrix

\[
B_L=\begin{pmatrix}4&-2\\-2&4\end{pmatrix}.
\]

All entries of $G$ are consequently even integers. The only surviving types are

\[
I_A=(1,5,7,31,73,82,91,147,193,212);
\qquad n_{10}=n_{25}=n_{35}=n_{100}=n_{130}=0.
\]

Only this conclusion from the lattice reduction is needed below. No later root-graph or individual count-case argument from the partial record is a premise of this closure.

## Count and quadratic coordinate

Write

\[
(e,j,p,f,s)=(n_{73},n_{91},n_{147},n_{193},n_{212}).
\]

The full five-dimensional affine solution of the original seven count rows on $I_A$ is

\[
\begin{aligned}
n_{82}&=9-j-2p-3s,\\
n_1&=30-3j-5p-5s+e+3f,\\
n_5&=3+3j+4p+4s+e+2f,\\
n_7&=3+j+3p+4s-2e-3f,\\
n_{31}&=14-j-p-s-e-3f.
\end{aligned}
\]

Every count and parameter is a nonnegative integer. These identities are obtained from the complete frozen count system, not a selected subset of its columns. In particular,

\[
n_5\ge3.
\]

Let $K=\mathbb Q[\theta]/(\theta^2-23\theta+114)$. Use the frozen quadratic coordinates $\beta_i=a_i+b_i\theta$, with one common rational sign switch simultaneously under both real embeddings. The switch exists because the appropriate rational polynomial in $S$, evaluated at $\theta$, has rank one over $K$, and each coordinate ratio differs from the frozen square root by a sign in $\{\pm1\}$. If type $1$ is absent, choose any present type as reference and divide by its nonzero $\beta_i$; the displayed normalization and kernel are unchanged. No independent sign choice at each embedding is allowed or needed.

After that switching, continue to write the Seidel matrix as $S$. Define

\[
C=(S+5I)E_q,\qquad M=72E_{11},\qquad H=18E_{13},
\]

where $E_q$ is the sum of the two quadratic spectral projectors. The frozen trace form gives

\[
9C_{ij}=a_i a_j+14(a_i b_j+b_i a_j)+208b_i b_j
=A_iA_j+3t_it_j,
\qquad A_i=a_i+14b_i,\quad t_i=2b_i.
\]

The complete required diagonal and coordinate data on $I_A$ are:

| Type $i$ | $a_i$ | $b_i$ | $A_i$ | $t_i$ | $G_{ii}$ | $M_{ii}$ | $H_{ii}$ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 0 | 1 | 0 | 4 | 10 | 2 |
| 5 | 6 | $-1/2$ | $-1$ | $-1$ | 0 | 16 | 1 |
| 7 | 8 | $-1/2$ | 1 | $-1$ | 4 | 4 | 3 |
| 31 | 3 | 0 | 3 | 0 | 0 | 18 | 0 |
| 73 | 10 | $-1/2$ | 3 | $-1$ | 4 | 0 | 3 |
| 82 | 13 | $-1$ | $-1$ | $-2$ | 4 | 4 | 2 |
| 91 | 3 | 0 | 3 | 0 | 12 | 0 | 2 |
| 147 | $-4$ | $1/2$ | 3 | 1 | 16 | 0 | 1 |
| 193 | 12 | $-1/2$ | 5 | $-1$ | 0 | 4 | 1 |
| 212 | $-11$ | 1 | 3 | 2 | 16 | 0 | 0 |

In particular $A,t$ are integral on every possible remaining coordinate, so $9C$ is an integer matrix. The spectral decomposition is

\[
S+5I=C+\frac16G+\frac29M+H.
\tag{1}
\]

The matrix $H$ is positive semidefinite and satisfies

\[
H^2=18H.
\tag{2}
\]

## Three integral projectors

For $\lambda\in\{9,11,13\}$, put

\[
p_\lambda(x)=\frac{m(x)}{x-\lambda}.
\]

The same divisibility argument applies to all three polynomials:

\[
p_\lambda(S)\in16M_{59}(\mathbb Z).
\tag{3}
\]

Here is the full argument, including the repeated odd eigenvalues. Over $\mathbb Z_2$, the two simple roots of $q$ lift to an even root $r_e$ and an odd root $r_o$. The even root has multiplicity one in $\chi_S$. Put $h_e(x)=\chi_S(x)/(x-r_e)$. All other roots are odd, hence $h_e(r_e)$ is a unit. Cayley–Hamilton gives the integral spectral projector

\[
E_e=\frac{h_e(S)}{h_e(r_e)}\in M_{59}(\mathbb Z_2),
\qquad (S-r_eI)E_e=0.
\]

Since $\overline S=J-I$ and $J^2=J$ in characteristic $2$ for order $59$, while $\overline h_e=(x-1)^{58}$, reduction gives $\overline E_e=J$. Therefore $P=I-E_e$ satisfies $SP\equiv P\pmod2$.

Each $p_\lambda$ is the product of $x-r_e$ with four odd-root factors. For every such odd root $u$, $(S-uI)P$ is divisible by $2$ over $\mathbb Z_2$. The factors commute and $P$ is idempotent, so their product on $P$ is divisible by $16$. The factor $S-r_eI$ kills $E_e$. Hence the whole matrix $p_\lambda(S)$ is divisible by $16$ over $\mathbb Z_2$. Since $p_\lambda\in\mathbb Z[x]$, this proves (3) in ordinary integers.

The exact normalizations are

\[
p_9(9)=-1344,\qquad p_{11}(11)=1152,\qquad p_{13}(13)=-2304.
\]

Consequently

\[
G=-\frac{p_9(S)}{16}=84E_9\in M_{59}(\mathbb Z),\qquad
M=\frac{p_{11}(S)}{16}=72E_{11}\in M_{59}(\mathbb Z),
\]

\[
8H=-\frac{p_{13}(S)}{16}=144E_{13}\in M_{59}(\mathbb Z).
\tag{4}
\]

The argument uses only the odd-root factors present in the minimal polynomial. Repetition in the characteristic polynomial is handled by $h_e$ when constructing $E_e$.

## Integrality of the $13$-projector multiple

On the surviving $2A_2$ lattice, $G$ is even and $9C$ is integral. Equation (1), together with integral $M$, gives

\[
9H=9(S+5I)-9C-\frac32G-2M\in M_{59}(\mathbb Z).
\]

Equation (4) also gives integral $8H$. Subtracting the two integer matrices yields

\[
H=9H-8H\in M_{59}(\mathbb Z).
\tag{5}
\]

Fix an actual type-$5$ coordinate $a$, which exists because $n_5\ge3$. Its zero $G$-diagonal makes its entire $G$-row zero. Types $91,147$ have zero $M$-diagonal, so their entire $M$-rows are zero. Their quadratic entries against type $5$ are

\[
C_{5,91}=-\frac13,\qquad C_{5,147}=-\frac23.
\]

If a coordinate $b$ of either type existed, it would be distinct from $a$, and (1) would give

\[
H_{ab}=S_{ab}+\frac13
\quad\text{or}\quad
H_{ab}=S_{ab}+\frac23.
\]

Both contradict (5), since $S_{ab}\in\{\pm1\}$. Thus the entire remaining support satisfies

\[
j=p=0.
\tag{6}
\]

## One row contradiction

After (6), every coordinate has type in

\[
I_B=(1,5,7,31,73,82,193,212).
\]

The type-$5$ row data are

\[
\begin{array}{c|rrrrrrrr}
i&1&5&7&31&73&82&193&212\\\hline
9C_{5i}&-1&4&2&-3&0&7&-2&-9\\
H_{ii}&2&1&3&0&3&2&1&0.
\end{array}
\]

For every actual coordinate $b$, equation (1) in row $a$ becomes

\[
9(S+5I)_{ab}=9C_{ab}+2M_{ab}+9H_{ab},
\]

because $G_{ab}=0$. The left side is odd: it is $45$ when $b=a$, and $9S_{ab}=\pm9$ otherwise. Integrality of $M,H$ gives

\[
H_{ab}\equiv1+9C_{ab}\pmod2.
\tag{7}
\]

Thus $H_{ab}$ is even for types $1,31,82,212$ and odd for types $5,7,73,193$. Positive semidefiniteness and $H_{aa}=1$ give

\[
|H_{ab}|\le\sqrt{H_{aa}H_{bb}}=\sqrt{H_{bb}}.
\]

All nonzero $H$-diagonals in the table are at most $3$. Therefore the even entries in (7) are zero and the odd entries are exactly $\pm1$. This includes the diagonal entry $H_{aa}=1$ itself. Since $H$ is symmetric, equation (2) at $a,a$ now gives

\[
18=(H^2)_{aa}=\sum_b H_{ab}^2
=n_5+n_7+n_{73}+n_{193}.
\tag{8}
\]

The complete count formulas with $j=p=0$ give

\[
n_5=3+4s+e+2f,\qquad n_7=3+4s-2e-3f,
\qquad n_{73}=e,\qquad n_{193}=f.
\]

Substitution in (8) yields $18=6+8s$, so $s=3/2$, contrary to the integer count $s=n_{212}$. Equivalently, the right side is $6\bmod8$ while the left side is $2\bmod8$.

This contradiction excludes the whole $2A_2$ case, without assumptions on the sign of any rational eigenvector, on the presence of type $1$ or type $212$, or on the type-$31$ root graph. Together with the complete frozen lattice reduction and inherited support/leaf coverage, it excludes the entire source-16 parent.

## Verification boundary

The earlier proof and its independent audit supply the complete exact reduction to $2A_2$ and the full count/coordinate data. Their ten bound input files remain unchanged. The new proof consists of the two additional integral projectors, integrality of $H$, the exclusion $j=p=0$, and the single row contradiction; these are all hand arguments. The companion closure audit independently checks the full logical dependency and every new step before final freezing.

No mathematical program CPU was consumed for source 16 in this hand-proof continuation. Static reads, text writes, and file hashes are provenance operations. No conclusion about another source or a later global spectrum transition is made by this document.
