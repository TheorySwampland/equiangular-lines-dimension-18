# Source 55: a global type-322 bound and compatible full-domain counts

**Every actual source-55 matrix in rank-one branch 2 satisfies \(n_{322}\leq3\).** This bound holds for arbitrary common eigenvector signs, without assuming the high-coordinate pair used in the [preceding hand proof](spectral_integer_source55_hand.md). Together with the preceding capacities, the new necessary conditions are

\[
n_{97}+n_{263}+n_{294}\leq2\quad\text{in branch }0,
\qquad
n_{97}+n_{263}\leq2,\quad n_{322}\leq3\quad\text{in branch }2.
\]

Both complete remaining count domains still have explicit points satisfying the full ordinary seven-row target, all three simple-eigenvector norms, common pairwise orthogonality, and these capacities. They are given below. **Neither branch nor source 55 is excluded.** All calculations in this extension are by hand; no deletion enumeration, LP, count search, classification, or mathematical program was run.

## Scope

The source, complete ordinary record, full-minimal-polynomial normalization, raw input hashes, and complete unsigned coordinate tables are those in the [frozen preceding note](spectral_integer_source55_hand.md), independently checked in its [capacity audit](spectral_integer_source55_capacity_hand_audit.md). Those files are unchanged. In particular, the complete remaining domains are

\[
\begin{aligned}
I_0&=\{0,6,7,22,25,34,59,68,97,102,148,216,263,294\},\\
I_2&=\{0,6,7,17,25,34,42,53,69,97,113,263,322\}.
\end{aligned}
\]

Every type in each domain remains available. Counts that vanish in the explicit examples below only specify those examples; they do not restrict the full domain. In particular, the conditional disappearance of types 69 and 113 inside the preceding same-sign-pair contradiction is not used globally.

Let \(S\) be an actual source-55 Seidel matrix, and let \(H=S+5I\succeq0\). Its positive eigenvalues are \(12^1,14^2,16^9,18^4,19^1,20^1\). In branch 2 the common simple eigenvectors satisfy

\[
Sz=14z,\qquad Sb=7b,\qquad Sc=15c,
\qquad
\|z\|^2=1995,\quad\|b\|^2=504,\quad\|c\|^2=40.
\]

They are pairwise orthogonal, and switching makes every \(z_i\) positive. Type 322 has \((z_i,|b_i|,|c_i|)=(1,6,2)\); every other type has \(|c_i|\) zero or one.

## Global bound

Put \(r=n_{322}\). The norm of \(c\) implies that there are \(40-4r\) light coordinates with \(|c_i|=1\), so

\[
\|c\|_1=40-2r.
\]

If \(r>0\), the 15-eigenvector equation at any heavy coordinate gives

\[
30=15|c_h|\leq\sum_{k\ne h}|c_k|=38-2r,
\]

and hence \(r\leq4\). It remains to exclude equality, without imposing any signs on \(b\).

Suppose \(r=4\), and denote the four heavy coordinates by \(T\). There are twenty-four light coordinates and thirty-one zero coordinates of \(c\). Write

\[
c_h=2\varepsilon_h,\qquad b_h=6s_h\quad(h\in T),
\qquad \varepsilon_h,s_h\in\{\pm1\}.
\]

At each heavy coordinate the preceding triangle inequality is an equality. Thus every support edge incident to that coordinate satisfies

\[
S_{hk}=\varepsilon_h\operatorname{sgn}(c_k)
\quad(k\ne h,\ c_k\ne0),
\qquad H[T]=4I_4+\varepsilon\varepsilon^{\mathsf T}.
\]

This statement imposes no condition on edges between two light coordinates. Remove the simple 15-direction:

\[
K=H-\tfrac12cc^{\mathsf T}\succeq0,
\qquad K[T]=4I_4-\varepsilon\varepsilon^{\mathsf T}.
\]

