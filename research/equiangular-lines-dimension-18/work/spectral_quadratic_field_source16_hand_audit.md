# Source 16 hand audit

## Status

**PASS for the stated partial reduction and its open boundary.** This independent hand audit checks the complete companion document [spectral_quadratic_field_source16_hand.md](spectral_quadratic_field_source16_hand.md), with SHA-256 `ebcfa589319826c8515248f5235007e40a9146bc02b22eff74d543d8b1ee04dd`. The entire document was reviewed, including its frozen scope, all fifteen count and projector columns, coefficient certificates, binary-lattice coverage, root-graph restrictions, and the two projection arguments closing $s=2,j=2,f=1$.

**Source 16 is not closed.** The reduction leaves cases in the integral lattice $2A_2$. Neither the discriminant reduction nor the subsequent local exclusions is a certificate rejecting the entire parent spectrum.

No mathematical program was run for this audit. The pair tables, coefficient identities, projection inequalities, and parity arguments were checked by hand. Static file reading and SHA-256 checks bind the frozen inputs; they do not constitute a mathematical verification run. Only this new audit document is written by the auditor.

## Input

The following SHA-256 values were independently checked against the existing files.

| File relative to `work/` | SHA-256 |
| --- | --- |
| `spectral_quadratic_field_frame.py` | `d6d6d8c717d4277b404b7ea5c76403595bc680f0c5627d16e1e11aa073181d01` |
| `spectral_quadratic_field_frame.json` | `a4ebd099284b8c711ff8c1a39360dfb738f5ee9f4a5a41b366cd9968469f61c0` |
| `spectral_quadratic_field_profile.py` | `776cb4c6daa9b6bf7f3a59c773d1fb360b612b8ce210045bb82ea684079a6554` |
| `spectral_quadratic_field_profile.json` | `8b9d54ec4ce517de4e17906bd9e2e545db8510792d2c68fc6da64ed094743ce4` |
| `spectral_quadratic_field_audit.py` | `a09c9285bfe5e4c80c3b2a9b265361a144e18eaed133ca7308304391f47a78ca` |
| `spectral_quadratic_field_audit.json` | `9f4465bbdd6f21a3b14cc1ca485846180f8d5aebbb49e8ecd79f6cf6d2ef4158` |
| `spectral_low_rank_projection_screen_record/source-16.json` | `43a7b060ca0c16ef4a18aa51103ba0e34ba951fb9f9a60043c4c90abb449d507` |
| `spectral_deletion_resume_record/25d87a1bdb010844a8e3787776f209d12d02524807057b5ef1f28acee23401d5.json` | `62c5231fd5661479b88ea4899848879a171beab02cd84db7d379ec3c7ed5cd05` |

The inherited scope is source 16, branch 0, support case 2, joint class 5, retained leaf 0. Its ordered type set is

\[
I=(1,5,7,10,25,31,35,73,82,91,100,130,147,193,212).
\]

The earlier support-case-1 joint class 4 was rejected. The other leaf in support case 2, with types 71 and 151, was infeasible. Its frozen seven-row multiplier $(23,0,0,2,-1,-2,-2)$ was also checked by hand: it evaluates to zero on both leaf columns and to $-776$ on the target. The present hand argument concerns the retained 15-type leaf only; it does not silently replace those inherited scope checks.

The spectrum is

\[
\chi_S(x)=(x+5)^{41}(x-9)^2(x-11)^9(x-13)^5q(x),
\qquad q(x)=x^2-23x+114.
\]

## Count row

**PASS.** In the order $I$, the seven original rows are $N,2N,-6N,A,B,C,R$, with targets $59,118,-354,-664,157,324,0$. Here $N$ is the all-ones row and

\[
\begin{aligned}
A&=(-12,-12,-11,-11,-11,-11,-10,-9,-9,-9,-9,-8,-8,-6,-6),\\
B&=(2,3,0,1,4,5,0,0,2,4,5,4,7,3,9),\\
C&=(5,8,2,0,5,9,0,0,2,0,2,2,0,2,0),\\
R&=(4,-18,2,-3,3,36,-27,54,-64,36,-41,81,-6,138,-72).
\end{aligned}
\]

The companion document calls the original row $A$ by the name $D$. For hand calculations here, the local symbol $D$ instead means the deficit $A+12N$, of target 44:

\[
D=(0,0,1,1,1,1,2,3,3,3,3,4,4,6,6).
\]

Thus the five independent target equations are $Nn=59,Dn=44,Bn=157,Cn=324,Rn=0$. The row $D$ is a count deficit; it is distinct from half the diagonal of $G$ below.

The nonnegative identity

\[
n_{10}+n_{25}+n_{35}+2n_{82}+2n_{91}+3n_{100}
+n_{130}+4n_{147}+6n_{212}=18
\tag{1}
\]

has multiplier

\[
\frac1{73}(126,0,0,8,32,-18,-1)
\]

against the original seven rows. Equivalently it is $(30N+8D+32B-18C-R)/73$. All fifteen coefficients were checked. In particular $n_{147}\le4$ and $n_{212}\le3$ already follow from the count equations.

The exact identity

\[
\begin{aligned}
6n_{31}-2n_1-4n_{10}+8n_{73}+3n_{82}+3n_{91}+n_{100}
+12n_{130}+2n_{147}+24n_{193}+5n_{212}=51
\end{aligned}
\tag{2}
\]

has original-row multiplier

