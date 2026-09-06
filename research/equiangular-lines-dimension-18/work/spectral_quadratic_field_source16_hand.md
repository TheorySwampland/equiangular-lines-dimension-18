# Source 16: hand reduction to a binary root lattice and partial Seidel obstruction

## Status

This record proves necessary restrictions and several complete subcase exclusions for source 16. **It does not exclude source 16 as a parent spectrum.** Its surviving binary projector lattice is $2A_2$; the remaining Seidel extension problem is open in this record.

The work below is exact hand reasoning from frozen inputs. No new mathematical program, enumeration, linear program, numerical factorization, or numerical certificate checker was run for this record. Reading frozen JSON, editing this text, and computing file hashes are provenance operations only. The independent hand audit is [spectral_quadratic_field_source16_hand_audit.md](spectral_quadratic_field_source16_hand_audit.md).

## Scope

Let $S$ be a hypothetical real symmetric Seidel matrix of order $59$, with diagonal zero, off-diagonal entries in $\{\pm1\}$, and characteristic polynomial

\[
\chi_S(x)=(x+5)^{41}(x-9)^2(x-11)^9(x-13)^5q(x),
\qquad q(x)=x^2-23x+114.
\]

The minimal polynomial is

\[
m(x)=(x+5)(x-9)(x-11)(x-13)q(x)
=x^6-51x^5+952x^4-7146x^3+3997x^2+205917x-733590.
\]

The frozen source has one inherited branch: branch index $0$, support case $2$, family `rank_two`, projection joint class $5$, from `spectral_low_rank_projection_screen_record/source-16.json`. The other incoming support case, case $1$ and projection joint class $4$, was already rejected by the frozen support audit. The inherited branch has two quadratic-field leaves. Leaf $1$, with types $71,151$, is already infeasible. Its full seven-row multiplier is $(23,0,0,2,-1,-2,-2)$, with margin $-776$. Leaf $0$, field class $0$, is the sole open leaf and is the domain of this note:

\[
I=(1,5,7,10,25,31,35,73,82,91,100,130,147,193,212).
\]

The frozen audit reports complete incoming scope, both leaf identities, and the exact retained type list. This note neither replaces an incoming branch by its union nor silently discards a quadratic-field sign choice.

All paths in the following table are relative to this directory.

| Frozen input | SHA-256 |
| --- | --- |
| `spectral_quadratic_field_frame.py` | `d6d6d8c717d4277b404b7ea5c76403595bc680f0c5627d16e1e11aa073181d01` |
| `spectral_quadratic_field_frame.json` | `a4ebd099284b8c711ff8c1a39360dfb738f5ee9f4a5a41b366cd9968469f61c0` |
| `spectral_quadratic_field_profile.py` | `776cb4c6daa9b6bf7f3a59c773d1fb360b612b8ce210045bb82ea684079a6554` |
| `spectral_quadratic_field_profile.json` | `8b9d54ec4ce517de4e17906bd9e2e545db8510792d2c68fc6da64ed094743ce4` |
| `spectral_quadratic_field_audit.py` | `a09c9285bfe5e4c80c3b2a9b265361a144e18eaed133ca7308304391f47a78ca` |
| `spectral_quadratic_field_audit.json` | `9f4465bbdd6f21a3b14cc1ca485846180f8d5aebbb49e8ecd79f6cf6d2ef4158` |
| `spectral_low_rank_projection_screen_record/source-16.json` | `43a7b060ca0c16ef4a18aa51103ba0e34ba951fb9f9a60043c4c90abb449d507` |
| `spectral_deletion_resume_record/25d87a1bdb010844a8e3787776f209d12d02524807057b5ef1f28acee23401d5.json` | `62c5231fd5661479b88ea4899848879a171beab02cd84db7d379ec3c7ed5cd05` |

## Count

Write $n_i$ for the nonnegative integer number of coordinates of deletion type $i$. The full seven equations have target

\[
b=(59,118,-354,-664,157,324,0)^{\mathsf T}.
\]

The six ordinary coefficients are those of the monic degree-five deletion polynomial $Q_i(t)$, in descending order. The seventh coefficient is the frozen signed norm row $4N_{K/\mathbb Q}(\beta_i)$. All columns, including the two universal redundant ordinary rows, are displayed here.

| $i$ | $t^5$ | $t^4$ | $t^3$ | $t^2$ | $t$ | $1$ | Norm row |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 2 | -6 | -12 | 2 | 5 | 4 |
| 5 | 1 | 2 | -6 | -12 | 3 | 8 | -18 |
| 7 | 1 | 2 | -6 | -11 | 0 | 2 | 2 |
| 10 | 1 | 2 | -6 | -11 | 1 | 0 | -3 |
| 25 | 1 | 2 | -6 | -11 | 4 | 5 | 3 |
| 31 | 1 | 2 | -6 | -11 | 5 | 9 | 36 |
| 35 | 1 | 2 | -6 | -10 | 0 | 0 | -27 |
| 73 | 1 | 2 | -6 | -9 | 0 | 0 | 54 |
| 82 | 1 | 2 | -6 | -9 | 2 | 2 | -64 |
| 91 | 1 | 2 | -6 | -9 | 4 | 0 | 36 |
| 100 | 1 | 2 | -6 | -9 | 5 | 2 | -41 |
| 130 | 1 | 2 | -6 | -8 | 4 | 2 | 81 |
| 147 | 1 | 2 | -6 | -8 | 7 | 0 | -6 |
| 193 | 1 | 2 | -6 | -6 | 3 | 2 | 138 |
| 212 | 1 | 2 | -6 | -6 | 9 | 0 | -72 |

For reference, call rows $1,4,5,6,7$ respectively $N,D,B,C,R$. Their targets are $59,-664,157,324,0$. A multiplier on these five rows is padded with zeros in positions $2,3$ when read as a multiplier on the full system.

The following exact identities are useful; each follows by multiplying the displayed full rows.