The extension of \(\varepsilon\) by zero outside \(T\) belongs to the full kernel of \(K\): its quadratic form is zero, and \(K\) is positive semidefinite. Since \(b\perp c\), one has \(Kb=12b\). Pairing with the kernel vector gives

\[
\varepsilon^{\mathsf T}s=0.
\]

Choose actual Gram vectors \(v_i\in\mathbb R^{18}\) with \(\langle v_i,v_j\rangle=H_{ij}\), and define

\[
g=\tfrac14\sum_{h\in T}s_hv_h,
\qquad F=\sum_{i=1}^{59}v_iv_i^{\mathsf T}.
\]

The heavy principal block and \(\varepsilon^{\mathsf T}s=0\) give \(\|g\|=1\) and \(\langle g,v_h\rangle=s_h\) on \(T\). Every light coordinate has pairing zero with \(g\), by the forced support-edge signs.

For a coordinate \(j\) with \(c_j=0\), the full kernel equation gives

\[
\sum_{h\in T}\varepsilon_hS_{jh}=0.
\]

Both four-entry sign vectors \((\varepsilon_hs_h)_{h\in T}\) and \((\varepsilon_hS_{jh})_{h\in T}\) therefore have two positive and two negative entries. Their scalar product belongs to \(\{-4,0,4\}\). Consequently,

\[
\langle g,v_j\rangle=\tfrac14\sum_{h\in T}s_hS_{jh}\in\{-1,0,1\}.
\]

It follows that the frame energy

\[
E=\langle g,Fg\rangle=\sum_{i=1}^{59}\langle g,v_i\rangle^2
\]

is an integer. On the simple Gram directions corresponding to eigenvalues 7, 14, and 15 of \(S\), the squared components of \(g\) are, respectively,

\[
\frac67,\qquad
\tau=\frac{(\sum_{h\in T}s_h)^2}{16\cdot105}\leq\frac1{105},
\qquad 0.
\]

Indeed, the coordinate components of \(v_i\) in those directions are \(b_i/\sqrt{42},z_i/\sqrt{105},c_i/\sqrt2\). The weighted sum defining \(g\) therefore has 7-component \(6/\sqrt{42}\), while its 15-component vanishes by \(\varepsilon^{\mathsf T}s=0\).

The remaining squared norm \(1/7-\tau\) lies in the Gram eigenspaces with eigenvalues fourteen, sixteen, and eighteen. Hence

\[
\frac{86}{7}
\leq\frac{86}{7}+5\tau
\leq E
\leq\frac{90}{7}+\tau
\leq\frac{193}{15}.
\]

This interval lies strictly between twelve and thirteen, contradicting the integrality of \(E\). Therefore \(r=4\) is impossible and the global bound \(n_{322}\leq3\) follows.

## Full count compatibility

The following two count points use the complete domains \(I_0,I_2\). Unlisted types in those domains have count zero at the displayed point. Each ordinary polynomial begins with coefficient triple \((1,1,-8)\); the four remaining coefficients are shown to make the complete target check explicit.

| Ordinary type | Branch-0 count | Branch-2 count | Cubic | Quadratic | Linear | Constant |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 15 | 22 | -5 | 18 | 5 | -10 |
| 6 | 11 | 0 | -4 | 17 | 0 | -4 |
| 7 | 3 | 6 | -4 | 17 | 1 | -6 |
| 17 | 0 | 14 | -4 | 18 | 1 | -7 |
| 22 | 16 | 0 | -4 | 19 | 1 | -10 |
| 42 | 0 | 3 | -3 | 15 | 3 | -7 |
| 53 | 0 | 2 | -3 | 16 | -1 | -3 |
| 59 | 2 | 0 | -3 | 16 | 1 | -6 |
| 68 | 1 | 0 | -3 | 17 | -2 | -4 |
| 69 | 0 | 3 | -3 | 17 | -1 | -7 |
| 102 | 11 | 0 | -2 | 13 | 2 | -4 |
| 113 | 0 | 6 | -2 | 14 | -1 | -3 |
| 322 | 0 | 3 | 0 | 14 | -4 | -4 |