\[
\frac1{146}(6199,0,0,601,-151,199,7).
\]

Consequently $n_{82}+n_{91}+n_{100}+n_{212}$ is odd. Also $-11N-A$ gives

\[
n_1+n_5-n_{35}-2(n_{73}+n_{82}+n_{91}+n_{100})
-3(n_{130}+n_{147})-5(n_{193}+n_{212})=15.
\]

Together these imply $n_1+n_5\ge17+3n_{212}$. These are necessary count conditions, not parent-exclusion certificates.

For example, the count vector

\[
n_5=17,\quad n_7=17,\quad n_{25}=16,\quad n_{31}=8,\quad n_{82}=1
\]

with all other counts zero satisfies the rows. The later geometry excludes it. After imposing $n_{25}=n_{35}=n_{130}=n_{91}=0$, the vector

\[
n_1=31,\quad n_5=4,\quad n_7=1,\quad n_{31}=13,\quad n_{73}=1,\quad n_{82}=9
\tag{3}
\]

also satisfies all seven rows and the later bound $n_{31}\le13$. Its existence records the limitation of count-only reasoning; it is not a surviving geometric configuration.

## Integral projector

**PASS, including repeated odd eigenvalues.** Modulo 2, an order-59 integral Seidel matrix satisfies

\[
\overline S=J-I,\qquad J^2=J.
\]

The polynomial $q$ has simple roots 0 and 1 modulo 2, hence roots $r_e,r_o\in\mathbb Z_2$, respectively even and odd. The even root occurs once in the spectrum. Put $h(x)=\chi_S(x)/(x-r_e)$. Its coefficients are 2-adic integers and $h(r_e)$ is a unit. Cayley–Hamilton gives

\[
E_e=\frac{h(S)}{h(r_e)}\in M_{59}(\mathbb Z_2),
\qquad E_e^2=E_e,\qquad (S-r_eI)E_e=0.
\]

Indeed $h(x)(h(x)-h(r_e))$ is divisible by $(x-r_e)h(x)$. This proof handles repeated odd eigenvalues without an assumption that they are simple. Since $\overline h=(x-1)^{58}$, one obtains $\overline E_e=J$. Thus $P=I-E_e$ satisfies $SP\equiv P\pmod2$.

For each odd $a\in\{-5,11,13,r_o\}$, the matrix $(S-aI)P$ is divisible by 2. The factors commute and $P^4=P$, so their product is divisible by 16. The remaining factor $S-r_eI$ annihilates $E_e$. Therefore

\[
p_9(S)\in16M_{59}(\mathbb Z_2),
\qquad p_9(x)=(x+5)(x-11)(x-13)q(x)\in\mathbb Z[x].
\]

As $p_9(S)$ is an ordinary integer matrix, its entries are divisible by 16 in $\mathbb Z$. Since $p_9(9)=-1344$,

\[
G=-p_9(S)/16=84E_9\in M_{59}(\mathbb Z),
\qquad G\succeq0,\quad \operatorname{rank}G=2,\quad G^2=84G.
\tag{4}
\]

The diagonal is $2d_i$, with

\[
d=(2,0,2,5,3,0,3,2,2,6,5,3,8,0,8).
\]

Hence the permitted nonzero Gram norms are $4,6,10,12,16$, and $\sum_i d_i n_i=84$.

## Quadratic coordinate

**PASS with coefficient separation in a rational matrix first.** The generator is the abstract residue class in

\[
K=\mathbb Q[\theta]/(\theta^2-23\theta+114).
\]

Its two real embeddings send $\theta$ to $(23\pm\sqrt{73})/2$. A common rational sign switch acts on both embeddings. If $\beta=a+b\theta$, the equation $G\beta=0$, with rational $G$, first gives $Ga=Gb=0$. For a real Gram factor $G=V^{\mathsf T}V$, equality of kernels then gives $Va=Vb=0$. Directly separating $1,\theta$ in an equation whose coefficients are arbitrary real vectors would not justify this step.

The polynomial and projector normalization in the companion document were independently checked by multiplication. With

\[
L_0(x)=(x+5)(x-9)(x-11)(x-13)
=x^4-28x^3+194x^2+508x-6435,
\]

the minimal polynomial is $m=L_0q$, with the expanded coefficients displayed in the companion document. For $h_i(x)=32Q_i((x-11)/2)$,

\[
m'(9)=-1344,\quad m'(11)=1152,\quad m'(13)=-2304.
\]

Writing $A_i,B_i,C_i$ for the last three ordinary coefficients in the count table gives

\[
d_i=-7-A_i+B_i-C_i,\quad
16(E_{11})_{ii}=\frac49 C_i,\quad
18(E_{13})_{ii}=\frac{3-A_i-B_i-C_i}{4}.
\]

These formulas check all fifteen projector diagonals. All fifteen displayed $\beta_i$ also satisfy $4N_{K/\mathbb Q}(\beta_i)=R_i$, using $N(a+b\theta)=a^2+23ab+114b^2$.

The weighted quadratic Gram form is

\[
C^{(q)}_{ij}=\frac{a_i a_j+14(a_i b_j+b_i a_j)+208b_i b_j}{9}.
\tag{5}
\]

Equivalently it is $\operatorname{Tr}_{K/\mathbb Q}(w(\theta)(\theta+5)\beta_i\beta_j)$, where $w=(-9+23\theta)/83439$. The normalization was checked in $K$ by

