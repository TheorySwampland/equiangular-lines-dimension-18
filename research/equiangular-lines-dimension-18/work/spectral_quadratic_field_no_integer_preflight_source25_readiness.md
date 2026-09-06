# Source 25 arithmetic readiness

The [complete main proof](spectral_quadratic_field_no_integer_preflight_source25.md) and [independent root theory audit](spectral_quadratic_field_no_integer_preflight_source25_root_theory_audit.md) give a complete hand exclusion within the frozen B22 classification. Root fully read both proofs and both final programs before separately authorizing one producer run and one independent checker run. Both sole runs completed normally and passed. This document preserves the approved arithmetic scope; the [execution record](spectral_quadratic_field_no_integer_preflight_source25_execution.md) gives the actual commands, hashes, and timing.

The final main proof has SHA-256 4d68bd892820d238218b8b4c7e8e716de440593ab3fb01af61f4bf873361386e; only its opening status paragraph changed after the reviewed pre-execution version 57c2517a411544e80560af73d010389860fbd55754412d7f7cbf5b31524d1f80. The root audit has SHA-256 5123d8ac6e764970c5f393a5f108f0b9160af7084dafe3bfee0b80717350e6cc. Its input and deletion argument also depends on the frozen [partial audit](spectral_quadratic_field_no_integer_preflight_source25_theory_audit.md), SHA-256 324eb8a88bc0328a722c19cfebd0021b457ddb147b7b2ecfec990c4463ddc666.

## Incoming domain

Only source 25 is in scope. Its sole retained B22 identity is inherited branch 0, support case 1, old projection joint class 2, field class vector \([0]\), leaf 0. Its complete ordered type list is \((0,3,26,35,78,80)\). The leaf has all six ordinary/frame rows and no omitted field leaf, no support-rejected branch at this stage, and no alternative retained branch.

The [ordinary record](spectral_deletion_resume_record/c043c4e615e9bc96ec66b5089c61e0e615d045cdc2646cb5117fd2ae0a07195d.json), SHA-256 4b97a189eaf0c94d7e43f0823eaad089d8af0d84429ba74aae5c803febc9f9b1, contains 81 deletion polynomials. Only the six selected polynomials receive arithmetic. Their complete coefficients are

\[
\begin{array}{c|rrrrr}
0&1&2&-7&-9&9\\
3&1&2&-7&-9&12\\
26&1&2&-7&-5&0\\
35&1&2&-7&-5&9\\
78&1&2&-7&3&0\\
80&1&2&-7&4&0
\end{array}.
\]

The [old projection source](spectral_low_rank_projection_screen_record/source-25.json) has SHA-256 ccccd03b0bbbc723f6924d4af475360bd092e60def6a5eb69d522f2d230e2efd.

## Fixed arithmetic

The producer and checker are restricted to these fixed certificate objects:

* All six original columns and target rows; the original-row multiplier \((261,0,0,45,14,6)/873\); and the affine count origin and two directions. One bounded \(6\times6\) rational row reduction may verify affine completeness, without enumerating integer counts.
* The actual factored spectrum from frozen metadata, the degree-five minimal polynomial, and the ordinary target reconstructed from its logarithmic derivative. No factorization is performed.
* Six original transforms \(h_i=16Q_i((x-11)/2)\), six frozen quadratic square identities, and all 21 entries in the upper triangle of the weighted quadratic trace kernel.
* The derivatives \(m_S'(11)=768\), \(m_S'(13)=-648\), \(m_T'(11)=-256\); all six rational-projector diagonals; the quadratic trace metric; the type-80 deletion factorization; and the distinguished-coordinate and main-vector scalar identities.
* The residual diagonal, the \(C\)-\(B\) values \(4/3,-2/3\), the mixed \(B\)-pair value \(-2/9\), and the forbidden dyadic entries \(2/3,-4/3\). Degree bounds remain symbolic affine inequalities.
* The denominator intersection, integral root-Gram formula and bounds, and the two supplied five-root representatives with multiplicities \((4,4,4,4,2)\).
* For \(A_2+A_2+A_1\): rank 5, total root count 18, \(V^2=72\), root heights 4, the \(A_1\) moment values 8 and 32, and \(6n_2=40\).
* For \(A_4+A_1\): the analogous root and height identities, \(g=e_5-\mathbf1/5\), \(g^2=4/5\), \(g\cdot V=0\), \(M_Bg=20g\), and the contradictory square sum \(208/5\).

The complete ADE exhaustion and universal dual-lattice arguments are proof dependencies bound to the independent audit. Checking the explicit representatives alone is not represented as an exhaustion proof.

## Output and limit

The source-25 prefix contains one producer, one JSON certificate, one run log, and one external timing record, plus the independently authored checker and its corresponding output. The JSON preserves every input hash, inherited identity, full allowed list, full columns and target, affine and multiplier certificate, transformed polynomial, quadratic identity, complete kernel, projector value, and both root/moment certificates.

Complete incoming coverage, every exact check, and normal complete output were required for success and were verified. The frozen producer's independent_audit_complete field records false because that artifact preceded the checker; its successful independent audit is the separate immutable checker output. That output has audit equal to pass, with audit_complete, parent_excluded, complete_incoming_coverage_verified, and all_saved_certificate_sections_verified all true and failure null.

Root reserved one whole-process CPU second and a 0.75-second working deadline, including imports, hashing, serialization, and output, for each of the producer and independent checker. The arithmetic consisted only of degree-at-most-five polynomials, 21 fixed quadratic kernel entries, one \(6\times6\) producer row reduction with an independently checked left certificate, and two five-root matrix certificates. Both final programs received static full review and explicit execution approval before their sole runs. The internal CPU samples through JSON output were 0.155233 seconds for the producer and 0.151570 seconds for the checker. No replay is authorized.

There is no LP, root-lattice search, dual-vector catalog, count or Seidel-entry enumeration, sign search, new field-square classification, earlier producer or auditor replay, or arithmetic on another source.