\[
\begin{aligned}
n_1+n_5- n_{35}-2(n_{73}+n_{82}+n_{91}+n_{100})
 -3(n_{130}+n_{147})-5(n_{193}+n_{212})&=15,\\
n_{10}+n_{25}+n_{35}+2n_{82}+2n_{91}+3n_{100}+n_{130}+4n_{147}+6n_{212}&=18,\\
6n_{31}-2n_1-4n_{10}+8n_{73}+3n_{82}+3n_{91}+n_{100}
 +12n_{130}+2n_{147}+24n_{193}+5n_{212}&=51.
\end{aligned}
\]

Their full seven-row multipliers are, in the same order,

\[
\begin{aligned}
&(-11,0,0,-1,0,0,0),\\
&\frac1{73}(126,0,0,8,32,-18,-1),\\
&\frac1{146}(6199,0,0,601,-151,199,7).
\end{aligned}
\]

In particular, $n_{147}\le4$, $n_{212}\le3$, and

\[
n_{82}+n_{91}+n_{100}+n_{212}\equiv1\pmod2.
\]

Combining this odd positive count with the first identity also gives $n_1+n_5\ge17+3n_{212}$.

The integer count equations alone are feasible. For example,

\[
n_5=17,\quad n_7=17,\quad n_{25}=16,\quad n_{31}=8,\quad n_{82}=1
\]

with all other counts zero satisfies every displayed row. This is a count witness, not a Seidel realization. The projector integrality below excludes that particular witness: the two coefficient equations for its nonzero $9$-projector vectors give $5U_7+7U_{82}=0$. Since $n_{82}=1$ and its squared norm is $4$, taking an inner product with that vector gives an integer equal to $-28/5$. No parent exclusion follows from rejecting this single witness.

## Quadratic coordinate

Use the abstract field

\[
K=\mathbb Q[\theta]/(\theta^2-23\theta+114).
\]

Its two real embeddings send $\theta$ to $(23\pm\sqrt{73})/2$. The symbol $\theta$ below is the field element, not a separately chosen sign at each coordinate. The frozen representatives are:

| $i$ | $\beta_i=a_i+b_i\theta$ | $D_i$ | $16(E_{11})_{ii}$ | $18(E_{13})_{ii}$ | $C_{ii}$ |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | $1$ | 2 | $20/9$ | 2 | $1/9$ |
| 5 | $6-\theta/2$ | 0 | $32/9$ | 1 | $4/9$ |
| 7 | $8-\theta/2$ | 2 | $8/9$ | 3 | $4/9$ |
| 10 | $7/2-\theta/4$ | 5 | 0 | $13/4$ | $1/12$ |
| 25 | $-3/2+\theta/4$ | 3 | $20/9$ | $5/4$ | $19/36$ |
| 31 | $3$ | 0 | 4 | 0 | 1 |
| 35 | $21/2-3\theta/4$ | 3 | 0 | $13/4$ | $3/4$ |
| 73 | $10-\theta/2$ | 2 | 0 | 3 | $4/3$ |
| 82 | $13-\theta$ | 2 | $8/9$ | 2 | $13/9$ |
| 91 | $3$ | 6 | 0 | 2 | 1 |
| 100 | $-17/2+3\theta/4$ | 5 | $8/9$ | $5/4$ | $43/36$ |
| 130 | $15/2-\theta/4$ | 3 | $8/9$ | $5/4$ | $67/36$ |
| 147 | $-4+\theta/2$ | 8 | 0 | 1 | $4/3$ |
| 193 | $12-\theta/2$ | 0 | $8/9$ | 1 | $28/9$ |
| 212 | $-11+\theta$ | 8 | 0 | 0 | $7/3$ |

Here $E_\lambda$ denotes the orthogonal spectral projector, $E_q$ is the sum of the two simple quadratic projectors, and

\[
C=(S+5I)E_q.
\]

The deletion cofactor is $h_i(x)=32Q_i((x-11)/2)$. In particular,

\[
m'(9)=-1344,\qquad m'(11)=1152,\qquad m'(13)=-2304,
\]

so that

\[
(E_9)_{ii}=D_i/42,\quad D_i=-Q_i(-1),\quad
16(E_{11})_{ii}=\frac49Q_i(0),\quad
18(E_{13})_{ii}=-\frac14Q_i(1).
\]

The rational matrix $m(x)(xI-S)^{-1}$, evaluated at $x=\theta$, has rank one over $K$. Its diagonal ratios to a reference coordinate of type $1$ are the frozen squares $\beta_i^2$. A reference of another present type gives the same argument after division by its nonzero $\beta$. Each off-diagonal square-root ratio therefore differs from the chosen $\beta_i$ by a rational sign $\pm1$, since an element of $K$ with square $1$ is $1$ or $-1$. One rational diagonal switching makes every quadratic coordinate equal to the displayed $\beta_i$, simultaneously under both real embeddings. This switching preserves Seidel entries and all other projector identities. The actual vectors in the rational $9,11,13$ eigenspaces retain their own unrestricted signs and directions.

For the reference type $1$,