\[
h_1(\theta)=7\theta-43,\qquad
m'(\theta)=1389\theta-6009,\qquad
w(\theta)m'(\theta)=h_1(\theta).
\]

The three unweighted trace moments are $7/1143,92/1143,1318/1143$, and multiplication by $\theta+5$ gives the weighted moments $1/9,14/9,208/9$. Thus the trace form is exactly (5). Each of the fifteen weighted diagonals in the companion table was checked by the equivalent expression $((a_i+14b_i)^2+12b_i^2)/9$.

For the eventual $2A_2$ support, the required data are as follows. Write $F=16E_{11}$, $H=18E_{13}$.

| Type | $a_i$ | $b_i$ | $G_{ii}$ | $F_{ii}$ | $H_{ii}$ |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 0 | 4 | $20/9$ | 2 |
| 5 | 6 | $-1/2$ | 0 | $32/9$ | 1 |
| 7 | 8 | $-1/2$ | 4 | $8/9$ | 3 |
| 31 | 3 | 0 | 0 | 4 | 0 |
| 73 | 10 | $-1/2$ | 4 | 0 | 3 |
| 82 | 13 | $-1$ | 4 | $8/9$ | 2 |
| 91 | 3 | 0 | 12 | 0 | 2 |
| 147 | $-4$ | $1/2$ | 16 | 0 | 1 |
| 193 | 12 | $-1/2$ | 0 | $8/9$ | 1 |
| 212 | $-11$ | 1 | 16 | 0 | 0 |

The off-diagonal Seidel equation is

\[
S_{ij}=C^{(q)}_{ij}+G_{ij}/6+F_{ij}+H_{ij}\in\{-1,1\}.
\tag{6}
\]

Zero diagonal in a positive semidefinite projector also means a zero row, a fact used throughout the local arguments.

The earlier witness involving types 7, 25 and a single 82 is excluded by the independently checked relation $5U_7+7U_{82}=0$. Here $\beta_7=8-\theta/2$, $\beta_{25}=-3/2+\theta/4$, and $\beta_{82}=13-\theta$. The single 82 has Gram norm 4, so its inner product with the integer sum $U_7$ would be $-28/5$. This excludes that witness only.

## Binary lattice

**PASS.** Choose two independent Gram vectors. The inverse of their integral Gram matrix expresses every other vector in coordinates with a common rational denominator. The group $L$ generated by the vectors is therefore a discrete rank-two lattice. It is integral, and all its norms are even: generator norms are even and cross terms in an integral combination occur with coefficient 2.

For a $\mathbb Z$-basis of $L$, write its even integral positive Gram matrix as $B_L$ and the generator-coordinate matrix as $Z$. Then

\[
G=Z^{\mathsf T}B_LZ,
\qquad B_LZZ^{\mathsf T}=84I,
\qquad \det B_L\mid84^2=7056.
\tag{7}
\]

The middle identity follows from $G^2=84G$ and the rank-two property of $Z$. If $\delta$ is the squarefree part of $\det B_L$, then

\[
\delta\in\{1,2,3,6,7,14,21,42\},
\quad
G_{ii}G_{jj}-G_{ij}^2=\delta t_{ij}^2
\quad(t_{ij}\in\mathbb Z).
\tag{8}
\]

For independent vectors the right side is positive. Dependence must also be checked when using a pair table; it requires the product of the two norms to be an integer square.

## Even discriminant

**PASS; all four even squareclasses are excluded at once.** Let $N_r$ denote the number of vectors of Gram norm $r$. The odd entries of the count row $B$ occur precisely in the groups $N_0,N_{10},N_{16}$. Since $Bn=157$ and the total count is 59,

\[
T=N_4+N_6+N_{12}\equiv0\pmod2.
\]

Subtract $2T$ from

\[
2N_4+3N_6+5N_{10}+6N_{12}+8N_{16}=84.
\]

This gives $N_6+N_{10}\equiv0\pmod4$.

If $\delta$ is even, evenness of $B_L$ forces its off-diagonal entry to be even, so $B_L=2C_L$. The valuation $v_2(\det B_L)$ is odd, at least 2 and at most 4, hence exactly 3. Write

\[
C_L=\begin{pmatrix}a&b\\b&c\end{pmatrix},
\quad\det C_L=2d\ (d\text{ odd}),
\quad\varepsilon=(a\bmod2,c\bmod2)\in\{(1,0),(0,1),(1,1)\}.
\]

For $\varepsilon=(1,0)$, one has $b$ even and $c\equiv2\pmod4$; the transposed case is the same. For $(1,1)$, all $a,b,c$ are odd, $ac\equiv3\pmod4$, and $a+c-2b\equiv2\pmod4$. Thus in all cases

\[
\varepsilon^{\mathsf T}\operatorname{adj}(C_L)\varepsilon\equiv2\pmod4.
\]

By (7), $M=ZZ^{\mathsf T}=21\operatorname{adj}(C_L)/d$ is integral. Reduction modulo 4 legitimately uses the inverse of odd $d$. Therefore $\varepsilon^{\mathsf T}M\varepsilon\equiv2\pmod4$. But $d_i=z_i^{\mathsf T}C_Lz_i\equiv\varepsilon\cdot z_i\pmod2$, and a square is 1 modulo 4 exactly when its argument is odd. Consequently

