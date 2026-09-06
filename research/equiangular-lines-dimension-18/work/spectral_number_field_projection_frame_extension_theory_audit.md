# Projection frame extension theory and schema audit

The B20 trace-frame condition applies to the 37 mixed-factor parents retained by the frozen number-field extension. A correct extension must use the entire minimal polynomial, select the factor whose characteristic-polynomial multiplicity is one, and keep all 44 inherited feasible field leaves separate. This preparatory review establishes the mathematical condition and the required input/output checks; it does not certify a new runner or auditor, execute a frame screen, or exclude any parent.

The review reads the [B20 derivation](spectral_number_field_projection_frame.md), [independent theory audit](spectral_number_field_projection_frame_theory_audit.md), [producer](spectral_number_field_projection_frame.py), and [arithmetic auditor](spectral_number_field_projection_frame_audit.py), together with the frozen extension and its independent audit. Only file inspection, hashing, and JSON schema/count inspection were performed. No Sage, field arithmetic pass, LP, new square decision, or old executable audit was run.

## Frozen input

| Input | SHA-256 |
| --- | --- |
| [Number-field extension](spectral_number_field_squareclass_extension.json) | `90bbe2ae55b8857d9165b9a106ff7591ccaf7ce2522876e1bc2e472ab1a0aca8` |
| [Extension audit](spectral_number_field_squareclass_extension_audit.json) | `ebc340e01316762da2a065ada7d831d737c31ec34927139f2d1066c2e2443ae5` |

Both inputs report completion, identical retained source lists, and no active source. The extension has no pending source. Their bytes were unchanged when this document was written. The [audit explanation](spectral_number_field_squareclass_extension_audit.md) describes the inherited factor, deletion, projection, support, and norm certificate chain; this review does not rerun those earlier screens.

| Retained input statistic | Count |
| --- | ---: |
| Parent | 37 |
| Feasible field leaf | 44 |
| Sum of allowed-type unions taken separately within each parent | 631 |
| Allowed type counted separately in every feasible leaf | 710 |
| Feasible leaf with zero type, fallback, or uncertified partition | 0 |
| Non-reference square-root certificate use required | 666 |
| Upper-triangular frame row before removing dependencies | 361 |

Factor degrees 3, 4, and 5 occur in respectively 21, 12, and 4 parents, and in respectively 26, 13, and 5 feasible leaves. Thus the last two counts are `710 - 44` and `26*6 + 13*10 + 5*15`. They describe expected coverage, not completed arithmetic verification. Each feasible leaf currently has a distinct norm joint index within its parent; this observed property must not replace the full leaf identity in the schema.

## Mathematical condition

Let \(S\in\operatorname{Sym}_{59}(\mathbb Q)\), let \(\chi\) be its characteristic polynomial, and let \(m\) be its entire square-free minimal polynomial. Choose a monic irreducible factor \(q\mid m\), of degree \(d\), with multiplicity one in \(\chi\). Put \(K=\mathbb Q(\theta)\), \(q(\theta)=0\). The polynomial matrix

\[
B(x)=m(x)(xI-S)^{-1}
\]

