# Source 25 hand preflight

This is an evolving, pure-hand investigation after the frozen B25 source-12, source-19, and source-334 exclusions. Source 25 is **not excluded**. No source-25 mathematical program or enumeration has been executed. The arguments below exclude the branch \(e=1\) and, within \(e=0\), the branches \(d=0,1,2\); the two cases \(d=3,4\) remain open. The [independent hand audit](spectral_quadratic_field_no_integer_preflight_source25_theory_audit.md) verifies those exclusions. The final three-axis subsection contains subsequent deductions still awaiting separate review.

## Input

The sole retained source-25 B22 leaf has inherited branch 0, support case 1, old projection joint class 2, field class vector \([0]\), and leaf 0. Its ordered type list is

\[
I=(0,3,26,35,78,80).
\]

The full six columns of the frozen [B22 frame](spectral_quadratic_field_frame.json) are

\[
A=\begin{pmatrix}
1&1&1&1&1&1\\
2&2&2&2&2&2\\
-7&-7&-7&-7&-7&-7\\
-9&-9&-5&-5&3&4\\
9&12&0&9&0&0\\
3&-4&-6&-27&-66&72
\end{pmatrix},
\qquad
t=(59,118,-413,-502,576,0)^{\mathsf T}.
\]

The spectrum is

\[
\chi_S(x)=(x+5)^{41}(x-11)^{12}(x-13)^4q(x),
\qquad q(x)=x^2-21x+86.
\]

The common quadratic amplitudes, in the same order, are

\[
\beta=a+\theta b=
\left(1,\frac{-7+\theta}{3},\frac{13-\theta}{3},
\frac{-17+2\theta}{3},-9+\theta,\frac{5+\theta}{3}\right).
\]

Here \(\theta^2-21\theta+86=0\). The two roots are simple; only the simultaneous coordinate switch supplied by this quadratic field is used.

## Count

Writing \(c=n_{26},d=n_{35},e=n_{78},f=n_{80}\), the first and fourth ordinary equations imply

\[
4(c+d)+12e+13f=29.
\]

Nonnegativity gives \(0\leq f\leq2\), while reduction modulo 4 gives \(f\equiv1\pmod4\). Thus \(f=1\). The remaining count equations give

\[
n=(24+3d+8e,\ 30-3d-6e,\ 4-d-3e,\ d,\ e,\ 1),
\]

where \(e\in\{0,1\}\) and \(0\leq d\leq4-3e\) are integers. These counts satisfy every displayed row.

## Distinguished coordinate

Let \(G=S+5I\). The vector \(g=a+10b\) has value 1 at every coordinate except the unique type-80 coordinate, where it has value 5. It lies in the quadratic eigenspace. Since

\[
Sa=-86b,\qquad Sb=a+21b,
\]

the count formula yields

\[
\|g\|^2=83,\qquad g^{\mathsf T}Sg=1078.
\]

On the quadratic eigenspace,

\[
(S+5I)^{-1}=\frac{26I-S}{216}.
\]

Consequently \(g^{\mathsf T}G^+g=5\). If \(e_{80}\) denotes the distinguished coordinate vector, then

\[
(e_{80}-G^+g)^{\mathsf T}G(e_{80}-G^+g)
=5-2g_{80}+g^{\mathsf T}G^+g=0.
\]

As \(G\succeq0\), this gives \(Ge_{80}=g\). Thus every off-diagonal entry in the type-80 row is \(+1\).

Delete that row and column, obtaining a Seidel matrix \(T\) of order 58. The type-80 deletion polynomial has

\[
Q_{80}(y)=y^4+2y^3-7y^2+4y=y(y-1)^2(y+4).
\]

Therefore

\[
h_{80}(x)=16Q_{80}\left(\frac{x-11}{2}\right)
=(x-11)(x-13)^2(x-3),
\]

and

\[
\chi_T(x)=(x+5)^{40}(x-3)(x-11)^{12}(x-13)^5.
\]

## Main vector

On the five remaining types, the row sums of \(T\) are respectively \(5,13,-3,21,29\). Set

\[
w=\frac{T\mathbf1-13\mathbf1}{8},
\]

so its type values are \((-1,0,-2,1,2)\). The bordering resolvent is