\[
N_6+N_{10}\equiv\sum_i(\varepsilon\cdot z_i)^2
=\varepsilon^{\mathsf T}M\varepsilon\equiv2\pmod4,
\]

a contradiction.

## Discriminant 21

**PASS.** Checking $ab-j^2=21t^2>0$ for the permitted norms gives only

\[
(a,b,|j|)=(10,10,4),\qquad(10,12,6).
\]

Every nonzero generator in a rank-two configuration has an independent generator as partner. Thus only norms 10 and 12 can occur. Their count is at most 16 by $\sum d_i n_i=84$, so $N_0\ge43$.

Type 193 has $C^{(q)}_{193,193}=28/9$, $G_{193,193}=0$, and residual diagonal $F_{193,193}+H_{193,193}=17/9$. Two such types would give $S_{ij}\ge28/9-17/9=11/9>1$. Hence $f=n_{193}\le1$. Since the zero-norm types are 5, 31 and 193, their count-row-$C$ contribution is at least $8N_0-6f\ge338>324$. The weaker bound 336 also suffices.

## Support with norms 6 and 12

**PASS, independent of the discriminant.** Suppose these are the only nonzero norms. Put $j=n_{91}$, $a=n_{25}$, $k=n_{130}$, $e=n_{31}$, $f=n_{193}$. Trace and total count give $N_6=28-2j$, $N_0=31+j$. Rows $B,D$ then give

\[
2e+4a+4k+7j=64,
\qquad e-a+2k+6f-j=-12.
\]

Adding the first equation to four times the second yields

\[
6e+12k+24f+3j=16,
\]

which is impossible modulo 3. This includes either norm being absent; no missing single-norm subcase remains.

## Discriminant 7

**PASS.** The pair table separates the nonzero support into $\{4,16\}$ or $\{6,12\}$; norm 10 has no independent partner. Cross-group dependence is also impossible. The latter support was just excluded.

For $\{4,16\}$, trace rules out norm 16 alone, so a norm-4 anchor exists. An independent pair involving it has determinant 7, 28 or 63. Index-square division gives precisely $\det L\in\{7,28,63\}$.

For determinant 7, the norm-4 anchor is primitive in the even lattice. Extend it to a basis, reduce the off-diagonal entry modulo 4, and obtain the equivalent form

\[
B_7=\begin{pmatrix}4&3\\3&4\end{pmatrix}.
\]

The norm-4 vectors are $\pm u,\pm v$; the norm-16 vectors are

\[
\pm2u,\quad\pm2v,\quad\pm(3u-2v),\quad\pm(-2u+3v).
\]

These follow exhaustively from $7(a+b)^2+(a-b)^2=2\|au+bv\|^2$. The covariance is

\[
84B_7^{-1}=\begin{pmatrix}48&-36\\-36&48\end{pmatrix}.
\]

Each mixed norm-16 line contributes $-6$ to its off-diagonal entry, so there must be six such vectors. However (1) gives $n_{147}\le4$. Two type-212 vectors have, by (6), $G_{ij}=6S_{ij}-14\in\{-8,-20\}$; positive semidefiniteness excludes $-20$. Their minor is $256-64=192=3\cdot8^2$, incompatible with $\delta=7$. Thus $n_{212}\le1$, and $N_{16}\le5$, a contradiction.

For determinant 28, a norm-4/norm-16 pair gives

\[
B_{28}=\begin{pmatrix}4&2\\2&8\end{pmatrix},
\qquad84B_{28}^{-1}=\begin{pmatrix}24&-6\\-6&12\end{pmatrix}.
\]

The norm-4 vectors are $\pm(1,0)$; norm 16 has vectors $\pm(2,0),\pm(1,1),\pm(-2,1)$. The covariance forces six vectors on each mixed line, after which its first diagonal would require $N_4+4N_{16,\mathrm{axis}}=-6$.

For determinant 63 the form is $\left(\begin{smallmatrix}4&1\\1&16\end{smallmatrix}\right)$. Its allowed vectors lie on only two nonorthogonal lines and cannot be tight. More directly, $84B^{-1}=(4/3)\left(\begin{smallmatrix}16&-1\\-1&4\end{smallmatrix}\right)$ is not integral, contradicting (7).

## Discriminant 1

**PASS, including the case with no actual norm-4 vector.** The pair table separates $\{4,10,16\}$ from $\{6,12\}$. For example, every cross-group product has 3-adic valuation one, whereas an integer sum of two squares cannot have that valuation. The $\{6,12\}$ support is already excluded.

With an actual norm-4 anchor, rotate it to $(2,0)$. A pair minor is an integer square, so every other vector has coordinates $(j/2,t/2)$ with $j^2+t^2=4r$. Modulo 4 both $j,t$ are even. If there is no actual norm 4, trace rules out norm 10 alone, so rotate an actual norm-16 anchor to $(4,0)$. Now $j^2+t^2=16r$; applying the sum-of-two-squares congruence modulo 4 twice makes both $j,t$ divisible by 4. Thus the coordinates are integral in this case too. The complete patterns are

\[
\begin{array}{c|c}
r&\text{vector}\\ \hline
4&(\pm2,0),(0,\pm2)\\
10&(\pm1,\pm3),(\pm3,\pm1)\\
16&(\pm4,0),(0,\pm4).
\end{array}
\]

Here $n_{25}=n_{35}=n_{130}=n_{91}=0$. One exact count certificate gives

