# Source 146 closure theory audit

**Independent hand theory verdict: PASS, conditional on the frozen projector data and the separately audited follow-on count reduction specified below.** The remaining fourteen vertices force a positive semidefinite matrix to have rank twelve. Two explicit columns in its Gram factor would then be orthogonal in the pseudoinverse inner product, although positivity of the inverse on their supporting graph components makes that inner product strictly positive. This excludes the remaining count regime.

This is a theory audit. No new numerical PASS is asserted, and no mathematical program, arithmetic replay, sign enumeration, integer-count enumeration, graph search, or internet search was used in this review.

## Dependency and scope

The source is 146, norm class 3, number-field class 0, compact branch 1, support case 2, family `rank_one`, original source `spectral_rank_one_odd.json`, and projection joint class 1. The [frozen preflight note](spectral_number_field_pair_support_146_preflight.md) records the projector normalization, the four type-10 simplex, and the earlier restrictions. Its [kernel output](spectral_number_field_pair_support_146_preflight.json) is bound by SHA-256 `add454d71456650c192b4935311dda9cee30d5e089ca679132df58a98c552b31`; the [independent arithmetic audit result](spectral_number_field_pair_support_146_preflight_numeric_audit.json) is bound by SHA-256 `231fba96790114e1e48d3326f924f95607b66afee098fe6b64bdef5ef5f07bb0`.

The [separate follow-on theory audit](spectral_number_field_pair_support_146_followon_audit.md), SHA-256 `6ab3b4f95560ad7a8f1c7666cd6634029ea3117c94b9a791a608667640006838`, supplies the unique remaining parameters

\[
(t,u,v,w)=(2,0,2,0),
\qquad
n_{16}=10,\quad n_{29}=2,\quad n_{110}=2.
\]

That count proof is a dependency of this closure audit and is not reconstructed here. The [combined closure note](spectral_number_field_pair_support_146_closure.md) integrates the count reduction with the present obstruction. The closure uses the principal block on precisely these fourteen vertices. The relative rational-7 signs of the two type-110 vertices are unnecessary for the argument. The earlier exclusion of source 146's norm-class-0 alternative also remains an inherited dependency. Accordingly, whole-source exclusion follows by combining this conditional closure with those prior reductions; this audit alone does not replace their coverage certificates.

## Projector normalization

Use the global coordinate switch already fixed by the cubic frame construction. On the selected vertices, let \(X_{13}\) be a Gram factor of \(18P_{13}\), let \(p_v\) be a Gram vector for \(16P_{11}\), and let \(h\) be the single Gram column for \(12P_7\). The spectral identity is

\[
S+5I=C+12P_7+16P_{11}+18P_{13},
\]

where \(C\) is the weighted cubic projector term. The characteristic polynomial gives \(\operatorname{rank}X_{13}\le6\). The rank-one column has the global normalization

\[
h_v=\frac{\sigma_v}{\sqrt3}
\quad\text{for types }16,29,
\qquad
h_v=\frac{2\sigma_v}{\sqrt3}
\quad\text{for type }110,
\qquad \sigma_v\in\{\pm1\}.
\]

These signs remain individual vertex signs. No two signs are identified merely because their vertices have the same type. The displayed magnitudes belong to the Gram factor of \(12P_7\), rather than to an unscaled unit eigenvector.

The bound \(\operatorname{rank}(p_v)\le3\) on this selected block follows from the frozen type-10 simplex. Its four vectors, in the \(16P_{11}\) scaling, have Gram matrix \(4I_4-J_4\), sum to zero, and span a three-dimensional subspace \(W\). A type-16 or type-29 vertex has four inner products with these simplex vectors equal to Seidel signs: the corresponding cubic entries vanish, and the type-10 rows of \(P_7\) and \(P_{13}\) vanish. Their sum is zero, so the sign column has two entries of each sign. Since \(4I_4-J_4\) acts by four on the zero-sum subspace, the squared norm of the projection onto \(W\) is

\[
\frac{1}{4}\left\|(1,1,-1,-1)^{\mathsf T}\right\|^2=1.
\]

The total squared \(16P_{11}\)-norm of either type is also one. Thus all type-16 and type-29 vectors lie in \(W\). Type 110 has zero \(P_{11}\) diagonal, hence its entire Gram vector is zero. This proves the required rank bound without any classification or enumeration of axis assignments.

## Switched positive semidefinite matrix

In type order \((16,29,110)\), the frozen weighted cubic kernel is

\[
C_{\mathrm{type}}=
\begin{pmatrix}
1&1&-1\\
1&15/7&-9/7\\
-1&-9/7&11/7
\end{pmatrix}.
\]

Switch only the selected type-110 coordinates, and put a prime on each resulting switched matrix or Gram factor. This changes each affected rational-7 sign individually; it imposes no equality among signs. Let \(a\) be the indicator column of type 110, let \(t\) be the indicator column of type 29, and put

