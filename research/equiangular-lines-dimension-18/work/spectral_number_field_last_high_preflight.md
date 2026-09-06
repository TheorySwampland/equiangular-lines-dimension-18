# Last high-degree parent preflight

This is a source-256-only theoretical preflight. The frozen frame witness is incompatible with necessary residual-projector bounds, but that does not exclude its complete 22-type count space. No new mathematical program, rank calculation, feasibility solve, sign enumeration or classification was run for this note. Read-only JSON extraction was used to inspect the frozen data. The within-type projector derivations below received a separate independent theoretical review.

## Frozen input and complete scope

The [projection-frame output](spectral_number_field_projection_frame.json) has one source-256 branch, with `(old_joint_class_index, number_field_class_index) = (0, 0)`. Its 22 allowed deletion indices are

\[
0,3,10,33,39,40,43,70,84,149,176,182,371,380,522,550,682,1012,1045,1331,1351,1379.
\]

The [independent frame audit](spectral_number_field_projection_frame_audit.json) marks source 256 complete, verifies complete feasible-class coverage, and checks all 17 ordinary and frame target coefficients for the stored integral witness. The ordinary source is [the complete 1465-type deletion record](spectral_deletion_resume_record/6a5def4358271409436015f4a649f3b2218511a2f4c6baebb6486f81ed1b3920.json), with SHA-256 `3ddadfbd7afe669cb1f77ab7ed5b719c3ab1e317f7577a14a0d3195944b83b30`. The audit binds the frame output to SHA-256 `fde2b4a773f4af64beb61f9f6a1638db74a005ece88416449ca23e91441f1bff`. No new hash audit is claimed here.

The source-256 entry of [the frozen factor profile](spectral_resultant_squareclass_profile.json) explicitly records multiplicity 2 at 13, multiplicity 12 at 11, and multiplicity one for the selected quartic. Thus

\[
\begin{aligned}
q(x)&=x^4-47x^3+801x^2-5853x+15506,\\
m(x)&=(x+5)(x-11)(x-13)q(x),\\
\chi(x)&=(x+5)^{41}(x-11)^{12}(x-13)^2q(x).
\end{aligned}
\]

All repeated eigenvalues are therefore \(-5,11,13\), with multiplicities \(41,12,2\). There is no simple rational eigenspace whose remaining freedom can be represented by one coordinate sign. In particular, the 13-projector has rank two.

The stored witness is

\[
(n_0,n_{10},n_{33},n_{39},n_{43},n_{70},n_{84},n_{176},n_{380})
=(2,2,10,25,2,1,4,6,7),
\]

with every other count zero. This is one feasible point of the necessary linear equations; it is not an exhaustive description of their solution space.

## Exact count space

Write each ordinary type as

\[
Q_t(y)=y^6-10y^4+A_ty^3+B_ty^2+C_ty+D_t.
\]

The representative type is 0. The frozen certificate supplies \(\beta_t\in\mathbb Q(\theta)\), with \(q(\theta)=0\), satisfying \(h_t=h_0\beta_t^2\), where

\[
h_t(x)=64Q_t\!\left(\frac{x-11}{2}\right).
\]

For a compact transcription let \(v_t=16b_t\), where \(\beta_t=\sum_{j=0}^3(b_t)_j\theta^j\). The following table gives all ordinary columns and all certified square roots; signs are exactly those stored in the frozen frame output.

| Type \(t\) | \((A_t,B_t,C_t,D_t)\) | \(v_t\) |
| --- | --- | --- |
| 0 | \((-2,24,4,-14)\) | \((16,0,0,0)\) |
| 3 | \((-1,21,2,-8)\) | \((-5506,1431,-116,3)\) |
| 10 | \((-1,22,0,-8)\) | \((-6904,1836,-152,4)\) |
| 33 | \((-1,24,0,-14)\) | \((-3916,1010,-80,2)\) |
| 39 | \((-1,25,2,-16)\) | \((-1574,421,-36,1)\) |
| 40 | \((0,18,0,0)\) | \((-6872,1836,-152,4)\) |
| 43 | \((0,18,2,-6)\) | \((-1382,405,-36,1)\) |
| 70 | \((0,19,2,-8)\) | \((-1606,421,-36,1)\) |
| 84 | \((0,20,-2,-6)\) | \((-8494,2257,-188,5)\) |
| 149 | \((0,22,-2,-6)\) | \((-8462,2257,-188,5)\) |
| 176 | \((0,24,0,-14)\) | \((-3948,1010,-80,2)\) |
| 182 | \((1,15,2,0)\) | \((-5538,1431,-116,3)\) |
| 371 | \((1,20,-2,-6)\) | \((-5314,1415,-116,3)\) |
| 380 | \((1,20,0,-8)\) | \((-2940,826,-72,2)\) |
| 522 | \((2,16,-2,-6)\) | \((-2550,605,-44,1)\) |
| 550 | \((2,17,-6,0)\) | \((-9438,2441,-196,5)\) |
| 682 | \((2,20,-8,0)\) | \((-10836,2846,-232,6)\) |
| 1012 | \((3,22,-8,-8)\) | \((-10052,2678,-224,6)\) |
| 1045 | \((4,14,-8,0)\) | \((-10084,2678,-224,6)\) |
| 1331 | \((5,19,-14,0)\) | \((-11418,3083,-260,7)\) |
| 1351 | \((6,12,-8,0)\) | \((-2908,826,-72,2)\) |
| 1379 | \((6,14,-8,0)\) | \((-3724,994,-80,2)\) |