\[
n_{10}-3n_{100}=8(n_{31}+n_{73}+n_{147}+3n_{193}+n_{212}-14).
\tag{9}
\]

Its multiplier against $(N,D,B,C,R)$ is $(253,-171,-27,-35,-6)/73$, with target $-112$ before rearrangement. On all fifteen columns the extra coefficients are $-3n_{25}+n_{35}-8n_{91}-15n_{130}$, which vanish here. Consequently $k=(n_{10}+n_{100})/4$ is an integer and $k\equiv n_{100}\pmod2$.

The required beta coefficients, besides those in the table, are $\beta_{10}=7/2-\theta/4$ and $\beta_{100}=-17/2+3\theta/4$. The constant equation divided by 2 and the slope equation, after scaling $\beta$ by 4, are

\[
\begin{aligned}
&2U_1+16U_7+7U_{10}+20U_{73}+26U_{82}-17U_{100}-8U_{147}-22U_{212}=0,\\
&-2U_7-U_{10}-2U_{73}-4U_{82}+3U_{100}+2U_{147}+4U_{212}=0.
\end{aligned}
\]

Add seven times the second to the first and divide by 2. This gives

\[
U_1+U_7+3U_{73}-U_{82}+2U_{100}+3U_{147}+3U_{212}=0.
\tag{10}
\]

Divide once more by 2 and reduce modulo 2. This is integral because norm-4 coordinates are even and norm-16 coordinates are multiples of 4. If $N_x$ counts norm-4 vectors on the first axis, the first coordinate gives $N_x\equiv n_{100}\pmod2$. Tightness modulo 8 gives

\[
4N_x+4k\equiv84\equiv4\pmod8,
\]

so $n_{100}\equiv k+1\pmod2$, contradicting (9).

## Discriminant 3 coverage

**PASS; no omitted branch without a norm-4 anchor.** With an actual norm 4, the independent pair minors are 12 for $(4,4)$, 12 or 48 for $(4,12)$, and 48 for $(4,16)$. Norms 6 and 10 cannot pair with norm 4, even dependently. Thus the lattice determinant is 3, 12 or 48 by square indices.

The norm-4 anchor is primitive. Write a basis Gram matrix as $\left(\begin{smallmatrix}4&b\\b&2c\end{smallmatrix}\right)$ and reduce $b$ modulo 4. Determinant 3 would give $b^2\equiv5\pmod8$, impossible. Determinant 12 forces $b=\pm2,c=2$, giving $2A_2$. Determinant 48 forces $b=0,c=6$, giving $\operatorname{diag}(4,12)$. No general binary-form classification is needed.

Without norm 4, the complete independent-pair table is

\[
\begin{array}{c|c}
(a,b)&|j|\\ \hline
(6,6)&3\\
(10,10)&5\\
(12,12)&6\\
(12,16)&0,12\\
(16,16)&8.
\end{array}
\]

All other distinct-norm pairs are impossible, including dependence. This leaves only norm 6, only norm 10, or support in $\{12,16\}$. Norm 6 alone has 28 vectors on at most the three lines $u,v,u-v$, with Gram matrix $\left(\begin{smallmatrix}6&3\\3&6\end{smallmatrix}\right)$. Tightness requires $28/3$ on each line. Norm 10 alone fails the trace equation. In the last support, every possible type $5,31,193,91,147,212$ has count-row-$B$ coefficient at least 3, so $Bn\ge177>157$.

## Rectangular form

**PASS.** In $\operatorname{diag}(4,12)$, norm 4 consists of $\pm u$, norm 12 of $\pm w$, and norm 16 of $\pm2u$ or $\pm u\pm w$. Let $A_0$ count the horizontal norm-16 vectors and $B_0$ the diagonal ones. Tightness gives

\[
N_4+4A_0+B_0=21,\qquad N_{12}+B_0=7.
\]

Identity (1) becomes

\[
n_{82}+2A_0+B_0+n_{212}=2,
\]

so $B_0\le2$. Let $U_{147},U_{212}$ be the signed vertical sums of the two diagonal types and $Z_{91}$ that of type 91. The beta equations give

\[
U_{147}+2U_{212}=0,
\qquad 3Z_{91}-4U_{147}-11U_{212}=0.
\]

A nonzero $U_{212}$ would require at least one diagonal 212 and at least two diagonal 147 vectors, contradicting $B_0\le2$. Hence both $U$'s and $Z_{91}$ vanish. Both diagonal-type counts are even, so $B_0$ is even; also $N_{12}$ is even. This contradicts $N_{12}+B_0=7$.

The only lattice left by the discriminant reduction is therefore $2A_2$. This is a reduction of source 16, not its closure.

## Remaining count family

**PASS.** In $2A_2$, norms 6 and 10 are absent, so $n_{25}=n_{35}=n_{130}=n_{10}=n_{100}=0$. Put

\[
e=n_{73},\quad j=n_{91},\quad p=n_{147},\quad f=n_{193},\quad s=n_{212}.
\]

The complete count solution is

\[
\begin{aligned}
n_{82}&=9-j-2p-3s,\\
n_1&=30-3j-5p-5s+e+3f,\\
n_5&=3+3j+4p+4s+e+2f,\\
n_7&=3+j+3p+4s-2e-3f,\\
n_{31}&=14-j-p-s-e-3f.
\end{aligned}
\tag{11}
\]