\[
\mathbf1^{\mathsf T}(xI-T)^{-1}\mathbf1
=\frac{58x-430}{(x-3)(x-13)}
=\frac{128/5}{x-3}+\frac{162/5}{x-13}.
\]

It follows that

\[
Tw=3w,\qquad \|w\|^2=40,\qquad \mathbf1^{\mathsf T}w=-32,
\qquad P_3=\frac{ww^{\mathsf T}}{40}.
\]

The graph adjacency matrix \(K=(J-I-T)/2\) consequently satisfies

\[
K\mathbf1=22\mathbf1-4w,\qquad Kw=-16\mathbf1-2w.
\]

Its complement has spectrum \(33,6^{(4)},5^{(12)},3,(-3)^{(40)}\), with positive Perron vector \(8\mathbf1+w\). This last observation is structural only.

## Exclusion of \(e=1\)

The unique type-78 vertex has \(w=2\), degree 14 in \(K\), and required sum of neighbor weights \(-20\). But only \(c=1-d\leq1\) vertices have weight \(-2\); every other available neighbor has weight at least \(-1\). Its neighbor-weight sum is therefore at least \(-15\), a contradiction.

Henceforth \(e=0\). Write \(A_0,B,C,D\) for types \(0,3,26,35\), of sizes

\[
a=24+3d,\qquad b=30-3d,\qquad c=4-d,\qquad d.
\]

## Residual projector

The eigenvalue-11 projector is inherited unchanged on deletion, and its diagonal on \(A_0,B,C,D\) is \(3/16,1/4,0,3/16\). This follows directly from \(h_i(11)/m_S'(11)\), with \(m_S'(11)=768\).

The main part of the eigenvalue-13 projector is

\[
P_{13,\mathrm{main}}
=\frac{(5\mathbf1+4w)(5\mathbf1+4w)^{\mathsf T}}{810}.
\]

Define

\[
R=18(P_{13}-P_{13,\mathrm{main}}).
\]

Then \(R\succeq0\), \(\operatorname{rank}R=4\), and its diagonal on \(A_0,B,C,D\) is

\[
\left(\frac{16}{9},\frac49,4,0\right).
\]

For \(i\in C\), the zero row of \(P_{11}\) gives

\[
R_{ij}=T_{ij}+\frac13+\frac23w_j\qquad(i\ne j).
\]

In particular, \(R_{CD}=T_{CD}+1=0\), so all \(C\)-\(D\) pairs are edges of \(K\). Distinct \(C\) vectors have inner product 0 or \(-2\), while \(C\)-\(B\) inner products are \(4/3\) or \(-2/3\).

The value \(4/3\) attains equality in Cauchy--Schwarz, since the corresponding squared norms are 4 and \(4/9\). Thus, if a \(B\) vertex is nonadjacent in \(K\) to a \(C\) vertex, their Gram vectors satisfy \(r_C=3r_B\). Distinct \(C\) vectors cannot coincide. Every \(B\) vertex is therefore nonadjacent to at most one \(C\) vertex.

## Exclusion of \(d=0\)

For a \(C\) vertex, let \(k_X\) count neighbors in class \(X\). Its degree and weighted degree give

\[
k_{A_0}=12-2k_C+k_D,\qquad
k_B=18+k_C-2k_D.
\]

Since every \(C\)-\(D\) pair is an edge, \(k_D=d\). Therefore

\[
|E(C,B)|=c(18-2d)+2|E(C,C)|.
\]

For \(d=0\), each of the \(b=30\) vertices of \(B\) has at least three neighbors in \(C\), so \(|E(C,B)|\geq90\). On the other hand,

\[
|E(C,B)|=72+2|E(C,C)|\leq72+12=84.
\]

This contradiction excludes \(d=0\).

## Exclusion of \(d=1\)

For \(d=1\), the same bound has equality: \(C\) is a triangle in \(K\), and every \(B\) vertex has exactly two \(C\) neighbors. The three \(C\) vectors sum to zero. The 27 vertices of \(B\) split into three classes of size 9 according to their unique \(C\) nonneighbor; their \(R\) vectors are \(r_{C_i}/3\).

Every \(A_0\) vertex has exactly one \(C\) neighbor, and these 27 vertices similarly split into three classes of size 9. The projection of its \(R\) vector onto the \(C\) plane is \(-r_{C_i}/3\). The orthogonal remainder \(R_{\mathrm{tail}}\) has rank 2, is supported only on \(A_0\), and has diagonal \(4/3\). Thus \(R_{\mathrm{tail}}=18P_{\mathrm{tail}}\).

