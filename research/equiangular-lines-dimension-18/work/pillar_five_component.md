# Five-core pillar component

## Scope

Assume that 59 vectors have squared norm 5, mutual inner products in \(\{1,-1\}\), span dimension at most 18, and maximum switching-negative clique size exactly 5. Fix a negative five-clique as the core. This note gives independent component restrictions for this conditional branch. It does not exclude the entire branch.

The main independent results are the positive-kernel height congruence and exclusion of a \(\widetilde D_{13}\) component. An elementary auxiliary argument gives big-pillar size at most 15 without invoking the full classification of graphs of spectral radius at most 2. The final subsection records the residual norm table for a conditional 15-point pillar \(3\widetilde D_4\); this table can also be used independently of that size bound.

The exact checks are in [pillar_five_component.py](pillar_five_component.py), with the generated certificate in [pillar_five_component.json](pillar_five_component.json). Only these three files belong to this component calculation.

## Projection

The core Gram matrix is \(6I-J\), with inverse \((I+J)/6\). Orient each noncore vector so that its core sign column has either one or two negative entries. A column with no negative entries would extend the core to a switched negative six-clique, so no other orientation type occurs.

Write \(x=p_x+q_x\), where \(p_x\) is its projection to the core span. A **small pillar** has a singleton negative support \(i\); a **big pillar** has a two-element negative support \(A\). Then

\[
\|p_x\|^2=\frac73,\quad \|q_x\|^2=\frac83
\quad\text{in a small pillar},
\qquad
\|p_x\|^2=1,\quad \|q_x\|^2=4
\quad\text{in a big pillar}.
\]

For distinct big pillars,

\[
p_A\cdot p_B=\frac13\quad (|A\cap B|=1),
\qquad
p_A\cdot p_B=-\frac13\quad (A\cap B=\varnothing).
\]

Consequently, a vector in another big pillar has residual pairings \(\{2/3,-4/3\}\) with the fixed pillar, or their negatives. One may negate this external residual vector when computing its projection norm, so both cases use the first pair of values. This sign choice depends only on the two pillar labels and is uniform throughout a fixed external pillar. For a small singleton label \(i\) and a big label \(A\), the core-projection inner product is 1 when \(i\in A\), and \(1/3\) otherwise.

Within a small pillar, the residual inner product must be \(-4/3\): the alternative \(-10/3\) violates Cauchy–Schwarz. Between distinct small pillars it is \(-2/3\) or \(-8/3\). Thus, if there are \(s\) small-pillar vectors in total,

\[
0\le\left\|\sum q_x\right\|^2
\le\frac83s-\frac23s(s-1)=\frac23s(5-s),
\]

and \(s\le5\).

## Positive kernel

Within a big pillar the residual Gram matrix is \(4I-2A\), where \(A\) is the adjacency matrix of the original negative-pair graph. The graph is triangle-free: a negative triangle, after negating its three vectors, together with the three complementary core vectors would be a negative six-clique. Its Gram matrix is positive semidefinite, so its adjacency spectral radius is at most 2.

For each connected component, Perron–Frobenius implies that the eigenvalue 2, if present, has multiplicity one and a positive eigenvector. Hence every singular connected component has nullity one and a primitive positive integer kernel vector \(z\). Put \(H=\sum z_i\). Pairing \(\sum z_iq_i=0\) with a vector from another big pillar gives, up to sign,

\[
0=\frac23\sum_i z_i(1-3\epsilon_i),
\qquad \epsilon_i\in\{0,1\}.
\]

Therefore

\[
H\equiv0\pmod3.
\]

For a circle, \(z\) is the all-ones vector, so its length is divisible by 3. In the residual rank bound 13, the possible circles are consequently \(C_6,C_9,C_{12}\). The congruence makes no assumption that a negative six-clique exists.

For clarity about the signs, an external big-pillar vector has original negative pairing with one third of a circle if the two labels meet. If the labels are disjoint, it has original positive pairing with one third of the circle. No bound obtained by reversing that second proportion is used here.

## Elementary size bound

The following argument uses only connected nullity one, the circle observation, and the complete tree census on four, five, and six vertices.

A triangle-free singular connected component has at least four vertices: all connected triangle-free graphs on at most three vertices have adjacency spectral radius less than 2. Before applying the height congruence, each singular component therefore costs at least three ranks. If a pillar has \(m\) vertices and \(c\) singular components, then

\[
m-c\le13,\qquad 3c\le13,
\]

so \(m\le17\). If there were only one nonempty big pillar, the whole configuration would have at most \(5+5+17=27\) vectors. Thus in the current 59-point branch every nonempty big pillar has another big pillar available, and the height congruence applies to all its singular components.

If a connected component contains a circle, it is exactly that circle. Indeed, a chord would make the squared norm of the sum of the circle residuals negative. Without chords that sum has squared norm zero, and its pairing with any other vertex is a sum of nonpositive terms, forcing all such terms to vanish. Thus no edge can connect the circle to another vertex.

There is no singular tree on four vertices. The only remaining singular four-vertex component is \(C_4\), whose height 4 fails the congruence. Each singular component now has at least five vertices and costs at least four ranks, giving

\[
c\le3,\qquad m\le16.
\]

For \(m=16\), necessarily \(c=3\) and the residual rank is exactly 13. The component sizes must be either \(5+5+5+1\), or \(5+5+6\). The possibilities on five and six vertices are elementary:

* A component containing a circle is \(C_5\) or \(C_6\); only \(C_6\) passes the height congruence.
* On five vertices, the only singular positive semidefinite tree is the four-leaf star \(\widetilde D_4\). Its positive kernel has centre weight 2 and leaf weights 1, with height 6.
* On six vertices, the only singular positive semidefinite tree consists of two adjacent degree-three vertices, each with two leaf neighbours. The centre weights are 2 and the leaf weights are 1, with height 8, so it is excluded.

