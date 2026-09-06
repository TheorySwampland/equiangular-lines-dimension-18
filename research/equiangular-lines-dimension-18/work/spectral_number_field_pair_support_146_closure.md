# Source 146 closure

The remaining source-146 count regime leads to a fourteen-vertex positive semidefinite matrix with two incompatible pseudoinverse inner products. A short sign-capacity argument first fixes the counts. The resulting matrix then has rank exactly twelve: its Gram factor forces an inner product to vanish, while nonnegative inverses on graph components force it to be positive.

The [count-reduction theory review](spectral_number_field_pair_support_146_followon_audit.md), the [independent closure theory review](spectral_number_field_pair_support_146_closure_audit.md), the [bounded scalar production](spectral_number_field_pair_support_146_closure.json), and the [independent scalar audit](spectral_number_field_pair_support_146_closure_numeric_audit.json) all pass. The new result excludes the whole source-146 parent, including a verified binding to every inherited branch. The six earlier source-146 preflight files remain unchanged.

## Inherited coverage

Source 146 has

\[
\chi_S(x)=(x+5)^{41}(x-7)(x-11)^8(x-13)^6q(x),
\qquad q(x)=x^3-32x^2+329x-1094.
\]

The [frame extension](spectral_number_field_projection_frame_extension.json) and [its independent audit](spectral_number_field_projection_frame_extension_audit.json) covered all field-frame alternatives. Its norm-class-7 leaf was infeasible. The retained norm-class-0 leaf was subsequently excluded by the [cross-factor count certificate](spectral_number_field_cross_factor.md), which forces the nonintegral occurrence \(n_{121}=1/2\).

The other retained leaf has norm class 3, number-field class 0, compact inherited branch 1, support case 2, family rank_one, source spectral_rank_one_odd.json, source SHA-256 669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e, and projection joint class 1. Its full allowed order is

\[
I=(0,2,3,10,12,16,25,29,44,101,110,132).
\]

The frozen [B24 partial result](spectral_number_field_pair_support_146_preflight.md) and [its independent numerical audit](spectral_number_field_pair_support_146_preflight_numeric_audit.json) leave only

\[
u=w=0,\qquad 1\le t\le2,\qquad 4-t\le v\le3,
\qquad (t,u,v,w)=(n_{29},n_{101},n_{110},n_{132}),
\]

with integer occurrence counts. In particular, \(2\le v\le3\). All thirteen original ordinary-plus-frame equalities and all twelve allowed columns remain in force. The new argument uses

\[
n_{16}=16-t-2v,\qquad n_{25}=10-t-v,
\qquad n_{16}-n_{25}=6-v.
\]

No count tuple or vertex-sign assignment is enumerated. The older result's false source146_excluded flag and the older audit's false source146_whole_parent_excluded flag record their earlier scope and are preserved.

## Exclusion of a same-sign type-110 pair

Use the global switch fixed by the cubic frame. Write \(P_7,P_{11},P_{13}\) for the rational spectral projectors and \(C=(S+5I)Q\) for the weighted cubic projector term. Then

\[
S+5I=C+12P_7+16P_{11}+18P_{13}.
\]

The rational-7 projector retains an individual sign \(\sigma_x\in\{\pm1\}\) at each supported vertex:

\[
(P_7)_{xy}=\frac{\sigma_x\sigma_y a_i a_j}{36},
\qquad
a_I=(0,1,0,0,0,1,1,1,0,1,2,2).
\]

These signs may differ within a deletion type. The frozen local certificate permits at most two type-110 vertices of each sign.

Suppose two type-110 vertices have the same sign \(\varepsilon\). In a Gram representation of \(18P_{13}\), their squared norms are \(44/21\), and their inner product is \(-40/21\). Their sum \(U\) therefore satisfies

\[
\|U\|^2=2\left(\frac{44}{21}-\frac{40}{21}\right)=\frac8{21}.
\]

A type-16 vertex has squared norm \(8/3\) in this Gram representation. Its cross entry against either type-110 vertex is fixed by the spectral identity because the type-110 \(P_{11}\) row vanishes. Since \(c_{16,110}=-1\), an opposite rational-root sign would give

\[
18(P_{13})_{xy}
=s+1+\frac23
\in\left\{\frac23,\frac83\right\},
\qquad s\in\{\pm1\}.
\]

The value \(8/3\) violates the individual Cauchy bound:

\[
\frac83\frac{44}{21}-\left(\frac83\right)^2=-\frac{32}{21}<0.
\]

Both cross entries would therefore be \(2/3\), making \((U,y)=4/3\). This also violates Cauchy:

\[
\frac8{21}\frac83-\left(\frac43\right)^2=-\frac{16}{21}<0.
\]