There are no zero \(\beta_t\) in this branch. With \(w=h_0(\theta)/m'(\theta)\), the trace matrix is

\[
T=\frac1{49016}
\begin{pmatrix}
1147&14317&189091&2590381\\
14317&189091&2590381&36298035\\
189091&2590381&36298035&515862685\\
2590381&36298035&515862685&7400275107
\end{pmatrix}.
\]

The frozen inverse is

\[
T^{-1}=\frac1{64}
\begin{pmatrix}
189908764&-50218194&4142456&-108922\\
-50218194&13287959&-1096932&28867\\
4142456&-1096932&90640&-2388\\
-108922&28867&-2388&63
\end{pmatrix}.
\]

The complete count space currently under consideration consists of every \(n\in\mathbb Z_{\ge0}^{22}\) satisfying all seven ordinary equations

\[
\sum_t n_t(1,0,-10,A_t,B_t,C_t,D_t)
=(59,0,-590,-34,1376,56,-768)
\]

and all ten upper-triangular equations of

\[
\sum_t n_t v_tv_t^{\mathsf T}=256T^{-1}.
\]

The real nonnegative solution set is a relaxation. The rank and affine kernel of this explicit 17-by-22 system have not been calculated in this preflight. No assertion that the stored witness is forced is warranted.

## Exact field kernel and residual projector

The [frame theory audit](spectral_number_field_projection_frame_theory_audit.md) supplies one rational sign per coordinate, common to every embedding of the quartic field. After switching the Seidel matrix by those signs, put

\[
\begin{aligned}
H_{ij}&=\operatorname{Tr}_{K/\mathbb Q}(w\beta_{t(i)}\beta_{t(j)}),\\
G_{ij}&=g_{t(i),t(j)}
=\operatorname{Tr}_{K/\mathbb Q}((\theta+5)w\beta_{t(i)}\beta_{t(j)}).
\end{aligned}
\]

Then \(H=E_q\), \(G=(S+5I)E_q\), and

\[
\boxed{S+5I=G+16P_{11}+18P_{13}.}
\]

Here \(P_{11}\) and \(P_{13}\) are mutually orthogonal positive semidefinite projectors of ranks 12 and 2, both orthogonal to \(H\). Their coordinate directions remain arbitrary subject to these identities. Switching the quartic signs does not fix their orientations.

The exact kernel can be reconstructed without embeddings or number-field square decisions. Let \(\mu_k=\operatorname{Tr}(w\theta^k)\); the displayed trace matrix gives \(\mu_0,\ldots,\mu_6\), and

\[
\mu_7=47\mu_6-801\mu_5+5853\mu_4-15506\mu_3.
\]

Define \((T_5)_{ab}=\mu_{a+b+1}+5\mu_{a+b}\). Then

\[
g_{tu}=\frac1{256}v_t^{\mathsf T}T_5v_u.
\]

The rational diagonal projectors require no field multiplication:

\[
\begin{aligned}
q(11)&=128,&m'(11)&=-4096,&a_t:=(P_{11})_{ii}&=-\frac{Q_t(0)}{64},\\
q(13)&=88,&m'(13)&=3168,&b_t:=(P_{13})_{ii}&=\frac{2Q_t(1)}{99}.
\end{aligned}
\]

Consequently

\[
g_{tt}=5-16a_t-18b_t
=5+\frac{D_t}{4}-\frac4{11}Q_t(1).
\]

Zero diagonal entries in a positive semidefinite projector force its whole row and column to vanish. In this branch the exact zero sets are

\[
\begin{aligned}
Z_{11}&=\{40,182,550,682,1045,1331,1351,1379\},\\
Z_{13}&=\{33,1012\}.
\end{aligned}
\]

They are disjoint. If \(t\in Z_{11}\) and \(u\in Z_{13}\) both occur, the entire residual off-diagonal entry vanishes, giving the required equality

\[
S_{ij}=g_{tu}\in\{-1,1\}.
\]

Thus these 16 type pairs are the smallest useful exact field-kernel diagnostic. A forbidden pair excludes simultaneous occurrence, not either type by itself.

More generally, every occurring pair must permit some \(s\in\{-1,1\}\) with

\[
|s-g_{tu}|\le16\sqrt{a_ta_u}+18\sqrt{b_tb_u}.
\]

This necessary condition preserves both residual eigenspaces. It can be checked exactly with rational arithmetic: put \(L=(s-g_{tu})^2-256a_ta_u-324b_tb_u\); accept the bound if \(L\le0\), or if \(L^2\le4\cdot256\cdot324a_ta_ub_tb_u\). The two-by-two Cauchy condition is not a sufficient projector realization test.

## Within-type capacity

Let \(n=n_t>0\) and restrict \(R=16P_{11}+18P_{13}\) to those coordinates. Its diagonal equals \(5-g\), where \(g=g_{tt}\), and its off-diagonal entries are \(1-g\) or \(-1-g\). If \(e\) is the number of unordered pairs with switched Seidel entry \(-1\), then

\[
0\le\boldsymbol1^{\mathsf T}R\boldsymbol1
=n\bigl(4-n(g-1)\bigr)-4e.
\]

For \(g>1\), this yields

\[
n_t\le\left\lfloor\frac4{g_{tt}-1}\right\rfloor.
\]

Also, every off-diagonal entry of this Gram matrix is strictly negative. Such a positive semidefinite matrix has nullity at most one: a kernel relation mixing positive and negative coefficients would equate two positive combinations of the Gram vectors, but their inner product would be negative. A two-dimensional kernel would contain a mixed-sign vector. Since \(\operatorname{rank}R\le14\), this proves \(n_t\le15\) whenever \(g_{tt}>1\).

For types 40 and 182, \(a_t=0\), \(b_t=2/11\), and \(g=19/11\). Their rank-two \(P_{13}\) Gram matrix has normalized off-diagonal values \(-2/9\) and \(-5/6\). For any three coordinates, according to whether zero, one, two or three pairs have the second value, its determinant is respectively

\[
\frac{605}{729},\qquad
\frac{121}{972},\qquad
-\frac{121}{162},\qquad
-\frac{121}{54}.
\]

None is zero, so no such triple has rank at most two. Hence \(n_{40},n_{182}\le2\). This argument allows arbitrary directions in the two-dimensional eigenspace; it does not assign signs to a fictitious one-dimensional eigenspace.

The resulting necessary capacities are:

| Type | \(g_{tt}\) | Count upper bound |
| --- | --- | --- |
| 0 | \(9/22\) | No additional bound here |
| 3 | \(13/11\) | 15 |
| 10 | \(17/11\) | 7 |
| 33 | \(3/2\) | 8 |
| 39 | \(7/11\) | No additional bound here |
| 40 | \(19/11\) | 2 |
| 43 | \(37/22\) | 5 |
| 70 | \(17/11\) | 7 |
| 84 | \(53/22\) | 2 |
| 149 | \(37/22\) | 5 |
| 176 | \(25/22\) | 15 |
| 182 | \(19/11\) | 2 |
| 371 | \(45/22\) | 3 |
| 380 | \(17/11\) | 7 |
| 522 | \(69/22\) | 1 |
| 550 | \(39/11\) | 1 |
| 682 | \(35/11\) | 1 |
| 1012 | \(3\) | 2 |
| 1045 | \(51/11\) | 1 |
| 1331 | \(51/11\) | 1 |
| 1351 | \(51/11\) | 1 |
| 1379 | \(43/11\) | 1 |

For type 33, the bound refines to \(8e\le n_{33}(8-n_{33})\). Thus seven or eight occurrences force every within-type switched Seidel entry to be \(+1\). For type 1012, two-by-two positivity forces the same sign, and at most two occurrences are possible.

The frozen witness violates \(n_{33}\le8\) and \(n_{84}\le2\). It cannot describe a Seidel matrix. Neither violation by itself excludes another count vector in the same complete leaf.

## Bounded next diagnostic

The next computation, if commissioned, can be one standard-library exact-rational process with a hard limit of two process CPU seconds including imports. Its inputs and outputs should be bound by hashes; failure to finish must leave the relevant result explicitly incomplete.

1. Reconstruct the 17-by-22 ordinary/frame matrix and its target from this sole frozen leaf. Calculate exact rank, augmented rank and an affine parametrization, retaining every allowed type.
2. Reconstruct \(T_5\), the 22 diagonal values and the 16 pairs \(Z_{11}\times Z_{13}\). Check the diagonal formula independently from the ordinary endpoints. Record every required pair value, including compatible values.
3. If the same budget permits, calculate the remaining kernel entries, at most 253 unordered pairs including the diagonal, and the exact necessary Cauchy status of each of the two Seidel signs. Record the within-type capacities as separately proved inequalities; do not mistake a diagonal kernel entry for an actual diagonal Seidel sign test.
4. Return the affine count space and exact pair obstruction data for theoretical inspection. Do not run a new linear program, enumerate signs or count vectors, classify a residual graph, or assert a parent exclusion from one infeasible witness.

The numerical result would need a separate audit before use in a parent exclusion. The presently established conclusion is the residual-projector formulation and the stated necessary capacities, together with a precise bounded diagnostic that could reveal a count-space contradiction.