The script verifies the tree statements without a graph-classification library: it exhausts all Prüfer sequences on four, five, and six vertices, applies exact rational positive semidefiniteness elimination, and computes the primitive positive kernel. These sequences contain every labelled tree. The singular five-vertex degree sequence \((4,1,1,1,1)\) uniquely specifies the star, and the singular six-vertex sequence \((3,3,1,1,1,1)\) uniquely specifies the double fork. Thus the two 16-point possibilities are exactly

\[
3\widetilde D_4+A_1,
\qquad
2\widetilde D_4+C_6.
\]

## Projection obstruction

Realize the four leaves of \(\widetilde D_4\) as \(2e_i\), and its centre as \(-\sum_i e_i\). For an external big-pillar residual oriented to have pairings \(\{2/3,-4/3\}\), the leaf projection coordinates are \(u_i/3\), with \(u_i\in\{1,-2\}\). Its pairing with the centre requires either all four entries to be 1, or exactly two to be \(-2\). The squared projection norm is respectively \(4/9\) or \(10/9\).

For \(C_6\), use \(q_i=\sqrt2(e_i-e_{i+1})\), with cyclic indices. The six normalized pairings \(t_i\in\{1,-2\}\) sum to zero, so precisely two are \(-2\). Solving \(a_i-a_{i+1}=t_i\) with \(\sum a_i=0\) gives squared projection norms \(8/9,11/9,20/9\). The multiplicities are 3, 6, 6; equivalently, the two exceptional positions have cyclic distance 3, 2, 1.

| Component | Squared projection norm | Number of patterns |
| --- | --- | --- |
| \(\widetilde D_4\) | \(4/9,10/9\) | \(1,6\) |
| \(C_6\) | \(8/9,11/9,20/9\) | \(3,6,6\) |
| \(A_1\) | \(1/9,4/9\) | \(1,1\) |

Different components are orthogonal. A 16-point pillar already spans all 13 residual dimensions. In the first candidate, an external big-pillar vector would therefore have squared norm

\[
\frac{13+6t}{9}\quad\text{or}\quad\frac{16+6t}{9},
\qquad t=0,1,2,3.
\]

In the second it would have squared norm in

\[
\frac{\{8,14,20\}+\{8,11,20\}}9.
\]

Neither set contains 4. This contradicts the existence of another big pillar, and proves **every big pillar has at most 15 points in the current 59-point branch**. This is an independent auxiliary bound, not a claim that size 15 survives other constraints.

## Exclusion of the large double fork

Suppose a pillar contains \(\widetilde D_{13}\). Use the affine roots

\[
\alpha_0=-e_1-e_2,\quad
\alpha_i=e_i-e_{i+1}\ (1\le i\le12),\quad
\alpha_{13}=e_{12}+e_{13},
\qquad q_i=\sqrt2\alpha_i.
\]

They span all 13 residual dimensions. For an external big-pillar vector, after the harmless sign choice described above, let \(a=3q/\sqrt2\) and \(b=2a\). Then \(a\cdot\alpha_i=t_i\in\{1,-2\}\), so

\[
b_{13}=t_{13}-t_{12}\in\{0,3,-3\},
\qquad
b_i-b_{i+1}=2t_i\equiv2\pmod6.
\]

In particular \(b\) is integral. Modulo 3 its coordinates comprise five zeroes, four ones, and four twos. Consequently

\[
\sum_i b_i^2\equiv2\pmod3.
\]

But \(\|q\|^2=4\) requires \(\sum b_i^2=18\|q\|^2=72\), a contradiction. The script independently enumerates all \(2^{13}\) simple-root sign assignments, retains the 975 satisfying the affine-root pairing, and checks this congruence and the absence of projection norm 4.

This component cannot acquire additional small-pillar vectors either. If the singleton label lies in the fixed pair, all its pairings with the component are 0 or \(-2\); the positive kernel forces all to be zero, impossible because the component spans the residual space. Otherwise the same modular argument applies, now requiring \(\sum b_i^2=18(8/3)=48\). Additional vertices of the same big pillar are excluded by the same positive-kernel orthogonality argument. Thus a configuration containing this component has only the five core vectors and its fourteen component vectors, and cannot be the 59-point configuration.

## Conditional three-star table

For a 15-point pillar \(3\widetilde D_4\), its residual span has dimension 12. Let \(t\) count the double-leaf patterns among the three component projections of an external big-pillar vector. Its remaining squared norm is

\[
4-\frac{12+6t}{9}
=\frac83,\ 2,\ \frac43,\ \frac23
\quad\text{for }t=0,1,2,3.
\]

The remaining space is one-dimensional, and all residual inner products and all component projections have rational Gram entries. Hence the product of any two remaining squared norms must be a rational square. The allowed classes of \(t\) are exactly \(\{0,3\}\), \(\{1\}\), and \(\{2\}\); all external big-pillar vectors must use one common class. This finite arithmetic statement is recorded in the certificate. No survival or nonexistence claim for a 15-point pillar is inferred from this table alone.

## Reproduction

Run from the repository root:

```sh
UV_CACHE_DIR=/tmp/codex-uv-cache uv run python research/equiangular-lines-dimension-18/work/pillar_five_component.py
```

The program uses only the Python standard library and writes its sibling JSON. It checks the complete low-order tree census, circle kernels, the projection spectra, the rational-product classes, and the affine \(D_n\) sign tables for \(n=4,7,10,13\). The frozen run passed in 0.101204 seconds of single-process CPU time, as recorded in the certificate. The analytic reduction from these exact checks is given above; the computation does not enumerate or exclude every possible 59-point configuration.