Substitution checks the five independent rows. Conversely, (1) fixes $n_{82}$; $N,D$ fix $n_1+n_5$ and $n_7+n_{31}$; and the remaining two equations for $n_5,n_{31}$ have coefficient determinant $-8$. Thus this is a complete parametrization of the count equations on this support, subject to nonnegativity and the further geometric restrictions.

Let $r_1+r_2+r_3=0$, $r_i^2=4$, $r_i\cdot r_j=-2$. The norm-4 vectors are the six roots, norm 12 consists of their differences, and norm 16 consists of twice a root. Formula (6) gives the following checked restrictions.

* Type 212 vectors are distinct coherent $2r_i$, with $s\le3$.
* A type 147 vector must be opposite every type 212 vector; hence $s\ge2\Rightarrow p=0$.
* With any type 212 present, types 1 and 73 lie in $\{-r_i\}$, and type 7 in $\{r_i\}$.
* A type 82 vector is $-r_k$ different from every 212 direction.
* For $s=2$, with 212 directions $r_1,r_2$, type 82 is $-r_3$, and the only 91 states are $r_3-r_1,r_3-r_2$.

There is always a type 5 by (11). A repeated 91 state would give two antipodal $H$-vectors, while every type 5 has $H$-inner product in $\{4/3,-2/3\}$ with each. That set contains no opposite pair, a contradiction. Thus 91 states cannot repeat. In particular $s=2\Rightarrow j\le2$, and $s=3\Rightarrow j=0$.

The bounds $p\le3$ and $p=3\Rightarrow j=0$ also check: a 147 pair cannot have equal or acute $G$-directions, so at most three coherent directions occur. A 91/147 pair has $H$-inner product zero and nonpositive $G$-inner product. Three coherent 147 directions sum to zero, making a nonzero 91 vector impossible.

## Root bound

**PASS.** On type 31, the principal block $16E_{11}=4I-2A\succeq0$ has rank at most 9, where $A$ is a simple-graph adjacency matrix. Each connected component has spectral radius at most 2. A component contributing eigenvalue 2 contributes it simply by Perron–Frobenius and has at least three vertices. If $m=n_{31}$ and $k$ is the nullity, then

\[
m-9\le k\le\lfloor m/3\rfloor,
\qquad m\le13.
\]

The abstract bound is attained by four triangles and an isolated vertex. Its attainability as a graph does not establish an actual source-16 realization.

Write the 31 roots as $r_i=\sqrt8P_{11}e_i$, so their Gram matrix is $2I-A$. A type-7 vector $y=3\sqrt8P_{11}e_7$ has norm 4 and inner products in $\{1,-2\}$ with these roots. The negative roots are pairwise orthogonal: an adjacent negative pair would alone require projection norm 8. Therefore there are at most two negative roots.

With no negative root, an affine component is impossible. The nonnegative Neumann inverse

\[
(2I-A)^{-1}=\tfrac12\sum_{k\ge0}(A/2)^k
\]

shows that projection energy is at least $m/2$, hence $m\le8$.

With one negative root $r$, write $y=-r+z$, $z\perp r$, $z^2=2$. The vector $z$ has inner product zero with $r$ and its neighbors, and 1 with all nonneighbors. The nonneighbor principal graph cannot contain an affine component; its inverse-energy bound gives at most four nonneighbors. Since the degree is at most 4, $m\ge9$ forces $m=9$, degree 4 and four nonneighbors. The degree-4 component is the closed affine $D_4$ star, and equality in the inverse-energy bound forces the other four vertices to be isolated. The vector $y$ is uniquely determined.

With two negative roots $r_a,r_b$, all norm is spent: $y=-r_a-r_b$. Every other root is adjacent to exactly one of them, so $m=2+\deg(a)+\deg(b)$. If $m\ge9$, one center has degree 4 and is a closed affine $D_4$ component. The other component is a 3- or 4-leaf star. Thus the only possibilities at $m\ge9$ are

\[
\widetilde D_4+4A_1,\quad
\widetilde D_4+D_4\quad(m=9),
\qquad
\widetilde D_4+\widetilde D_4\quad(m=10).
\]

The negative centers and the resulting $y$ are fixed in each graph. No graph with $m\ge11$ admits such a vector. The same statement applies to the negative of a type-82 vector, whose root inner products are also $\{1,-2\}$.

If all type-7 $E_{11}$-vectors are identical and their $G$-orientations are coherent, their entire $H$-block has nonpositive off-diagonal entries. Within each of the at most three $G$-fibers every off-diagonal entry is strictly negative. Thus the block has at most three irreducible components. A positive semidefinite irreducible symmetric Z-matrix has nullity at most one, by applying Perron–Frobenius to $cI-H$ for large $c$. Consequently $\operatorname{rank}H\ge n_7-3$, and $n_7\le8$.

At $m=8$, the negative-root argument is also exhaustive. The graphs that can make $y$ nonunique are exactly

\[
\widetilde D_4+3A_1,
\qquad \widetilde D_4+\widetilde A_2.
\tag{12}
\]

For completeness, the fixed cases are $8A_1$, $D_4+4A_1$, $\widetilde D_4+A_3$, $D_4+D_4$, and the connected $\widetilde D_7$. In the one-negative case, degree/nonneighbor counts are $(3,4)$ or $(4,3)$; equality gives the first fixed star case or the free residual in (12). In the two-negative case the center degrees sum to 6. Degree 4 leaves $A_3$ or $\widetilde A_2$; degrees $3+3$ give two stars or a single connecting edge. The latter graph already has spectral radius 2, with weights 2 on its four-vertex spine and 1 on the four terminal leaves, so no extra edge is possible. Its centers are fixed.