Consequently every type-16 vertex must have the same sign \(\varepsilon\) as the assumed type-110 pair.

For a supported type, put \(z_i=\sum_{x:\,t(x)=i}\sigma_x\). Orthogonality between the rational-7 and cubic eigenspaces gives \(\sum_i a_i z_i\beta_i=0\). The exact functional \(L=(1/2,4,33)\) on its constant, linear, and quadratic coefficient rows evaluates on the full twelve-column domain to

\[
(0,0,0,0,0,1,1,0,0,-1,-1,1).
\]

Thus the complete relation is

\[
z_{16}+z_{25}-z_{101}-z_{110}+z_{132}=0.
\]

The already-proved absences \(u=w=0\) remove the type-101 and type-132 terms, giving \(z_{25}=z_{110}-z_{16}\). Because the assumed same-sign pair fills its sign class, the remaining \(v-2\) type-110 vertices have sign \(-\varepsilon\). Hence

\[
z_{110}=(4-v)\varepsilon,\qquad z_{16}=n_{16}\varepsilon.
\]

It follows that

\[
|z_{25}|=n_{16}-(4-v)
=n_{25}+2>n_{25},
\]

which is impossible. This single argument excludes every same-sign type-110 pair throughout the remaining count regime.

There are only two signs, so \(v\le2\). The inherited lower bound gives \(v=2\), and \(t+v\ge4\), \(t\le2\) force \(t=2\). The two type-110 signs are opposite. The full count vector is now

\[
(t,u,v,w)=(2,0,2,0),
\qquad
n_I=(24,10,0,4,0,10,6,2,1,0,2,0).
\]

The fourteen-vertex argument below only needs these counts; it does not need to assume the two type-110 signs are opposite.

## Fourteen-vertex matrix

Select all ten type-16 vertices, both type-29 vertices, and both type-110 vertices. The frozen cubic type kernel on these three types is

\[
C_{\mathrm{type}}=
\begin{pmatrix}
1&1&-1\\
1&15/7&-9/7\\
-1&-9/7&11/7
\end{pmatrix}.
\]

On this principal block, \(P_{13}\) has rank at most six and \(P_7\) has rank at most one. The restricted \(P_{11}\) rank is at most three. Indeed, the four type-10 vectors in the \(16P_{11}\) Gram representation form the simplex \(4I-J\). Every type-16 and type-29 vector has total squared norm one and squared projection one onto that simplex span, so it lies in the same three-dimensional space. The type-110 \(P_{11}\) vectors vanish.

Switch just the two selected type-110 coordinates and denote the switched matrices by primes. Let \(a\) indicate type 110, let \(\mathbf t\) indicate type 29, and put

\[
b=\mathbf t+\frac14a.
\]

The switched cubic kernel has the exact positive semidefinite remainder

\[
C'-J=\frac87bb^{\mathsf T}+\frac12aa^{\mathsf T}.
\]

This identity holds for every pair in the block, including the diagonal. Its nonzero type entries are \(8/7\) on \((29,29)\), \(2/7\) on \((29,110)\), and \(4/7\) on \((110,110)\).