Both count columns sum to fifty-nine, and each weighted tail sums to \((-226,1004,116,-432)\). Thus each satisfies the full target \((59,59,-472,-226,1004,116,-432)\). Their simple-eigenvector squared norms are

\[
\begin{array}{c|ccc}
&\|z\|^2&\|y\|^2\ \text{or}\ \|b\|^2&\|c\|^2\\ \hline
\text{branch }0&1995&126&30\\
\text{branch }2&1995&504&40
\end{array}
\]

The high-type count is zero in each example, and the branch-2 example has \(n_{322}=3\). The branch-0 example is the already saved [common-orthogonality witness](spectral_rank_one_core_remaining_witness.json), now checked directly against the full target and new capacity. The branch-2 example is a new hand-constructed point; it is not obtained by declaring the previous witness support to be the full domain.

For reproducibility, the following common signs realize the pairwise orthogonality. The first sign is that of \(y\) in branch 0 or \(b\) in branch 2; the second is that of \(c\). Entries are counts. A sign attached to a zero coordinate has no mathematical effect.

| Branch | Type | \((+,+)\) | \((+,-)\) | \((-,+)\) | \((-,-)\) |
| --- | --- | ---: | ---: | ---: | ---: |
| 0 | 0 | 5 | 0 | 10 | 0 |
| 0 | 6 | 11 | 0 | 0 | 0 |
| 0 | 7 | 3 | 0 | 0 | 0 |
| 0 | 22 | 9 | 7 | 0 | 0 |
| 0 | 59 | 0 | 1 | 1 | 0 |
| 0 | 68 | 0 | 0 | 0 | 1 |
| 0 | 102 | 1 | 5 | 0 | 5 |
| 2 | 0 | 6 | 0 | 16 | 0 |
| 2 | 7 | 4 | 0 | 2 | 0 |
| 2 | 17 | 2 | 5 | 0 | 7 |
| 2 | 42 | 1 | 1 | 1 | 0 |
| 2 | 53 | 1 | 0 | 0 | 1 |
| 2 | 69 | 1 | 1 | 1 | 0 |
| 2 | 113 | 2 | 1 | 1 | 2 |
| 2 | 322 | 0 | 2 | 0 | 1 |

Using the complete unsigned tables from the preceding note, the branch-0 cross products are

\[
z^{\mathsf T}y=3-25-5+27=0,\qquad
z^{\mathsf T}c=-9-5+14=0,\qquad
y^{\mathsf T}c=3-4+1=0.
\]

The branch-2 cross products are

\[
z^{\mathsf T}b=-100+36+25+33+6=0,\qquad
z^{\mathsf T}c=-10+5+11-6=0,\qquad
b^{\mathsf T}c=4-5+6-3+10-12=0.
\]

Thus the combined count, norm, common-orthogonality, and capacity conditions are feasible in both branches. These examples certify only those necessary conditions. They are not Seidel matrices, Gram realizations, or certificates satisfying the eigenvector row equations or positive semidefinite residuals. In particular, the global \(n_{322}\leq3\) proof supplies new information beyond the earlier saved branch-2 witness with \(n_{322}=4\), but it does not close branch 2.

## Artifact boundary

This extension changes no old evidence, enumeration, count table, canonical output, or summary. It inherits the frozen raw inputs identified in the preceding note. The additional saved witness file read for the branch-0 example has SHA-256 `84c4a12d1f822e9f9ebb89a2f54479de531545bd53ec2102c4b33455ae2071e9`.

At creation of this extension, the unchanged preceding hand note has SHA-256 `31eb7cb2d6ef9005f13223d8c8791dcd964e5ae02873b8c0e7a4f4df56fc6af5`, and its unchanged capacity audit has SHA-256 `e85732955904123284f0347ed19fe30977ef819797dc035571e831fb46d34eb6`.
