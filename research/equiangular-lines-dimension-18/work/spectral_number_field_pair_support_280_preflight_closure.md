# Source-280 projection frame exclusion

Source 280 is excluded within the inherited complete spectral/deletion framework. Its sole retained field leaf forces two coordinates of type 742, while a positive semidefinite projector sum permits at most one. The [independent numerical audit](spectral_number_field_pair_support_280_preflight_audit.json) passes, and the argument has a separate [theory audit](spectral_number_field_pair_support_280_preflight_theory_audit.md). This is a parent-spectrum exclusion; it makes no assertion about other parents.

The excluded characteristic polynomial is

\[
\chi(x)=(x+5)^{41}(x-11)^{13}(x-9)(x-15)q(x),
\qquad q(x)=x^3-38x^2+463x-1786.
\]

## Complete count certificate

The frozen [projection-frame extension](spectral_number_field_projection_frame_extension.json) and [its audit](spectral_number_field_projection_frame_extension_audit.json) retain exactly one source-280 leaf: norm class 7, number-field class 0, inherited branch 2, support case 6, original rank-one joint class 5. Its complete type order is

\[
I=(0,13,21,24,36,249,393,711,742,874,933).
\]

The [preflight note](spectral_number_field_pair_support_280_preflight.md) gives all ordinary columns and cubic square-root certificates. The [new diagnostic](spectral_number_field_pair_support_280_preflight.json) and its independent audit retain all 13 ordinary/frame equations and all 11 types. Their coefficient and augmented ranks are 7, with the complete four-parameter affine solution recorded. No conclusion is drawn from the stored sample witness alone.

Let \(\beta_t=u_t+v_t\theta+w_t\theta^2\) be the frozen field square root, where \(q(\theta)=0\). The quadratic function

\[
f(u,v,w)=\frac12(v+21w)(-u-11v-125w)
\]

is exactly the indicator of type 742 on this complete type list. It is unchanged by negating a chosen square root. The six frame equations, in their stored order \((00,01,02,11,12,22)\), admit the integer multiplier

\[
\boxed{(0,-2,-42,-11,-356,-2625).}
\]

It evaluates the eleven type columns as

\[
(0,0,0,0,0,0,0,0,128,0,0),
\]

and its value on the frame target is

\[
-2(-232446)-42(10582)-11(90286)-356(-4134)-2625(190)=256.
\]

Therefore every count vector in the complete leaf satisfies

\[
\boxed{n_{742}=2.}
\]

This six-row certificate requires neither a feasibility solver nor a count-vector enumeration. The independent audit reconstructs the scaled frame columns and target from the raw field data and checks each multiplier product.

## Projector capacity

The entire minimal polynomial is

\[
m(x)=(x+5)(x-9)(x-11)(x-15)q(x).
\]

If \(Q_t\) is an ordinary deletion type, write \(h_t(x)=64Q_t((x-11)/2)\). For type 742,

\[
Q_{742}(y)=y^6-y^5-10y^4+12y^3+12y^2-10y.
\]

Its three relevant evaluations and the full-minimal-polynomial derivatives are

\[
\begin{array}{c|ccc}
\lambda&9&11&15\\\hline
Q_{742}((\lambda-11)/2)&2&0&-4\\
m'(\lambda)&5376&-5120&-7680.
\end{array}
\]

Thus the corresponding orthogonal projectors have diagonal entries

\[
(P_9)_{ii}=\frac1{42},\qquad
(P_{11})_{ii}=0,\qquad
(P_{15})_{ii}=\frac1{30}.
\]

The two simple rational eigenvalues are joined by value, not by their positions in the input arrays: the original rank-one record orders them as \((9,15)\), whereas another factor record uses the reverse order. In particular, the negative derivative at 15 is paired with its negative raw diagonal \(h_{742}(15)=-256\), yielding a positive projector diagonal.

The simple-cubic frame argument supplies coordinate signs common to all three embeddings. Switch the Seidel matrix by those signs, so that the weighted cubic projector has entries