The unit-diagonal Gram matrix \(H=3R_{\mathrm{tail}}/4\) has eigenvalue \(27/2\) twice. Its off-diagonal entries are

\[
H_{ij}=
\begin{cases}
\frac34(T_{ij}-16(P_{11})_{ij}-\frac23),&i,j\text{ in the same class},\\
\frac34(T_{ij}-16(P_{11})_{ij}),&i,j\text{ in different classes}.
\end{cases}
\]

Since \(P_{11}=(T+5I)(T-3I)(T-13I)/(-256)\), all entries of \(H\) are dyadic rationals. More precisely, its entries between different classes belong to \(3\mathbb Z[1/2]\). Select one vertex from each of the three nonempty classes. The resulting \(3\times3\) principal submatrix reduces to the identity over \(\mathbb F_3\), so its determinant is nonzero in \(\mathbb Z[1/2]\). This contradicts \(\operatorname{rank}H=2\).

This argument uses only the displayed rank, diagonal, and denominator constraints. It requires no classification of rational rank-two frames.

## Exclusion of \(d=2\)

Here \(a=30,b=24,c=2\). If the two \(C\) vertices were nonadjacent in \(K\), their \(R\) inner product would be zero. A \(B\) nonneighbor of either one would force \(r_{C_i}=3r_B\); its inner product with the other \(C\) vector would then belong to \(\{4,-2\}\), a contradiction. Every \(B\) vertex would consequently be adjacent to both \(C\) vertices, giving 48 edges, whereas the exact neighbor equation gives 28. Therefore the two \(C\) vertices are adjacent.

Each \(C\) vertex then has 15 neighbors and 9 nonneighbors in \(B\). The 24 \(B\) vectors all lie in the two-dimensional \(C\) plane: their three possible values are

\[
\frac{r_{C_1}}3,\qquad \frac{r_{C_2}}3,\qquad
-\frac{r_{C_1}+r_{C_2}}3,
\]

with multiplicities \(9,9,6\), respectively. The three underlying vectors \(r_{C_1},r_{C_2},-r_{C_1}-r_{C_2}\) have squared norm 4 and pairwise inner product \(-2\).

For an \(A_0\) vertex, record its two \(C\)-adjacencies as \(00,10,01,11\). Its \(R\) projection onto the \(C\) plane is, respectively,

\[
\frac{r_{C_1}+r_{C_2}}3,\qquad
-\frac{r_{C_1}}3,\qquad
-\frac{r_{C_2}}3,\qquad
-\frac{2(r_{C_1}+r_{C_2})}3.
\]

The first three projections have squared norm \(4/9\), leaving squared norm \(4/3\) in the orthogonal complement. The last has squared norm \(16/9\), leaving zero.

Each \(C\) vertex has 12 neighbors in \(A_0\). If \(z\) is the number of pattern-\(11\) vertices, the four pattern counts are therefore

\[
(6+z,\ 12-z,\ 12-z,\ z).
\]

The orthogonal remainder of \(R\) has rank 2 and is 18 times an orthogonal projector. Indeed, writing \(R=YY^{\mathsf T}\) with \(Y^{\mathsf T}Y=18I_4\), any orthogonal split of the four-dimensional Gram space gives a corresponding scaled projector. Here all \(B,C,D\) rows have zero remainder. Taking its trace gives

\[
\frac43(30-z)=36,
\]

so \(z=3\). The three nonzero remainder classes each have size 9, and their \(C\)-plane projections have the same three equilateral directions as in the \(d=1\) argument. The normalized remainder Gram again has diagonal 1 and entries in \(3\mathbb Z[1/2]\) between different classes. Its \(3\times3\) minor on one vertex from each class is the identity modulo 3, contradicting rank 2.

This excludes \(d=2\) for either possible adjacency between the two \(D\) vertices.

## Remaining case

For any \(d\), the \(D\)-principal Gram matrix of \(16P_{11}\) has diagonal 3 and off-diagonal entries \(T_{ij}-2\in\{-1,-3\}\). An entry \(-3\) makes two vectors antipodal, which is impossible if a third \(D\) vertex exists. Thus \(d\geq3\) forces \(D\) to be independent in \(K\), and each \(D\) vertex then has exactly \(c=4-d\) neighbors in \(B\).

