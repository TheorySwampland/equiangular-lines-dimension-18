# Source-38 f2 exclusion hand audit

**Independent hand review: PASS.** The proof excludes the entire \(f=2\) count branch of original source-38 joint class 7. It covers every six-E allocation, all six four-E induced graphs, and every remaining pair of four-E structures. It does not exclude \(f=0\) or by itself exclude the parent spectrum.

The final [new manuscript](spectral_integer_source38_f2_hand.md) was read in full at SHA-256 `0ccf4715f4bbe98fc7e6496819d1bc61b19783f20efbd5fda9487c41fbb76b21`, including the author's explicit overall-sign normalization added during review. Every displayed arithmetic identity and every case below was independently checked by hand. Separate hand subreviews read the complete draft and checked the E-count reduction, the complete induced-graph and matching arguments, and all terminal pair cases. No mathematical program, search, enumeration, LP, or old-certificate replay was run.

## Scope and operative projection data

The [frozen base proof](spectral_integer_source38_hand.md), SHA-256 `53de53f81227d684ba6b6ede7ef5587ad0cdaaec5cff9e2c607b009b9cc76ef3`, and its [frozen independent audit](spectral_integer_source38_hand_audit.md), SHA-256 `83042493580f4d0ddfefdba93228f103ccb3747540e9941dc3b61c406352f1fb`, were previously read in full by this auditor and remain unchanged.

The original domain is all seven types

\[
(3,5,28,41,43,101,154),
\]

with full target \((59,177,-177,-729,-216,288,112)^{\mathsf T}\). Its complete count reduction gives \((18+f,24,0,2-f,12-f,f,3)\); the inherited geometry excludes \(f=1\). The new proof assumes precisely

\[
f=2,
\qquad (20,24,0,0,10,2,3).
\]

The two zero counts follow from the complete-domain argument. No original type is removed because it is absent from a saved witness.

The inherited actual five-clique gives fibers of sizes \((12,12,10,10,10)\). In the thirteen-dimensional residual space

\[
\mathbb Rj\oplus U_{11}\oplus U,
\qquad \dim U_{11}=7,
\quad \dim U=5,
\]

the compression is \(K=14P_j+16P_{11}+18P_U\). The proof consistently uses this compression and never treats \(j\) as an eigenvector of the full frame operator.

Each E residual has the form \(dj+u\), with \(d=\pm1\), \(u\in U\), and \(u^2=3\); its \(U_{11}\) component is zero. Each A residual has zero \(j\)-coordinate and squared components 2 in both \(U_{11}\) and \(U\). There are twenty B residuals with zero \(j\)-coordinate, whose \(U\)-projections form a multiset \(\mathcal B\) satisfying

\[
s^2=1,
\qquad |\mathcal B|=20,
\qquad \sum_{s\in\mathcal B}ss^{\mathsf T}\preceq18I_U.
\tag{1}
\]

The inequality is the positive-semidefinite contribution of these twenty actual points to the \(U\)-compression. It rules out twenty collinear unit projections, even with repetitions and arbitrary signs.

For every such B projection and every E projection, the exact cross-fiber pairing gives \(s\cdot u=\pm1\). This is legitimate because B has zero \(j\)-coordinate and E has zero \(U_{11}\)-component. The manuscript does not impose this condition on B–A pairings. Its one A-based contradiction in the all-E six-cycle case uses actual orthogonality to E, and keeps the relevant components explicitly.

## Same-sign edge and six-E reduction

For an adjacent E pair with common \(j\)-sign \(\varepsilon\), their \(U\)-inner product is \(-3\). Hence their \(U\)-projections are opposite and their residual sum is \(2\varepsilon j\). Pairing this sum with every position of the same fiber forces the two endpoints to have \(j\)-coordinate \(\varepsilon\), their two outside neighbors to have coordinate \(-\varepsilon\), and every other position to have coordinate zero. The two outside neighbors are distinct because the permitted cycles have length at least four. Thus the whole fiber has exactly four E positions.

An E from another fiber pairs with this opposite pair as \(\varepsilon d\pm u_a\cdot u\). Both values must be \(\pm1\), while \(\varepsilon d=\pm1\). Therefore \(u_a\cdot u=0\). This is the exact cross-fiber orthogonality used later.

