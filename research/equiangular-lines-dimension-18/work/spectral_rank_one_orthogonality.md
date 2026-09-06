# Joint simple-root orthogonality

Status: new necessary conditions and a completed inexpensive profile, 2026-09-06. The conditions below genuinely use several integer eigenvectors at once and are not implied by checking each pair separately. Their present count-residue relaxation, however, **excludes no additional parent spectrum**. Its frozen historical rank-one baseline has 593 survivors. Separate B17 results subsequently reduce the integrated list to 577; this profile supplies no further reduction and asserts no Seidel realization.

The computation covers all 37 currently retained spectra with at least two simple odd integer roots, including every one of their 169 previously retained square-class branches. It does not choose one favorable rational count witness and treat it as the only possible configuration. All possible common powers of two in the eigenvectors are covered.

## Input and normalization

Let \(S\) be a 59-by-59 Seidel matrix. For a simple integer eigenvalue \(\lambda_j\), the existing [integer rank-one projector argument](spectral_rank_one_general.md) gives

\[
R_j=c_j u_j u_j^{\mathsf T}\in\mathbb Z^{59\times59},\qquad
C_j=\operatorname{tr}R_j=c_j\|u_j\|^2,
\]

where \(u_j\) is a primitive integer eigenvector and \(c_j\) is a positive integer. A deletion type \(t\) specifies the nonnegative diagonal \(D_{t,j}=c_j u_{t,j}^2\). The existing square-class branch fixes a squarefree integer \(\delta_j\) for which all its positive diagonals have the form

\[
D_{t,j}=\delta_j b_{t,j}^2,\qquad b_{t,j}\in\mathbb Z_{\ge0}.
\]

In an actual realization, \(c_j=\delta_j g_j^2\) and the signed vector with absolute coordinates \(b_{t,j}\) is \(g_j u_j\). Write \(g_j=2^{k_j}h_j\), with \(h_j\) odd, and use absolute coordinates

\[
a_{t,j}=\frac{b_{t,j}}{2^{k_j}},\qquad
N_j=\frac{C_j}{\delta_j4^{k_j}}.
\]

The corresponding signed vector is \(h_j u_j\), so it is integral and has at least one odd coordinate. Removing the remaining odd gcd is unnecessary: \(h_j^2\equiv1\pmod8\), and an odd scalar is invertible modulo four. Thus its norm residue modulo eight and its modular signing constraints are exactly as useful as those of the primitive vector.

For an odd root, \(S\equiv I+J\pmod2\) gives an even coordinate sum. Its odd-coordinate support is nonempty and even, and \(N_j\) is even. Consequently the possible \(k_j\) are among the valuations of the positive allowed \(b_{t,j}\), with

\[
2k_j<v_2(C_j/\delta_j).
\]

After selecting all \(k_j\), delete every type for which some \(b_{t,j}\) is not divisible by \(2^{k_j}\), and require a possible odd coordinate for each odd-root column. Every actual configuration occurs in one of these finitely many layers. Zero diagonal entries stay available and do not specify a minimum valuation.

A simple even integer root has an all-odd eigenvector and uses \(k_j=0\). There is at most one such root, since the Seidel characteristic polynomial modulo two is \(x(x+1)^{58}\).

## Support relation

Let \(p_j\in\mathbb F_2^{59}\) be the nonzero even-weight reduction of the scaled integer vector for an odd root. Distinct-root eigenvectors are orthogonal, so

\[
p_j\cdot p_k=0\quad(j\ne k).
\]

There are further restrictions on a binary relation

\[
\sum_{j\in T}p_j=0.
\]

First, this relation must split according to the two possible odd residues of the eigenvalue:

\[
\sum_{\substack{j\in T\\\lambda_j\equiv1\ (4)}}p_j=0,
\qquad
\sum_{\substack{j\in T\\\lambda_j\equiv3\ (4)}}p_j=0.
\]

Second, every resulting relation satisfies

\[
\boxed{\ \sum_{j\in T}N_j\equiv0\pmod8.\ }
\]

To prove both statements directly, let \(v_j\) be the signed scaled eigenvectors, choose an odd integer \(\lambda_0\), and put

\[
h=\frac12\sum_{j\in T}v_j\in\mathbb Z^{59}.
\]