## Type 193 restriction

**PASS.** If $f=1$, the vector $y_{193}=3\sqrt8P_{11}e_{193}$ has norm 4 and 31-root inner products in $\{-1,-4\}$. Cauchy–Schwarz excludes $-4$, so they are all $-1$. For $R_0=\sum r_i$,

\[
m^2\le4\|R_0\|^2=8(m-|E(A)|).
\tag{13}
\]

In particular $m\le8$. At $m=7,8$, the 31 graph is edgeless. At $m=8$, both the type-193 vector and every type-7 vector are fixed, with opposite signs.

For $s\ge1,f=1$, also $e=n_{73}\le3$. One type 212 already forces the coherent orientation needed here. Let $z_i$ be the $H$-vectors of type 73 and $w$ the unit $H$-vector of type 193. Formula (6) gives $\langle z_i,w\rangle=-1$. The vectors $u_i=z_i+w\perp w$ have squared norm 2. Two 73 vectors in the same $G$-direction have $u$-inner product $-2$; two in different directions have inner product $-1$. The more negative alternatives violate Cauchy–Schwarz. An antipodal pair in one direction forbids any other direction. Otherwise there is at most one vector in each of the three directions. Hence $e\le3$.

## Three type-212 vector

**PASS for the exclusions stated here.** With $s=3$, one has $p=j=n_{82}=0$ and

\[
n_1=15+e+3f,\quad n_5=15+e+2f,\quad
n_7=15-2e-3f,\quad n_{31}=11-e-3f.
\]

For $f=0$, the cases $e=0,1,2$ are excluded. At $e=0$, $m=11$ contradicts the root bound. At $e=1,2$, $m=10,9$, respectively, fixes every type-7 vector and contradicts $n_7\le8$. At $e=3$, $m=8,n_7=9$, so the fixed root graphs are excluded, leaving only the two exceptional graphs in (12). This last statement is a restriction, not an exclusion of $e=3$.

For $f=1,e=0$, equation (13) gives eight orthogonal 31 roots and identical type-7 $E_{11}$-vectors. The $G$- and beta equations put four type-7 vectors in each of the three root directions. A four-vector $H$-fiber has diagonal 3 and off-diagonal $-1$ or $-3$; positivity forces exactly $4I-J$, with zero vector sum and rank 3. Between fibers the entries are 0 or $-2$; their zero sums force every cross entry to be zero. Thus $H$ would have rank at least 9, contrary to rank 5. The earlier identical-vector bound also excludes this case. The remaining $f=1$ cases satisfy $1\le e\le3$; they are not all excluded here.

## Two type-212 vector

**PASS for the complete $j=2,f=1$ exclusion below.** Here $p=0$, $n_{82}=3-j$, and the two possible 91 states are $r_3-r_1,r_3-r_2$. Their $H$-vectors have norm 2; same-state pairs would be antipodal, and different-state inner product is $-1$. The nonrepetition argument above gives $j\le2$.

For reference, with $t_i$ counting type 73 in direction $-r_i$, and $j_1,j_2$ counting the two 91 states, one has $t_1+t_2+t_3=e$, $j_1+j_2=j$, and

\[
\begin{aligned}
n_{7,1}&=t_1+3+j-e-f,&n_{7,2}&=t_2+3+j-e-f,&n_{7,3}&=t_3+5-j-e-f,\\
n_{1,1}&=7+e+f-2t_1-3j_1,&n_{1,2}&=7+e+f-2t_2-3j_2,&n_{1,3}&=6+e+f-2t_3.
\end{aligned}
\]

If $f=1$, (13) excludes $j+e=0$. When $j+e=1$, the eight orthogonal 31 roots force identical type-82 $E_{11}$-vectors. Their $H$-vectors in the single $G$-direction have norm 2 and pairwise inner product $-2$, so there are at most two. This excludes $(j,e)=(0,1)$. For $(j,e)=(1,0)$, the two are antipodal, while the 91 vector has inner product $1/3$ with each, again impossible.

If $f=0$, the root argument excludes every $n_{31}\ge9$. For $j=0$, the three type-82 vectors violate the same antipodal bound. For $j=1$, the two type-82 vectors are antipodal and conflict with the 91 vector. For $j=2$ and $j+e\le3$, the count $n_7\ge11$ conflicts with identical-vector bound $n_7\le8$. Thus the surviving $s=2,f=0$ cases require $j+e\ge4$.

### Projection for $j=2,f=1$

Let $x_1,x_2$ be the two 91 $H$-vectors. They have Gram matrix $\left(\begin{smallmatrix}2&-1\\-1&2\end{smallmatrix}\right)$. Put $u=x_1+x_2$, so $u^2=2$. The unit vector $w=H_{193}$ satisfies $\langle x_i,w\rangle=-2/3$. Write

\[
w=-\tfrac23u+v,\qquad v\perp x_1,x_2,\qquad v^2=\tfrac19.
\]

The type-82 $H$-vector has inner product $1/3$ with both $x_i$.