The inherited bound \(k\le6\) is correctly recovered: \(k\) is even, \(k\le8\) follows from \(T_i\preceq8I\), and equality at 8 would make the coordinate vector a \(-2\) adjacency eigenvector supported on a union of entire even cycles of total length 8. Neither allowed ten-point graph has that union.

For the improvement, the cycle-flow identity is valid for arbitrary integer flows. With \(d_i=b_i-b_{i-1}\), the residual Gram matrix is twice the cycle Laplacian, and least-norm inversion of the difference map gives

\[
\|P_{\operatorname{span}\{r_i\}}j\|^2
=\frac12\sum_i(b_i-\bar b)^2.
\]

If exactly \(2h\) differences are nonzero, each level occurs at most \(n-h\) times: each changed edge touches a position outside that level, and each such position touches at most two edges. Since \(n-h\ge n/2\), concentrating nonnegative frequencies subject to this cap gives

\[
\sum_v m_v^2\le(n-h)^2+h^2.
\]

The integer pair-difference identity therefore gives the claimed lower bound

\[
\frac12\sum_i(b_i-\bar b)^2\ge\frac{h(n-h)}{2n}.
\tag{2}
\]

This is an inequality on frequencies, not an assumption that the actual flow has only two levels. Different cycle components are orthogonal, so their projection costs add.

The complete six-E case check is:

| Fiber graph and E allocation | Independent contradiction |
| --- | --- |
| \(C_{10}\), six E | Equation (2) gives \(21/20>1\). |
| \(C_4\sqcup C_6\), allocation \((2,4)\) | The two costs add to \(3/8+2/3=25/24>1\). |
| \(C_4\sqcup C_6\), allocation \((0,6)\) | The same-sign-edge lemma forces alternating signs on the six-cycle. Its \(U\)-Gram has rank 5, contradicting the nonzero \(U\)-components of A points in the other cycle. |
| \(C_4\sqcup C_6\), allocation \((4,2)\) | The alternating four-cycle forces every B projection into its tetrahedron space; either E in the other cycle then forces all B projections onto one line. |

For \((0,6)\), the displayed matrix is exactly \(4I_6-J_6+2P\), where \(P\) pairs opposite vertices. On \(\mathbf1^\perp\), its eigenvalues are \(6,6,2,2,2\); its only kernel is \(\mathbf1\). Thus the E projections fill \(U\). An A in the other cycle is orthogonal to all these projections, because its \(j\)-coordinate and their \(U_{11}\)-components vanish. This contradicts its squared \(U\)-norm 2.

For \((4,2)\), the four-cycle tetrahedron has Gram \(4I_4-J_4\), frame \(4P_W\), and \(\dim W=3\). The four squared B–E pairings sum to 4, so every unit B projection belongs to \(W\). The vector \(h=\frac14\sum d_i u_i\) is unit and satisfies \(u_i\cdot h=d_i\). Any E in the other cycle has \(P_Wu=-dh\), so its B pairings force \(|s\cdot h|=1\) for every \(s\in\mathcal B\). This contradicts (1).

All six-E cases are exhausted. Since the three even counts sum to ten, they must be \((4,4,2)\).

## All six four-E induced graphs

Four vertices in a triangle-free graph of maximum degree two have exactly the six induced graphs listed in the manuscript:

\[
4K_1,\quad K_2\sqcup2K_1,\quad2K_2,\quad
P_3\sqcup K_1,\quad P_4,\quad C_4.
\]

The same-sign-edge lemma accounts for all nonalternating sign patterns: such an edge forces either a nonalternating four-cycle or a four-point path with signs \((-1,1,1,-1)\), up to reversal and common sign.

For the empty graph, the four orthogonal E residuals give

\[
j=\frac14\sum d_a r_a.
\]

Every A adjacent to an E must then have two E neighbors with opposite signs. The eight incidences from the four E positions consequently meet exactly four A positions, all with their full degree already used. These eight positions form entire alternating cycle components. The allowed ten-point graph has no union of components of order 8, so the empty graph is impossible.

For the single edge and the three-point path, no E edge can have equal signs. The manuscript's order gives \(d=(1,-1,1,-1)\). The stated inverse vectors are correct:

\[
\begin{array}{c|c|c}
&G^{-1}d&d^{\mathsf T}G^{-1}d\\ \hline
K_2\sqcup2K_1&(1/6,-1/6,1/4,-1/4)&5/6\\
P_3\sqcup K_1&(1/4,0,1/4,-1/4)&3/4.
\end{array}
\]