At \(d=4\), the four \(D\) vectors form a simplex with zero sum. Every \(A_0\) vertex has exactly two \(D\) neighbors, and no \(B\) vertex has a \(D\) neighbor. At \(d=2\), an antipodal \(D\) pair is not excluded: it has no \(B\) neighbors and complementary \(A_0\) neighborhoods.

These statements do not close \(d=3\) or \(d=4\). All computations in this note are hand derivations. Any exact numerical certificate requires a separate bounded readiness authorization.

## Three-axis continuation

The deductions in this subsection are prospective additions after the independent audit's snapshot. They do not exclude either remaining case.

Put \(Z=16P_{11}\). For \(d=3\), \(Z_{DD}=4I_3-J_3\). A \(B\) vertex with \(k\) neighbors in \(D\) has squared projection onto the \(D\)-span equal to \(k(k+1)\). Its full squared norm is 4, so \(k\leq1\). Each \(D\) vertex has one \(B\) neighbor, giving three distinct marked \(B\) vertices.

Removing the three-dimensional \(D\)-span leaves a Gram matrix of rank 9 and nonzero eigenvalue 16. Its \(B\)-diagonal contribution is \(18\cdot4+3\cdot2=78\). For an \(A_0\) vertex, zero or three \(D\) neighbors leave squared norm zero, while one or two leave squared norm 2. The remaining trace is \(144-78=66\), so every one of the 33 \(A_0\) vertices has one or two \(D\) neighbors. There are 18 with one neighbor and 15 with two.

Let \(x_j\) count the vertices with sole \(D_j\) neighbor and \(y_j\) those whose sole \(D\) nonneighbor is \(D_j\). Degree counting gives \(x_j-y_j=1\). In fact

\[
x_j=6,\qquad y_j=5\qquad(j=1,2,3).
\]

To see this, the \(D\)-principal block of \(Z^2=16Z\), after subtracting the \(D\) block and the three marked \(B\) contributions, is

\[
\sum_{i\in A_0} Z_{Di}Z_{iD}=44I_3-11J_3.
\]

The three unoriented incidence vectors are \(t_j=\mathbf1-2e_j\), with multiplicities \(x_j+y_j\). Comparing an off-diagonal entry gives \(x_j+y_j=11\).

For \(d=4\), the same argument with \(Z_{DD}=4I_4-J_4\) shows that each of the six two-neighbor patterns in \(D\) occurs six times. Indeed, opposite patterns have equal counts by degree counting, their three sign vectors are orthogonal, and

\[
\sum_{i\in A_0}Z_{Di}Z_{iD}=12(4I_4-J_4).
\]

In the \(d=3\) case, realize the \(D\)-span by three orthonormal vectors \(u_1,u_2,u_3\). If \(r\) is the common quadratic component of the \(D\) vectors, then \(\|r\|^2=2\) and

\[
v_{D_j}=r+u_1+u_2+u_3-2u_j.
\]

Every \(A_0\) vertex has projection \(+u_j\) or \(-u_j\), according to its one- or two-neighbor pattern. The three marked \(B\) vertices have projections \(-u_2-u_3\), \(-u_1-u_3\), and \(-u_1-u_2\), respectively.

The marked \(B\) vertices are pairwise nonadjacent in \(K\). After subtracting these three-axis projections and the projection \(r/2\), their residual squared norms are \(5/2\), and their pairwise inner products are \(-1/2\) or \(-5/2\). The latter value would make two residuals antipodal, impossible in the presence of the third, whose inner products with both are strictly negative.

There is a conditional reduction to \(d=4\). Suppose all three marked \(B\) vertices are nonneighbors of \(C\). Their \(R\) vectors are all \(r_C/3\). Their \(Z\) remainders after removing the \(D\)-span have squared norm 2 and pairwise inner product \(-1\), so their sum is zero. Apply the orthogonal transformation

\[
U=\frac{J_4-2I_4}{2}
\]

to the four Gram vectors \((v_C,v_{B_1},v_{B_2},v_{B_3})\). The new vector replacing \(C\) is

\[
v_*=\frac{-v_C+v_{B_1}+v_{B_2}+v_{B_3}}2
=r-u_1-u_2-u_3.
\]