Let \(A\) be the simple graph adjacency matrix whose edges are the negative switched Seidel entries. This graph is used only in the proof; no adjacency matrix or graph is generated computationally. Since \(S'=J-I-2A\), the matrix

\[
\begin{aligned}
R&=S'+5I-J=4I-2A\\
&=18P'_{13}+16P'_{11}+12P'_7
  +\frac87bb^{\mathsf T}+\frac12aa^{\mathsf T}
\end{aligned}
\]

is positive semidefinite. It has a Gram factor

\[
F=\left[X_{13}\ \ X_{11}\ \ h\
\sqrt{8/7}\,b\ \ a/\sqrt2\right],
\qquad R=FF^{\mathsf T},
\]

with at most \(6+3+1+1+1=12\) columns. Padding with zero columns if necessary gives exactly twelve. Therefore

\[
\operatorname{rank}R\le12,\qquad \dim\ker R\ge2.
\]

## Exact nullity

Every connected component of \(A\) has spectral radius at most two. A singular block of \(R\) has spectral radius exactly two and, by Perron–Frobenius, a one-dimensional kernel spanned by a vector positive throughout that component. Hence the nullity of \(R\) equals the number of singular connected components.

Every kernel vector \(x\) satisfies \(F^{\mathsf T}x=0\), including \(b^{\mathsf T}x=0\). Since \(b\) is nonnegative and positive exactly on types 29 and 110, a singular connected component can contain only type-16 vertices.

Such a component has at least four vertices. A simple connected graph on fewer than three vertices has spectral radius below two. The only three-vertex graph with spectral radius two is the triangle, whose kernel vector for \(4I-2A\) is the all-ones vector. The \(12P_7\) Gram coordinate at a type-16 vertex is \(\sigma_x/\sqrt3\), so orthogonality to that kernel would require three signs to sum to zero. This is impossible. No classification of larger graphs is needed.

Only ten type-16 vertices are available. Thus there are at most \(\lfloor10/4\rfloor=2\) singular components. Combining this upper bound with the previous lower bound gives

\[
\dim\ker R=2,\qquad \operatorname{rank}R=12.
\]

## Contradictory pseudoinverse inner product

The fourteen-by-twelve Gram factor \(F\) now has full column rank. Its Moore–Penrose identity is

\[
F^{\mathsf T}R^+F=I_{12}.
\]

The final two columns therefore require

\[
b^{\mathsf T}R^+a=0.
\]

Both \(a\) and \(b\) vanish on singular connected components. On each remaining component, \(\rho(A)<2\), so

\[
(4I-2A)^{-1}
=\frac14\sum_{k\ge0}(A/2)^k
\]

is entrywise nonnegative. Since \(b\ge a/4\ge0\) and \(a\) is a nonzero vector supported on these positive definite blocks,

\[
b^{\mathsf T}R^+a
\ge\frac14a^{\mathsf T}R^+a
>0.
\]

This contradicts the zero inner product forced by full column rank. The final norm-class-3 regime is impossible. Together with the complete inherited exclusion of the other leaves and the passed independent scalar and binding audit, this excludes the whole source-146 parent.

## Verification scope

The [scalar producer](spectral_number_field_pair_support_146_closure.py) evaluates only the new certificate. It inherits the old complete count rank, all 78 pair domains, and their independent audit without replaying those calculations. Its new scalar work checks the selected cubic kernel, the two opposite-sign type-16/type-110 cases, the same-sign pair-sum Cauchy inequality, the full twelve-column orthogonality functional, the forced count vector against all thirteen saved equalities, the three-by-three switched cubic remainder, and the integer rank/nullity budget. It does not construct an unknown graph or \(R\), run an LP, classify graph components, or enumerate count or sign assignments.

The follow-on count theory audit is frozen at SHA-256 6ab3b4f95560ad7a8f1c7666cd6634029ea3117c94b9a791a608667640006838. The independent closure theory audit is frozen at SHA-256 e6efd5a5c9ef4be683869e6819c8bd525205d2831b9702c29a89c9d77dbd0232. These reviews justify the sign-capacity interpretation, the simplex rank restriction, positive Perron kernels, the odd triangle obstruction, the full-column pseudoinverse identity, and strict positivity of the inverse pairing.

Exactly one scalar production pass and one [independent scalar audit](spectral_number_field_pair_support_146_closure_numeric_audit.py) were executed. Each had a two-CPU-second limit including imports and output and a 1.5-second working deadline. Production used 0.098065 CPU seconds before output and 0.098573 after output; external timing was 0.16 seconds real, 0.08 user, and 0.02 system. The independent audit used 0.081621 CPU seconds before output; external timing including output was 0.15 seconds real, 0.06 user, and 0.02 system. Both exited successfully, and neither was replayed.

The audit verified all 180 producer input bindings, every new scalar certificate, the twelve-column functional, the forced count vector against all thirteen inherited equations, the selected cubic decomposition, and the rank/nullity constants. Its audit_complete, independent_scalar_arithmetic_pass, source146_norm3_excluded, and source146_whole_parent_excluded fields are true, with failure null. The earlier count rank and 212 local cases were inherited from their frozen independent audit; no graph, unknown matrix, LP, or sign/count assignment enumeration was run. All earlier B24 preflight files and both new hand-review files remain frozen. The global exclusion list is maintained separately.

The scalar artifact SHA-256 bindings are:

| Artifact | SHA-256 |
|---|---|
| [Producer](spectral_number_field_pair_support_146_closure.py) | 45442427c13cadec7d40c3a5d7d7459fa5e7decef27a4c62cfb1d90c65c96602 |
| [Production result](spectral_number_field_pair_support_146_closure.json) | e2714f206fe02673f6527c99f24d1263b51e533b83ef396bddac02428895c2e3 |
| [Independent auditor](spectral_number_field_pair_support_146_closure_numeric_audit.py) | af72107c6bc34457bdd414be54ed4dcf6aefdaf268c666f0690b6ecf5fcc695a |
| [Independent audit result](spectral_number_field_pair_support_146_closure_numeric_audit.json) | 5594b549ca03620892cef59a7f7054b96a4fd1556707d66e89d4f5cba13345a5 |