For \(H=G-dd^{\mathsf T}\), both denominators in the rank-one inverse formula are positive, so \(H\) is positive definite. Direct sign substitution gives:

| Graph | Only B pairing vectors with \(\sigma^{\mathsf T}H^{-1}\sigma\le1\) | Value |
| --- | --- | --- |
| Single edge and two isolated points | \(\pm(1,-1,-1,1)\) | 1 |
| Three-point path and one isolated point | \(\pm(1,-1,1,1)\) | 1 |
| Alternating four-point path | \(\pm(1,-1,-1,1)\) | 1 |

For the first row, equal endpoint signs already give \(3/2\). Opposite endpoint signs give \(5/6+6(a/3+(c-e)/4)^2\), whose sole admissible choice is the displayed one. For the second row, the exact form is

\[
\frac32+\frac{ab+bc}{2}+\frac{ac}{4}+\frac{(a+c-e)^2}{4}.
\]

If \(a=-c\), it is \(3/2\). If \(a=c\), only \(b=-a,e=a\) gives a value at most 1. For the third row, the displayed four-by-four matrix has inverse form

\[
\frac32+\frac{XY}{2}+\frac{3Y^2}{8},
\qquad X=\sigma_1+\sigma_4,\quad Y=\sigma_2+\sigma_3.
\]

The possibilities \(Y=0,\pm2\) give exactly the claimed signs. In all three cases the projection norm is 1 and the sign vector is unique up to negation. Positive definiteness then makes all actual B projections lie on one line, contradicting (1).

## Complete matching case

For \(2K_2\), a same-sign edge would force the other edge to have the opposite common sign. Then \(Gd=2d\), so \(d^{\mathsf T}(G-dd^{\mathsf T})d=8-16=-8\), impossible. Both edges therefore have opposite signs.

With \(\varepsilon\) chosen as in the manuscript,

\[
H=2I+\varepsilon\varepsilon^{\mathsf T},
\qquad H^{-1}=\frac12I-\frac1{12}\varepsilon\varepsilon^{\mathsf T}.
\]

The possible sign dot products are \(0,\pm2,\pm4\); the inverse bound only permits \(\sigma=\pm\varepsilon\). Its projection norm is \(2/3\), so the later argument correctly retains the remaining component rather than concluding collinearity at this step.

Choose one actual unit B projection \(s\), and orient the four E projections algebraically so that \(s\cdot u_i^*=1\). Their Gram is \(2I+J\), and

\[
u_i^*=s+\sqrt2p_i
\]

gives four orthonormal vectors spanning \(s^\perp\subset U\). For another B projection \(t\), writing \(a=s\cdot t\) and \(\tau_i=t\cdot u_i^*\) gives exactly

\[
3a^2-a\sum_i\tau_i+1=0.
\]

Its discriminant is nonnegative only when all four \(\tau_i\) agree. The two positive-sign roots are \(a=1,1/3\); the negative-sign roots are their negatives. Thus all B projections lie on the two displayed lines, generated by \(s\) and \(t_0=(s+\sqrt2\sum p_i)/3\). Both lines must occur by (1).

An E from another M fiber can be oriented as \(u^*=s+\sqrt2p\), with \(p^2=1\). Cross-fiber E inner products, even after algebraic signs, belong to \(\{0,\pm2\}\). Since \(1+2p_i\cdot p\ge-1\), they can only be 0 or 2. Therefore every coordinate of \(p\) in the \(p_i\)-basis is \(\pm1/2\). Pairing with the actually occurring \(t_0\) line gives precisely

\[
p=q_i=\frac12\sum_jp_j-p_i\quad(1\le i\le4),
\qquad\text{or}\qquad
p=q_0=-\frac12\sum_jp_j.
\]

The four \(q_i\) are orthonormal, whereas \(q_0\cdot q_i=-1/2\). Within one M fiber the algebraically oriented \(U\)-inner products can only be \(\pm1,\pm3\); this forbids mixing \(q_0\) with any \(q_i\).

If all E positions in one such fiber use \(q_0\), their oriented \(U\)-vectors agree. Returning to the original signs gives the exact condition

\[
dd'+3\sigma\sigma'\in\{0,-2\}.
\]