It has squared norm 5 and inner product \(\pm1\) with every outside vector. This implies that every outside row has an even number of negative entries on the four switched positions; consequently all four transformed outside entries remain \(\pm1\). The original four vectors have Gram matrix \(4I_4+J_4\), which \(U\) preserves.

The new distinguished vector has type \(D\). The three other transformed vectors have type \(A_0\), with the three missing two-neighbor patterns. The transformation preserves the frame operator and therefore its spectrum. Thus this subcase yields another realization of source 25 with \(d=4\). This reduces a subcase of \(d=3\); it does not exclude \(d=4\), nor does it settle the other positions of the marked \(B\) vertices relative to \(C\).

## Root continuation

This further pure-hand reduction concerns \(d=4\) only and is awaiting independent review. It is not a completed root-system classification.

The matrix \(R\) is also the restriction of \(18P_{13}(S)\) to the 58 undeleted coordinates. Since

\[
m_S'(13)=18\cdot2\cdot(-18)=-648,
\]

the polynomial formula for this projector gives \(R_{ij}\in\frac1{36}\mathbb Z\). The weighted quadratic kernel \(Q=G-Z-R\), on the surviving types \(A_0,B,D,80\), has entries with denominators dividing 9. In particular,

\[
Q_{A_0A_0}=\frac29,\quad Q_{A_0B}=\frac19,\quad
Q_{BB}=\frac59,\quad Q_{DA_0}=0,\quad Q_{DB}=1,\quad Q_{DD}=2.
\]

Consequently \(Z_{ij}\in\frac1{36}\mathbb Z\). The projector formula for \(T\) independently gives \(Z_{ij}\in\frac1{16}\mathbb Z\). Their intersection is \(\frac14\mathbb Z\).

Since the \(D\) and type-80 rows of \(R\) vanish, orthogonality to both quadratic coefficient vectors gives

\[
R\mathbf1_B=0,\qquad R\mathbf1_{A_0}=0.
\]

Define the \(18\times18\) matrix

\[
F=4R_{BB}+\frac29J_{18}.
\]

It is positive semidefinite of rank at most 5, with diagonal 2 and row sum 4. For distinct \(B\) vertices,

\[
F_{ij}=4T_{ij}-4Z_{ij}-2\in\mathbb Z.
\]

Cauchy--Schwarz for \(R\) restricts this integer to \(\{-1,0,1,2\}\). Thus \(F\) is the Gram matrix of 18 norm-two roots, with repetitions permitted, in a positive definite integral root lattice of rank at most 5.

If \(V\) is their sum, then

\[
\|V\|^2=72,\qquad \langle V,x_j\rangle=4
\]

for every selected root \(x_j\). Every irreducible component separately has the analogous height-four condition. A bound on the number of distinct roots would not suffice, because equal Gram vectors are allowed.

This leaves a small ADE classification problem. Two feasible weighted root patterns are \(A_4+A_1\) and \(A_2+A_2+A_1\), each with multiplicities \((4,4,4,4,2)\) on five selected root directions. The first gives nonzero eigenvalues \(1,1,1,5\) for \(R_{BB}\); the second gives \(1,1,3,3\). It has not yet been proved that these are the only possibilities.

There is a prospective finite extension problem if that classification forces the \(B\) roots to span the full five-dimensional space, as they do in the two displayed patterns. Realize the roots as

\[
x_B=2r_B+u,\qquad \|u\|^2=\frac29,\qquad u\perp\operatorname{span}\{r_i\}.
\]

Then \(V=18u\). For every \(A_0\) vertex, define \(x_A=r_A+u\). These also have squared norm 2 and height \(\langle x_A,V\rangle=4\). Their inner products with the \(B\) roots satisfy

\[
\langle x_A,x_B\rangle
=2R_{AB}+\frac29
=2T_{AB}-2Z_{AB}\in\frac12\mathbb Z.
\]

Under this full-span condition, \(2x_A\) belongs to the dual of the lattice generated by the \(B\) roots, has squared norm 8, and has height 8 against \(V\). This specifies a finite lattice-vector catalog once the root lattice and \(V\) are fixed. A lower-rank \(B\) root span would require separate treatment of an orthogonal component. No such catalog has been generated, and no mathematical execution is authorized by this note.