The common eigenvector equations give, modulo two,

\[
\left(\sum_i h_i\right)\mathbf1
=\sum_{\substack{j\in T\\\lambda_j-\lambda_0\equiv2\ (4)}}p_j.
\]

The right side has even weight parity. The left side, if nonzero, has odd weight 59. Hence both sides vanish. This proves the residue splitting and that \(\sum_i h_i\) is even. Therefore \(\|h\|^2\) is even, while orthogonality gives

\[
4\|h\|^2=\sum_{j\in T}N_j.
\]

Applying the same argument to each split relation proves its separate norm congruence as well.

In particular, two odd roots with different residues modulo four cannot have the same nonempty odd-coordinate support. This is stronger than abstract pairwise orthogonality. For example, the two vectors \((1,1,1,1)\) and \((1,1,-1,-1)\), padded with zeroes, are orthogonal, have the same odd support, have coordinate sums divisible by four, and have norm sum eight; they still cannot be eigenvectors of the same 59-order Seidel matrix for roots in different odd residue classes modulo four.

## A common coordinate-sum condition

All odd-root columns may be required to have coordinate sum zero modulo four in one common switching.

Indeed, write \(S=J-I-2A\). Switching the vertices whose degrees in \(A\) are odd makes every degree even: the number switched is even, and for odd matrix order the new degree parity at vertex \(i\) is its old degree parity plus its switching indicator. In this Euler representative,

\[
S'\mathbf1\equiv58\mathbf1\equiv2\mathbf1\pmod4.
\]