Its only possibility is \(dd'=1\), \(\sigma\sigma'=-1\). In particular all original \(j\)-signs agree, contradicting the E balance of that fiber, whether it contains four or two E positions. The remaining two M fibers must consequently use only the \(q_i\). Across these two fibers the required \(p\)-inner product is \(\pm1/2\), but the available values are 0 and 1. This closes the matching case without treating algebraic orientations as physical switches.

## All remaining pairs of four-E structures

After the preceding exclusions, each of the two E4 fibers has one of three structures: an alternating four-cycle, a nonalternating four-cycle, or a nonalternating four-point path. The following checks cover every unordered pair.

### A nonalternating four-cycle

Its \(U\)-projections are \(v,-v,w,-w\), with \(v^2=w^2=3\), \(v\cdot w=1\). Its same-sign edges force all E projections in the other M fibers to be perpendicular to \(W=\operatorname{span}\{v,w\}\).

The orthonormal coordinates \(x=(v+w)/\sqrt8\), \(y=(v-w)/2\) correctly give the two B possibilities: \(s=\pm y\), or \(s=\pm x/\sqrt2+z\) with \(z\perp W\), \(z^2=1/2\). The first is impossible because another fiber contains E. Thus all B projections have the second form.

Choose one actual \(z_0\) and put \(q=\sqrt2z_0\). Each E of the second E4 fiber lies in \(W^\perp\) and pairs with \(q\) as \(\pm\sqrt2\). After algebraic orientation it is \(\sqrt2q+p_i\), with \(p_i^2=1\). Same-fiber pairings force \(2+p_i\cdot p_j\in\{1,3\}\), so all \(p_i\) are collinear. The original four projections must be exactly \(v',-v',w',-w'\): a repeated original projection would give residual inner product 2 or 4. Opposite pairs have equal original \(j\)-signs, and the two pairs have opposite signs. Hence the second E4 is also a nonalternating four-cycle, with plane \(W'\perp W\).

The inverse Gram matrix for \(v',w'\) gives squared projection cost \(1/2\) for equal B pairing signs and 1 for opposite signs. Since \(z^2=1/2\), only equality in the first case is possible, and \(z=\pm(v'+w')/4\). All B projections thus lie in \(W\oplus W'\). The two E projections of the third M fiber are perpendicular to both planes, contradicting their B pairings. This handles a nonalternating four-cycle paired with any remaining structure.

### An alternating four-cycle and a nonalternating path

The tetrahedron from the four-cycle places all unit B projections in its three-dimensional span \(W\). The central same-sign edge of the path has opposite \(U\)-projections \(v,-v\); the cross-fiber edge observation gives \(v\perp W\). Their B pairings would therefore be zero, a contradiction.

### Two alternating four-cycles

Let the tetrahedron spaces be \(W,W'\). All B projections lie in their intersection \(Z\), and (1) gives \(\dim Z\ge2\). The cross matrix has entries \(-2d_i e_jM_{ij}\), with \(M_{ij}\in\{0,1\}\). Zero row and column sums force even support sizes. A zero column contradicts B–E pairing; a column with four nonzero entries has projection cost 4, exceeding the E squared norm 3. Every row and column therefore has exactly two nonzero entries.

The frame identity then gives \(\operatorname{tr}(P_WP_{W'})=2\). Since an intersection of dimension at least two already contributes at least two to this trace, \(\dim Z=2\).

The unit vectors \(h=\frac14\sum d_i u_i\), \(h'=\frac14\sum e_j u'_j\) satisfy \(P_Wh'=-h\). Equality of unit norms yields \(h'=-h\in Z\). For a third-fiber E projection \(u\), its four residual pairings with either cycle form a balanced sign vector. The resulting formula

\[
u\cdot h=\frac14\sum_i d_i\tau_i-d
\]

and \(|u\cdot h|\le\sqrt3\) give \(d(u\cdot h)\in\{-1,0\}\). Applying the same argument to \(-h\) forces \(u\cdot h=0\).

For each unit B projection, \(s\cdot h\in\{-1,0,1\}\), because both its tetrahedron pairing vector and \(d\) are balanced. Within the two-dimensional \(Z\), it must lie on the \(h\)-line or the perpendicular line. All twenty cannot lie on the latter by (1), so an actual \(s=\pm h\) exists. It pairs to zero with the third-fiber E projection, a contradiction.

### Two nonalternating paths

For a path whose original \(j\)-signs are \(\delta(-1,1,1,-1)\), first use the manuscript's algebraic triple \((w,v,z)=(u_1,-u_2,-u_4)\), with \(v=u_3\). Multiply the entire triple and its effective signs by \(\delta\). This changes no physical graph or count and normalizes the endpoint effective signs to \((-1,+1)\). Apply the same convention independently to the second path. This explicit convention absorbs the otherwise present common factor \(\delta\delta'\) in the cross matrix.

Each triple has Gram \(2I_3+J_3\), and each center is perpendicular to the entire other triple. The centers \(v,v'\) are therefore nonzero, orthogonal, and of squared norm 3. Their joint orthogonal complement \(R\subset U\) has dimension exactly three.

The normalized endpoint signs give

\[
D=2\begin{pmatrix}-a&b\\c&-d\end{pmatrix},
\qquad a,b,c,d\in\{0,1\}.
\]

Two nonzero entries in a row would produce pairings \((0,2,-2)\) with the other triple. Its inverse Gram \(\frac12I-\frac1{10}J\) gives projection cost 4, exceeding squared norm 3. Thus every row and column has at most one nonzero entry.

The vectors

\[
A=(w+z)/2-v/3,
\qquad Q=(w-z)/2
\]

and their primed counterparts lie in \(R\), with \(A^2=5/3\), \(Q^2=1\), and \(A\perp Q\). This gives independent orthogonal pairs in the actual three-dimensional space. The entire sparse-matrix case check is:

| Number of nonzero entries in \(D\) | Exact consequence |
| --- | --- |
| Zero | The two two-dimensional spans are mutually orthogonal, requiring dimension four. |
| One | After normalizing \(A,A'\), the cross matrix has rank one and singular value \(\frac12(3/5+1)=4/5\). The four-vector Gram has positive eigenvalues \(9/5,1/5,1,1\), again requiring dimension four. |
| Two | The entries occupy a diagonal or antidiagonal. One gets \(Q'=\pm Q\), \(A\cdot A'=\kappa\in\{1,-1\}\), and the unit B projections become unique up to sign. |

For completeness, in the two-entry case the Gram determinant of \(A,A'\) is \(25/9-1=16/9>0\). They therefore form a basis of \(Q^\perp\cap R\); no rank assumption is missing.

The inverse Gram of either triple shows that three nonconstant B pairing signs have projection cost \(7/5>1\). Each triple must therefore have a common pairing sign, say \(\varepsilon,\eta\). Removing the center components leaves

\[
t=\varepsilon v/3+\eta v'/3+t_R,
\qquad t_R^2=1/3,
\qquad t_R\perp Q,
\]

with \(t_R\cdot A=2\varepsilon/3\), \(t_R\cdot A'=2\eta/3\). Exact inversion of \(\begin{psmallmatrix}5/3&\kappa\\\kappa&5/3\end{psmallmatrix}\) gives

\[
t_R^2=\frac56-\frac{\kappa\varepsilon\eta}{2}.
\]

The value is \(1/3\) only when \(\eta=\kappa\varepsilon\). The two independent pairing equations then determine \(t_R\), and hence all of \(t\), uniquely up to \(\varepsilon=\pm1\). Equation (1) excludes this final collinearity. All zero, one, and two-entry cases of \(D\) are covered, including all allowed signs.

## Audited conclusion

The full \(f=2\) domain first forces E counts \((4,4,2)\). All six induced E4 graphs are addressed; the matching argument is global and retains the original physical signs throughout. The three remaining E4 structures have all their pairings covered by the four terminal cases above. Every final contradiction uses actual residual geometry and the twenty actual B unit projections.

The overall algebraic orientation convention before the double-path cross matrix is explicit in both the final manuscript and this audit. The final complete-file review found no remaining gap. No withdrawn B–A projection argument, full-rank root hypothesis, or global negative-six-clique prohibition is needed.

The stated conclusion is the exclusion of \(f=2\) in original joint class 7 of source 38. Combining it with the frozen base leaves \(f=0\) in that class; no broader parent-spectrum exclusion is claimed here.

The final manuscript and all five input identities quoted by it were checked from complete-file SHA-256 hashes. Both frozen base files match the identities given above; the ordinary, general rank-one, and support records retain hashes `ca1e87e594f51d044fc02cb7150a4e8c991a753ed266b80292a31fee6ae86bb6`, `81e61946830d3d701c0328512bdc55fa0eae8e313a73f820b21d801e394b2eef`, and `a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64`, respectively. This auditor created only this new audit file and modified no frozen evidence.