satisfies \(B(\lambda)=m'(\lambda)E_\lambda\), with \(E_\lambda\) rank one, at every root of \(q\). The mixed low-degree factors remain in \(m\). Replacing \(m\) by \(q\) changes the projector normalization and is invalid. Square-freeness of \(m\) alone does not make the chosen eigenspace rank one; the true multiplicity of \(q\) in \(\chi\) must be one.

For deletion type \(i\), let \(h_i=\chi_i/(\chi/m)\). A certified field class supplies a nonzero reference \(h_r(\theta)\) and

\[
h_i(\theta)=h_r(\theta)\beta_i^2,
\qquad
\beta_i=\sum_{a=0}^{d-1}(b_i)_a\theta^a.
\]

Rank-one minors give signs \(\varepsilon_j\in\{\pm1\}\) in \(K\), so the same coordinate signs apply to every real embedding. The reference type need not occur: an actual nonzero coordinate provides the anchor in this argument. Define

\[
w=\frac{h_r(\theta)}{m'(\theta)},
\qquad
T_{ab}=\operatorname{Tr}_{K/\mathbb Q}\!\left(w\theta^{a+b}\right),
\qquad 0\leq a,b<d.
\]

Every actual branch has \(\sigma(w)>0\) at each embedding, hence \(T\) is positive definite. If row \(j\) of \(U\) is \(\varepsilon_j b_{t(j)}^{\mathsf T}\), the full \(q\)-projector is \(UTU^{\mathsf T}\), of rank \(d\). Its idempotence gives the necessary count identity

\[
\boxed{\sum_i n_i b_i b_i^{\mathsf T}=T^{-1}.}
\]

Changing any certified root to its negative does not change this identity. Its diagonal equations after applying the embedding matrix recover \(\sum_i n_i h_i(\theta)=m'(\theta)\); other equations can impose additional restrictions. Strict strengthening on every leaf is not guaranteed. Feasible rational counts remain a necessary-condition witness and do not construct signs or a Seidel matrix.

## Leaf identity

The new runner and auditor must select exactly the parents in both frozen `retained_source_id` lists and exactly their subbranches whose configuration is `rationally feasible`. The source uses `subbranch.configuration.status`; its audit uses `subbranch.status`. Equality of totals alone does not establish coverage: match every source, inherited branch, field-class index, allowed list, and status, with no duplicate or omitted leaf.

Each output leaf must preserve `source_id`, `norm_joint_class_index`, `number_field_class_index`, and the complete `inherited_projection_identity` object. The latter contains `inherited_branch_index`, `support_case_index`, `family`, `source_file`, `source_sha256`, and `projection_joint_class_index`. In particular, the B20 producer's `old_joint_class_index` is not the extension's schema. The compact inherited index and the original support-case index are distinct quantities.

Bind these values to the corresponding norm record, its inherited projection branch, and the frozen extension audit. Preserve the ordinary-record filename and digest. The prior audit's verified support-to-compact-index mapping and full projection-source binding must remain in the inherited hash chain. Two alternatives may overlap or even have the same allowed list; they remain separate alternatives. Neither their union nor their intersection replaces either LP domain. The 631-type parent-union statistic cannot replace the 710 leaf-weighted columns.

## Exact arithmetic check

The runner and independent auditor must enforce the following conditions.

* Verify the frozen extension/audit digests, their completion and producer/auditor bindings, and the consumed input hash chain. Reconcile parent, ordinary-record, norm-record, and factor-profile identity. Inherit factor irreducibility and true multiplicity only through the identified frozen audit chain.
* Rebuild \(m=(x+5)\prod_j q_j\) from all distinct metadata factors and check its stored coefficients and degree. Check \(41+\sum_j r_j\deg q_j=59\). The selected factor must be the metadata factor with `simple == true`, `multiplicity == 1`, and the specified degree and coefficients; its index in a filtered high-factor profile is not its index among all factors. Verify \(q\mid m\) and the inverse of \(m'\) modulo \(q\).
* With \(e=\deg m\), reconstruct each permitted deletion value as \(h_i(x)=2^{e-1}Q_i((x-11)/2)\), checking the complete ordinary-column length, integrality, and original deletion index. The ordinary target is the normalized coefficient vector of

    \[
    G=\frac{\chi'}{\chi/m}
    =41\frac{m}{x+5}+\sum_j r_jq_j'\frac{m}{q_j}.
    \]

    Rebuild \(G(2t+11)/2^{e-1}\) and compare every coefficient with the frozen target and audit. Generally \(G\ne m'\); only their residues modulo the selected simple factor agree. The frame rows supplement this complete ordinary system.
* For each retained leaf, use `permitted_class_block[number_field_class_index]` within its own inherited norm branch. Verify its reference belongs to the allowed list, the complete positive class equals that list, and the zero list and fallback flags match the frozen no-zero, no-fallback scope. Set \(\beta_r=1\). Each other allowed type requires exactly the saved positive comparison with that type and that reference, `independent_certificate_available == true`, and a rational root vector of length \(d\) in ascending powers. Check the saved ratio, \(\beta_i^2\) modulo \(q\), and \(h_r\beta_i^2=h_i\) directly. Do not perform a new square-root search or transfer a root from a differently referenced class.
* Reconstruct \(w=h_r(m')^{-1}\bmod q\), all entries of \(T\), positive definiteness, and the inverse identity exactly. A standard-library auditor can use rational polynomial Euclid, Newton power sums through degree \(3d-3\), and a positive rational LDL decomposition, without importing the producer, Sage, an old executable auditor, or an LP solver. An unexpected zero reference, missing root, fallback, or failure of positivity must leave the proposed fixed-scope computation incomplete unless separately handled by a justified certificate.
* Enumerate each upper-triangular coordinate \((a,b)\), \(a\leq b\), once. Clear denominators by a positive integer row scale shared by every allowed column and its target. Check each column is the scaled \((b_i)_a(b_i)_b\), and each target is the scaled \((T^{-1})_{ab}\). There is no extra factor of two in these matrix-entry equations. Record the complete ordered allowed list, root vectors, matrices, coordinates, scales, columns, and target.
* Append these rows to every ordinary coefficient row, including the total count 59. Before using the inherited phase-one solver, verify its two omitted ordinary moment rows are universal multiples of the count row on every allowed column and the target. Verify every returned certificate against the full, unreduced system. A rational witness needs distinct permitted support indices, positive listed counts, sum 59, and equality in every row. A Farkas certificate needs full dimension, nonnegative evaluation on every permitted column, and strictly negative evaluation on the target; verify any stored margin independently.

## Completion rule

The new output must cover all 44 inherited feasible leaves, with 710 allowed-column uses and 361 frame rows before dependencies, and reconcile the 631 parent-union statistic independently. Every retained parent has at least one input leaf, so an empty list must never produce a vacuous exclusion. A parent can be newly excluded only after every one of its inherited feasible leaves receives a verified contradiction; earlier discarded alternatives remain covered by the frozen extension audit. Any incomplete parent or interrupted leaf remains pending.

This review introduces no support-moment intervals, integer-count search, new field classification, or result from another research branch. Producer completion and independent arithmetic-audit completion remain separate claims. A complete screen and independent certificate audit are required before recording any new exclusion. The computational launch and its authorization are outside this preparatory review.