\[
w(\theta)=\frac{h_1(\theta)}{m'(\theta)}=\frac{-9+23\theta}{83439},\qquad
\left[\operatorname{Tr}(w\theta^{a+b})\right]_{a,b=0}^1
=\frac1{1143}\begin{pmatrix}7&92\\92&1318\end{pmatrix}.
\]

The weighted kernel is consequently

\[
C_{ij}=\operatorname{Tr}_{K/\mathbb Q}\bigl(w(\theta)(\theta+5)\beta_i\beta_j\bigr)
=\frac{a_i a_j+14(a_i b_j+b_i a_j)+208b_i b_j}{9}.
\]

The identity $S+5I=C+14E_9+16E_{11}+18E_{13}$ will be used throughout. In particular, $C_{193,193}=28/9$, while the diagonal of the remaining positive semidefinite matrix is $17/9$. Two distinct type-$193$ coordinates would have remaining inner product at most $1-28/9=-19/9$, contradicting Cauchy–Schwarz. Thus

\[
n_{193}\le1.
\]

## Integral projector

Set

\[
p_9(x)=m(x)/(x-9)=(x+5)(x-11)(x-13)q(x).
\]

**Integral projector lemma.** The matrix

\[
G=-\frac{p_9(S)}{16}=84E_9
\]

is integral, positive semidefinite, and of rank two. Its diagonal is $2D_i$, and $G^2=84G$.

To prove divisibility, work over $\mathbb Z_2$. The reduction of $q$ is $x(x-1)$, so Hensel lifting gives a simple even root $r_e$ and a simple odd root $r_o$. Put $h=\chi_S/(x-r_e)$. Every other eigenvalue is odd, hence $h(r_e)$ is a unit. The rank-one spectral projector

\[
E=\frac{h(S)}{h(r_e)}
\]

is integral over $\mathbb Z_2$. Since $S\bmod2=J-I$, the order is odd, and $h(x)\bmod2=(x-1)^{58}$, one has $E\bmod2=J$. Thus $P=I-E$ satisfies $SP\equiv P\pmod2$. Each of

\[
(S+5I)P,\quad(S-11I)P,\quad(S-13I)P,\quad(S-r_oI)P
\]

is divisible by $2$. The remaining factor $S-r_eI$ kills $E$; all factors commute. Their product $p_9(S)$ is therefore divisible by $16$ over $\mathbb Z_2$, and hence entrywise over $\mathbb Z$. Finally $p_9(9)=-1344$, giving the displayed normalization. Repeated odd eigenvalues cause no difficulty in this argument.

Choose Gram vectors $v_i$ with $G_{ij}=\langle v_i,v_j\rangle$, and let $U_i$ be the sum of the actual vectors of type $i$. Their possible squared norms are

\[
0,4,6,10,12,16.
\]

The quadratic eigenspace is orthogonal to $E_9$. More precisely, $G\beta=0$ is an equation over $K$ with a rational matrix $G$, so it first gives $Ga=Gb=0$. From $G=V^{\mathsf T}V$ it then follows that $Va=Vb=0$. The same rational-matrix argument applies to $16E_{11}$ and $18E_{13}$ and their Gram vectors. This is the valid coefficient-separation argument; one must not split arbitrary real vector coefficients merely by naming $1,\theta$.

Let $N_r$ count the Gram vectors of squared norm $r$, with $N_0=n_5+n_{31}+n_{193}$. The trace equation is

\[
2N_4+3N_6+5N_{10}+6N_{12}+8N_{16}=84.
\]

The ordinary $B$-row gives $N_0+N_{10}+N_{16}$ odd. Since $\sum_rN_r=59$, the integer $N_4+N_6+N_{12}$ is even. Reducing the trace equation modulo $4$ now yields

\[
N_6+N_{10}\equiv0\pmod4.
\]

## Binary lattice

The actual vectors $v_i$ generate an even integral lattice $L$ in their two-dimensional real span. To see discreteness, choose two independent actual vectors. Every other vector has rational coordinates with bounded denominator in this basis, because its two inner products are integers. A lattice basis has even integral Gram matrix $B_L$, and if $Z$ is the integer coordinate matrix of all $v_i$, then tightness gives

\[
B_LZZ^{\mathsf T}=84I_2,\qquad
\det B_L\mid84^2=7056.
\]

Every nonzero two-vector Gram determinant is $\det B_L$ times an integer square. Consequently its squarefree part is a common value

\[
\delta\in\{1,2,3,6,7,14,21,42\}.
\]

This is the squareclass of the new integral $9$-projector lattice, not the old squareclass label $762$ of the quadratic projector.

### Even squareclass

Suppose $\delta$ is even. Since an even binary Gram matrix has determinant congruent to $0$ or $3\pmod4$, and its determinant divides $7056$, the odd valuation of $2$ in $\det B_L$ must be $3$. Its off-diagonal entry is even, so write

\[
B_L=2C_0,\qquad \det C_0=2d,\quad d\text{ odd},\qquad
M=ZZ^{\mathsf T}=\frac{21}{d}\operatorname{adj}(C_0).
\]

For $C_0=\begin{pmatrix}a&b\\b&c\end{pmatrix}$, let $w=(a\bmod2,c\bmod2)$. The determinant condition implies $w\ne0$ and

\[
w^{\mathsf T}\operatorname{adj}(C_0)w\equiv2\pmod4.
\]

Indeed, if $a$ is odd and $c$ even, then $b$ is even and $c\equiv2\pmod4$; the transposed case is identical. If both $a,c$ are odd, then $b$ is odd, $ac\equiv3\pmod4$, and $a+c-2b\equiv2\pmod4$.

For an integer coordinate vector $z$, its half-norm $z^{\mathsf T}C_0z$ is odd precisely when $w\cdot z$ is odd. Counting odd squares modulo $4$ gives

\[
N_6+N_{10}\equiv\sum_i(w\cdot z_i)^2
=w^{\mathsf T}Mw\equiv2\pmod4,
\]

contrary to the count identity. This excludes $\delta=2,6,14,42$ without any assumption that a particular norm occurs.

### Norm $6,12$ support

A count obstruction used below applies whenever the only nonzero norms are $6,12$. Write

\[
j=n_{91},\quad a=n_{25},\quad k=n_{130},\quad e=n_{31},\quad f=n_{193}.
\]

The trace and total count give $N_6=28-2j$, $N_0=31+j$. Substitution into the ordinary $B$- and $D$-rows gives

\[
2e+4a+4k+7j=64,\qquad e-a+2k+6f-j=-12.
\]

Adding four times the second equation to the first yields

\[
6e+12k+24f+3j=16,
\]

which is impossible modulo $3$. This excludes the whole support, including cases where one of its two nonzero norms is absent.

### Squareclass $21$

For squared norms in $\{4,6,10,12,16\}$, checking the integer inner product $k$ in $rs-k^2$ shows that squareclass $21$ permits only norms $10,12$. The compatible independent pairs are $(10,10)$ with $|k|=4$, and $(10,12)$ with $|k|=6$, both of determinant $84$. Thus the complete compatible nonzero norm support is $\{10,12\}$.

The trace gives at most $16$ nonzero vectors, hence $N_0\ge43$. The ordinary $C$-row is at least $8(n_5+n_{31})+2n_{193}$. Since $n_{193}\le1$, it is at least $338$, exceeding its target $324$. Thus $\delta=21$ is impossible.

### Squareclass $7$

The bounded two-norm determinant test splits this squareclass into disjoint supports $\{6,12\}$ and $\{4,16\}$. The first was excluded above. In the second, the trace excludes norm $16$ alone, so an actual norm-$4$ vector exists. The compatible independent determinants with this anchor are $7,28,63$. The full even lattice therefore has determinant $7,28$, or $63$.

For determinant $7$, an integral change of basis gives

\[
B_L=\begin{pmatrix}4&3\\3&4\end{pmatrix}.
\]

Its norm-$4$ vectors are $\pm(1,0),\pm(0,1)$, and its norm-$16$ vectors are

\[
\pm(2,0),\quad\pm(0,2),\quad\pm(3,-2),\quad\pm(-2,3).
\]

Completeness follows from $2\| (a,b)\|^2=7(a+b)^2+(a-b)^2$. The tight coordinate matrix is

\[
ZZ^{\mathsf T}=\begin{pmatrix}48&-36\\-36&48\end{pmatrix}.
\]

Its off-diagonal entry requires six vectors on the two mixed norm-$16$ lines. But $n_{147}\le4$. Also $n_{212}\le1$ in squareclass $7$: two $212$ coordinates would force $G_{ij}=-8$, giving determinant $16^2-8^2=192$, of squareclass $3$. Thus $N_{16}\le5$, a contradiction.

For determinant $28$, the norm-$4$ anchor gives

\[
B_L=\begin{pmatrix}4&2\\2&8\end{pmatrix},\qquad
ZZ^{\mathsf T}=\begin{pmatrix}24&-6\\-6&12\end{pmatrix}.
\]

The norm-$4$ line is $\pm(1,0)$; the norm-$16$ lines are $\pm(2,0),\pm(1,1),\pm(-2,1)$. The lower diagonal and off-diagonal entries require six vectors on each mixed line, making the first diagonal contribution from those twelve vectors equal to $30>24$. For determinant $63$, the corresponding form is $\begin{pmatrix}4&1\\1&16\end{pmatrix}$, but $84B_L^{-1}=\frac43\begin{pmatrix}16&-1\\-1&4\end{pmatrix}$ is not integral. All possibilities are excluded.

### Squareclass $1$

The bounded pair test splits squareclass $1$ into supports $\{6,12\}$ and $\{4,10,16\}$. The first has already been excluded. In the second, a norm-$4$ vector provides coordinates in which all vectors are integral and have one of the patterns

\[
\begin{array}{c|c}
\text{squared norm}&\text{coordinate pattern}\\\hline
4&(\pm2,0),(0,\pm2)\\
10&(\pm1,\pm3),(\pm3,\pm1)\\
16&(\pm4,0),(0,\pm4).
\end{array}
\]

The same coordinate conclusion holds if only a norm-$16$ anchor is present: take it to be $(4,0)$. For another vector of norm $r$, integrality and squareclass $1$ give $16r-j^2=t^2$. The congruence $j^2+t^2\equiv0\pmod{16}$ forces $4\mid j,t$, so its coordinates are $(j/4,\pm t/4)$. If neither anchor is present, all nonzero norms are $10$, contradicting $10N_{10}=168$.

Here $n_{25}=n_{35}=n_{91}=n_{130}=0$. A full-row identity is

\[
n_{10}-3n_{100}
=8(n_{31}+n_{73}+n_{147}+3n_{193}+n_{212}-14).
\]

Its multiplier on the original rows $(N,D,B,C,R)$ is $(-1799,-171,-27,-35,-6)/73$, or $(-1799,0,0,-171,-27,-35,-6)/73$ on all seven rows. Equivalently, after replacing the original row $D$ by the deficit row $D+12N$ of target $44$, the first coefficient is $253$. On the full fifteen-column system the extra left coefficients are $-3n_{25}+n_{35}-8n_{91}-15n_{130}$, all zero in this support. Therefore

\[
k=(n_{10}+n_{100})/4\in\mathbb Z,\qquad k\equiv n_{100}\pmod2.
\]

The two rational coefficient equations $Va=Vb=0$, combined as constant plus fourteen times the slope, give

\[
U_1+U_7+3U_{73}-U_{82}+2U_{100}+3U_{147}+3U_{212}=0.
\]

Divide this vector identity by $2$, then reduce an ordinary Cartesian coordinate modulo $2$. Norm-$16$ terms vanish; the type-$100$ contribution is congruent to $n_{100}$. If $N_x$ is the number of norm-$4$ vectors on the horizontal axis, this gives $N_x\equiv n_{100}\pmod2$. Tightness in the horizontal coordinate modulo $8$ gives

\[
4N_x+N_{10}\equiv84\pmod8,\qquad
N_x+k\equiv1\pmod2.
\]

Thus $n_{100}\equiv k+1\pmod2$, contradicting the full-row identity. This excludes the entire squareclass-$1$ branch, without a bound on $n_{31}$.

### Squareclass $3$

If an actual norm-$4$ vector is present, it cannot coexist with norm $6$ or $10$. Its compatible independent minors are $12$ for a second norm-$4$ vector, $12$ or $48$ for norm $12$, and $48$ for norm $16$. Hence $\det L\in\{3,12,48\}$. The norm-$4$ anchor is primitive in an even lattice, so extend it to a basis with Gram matrix $\begin{pmatrix}4&b\\b&2c\end{pmatrix}$ and reduce $b$ modulo $4$. Determinant $3$ is impossible because it would give $b^2\equiv5\pmod8$. Determinant $12$ gives $b=\pm2,c=2$, namely $2A_2$; determinant $48$ gives $b=0,c=6$, namely $\operatorname{diag}(4,12)$.

If norm $4$ is absent, the complete compatible independent-pair list among the remaining norms is

\[
(6,6):|k|=3,\quad(10,10):|k|=5,\quad(12,12):|k|=6,\quad
(12,16):k=0,\pm12,\quad(16,16):|k|=8.
\]

Thus the support is norm $6$ alone, norm $10$ alone, or $\{12,16\}$. Norm $6$ gives three possible unoriented lines with Gram basis $\begin{pmatrix}6&3\\3&6\end{pmatrix}$; tightness requires $28/3$ vectors per line. Norm $10$ contradicts the trace. For $\{12,16\}$, every allowed type $5,31,193,91,147,212$ has ordinary $B$-coefficient at least $3$, so $157\ge3\cdot59=177$, impossible.

It remains to exclude the rectangular lattice. In $\operatorname{diag}(4,12)$, choose orthogonal vectors $u,w$ with squared norms $4,12$. The norm-$4$ vectors are $\pm u$; the norm-$12$ vectors are $\pm w$; the norm-$16$ vectors are $\pm2u$ and $\pm u\pm w$. Let $A$ count the horizontal norm-$16$ vectors and $B_0$ the diagonal ones. Tightness gives

\[
N_4+4A+B_0=21,\qquad N_{12}+B_0=7.
\]

The positive count identity becomes $n_{82}+N_{12}+2n_{147}+3n_{212}=9$, hence

\[
n_{82}+2A+B_0+n_{212}=2.
\]

In particular $B_0\le2$. Write the signed vertical sums of the norm-$16$ types as $U_{147}^{(w)},U_{212}^{(w)}$, and the signed vertical sum of type $91$ as $Z_{91}$. The quadratic slope equation gives $U_{147}^{(w)}+2U_{212}^{(w)}=0$. If the latter sum were nonzero, at least one $212$ diagonal and two $147$ diagonals would be needed, contrary to $B_0\le2$. Both sums vanish, so $B_0$ is even. The constant equation then gives $3Z_{91}=0$, making $N_{12}$ even. This contradicts $N_{12}=7-B_0$. Therefore the only surviving lattice is $2A_2$.

## Remaining \(2A_2\) model

Choose norm-$4$ roots $r_1,r_2,r_3$ with

\[
r_1+r_2+r_3=0,\qquad
r_i^2=4,\qquad r_i\cdot r_j=-2\quad(i\ne j).
\]

The actual norm-$4$, norm-$12$, and norm-$16$ vectors of $L=2A_2$ are respectively

\[
\pm r_i,\qquad \pm(r_i-r_j),\qquad \pm2r_i.
\]

The types $10,25,35,100,130$ vanish. Write

\[
(e,j,p,f,s)=(n_{73},n_{91},n_{147},n_{193},n_{212}),\qquad h=n_{82}.
\]

Solving the five independent displayed count rows gives the complete affine count description

\[
\begin{aligned}
h&=9-j-2p-3s,\\
n_1&=30-3j-5p-5s+e+3f,\\
n_5&=3+3j+4p+4s+e+2f,\\
n_7&=3+j+3p+4s-2e-3f,\\
n_{31}&=14-j-p-s-e-3f.
\end{aligned}
\]

Every variable and every displayed count must be a nonnegative integer, and $f\le1$. This is an affine description, not a list of feasible Seidel configurations.

Put

\[
F=16E_{11},\qquad H=18E_{13},\qquad
X_i=3\sqrt8\,E_{11}e_i,\qquad z_i=\sqrt{18}\,E_{13}e_i.
\]

Then $F_{ij}=(2/9)X_i\cdot X_j$, $H_{ij}=z_i\cdot z_j$, and

\[
S_{ij}=C_{ij}+G_{ij}/6+F_{ij}+H_{ij}\quad(i\ne j).
\]

Subscripts on an actual vector denote coordinates; a type subscript describes all coordinates of that type.

### Type \(212\) row

A type-$212$ coordinate has $F$- and $H$-diagonal zero, so its entire rows in those projectors vanish. The weighted quadratic entries against the ten remaining types are

\[
\begin{array}{c|rrrrrrrrrr}
i&1&5&7&31&73&82&91&147&193&212\\\hline
C_{212,i}&1/3&-1&-1/3&1&1/3&-5/3&1&5/3&1&7/3.
\end{array}
\]

Two $212$ coordinates must have $G$-inner product $-8$. Thus their vectors are $2r_i$ in distinct coherent directions, and $s\le3$. Once one such direction is chosen and the roots are labelled coherently:

* Type $1$ and type $73$ vectors lie in $\{-r_1,-r_2,-r_3\}$.
* Type $7$ vectors lie in $\{r_1,r_2,r_3\}$.
* A type $82$ vector must be $-r_k$ with $k$ different from every occupied $212$ direction.
* A type $147$ vector must be opposite every $212$ vector. Hence $s\ge2$ implies $p=0$.
* For a type $91$ vector $v$, each occupied direction imposes $v\cdot r_i\in\{0,-6\}$.

Consequently $s=3$ implies $p=j=h=0$. For $s=2$, take the occupied directions to be $r_1,r_2$. Then $p=0$, $h=3-j$, all type $82$ vectors are $-r_3$, and the only type $91$ vectors are

\[
r_3-r_1,\qquad r_3-r_2.
\]

Their $H$-norm is $2$. Two in the same $G$ direction would be $H$-antipodal; two in different directions have $H$-inner product $-1$. An antipodal pair cannot coexist with the other direction. Thus $j\le2$. If $j=2$, one vector occurs in each direction: a repeated direction would be antipodal, whereas the required $h=1$ type-$82$ vector has $H$-inner product $1/3$ with both.

The last repeated-direction exclusion is also valid globally without a type-$82$ assumption. The affine formula gives $n_5\ge3$. A repeated type-$91$ $G$ direction would give an antipodal pair in $H$, while every type-$5$ vector has inner product in $\{4/3,-2/3\}$ with each member, because $C_{91,5}=-1/3$ and the other cross-projectors vanish. These two possible values contain no opposite pair. Hence no type-$91$ $G$ direction repeats.

### Type \(147\) support

The diagonal of $H$ at type $147$ is $1$. Its pair formula excludes equal $G$ vectors and acute pairs of norm-$16$ root directions. A subset of the six oriented $A_2$ roots with those exclusions has at most three elements; if it contains an opposite pair it has at most two. Therefore $p\le3$.

For types $91,147$, the known contribution is $C_{91,147}+G_{91,147}/6=1+G_{91,147}/6$. Since $G_{91,147}/6$ is $0$ or $\pm2$ and the $H$-norms are $2,1$, Cauchy–Schwarz forces

\[
H_{91,147}=0,\qquad G_{91,147}\le0.
\]

Thus three coherent $147$ directions imply $j=0$. These restrictions are supplementary partial information; this note does not close the $p>0$ branches.

## Type \(31\) root graph

For a type-$31$ coordinate let $r=\sqrt8\,E_{11}e_i$. Its squared norm is $2$. Distinct such roots have inner product $0$ or $-1$, according as the corresponding Seidel entry is $+1$ or $-1$. Their Gram matrix is

\[
2I-A,
\]

where $A$ is a simple graph adjacency matrix. It is positive semidefinite and has rank at most $9$. Each connected singular component has one-dimensional kernel by Perron–Frobenius, and contains at least three vertices. If there are $n=n_{31}$ roots and $k$ singular components, then $k\ge n-9$ and $3k\le n$. Hence the unconditional bound is

\[
n_{31}\le13.
\]

For a type-$7$ coordinate, $X=X_7$ has squared norm $4$ and

\[
X\cdot r\in\{1,-2\}.
\]

The same statement holds for $-X_{82}$. The following argument therefore applies whenever at least one of types $7,82$ occurs.

Call a root negative when its inner product with $X$ is $-2$. Two negative roots cannot be adjacent, since their $2\times2$ Gram matrix would require projection energy $8>4$. They are therefore orthogonal, and there are at most two.

If no root is negative, there is no singular component. For a positive definite component,

\[
(2I-A)^{-1}=\frac12\sum_{k\ge0}(A/2)^k
\]

is entrywise nonnegative. The projection energy for all inner products equal to $1$ is at least half the number of vertices. Thus $n\le8$ in this case.

With one negative root $r$, write $X=-r+z$. Then $z\perp r$, $z^2=2$, and its inner products are zero on the neighbors of $r$ and one on all nonneighbors. The nonneighbor principal graph cannot contain a singular component, because a positive kernel would contradict those inner products. The same inverse-energy bound gives at most four nonneighbors. A vertex of a graph with spectral radius at most $2$ has degree at most four. A degree-four vertex already spans the singular four-leaf star, so its connected component is exactly that star: any additional edge or vertex would increase the spectral radius above $2$.

With two negative roots $r_a,r_b$, all norm is used and $X=-r_a-r_b$. Every other root is adjacent to exactly one of them. Thus

\[
n=2+\deg(r_a)+\deg(r_b)\le10.
\]

These observations prove $n_{31}\le10$ whenever type $7$ or type $82$ occurs. They also prove the following precise statement.

**Large root graph lemma.** If $n_{31}\ge9$ and type $7$ occurs, every type-$7$ vector $X_7$ is identical. The possible graphs are:

| Number of roots | Graph |
| ---: | --- |
| 9 | Four-leaf star together with four isolated vertices |
| 9 | Four-leaf star together with a three-leaf star |
| 10 | Two four-leaf stars |

For the one-negative case with nine vertices, equality in the inverse-energy bound forces the four nonneighbors to be orthogonal, and $z$ is half their sum. For two negatives and at least nine vertices, one center has degree four and therefore is a closed four-leaf star. The other center has degree three or four. Edges among its leaves would create a triangle plus an extra leaf, whose spectral radius exceeds $2$, so the other component is the stated star. In every listed graph the negative centers and the remaining projection are forced. The same uniqueness holds for the flipped vectors $-X_{82}$.

There is a useful refinement at $n_{31}=8$. The only graphs that permit nonidentical type-$7$ vectors are

\[
\widetilde D_4+3A_1,\qquad \widetilde D_4+\widetilde A_2.
\]

Here $\widetilde D_4$ means the four-leaf star and $\widetilde A_2$ the triangle. In the first exception, $X_7$ has a fixed projection of squared norm $7/2$ and a free orthogonal residual of squared norm $1/2$; the available residual space has dimension two. In the second, the triangle supplies three possible choices of negative root.

For completeness, the other eight-vertex possibilities are $8A_1$, $D_4+4A_1$, $D_4+D_4$, $\widetilde D_7$, and $\widetilde D_4+A_3$, and all fix $X_7$. This list follows from the same negative-root split. With one negative root the degree/nonneighbor counts are $(3,4)$ or $(4,3)$. Equality in the former gives the three-leaf star plus four isolated roots; in the latter the three nonneighbors must be isolated. With two negatives their degrees sum to six. A degree-four center closes a four-leaf star and leaves a path of three vertices or a triangle. Degrees $(3,3)$ give two three-leaf stars; at most one cross-edge can join their leaves. One such edge is the eight-vertex singular graph $\widetilde D_7$, with positive kernel weights two along its four-vertex spine and one on its terminal leaves; another edge would violate the spectral-radius bound. No root-system classification theorem is needed for this list.

### Consequence for coherent type \(7\)

Suppose the type-$7$ $G$ vectors use the three coherent directions $r_i$ and all $X_7$ are identical. Their $H$-diagonal is $3$. In one $G$ direction the off-diagonal entries are $-1$ or $-3$; between different directions they are $0$ or $-2$. Thus the full $H$ block has nonpositive off-diagonal entries, and each occupied direction is contained in one connected component. There are at most three components. A positive semidefinite irreducible symmetric matrix with nonpositive off-diagonal entries has nullity at most one, again by Perron–Frobenius. Consequently

\[
\operatorname{rank}H\ge n_7-3,\qquad n_7\le8.
\]

This argument uses the coherent orientation forced by an occupied $212$ type. It is not asserted for arbitrary six-direction support.

### Consequence of type \(193\)

If $f=1$, its vector $X_{193}$ has squared norm $4$ and inner product $-1$ or $-4$ with every type-$31$ root. The latter value violates Cauchy–Schwarz, so all these inner products are $-1$. If the root graph has $n$ vertices and $a$ edges, then

\[
n^2\le4\left\|\sum r_i\right\|^2=8(n-a).
\]

In particular $n_{31}\le8$. At $n_{31}=8$ the graph is edgeless, and

\[
X_{193}=-\frac12\sum r_i,\qquad
X_7=\frac12\sum r_i,\qquad X_{82}=X_{193}.
\]

At $n_{31}=7$ the same inequality also makes the graph edgeless. The projections of $X_{193},X_{82}$ onto its span are $-\frac12\sum r_i$, with squared norm $7/2$; each remaining residual has squared norm $1/2$.

If $s\ge1$ and $f=1$, then $e\le3$. Indeed let $w=z_{193}$, of norm one. Since $C_{73,193}=2$ and the other known cross-projectors vanish, every type-$73$ vector $z$ has $z\cdot w=-1$. The vectors $u=z+w$ have squared norm two and are orthogonal to $w$. Within one coherent $G$ direction their mutual inner product is forced to be $-2$; between different directions it is forced to be $-1$. A same-direction antipodal pair excludes every other direction. Otherwise there is at most one vector per direction. This proves the bound.

## Closed \(s=3\) subcase

For $s=3$, one has $p=j=h=0$ and

\[
n_1=15+e+3f,\quad n_5=15+e+2f,\quad
n_7=15-2e-3f,\quad n_{31}=11-e-3f.
\]

The following subcases are excluded.

* $f=0,e=0$: there are eleven type-$31$ roots and at least one type-$7$ vector, contrary to $n_{31}\le10$.
* $f=0,e=1$: there are ten roots, so all $X_7$ are identical; $n_7=13>8$.
* $f=0,e=2$: there are nine roots, so all $X_7$ are identical; $n_7=11>8$.
* $f=0,e=3$, except for the two nonfixed eight-vertex root graphs displayed above: in every other graph all $X_7$ are identical and $n_7=9>8$.
* $f=1,e=0$: there are eight roots. The preceding type-$193$ argument fixes every $X_7$, but $n_7=12>8$.

The last exclusion also has a direct rank witness. Let $t_i$ be the number of type-$73$ vectors in direction $-r_i$. The two quadratic coefficient equations give

\[
n_{7,i}=t_i+5-e-f,\qquad n_{1,i}=5+e+f-2t_i.
\]

When $f=1,e=0$, there are four type-$7$ vectors in each direction. Each corresponding $H$ block is $4I-J$, of rank three and with zero vector sum. All cross-block entries are nonpositive; zero sums force every cross-block entry to vanish. Three orthogonal three-dimensional subspaces would require $\operatorname{rank}H\ge9>5$.

The remaining $s=3$ possibilities have not been excluded. The proved bounds restrict $f=1$ to $e=1,2,3$. For $f=0$, $e=3$ still allows the two stated root-graph exceptions, and larger $e$ remain open here.

## Closed \(s=2,j=2,f=1\) subcase

For $s=2$, the root bounds also give useful preliminary restrictions. When $f=0$, all cases with $n_{31}\ge9$ are excluded. If $j=0$, the three type-$82$ vectors would have identical $X_{82}$ and the same $G$ vector, forcing a norm-$2$ $H$ block with off-diagonal entries $-2$, which has size at most two. If $j=1$, the two type-$82$ vectors are $H$-antipodal, while the type-$91$ vector has inner product $1/3$ with both. If $j=2$ and $j+e\le3$, the identical-$X_7$ bound gives $n_7\ge11>8$. Thus an $s=2,f=0$ survivor must have $j+e\ge4$.

For $s=2,f=1$, the count and root bounds require $j+e\ge2$. The case $j+e=0$ violates $n_{31}\le8$. At $j+e=1$ there are eight orthogonal roots: $(j,e)=(0,1)$ has three identical-$X_{82}$ vectors and fails the same norm-$2$ bound, while $(1,0)$ has an antipodal pair seen with inner product $1/3$ by the single type-$91$ vector. Also $e\le3$ as proved above.

We now exclude **every** case with $s=2,j=2,f=1$. The two type-$91$ vectors, denoted $x_1,x_2$ in the $H$ space, satisfy

\[
\operatorname{Gram}(x_1,x_2)=
\begin{pmatrix}2&-1\\-1&2\end{pmatrix},\qquad
u=x_1+x_2,\quad u^2=2.
\]

The type-$193$ vector $w$ satisfies $w\cdot x_i=-2/3$ and $w^2=1$. Write

\[
w=-\frac23u+\frac13n,\qquad n^2=1,\quad n\perp x_1,x_2.
\]

For any $H$ vector $z$, set $b_i=z\cdot x_i$ and $q_z=z\cdot n$. Its projection energy obeys

\[
\frac23(b_1^2+b_1b_2+b_2^2)+q_z^2\le z^2.
\tag{P}
\]

### Restriction on type \(73\)

A type-$73$ vector in $G$ direction $-r_1$ has $(b_1,b_2)=(-1,0)$; the alternative second entry $-2$ already violates the $A_2$ projection bound. Its projection has squared norm $2/3$ and inner product $2/3$ with the projection of $w$. Its required total inner product with $w$ is $-1$, which the residual norms cannot supply. Direction $-r_2$ is identical.

For direction $-r_3$, the entries $b_i$ are initially $\pm1$. Condition (P) together with $z\cdot w=-1$ permits only $(b_1,b_2)=(1,1)$ and forces

\[
z=u+n.
\]

Every type-$73$ vector would therefore be identical and have the same $G$ direction; two such vectors contradict their Seidel pair equation. Thus $e\le1$.

### The case \(e=1\)

The counts are

\[
n_5=20,\quad n_7=8,\quad n_{82}=n_{73}=n_{193}=1.
\]

Put $t=z_{73}=u+n$. For any vector $z$, one has $q_z=z\cdot t-b_1-b_2$. The finite possibilities in the Seidel pair equations, checked with (P), give:

| Type | Necessary coordinate on \(n\) |
| --- | ---: |
| 5 | \(1/3\) |
| 82 | \(-2/3\) |
| 193 | \(1/3\) |
| 73 | \(1\) |
| 7 in direction \(r_1\) or \(r_2\) | \(-1/3\) |
| 7 in direction \(r_3\) | \(-1/3\) or \(5/3\) |

Here are the small checks behind the table. A type-$5$ vector has $b_i\in\{4/3,-2/3\}$, $z^2=1$, and $z\cdot t\in\{\pm1\}$. The pair $(4/3,4/3)$ is impossible; every other surviving pair has projection energy $8/9$, and only $q_z=1/3$ remains. A type-$82$ vector has $b_1=b_2=1/3$, $z^2=2$, and $z\cdot t\in\{0,-2\}$, forcing $q_z=-2/3$. For type $7$ in direction $r_1$, the possible pairs are

\[
(b_1,b_2)\in
\{(5/3,2/3),(5/3,-4/3),(-1/3,2/3),(-1/3,-4/3)\},
\]

and $z\cdot t\in\{0,-2\}$; (P) leaves only $q_z=-1/3$. Direction $r_2$ interchanges the entries. In direction $r_3$, (P) forces $b_1=b_2=-1/3$ and $z\cdot t\in\{\pm1\}$, giving the two displayed values.

The slope coefficient of the quadratic orthogonality equation in the $H$ space is

\[
Z_5+Z_7+Z_{73}+2Z_{82}+Z_{193}=0,
\]

where $Z_i$ is the sum of the actual $H$ vectors of type $i$. Pairing with $n$ forces

\[
\sum_{\text{type }7}q_z=-20/3,
\]

whereas eight entries each at least $-1/3$ give a lower bound $-8/3$. This excludes $e=1$.

### The case \(e=0\)

Now

\[
n_5=19,\quad n_7=10,\quad n_{31}=7,\quad n_{82}=n_{193}=1.
\]

The seven type-$31$ roots are orthogonal. The $X_{82}$ and $X_{193}$ projections onto their span agree, have squared norm $7/2$, and their residuals have squared norm $1/2$. Hence

\[
F_{82,193}\in[2/3,8/9].
\]

Since $C_{82,193}=1/9$, the Seidel value $-1$ violates Cauchy–Schwarz in $H$, and the value $+1$ gives $H_{82,193}\ge0$.

On the other hand, the type-$82$ $H$ vector has projection $u/3$ onto $\operatorname{span}(x_1,x_2)$, of squared norm $2/9$, and residual length $4/3$. The projection of $w=z_{193}$ is $-2u/3$, with residual length $1/3$. Thus

\[
H_{82,193}\le-\frac49+\frac43\frac13=0.
\]

Equality is forced. It implies $X_{82}=X_{193}$, and, after fixing the sign of the unit vector $n$,

\[
z_{82}=\frac13u+\frac43n,\qquad
z_{193}=-\frac23u+\frac13n.
\]

The difference

\[
t=z_{82}-z_{193}=u+n
\]

is a **virtual** norm-$3$ vector. No additional deletion coordinate is asserted.

Because $X_{82}=X_{193}$, subtraction of their Seidel pair equations gives the following permitted inner products with $t$:

\[
\begin{array}{c|c}
\text{type of }z&z\cdot t\\\hline
5&-3,-1,1\\
7\text{ in direction }r_1\text{ or }r_2&-2,0,2\\
7\text{ in direction }r_3&-1,1,3.
\end{array}
\]

Using $q_z=z\cdot t-b_1-b_2$ in (P), every type-$5$ vector again has $q_z=1/3$. For type $7$ the possible $b$ pairs are exactly those in the previous subcase. In directions $r_1,r_2$, their projection energies are respectively $26/9,14/9,2/9,14/9$; in direction $r_3$ only $(-1/3,-1/3)$ survives, with energy $2/9$. The displayed integer inner-product sets therefore give only

\[
q_z\in\{-1/3,5/3\}.
\]

The same slope equation, now with no type $73$, forces

\[
\sum_{\text{type }7}q_z
=-\frac{19}{3}-2\frac43-\frac13=-\frac{28}{3},
\]

contrary to the lower bound $-10/3$. This excludes $e=0$ and completes the whole $s=2,j=2,f=1$ subcase.

## Boundary

The proven chain is

\[
\text{the sole frozen source-16 leaf}
\Longrightarrow G=84E_9\text{ integral}
\Longrightarrow \delta=3,\ L=2A_2
\Longrightarrow \text{the count and partial Seidel restrictions above}.
\]

The parent spectrum remains open. In particular:

* The branches $s=0$ and $s=1$ have not been excluded.
* For $s=2$, the restrictions $p=0$, $j\le2$, the stated root/count bounds, and the complete $j=2,f=1$ exclusion hold. Other subcases remain open.
* For $s=3,f=0$, $e=0,1,2$ are excluded; at $e=3$ only the two nonfixed eight-vertex root graphs remain, and larger $e$ have not been excluded.
* For $s=3,f=1$, only $e=1,2,3$ remain after the proved $e\le3$ and $e=0$ exclusion.

The early count witness and the surviving $G$-only models must not be promoted to realizations. For example, before the $31$-root obstruction is applied, the counts $n_1=n_5=n_7=15$, $n_{31}=11$, $n_{212}=3$ admit the integral $9$-projector tight-frame and quadratic-orthogonality model: take the three $212$ vectors to be $2r_i$, five type-$1$ vectors equal to $-r_i$ in each direction, and five type-$7$ vectors equal to $r_i$ in each direction. This demonstrates why those two projector conditions alone do not close the parent; the additional $11$- and $13$-projector Seidel coupling is essential.

No numerical completeness claim, new parent exclusion, or replay of an older production run is attached to this note. Its independent audit checks the exact hand arguments and the stated open boundary.