If \(S'v=\lambda v\) with \(\lambda\) odd, symmetry gives

\[
(\lambda-2)\sum_i v_i\equiv0\pmod4.
\]

The coefficient is invertible modulo four, so \(\sum_i v_i\equiv0\pmod4\). Switching multiplies a coordinate in every column by the same sign; it preserves absolute coordinates, mutual orthogonality and binary supports. Thus these coordinate-sum congruences can be imposed simultaneously, without assuming that a true even integer root exists.

In the modular signing problem this acts as a virtual all-ones column, indexed by zero. It is a device for expressing sums modulo four, not an assertion that \(\mathbf1\) is an exact eigenvector or is exactly orthogonal to the odd-root columns.

If a true even root is present, its eigenvalue is \(2\bmod4\) and its primitive eigenvector is \(\pm\mathbf1\bmod4\) in the Euler representative. For the first assertion, take its coordinate sum, which is odd. For the second, write its all-odd vector as \(\mathbf1+2z\) and reduce the eigenvector equation modulo four to obtain \(z=(\sum_i z_i)\mathbf1\bmod2\). Thus at this modulus it gives the same virtual coordinate-sum condition.

## Exact simultaneous signing criterion

For fixed actual absolute coordinates \(a_{ij}\), introduce sign variables \(x_{ij}\in\mathbb F_2\) and write

\[
v_{ij}=(-1)^{x_{ij}}a_{ij}.
\]

For two columns set \(B_{jk}=\sum_i a_{ij}a_{ik}\). Orthogonality modulo two first requires \(B_{jk}\) even. Conditional on this, all pairings can be zero modulo four simultaneously if and only if the following binary linear equations have a common solution:

\[
\sum_{i:\ a_{ij},a_{ik}\ \mathrm{odd}}(x_{ij}+x_{ik})
=\frac{B_{jk}}2\pmod2.
\]

For the virtual column take \(a_{i0}=1\), \(x_{i0}=0\). Its equations are exactly the coordinate-sum conditions. The displayed system follows by expanding each product modulo four; changing the sign of an even product has no effect at this modulus.

A useful exact description of the left kernel is a binary graph \(Y\) on the columns, including the virtual column. For every actual coordinate, the subgraph induced on its odd columns together with vertex zero must have every degree even. Each such graph imposes

\[
\sum_{\{j,k\}\in E(Y)} B_{jk}\equiv0\pmod4.
\]

These left-kernel conditions, together with the evenness of each \(B_{jk}\), are equivalent to solvability of the binary system. The virtual vertex has no sign variable, but once every other degree is even, its degree is even as well.

There are at most three odd-root columns in the current data, so at most six edges and 63 nonzero candidate graphs. The exact criterion is therefore very small once an actual coordinate support is fixed.

## Why the condition is new

Take three 0–1 absolute-coordinate columns with supports

\[
P_1=\{1,2,3,4\},\qquad
P_2=\{1,2,5,6\},\qquad
P_3=\{1,2,7,8\},
\]

and pad them to 59 coordinates. Each support has weight four, each pair has intersection size two, and the three binary supports are linearly independent. Thus no nonzero support relation exists, so the support-relation restrictions above impose nothing. Each pair can be made exactly orthogonal by an appropriate choice of signs.

Nevertheless the three columns cannot be signed to be mutually orthogonal even modulo four. No coordinate belongs to exactly two of the supports. Hence the triangle on the three genuine columns is a left-kernel graph. Its required congruence is

\[
B_{12}+B_{13}+B_{23}=2+2+2\equiv2\pmod4,
\]

a contradiction. The independent audit also exhausts all \(2^{12}=4096\) sign assignments: each pair separately has 2048 exact solutions, and the joint modulo-four system has none. This is a formal amplitude example distinguishing necessary conditions, not a candidate Seidel construction.

For only two odd columns, with nonempty even supports \(P,Q\) and even intersection, the virtual-column system has a short complete classification:

* If \(P\cap Q=\varnothing\), the product sum must itself be zero modulo four, since all products are even and their signs are immaterial.
* If \(P=Q\), the extra condition is exactly \(N_1+N_2\equiv0\pmod8\).
* If the supports differ and intersect, the three binary equations have full row rank, so this modulo-four signing test always has a solution.

Thus genuine three-odd-column configurations are the natural place to look for additional simultaneous-sign obstructions. Their existence remains a separate question from the formal example.

## Removing a common product divisor

There is a safe additional normalization. For an allowed deletion-type set \(I\), let

\[
m_{jk}=\min_{t\in I:\ a_{tj}a_{tk}>0}v_2(a_{tj}a_{tk}),
\qquad d_{t,jk}=\frac{a_{tj}a_{tk}}{2^{m_{jk}}}.
\]

If all products are zero, use the zero equation. Otherwise every \(d_{t,jk}\) is integral. The true signed dot product is exactly zero, so it remains zero after this division. Taking the minimum over every allowed type is safe even if some types ultimately have count zero.

Apply the same modulo-two and modulo-four signing argument to these normalized products. The binary coefficient on edge \(jk\) at type \(t\) is now \(d_{t,jk}\bmod2\). Sign variables of even-amplitude coordinates can matter after division and must be retained. A left-kernel graph requires the sum of its incident normalized coefficients to be even at each nonvirtual column and every allowed type. The virtual-column product \(a_{tj}\) already has minimum valuation zero and is not further divided.

This can strengthen a low-modulus test that would otherwise vanish because every unnormalized product was even. It was included in the second complete profile below.

## What the profile checks

The input is the disjoint union of the 33 general, 137 odd, 39 completed extension, 75 tail and five final audited rank-one records. These total 289 spectra among the final 642 ordinary rational survivors. Their previously proved 49 parent exclusions are retained, including the separate odd-support exclusions. Only the 37 remaining spectra with at least two odd simple roots need the new joint test; 34 have two such roots and three have three.

[The first profile](spectral_rank_one_orthogonality_profile.py) consumes the existing complete branch lists and applies:

* Every possible column minimum \(k_j\), with all incompatible deletion types removed and every odd support required to be potentially nonempty.
* Binary support relations forced by **every currently allowed type**. Relations are split by eigenvalue residue, incompatible types are removed, and the process is repeated. Every resulting universal relation is checked against its norm sum modulo eight.
* The original coefficient equalities for deletion counts and the scaled norm equalities, reduced modulo eight after clearing denominators exactly.
* Pairwise orthogonality modulo two and every joint modulo-four graph constraint valid on every allowed type. Modulo-two constraints are multiplied by four and modulo-four constraints by two to place the complete necessary system over \(\mathbb Z/8\mathbb Z\).

The modular solver uses invertible pivots; when all remaining coefficients are even, it either obtains an immediate contradiction or divides the reduced system by two. Every rejected modular system stores an explicit row combination that annihilates all columns modulo eight but not the target. Every retained modular system stores an explicit count-residue witness, so its stated modular feasibility is directly checkable without trusting the solver.

The second [normalized-product profile](spectral_rank_one_orthogonality_scaled.py) consumes only the first profile's retained layers, applies the common-product division and recomputes the weighted left kernel. If an earlier count-residue witness fails a stronger equation, the script solves the full new modular system; failure of one chosen witness is never used as a branch exclusion.

This remains a relaxation of actual signing. Types assigned zero count can create additional binary relations or enlarge the actual sign-system left kernel. The present computation only uses constraints forced over the whole allowed-type set. Likewise, a residue solution does not solve the exact deletion equalities in nonnegative integers, let alone construct eigenvectors or a Seidel matrix.

## Result

The first profile covers 169 square-class branches and 284 column-valuation layers in approximately 1.09 CPU seconds. It records:

| Layer result | Count |
| --- | --- |
| No possible primitive odd support | 22 |
| Integer count and norm system inconsistent modulo eight | 1 |
| Modularly retained, with an explicit residue witness | 261 |

One additional square-class branch has no possible valuation layer at all: source 55, branch 1, with classes \((1,1,2)\) at roots \((14,7,15)\). Its root 15 has trace \(C=7680\), and every positive allowed diagonal is 512. An actual primitive vector would therefore have exactly 15 nonzero coordinates of absolute value one, contradicting the even support of an odd-root eigenvector. This is an application of the existing primitive-support condition to a mixed-root branch, not a new simultaneous-sign mechanism. Source 55 has other surviving branches.

The one modular count rejection is source 189, branch 7, layer \((4,4)\), whose scaled norms at roots \((7,15)\) are \((18,30)\). Against the seven deletion-coefficient rows followed by the two norm rows, its certificate is

\[
(4,0,0,1,1,0,0,1,6).
\]

It annihilates every one of the 15 allowed columns modulo eight and has target residue four. This rejection precedes the new orthogonality rows, so it is correctly attributed to integer count arithmetic. The parent spectrum retains other valuation layers.

Among the 261 retained layers, the numbers of nonzero universal graph constraints are zero for 171 layers, one for 85 layers, and seven for five layers. The three-odd-root spectra are 102, 466 and 469. All retain at least one layer.

The normalized-product continuation checks all 261 retained layers in approximately 0.64 CPU seconds; all have explicit residue witnesses for the stronger necessary system. Among its 837 edge equations, 42 have identically zero products and only one has a positive common power of two to remove. All earlier residue witnesses also satisfy the normalized system. Thus there is no new joint-orthogonality layer exclusion in this profile and **no new parent exclusion** in either pass.

The frozen 593-spectrum baseline is historical. The separate B17 rank-two exclusions remove 15 spectra without simple integer roots, and its integer-count exclusion removes source 689, which has only one simple odd root. Those 16 spectra lie outside this profile's 37-spectrum scope. The B17 integrated survivor count is therefore 577, with no additional change from this work.

## Verification and continuation boundary

The [independent standard-library audit](spectral_rank_one_orthogonality_audit.py), with its [result](spectral_rank_one_orthogonality_audit.json), reconstructs the selected scope, valuations, allowed types, binary relations, graph constraints and modular rows without importing either producer. It checks all explicit witnesses and the separating row, verifies input hashes, and exhausts the small three-column counterexample. The scaled profile and its witness chain are audited separately within the same artifact. The complete combined audit passed in approximately 0.781 CPU seconds.

The first [result](spectral_rank_one_orthogonality_profile.json) and the [normalized result](spectral_rank_one_orthogonality_scaled.json) preserve the exact input fingerprints and per-branch evidence. No old source, polynomial, deletion deck or rank-one certificate is modified. The exploration stayed within the inexpensive initial CPU allowance; no large count enumeration, LP solve, SAT search or literature lookup was started.

From the repository root, the frozen evidence can be checked by:

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_rank_one_orthogonality_audit.py
```

The proved simultaneous-sign condition is nonredundant, but the full allowed-type relaxation is too weak to produce a parent exclusion here. A more demanding continuation would have to determine which types actually occur, impose exact integer counts, and then solve the resulting joint sign system. No claim is made that the displayed residue witnesses satisfy those stronger requirements.