A type-73 vector in the first $G$-direction would have inner products $(-1,0)$ with $x_1,x_2$; the alternative $(-1,-2)$ exceeds its norm 3. Its projection has norm $2/3$ and inner product $2/3$ with the projection of $w$. Requiring total inner product $-1$ with $w$ violates Cauchy–Schwarz for the residuals. The second direction is identical. In the third direction the only admissible pair is $(1,1)$, and equality in Cauchy–Schwarz forces

\[
z_{73}=u+3v.
\]

Thus all type-73 vectors would coincide, whereas a same-state pair has negative $H$-inner product. Hence $e\le1$.

### Case $e=1$

Put $n=3v$, a unit vector perpendicular to $x_1,x_2$, so $z_{73}=u+n$. For any $H$-vector $z$, set $b_i=\langle z,x_i\rangle$, $q_z=\langle z,n\rangle$. Then

\[
q_z=\langle z,z_{73}\rangle-b_1-b_2,
\qquad
\tfrac13b^{\mathsf T}\begin{pmatrix}2&1\\1&2\end{pmatrix}b+q_z^2\le z^2.
\tag{14}
\]

The permitted Seidel inner products give the following exact restrictions:

| Type | Permitted $q_z$ needed here |
| --- | --- |
| 5 | $1/3$ |
| 7, directions 1 or 2 | $-1/3$ |
| 7, direction 3 | $-1/3$ or $5/3$ |
| 73 | 1 |
| 82 | $-2/3$ |
| 193 | $1/3$ |

For type 5, the 91 inner products are in $\{4/3,-2/3\}^2$; the double $4/3$ case exceeds norm 1, and (14) forces $q_z=1/3$ in each remaining case. For type 7 in direction 1, the pairs lie in $\{5/3,-1/3\}\times\{2/3,-4/3}$, while its 73 inner product is 0 or $-2$; (14) leaves only $-1/3$. Direction 2 interchanges the entries. In direction 3 only $b=(-1/3,-1/3)$ fits norm 3, giving the two listed values. Type 82 has $b=(1/3,1/3)$, and its 73 inner product 0 or $-2$ leaves only $-2/3$.

The counts are $n_5=20,n_7=8,n_{73}=n_{82}=n_{193}=1$. The slope equation

\[
Z_5+Z_7+Z_{73}+2Z_{82}+Z_{193}=0
\]

paired with $n$ would give $\sum_{7}q_z=-20/3$. Every type-7 term is at least $-1/3$, giving a lower bound $-8/3$, a contradiction.

### Case $e=0$

Now $n_{31}=7$, so (13) forces the 31 graph to be edgeless. Both $y_{82}$ and $y_{193}$ have projection $-\frac12\sum r_i$, of squared norm $7/2$, and residual squared norm $1/2$. For $y_{82}$, any root inner product 2 would alone contribute 2 to the projection energy and the other six roots contribute at least 3, exceeding its squared norm 4; thus all seven root inner products are $-1$. Therefore $F_{82,193}\in[2/3,8/9]$. Together with $C^{(q)}_{82,193}=1/9$, the Seidel equation and Cauchy–Schwarz force $H_{82,193}\ge0$.

The 91 projections of the two $H$-vectors are $u/3$ and $-2u/3$, with residual lengths $4/3$ and $1/3$. Thus $H_{82,193}\le-4/9+(4/3)(1/3)=0$. Equality forces $y_{82}=y_{193}$, and, for a suitable unit $n\perp x_1,x_2$,

\[
H_{193}=-\tfrac23u+\tfrac13n,
\qquad H_{82}=\tfrac13u+\tfrac43n.
\]

The difference $t=H_{82}-H_{193}=u+n$ is a virtual norm-3 vector. Replace $z_{73}$ by $t$ in (14). Since the two $E_{11}$-vectors are equal, a type-5 vector has $\langle z,t\rangle\in\{-3,-1,1\}$; its allowed 91 inner products force $q_z=1/3$. A type-7 vector has $\langle z,t\rangle\in\{-2,0,2\}$ in directions 1 or 2, and in $\{-1,1,3\}$ in direction 3. The same projection inequality gives $q_z\in\{-1/3,5/3\}$.

The counts are $n_5=19,n_7=10$, and $q_{82}=4/3,q_{193}=1/3$. The slope equation $Z_5+Z_7+2Z_{82}+Z_{193}=0$ would force $\sum_7q_z=-28/3$, contrary to its lower bound $-10/3$. This completes the exclusion of the whole $s=2,j=2,f=1$ branch. The virtual-vector step and both projection tables were independently rechecked by hand.

## Audit boundary

The proved result is a partial reduction to unresolved $2A_2$ cases, together with the specific local exclusions above. In particular:

* The squareclass exclusions and rectangular-form exclusion do not reject the remaining $2A_2$ form.
* The root-graph classification at $n_{31}=8$ leaves two nonfixed-vector exceptions.
* The count witnesses are limitations of count-only methods and are not geometric counterexamples.
* No new exhaustive enumeration, program execution, numerical verification, or source-16 parent closure is claimed.

The complete companion document preserves this boundary. Its final illustrative $G$-only model was also checked: the three coherent root lines each contribute coefficient 14 to the frame operator, and $\sum_i r_i r_i^{\mathsf T}=6I$, giving $84I$; both quadratic coefficient sums vanish. That example already fails the later type-31 root obstruction and is not a Seidel realization.

The SHA-256 binding in the status paragraph identifies the exact companion bytes reviewed. The result is a completed independent hand audit of a partial theorem. It is neither a numerical verification run nor a new parent-exclusion certificate.