\[
b=t+\frac14a.
\]

Subtracting the all-ones matrix after this switch gives the exact entrywise factorization

\[
C'-J=\frac87bb^{\mathsf T}+\frac12aa^{\mathsf T}.
\]

Indeed, the only nonzero type entries of \(C'-J\) are \(8/7\) on \((29,29)\), \(2/7\) on \((29,110)\), and \(4/7\) on \((110,110)\); the proposed factorization has exactly these entries, including the diagonal.

Let \(A\) be the adjacency matrix whose edges are the negative off-diagonal entries of the switched Seidel matrix \(S'\). It is the adjacency matrix of a simple undirected graph. On the fourteen selected vertices,

\[
\begin{aligned}
R&=S'+5I-J=4I-2A\\
&=X'_{13}(X'_{13})^{\mathsf T}
  +pp^{\mathsf T}+h'(h')^{\mathsf T}
  +\frac87bb^{\mathsf T}+\frac12aa^{\mathsf T}
  =FF^{\mathsf T}\succeq0,
\end{aligned}
\]

where \(p\) may be written in three columns, and

\[
F=\left[
X'_{13}\ \ p\ \ h'\ \ \sqrt{8/7}\,b\ \ a/\sqrt2
\right]
\]

has at most \(6+3+1+1+1=12\) columns. Zero columns may be added to give exactly twelve columns. Consequently,

\[
\operatorname{rank}R\le12,
\qquad \dim\ker R\ge2.
\]

## Singular component count

On any connected component, positivity of \(4I-2A\) gives \(\rho(A)\le2\). The corresponding block of \(R\) is singular exactly when \(\rho(A)=2\). By the Perron–Frobenius theorem, such a connected component has a one-dimensional kernel spanned by a vector strictly positive on that component. Therefore the nullity of \(R\) is exactly its number of singular connected components.

For a kernel vector \(x\), the Gram decomposition gives \(F^{\mathsf T}x=0\), in particular \(b^{\mathsf T}x=0\). Since \(b\) is nonnegative and positive precisely at types 29 and 110, the positive kernel of a singular connected component can contain only type-16 vertices.

A singular component contains at least four vertices. A connected simple graph on at most two vertices has spectral radius less than two. On three vertices, only the triangle has spectral radius two, and its positive kernel for \(4I-2A\) is the all-ones vector. But \((h')^{\mathsf T}x=0\) would then require three type-16 coordinates, each equal to \(\pm1/\sqrt3\), to sum to zero. This is impossible. The type-110 switch does not affect those type-16 coordinates.

There are only ten type-16 vertices, so there are at most two singular connected components. Together with the lower bound on nullity, this yields

\[
\dim\ker R=2,
\qquad \operatorname{rank}R=12.
\]

No classification of graphs with spectral radius two is required beyond the elementary case of at most three vertices.

## Pseudoinverse contradiction

Since \(R=FF^{\mathsf T}\) has rank twelve, its fourteen-by-twelve factor \(F\) has full column rank. For the Moore–Penrose pseudoinverse \(R^+\),

\[
F^{\mathsf T}R^+F=I_{12}.
\]

Taking the off-diagonal entry corresponding to the final two columns of \(F\) forces

\[
b^{\mathsf T}R^+a=0.
\]

On every nonsingular connected component, \(\rho(A)<2\), so its inverse has the convergent entrywise nonnegative expansion

\[
(4I-2A)^{-1}
=\frac14\sum_{k=0}^{\infty}(A/2)^k\ge0.
\]

Both \(a\) and \(b\) vanish on singular components, as those components contain only type-16 vertices. Hence their pseudoinverse inner products involve only the displayed nonsingular inverse blocks. Since \(b\ge a/4\ge0\) entrywise and \(a\ne0\),

\[
b^{\mathsf T}R^+a
\ge\frac14a^{\mathsf T}R^+a
>0.
\]

The final inequality holds because the nonsingular blocks are positive definite and \(a\) is a nonzero vector supported on them. This contradicts the zero inner product forced by full column rank and completes the closure.

## Audit status

The reviewer independently checked the cubic factorization, all rank and nullity implications, the positive-kernel support argument, the three-vertex obstruction, the pseudoinverse identity, and the strict positivity argument by hand. The selected-block rank bound for \(P_{11}\) was also checked directly from the frozen simplex normalization. Individual rational-root signs remain free throughout the proof.

The verdict is a conditional independent theory PASS for this closure step. Acceptance of the separately hand-audited unique-count reduction and the frozen kernel makes the remaining norm-class-3 regime impossible. Combining that result with the inherited norm-class-0 exclusion closes source 146. No numerical verification was performed for this new closure step, and no earlier numerical certificate was replayed or modified. Documentation reads and writes and a SHA-256 binding of this new audit are the only tool-assisted operations associated with this audit record.