\[
G_{ij}=g_{t(i),t(j)}
=\operatorname{Tr}_{K/\mathbb Q}
\left((\theta+5)\frac{h_0(\theta)}{m'(\theta)}
\beta_{t(i)}\beta_{t(j)}\right).
\]

Coordinates of the same type have the same coefficient vector after this switch. Spectral decomposition gives

\[
S+5I=G+14P_9+16P_{11}+20P_{15}.
\]

Taking the diagonal at type 742 shows

\[
g_{742,742}
=5-14\left(\frac1{42}\right)-20\left(\frac1{30}\right)=4.
\]

This value is independently checked by the raw field trace. For example, with \(v=8\operatorname{coeff}(\beta_{742})=(2,-13,1)\),

\[
T_5=\frac15
\begin{pmatrix}
7&92&1222\\
92&1222&16342\\
1222&16342&219522
\end{pmatrix},
\qquad
\frac1{64}v^{\mathsf T}T_5v=4.
\]

Now put

\[
R=14P_9+16P_{11}+20P_{15}\succeq0.
\]

Two distinct type-742 coordinates would give the principal block

\[
R[\{i,j\}]=
\begin{pmatrix}
1&s-4\\
s-4&1
\end{pmatrix},
\qquad s=S_{ij}\in\{-1,1\}.
\]

Its determinant is \(-24\) for \(s=-1\) and \(-8\) for \(s=1\), contradicting positive semidefiniteness. Hence

\[
\boxed{n_{742}\le1.}
\]

Together with the forced count \(n_{742}=2\), this excludes every possible realization of the sole leaf and therefore excludes source 280.

## Sign scope and independent verification

The proof does not identify the coordinate signs at eigenvalues 9 and 15. The diagnostic retains two independent signs \(\sigma_i,\tau_i\) at every coordinate. In the normalized magnitude notation of the preflight, it uses

\[
P_9=aa^{\mathsf T}/42,\quad a_i=\sigma_iA_{t(i)},
\qquad
P_{15}=bb^{\mathsf T}/30,\quad b_i=\tau_iB_{t(i)}.
\]

All 66 unordered type pairs and all eight local choices of the Seidel sign and the two rational sign products are recorded, for 528 fixed tests. These pair choices are not treated as independently assignable signs on a graph. The two cubic orthogonality conditions and the mutual condition \(a^{\mathsf T}b=0\) remain necessary for any realization. The capacity proof above already fails before those additional conditions are needed.

The [independent auditor](spectral_number_field_pair_support_280_preflight_audit.py) did not read or replay the [producer implementation](spectral_number_field_pair_support_280_preflight.py). Using its own polynomial Euclid and multiplication-map trace calculations, it reconstructs \(h_t/m'\), all 11 cubic square identities, the complete count matrix and target, the affine parametrization, all projector diagonals, all 66 kernel entries and 528 local tests, and the short count/capacity contradiction. Complete earlier enumeration is inherited through the frozen audited input chain; the audit verifies the full surviving leaf and its original rational-branch identity.

The producer and auditor each ran once, each with a 1.5-second working deadline and a two-second total process CPU limit including output. Both exited successfully. The producer's checkpoint through JSON output was 0.067600 CPU seconds; the auditor's was 0.079497 seconds. Their sum is 0.147097 seconds, including imports and JSON writing but excluding final completion-line printing, interpreter teardown and launcher overhead. The respective checkpoints through hashing the outputs were 0.067731 and 0.079534 seconds. There was no LP, global sign search, count enumeration or numerical rerun.

The producer output is frozen at SHA-256 `4d2b0cc5e8aa38bfa0b49cd8d26b748f286330c8a556fc581a5a89818f0f17d9`. Its historical independent-audit-pending fields remain unchanged. The separate completed audit output has SHA-256 `195ef497f8fa7a5c07158b3f9bc683bd8bd3b1ccd9e0c1d80d79d93c27d61675` and records the verified source exclusion.
