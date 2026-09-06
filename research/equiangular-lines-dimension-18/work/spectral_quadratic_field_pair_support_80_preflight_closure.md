# Source-80 projector capacity exclusion

The source-80 count equations force five coordinates among deletion types 117, 190 and 379, while the projector constraints permit at most four. This excludes the entire retained leaf and, together with the frozen incoming coverage, the source-80 parent spectrum. The [complete proof](spectral_quadratic_field_pair_support_80_preflight.md), [separate theory review](spectral_quadratic_field_pair_support_80_preflight_theory_audit.md), producer verification and [independent numerical audit](spectral_quadratic_field_pair_support_80_preflight_audit.json) all pass. This conclusion concerns source 80 within the inherited complete spectral/deletion framework.

The characteristic polynomial is

\[
\chi(x)=(x+5)^{41}(x-7)(x-11)^{11}(x-13)^4(x^2-25x+142).
\]

## Complete domain

The frozen [B25 tail frame](spectral_quadratic_field_tail_frame.json), [profile](spectral_quadratic_field_tail_profile.json) and [independent audit](spectral_quadratic_field_tail_audit.json) cover 281 field leaves in four source-80 inherited branches of sizes 71, 85, 54 and 71. All 280 discarded leaves have audited infeasible status. There are no omitted all-zero leaves or support-rejected branches at this stage. Earlier deletion, projection and field-classification completeness is inherited from that completed audit.

The unique retained leaf is inherited branch 2, support case 3, family `rank_one`, original projection joint class 2, joint leaf 0, field-class list \([0]\). Its full allowed order is

\[
I=(0,7,13,117,123,190,205,379).
\]

The proof applies to every count vector in this full eight-type domain. In particular, it includes all three types absent from the saved integer witness. All six frozen input digests are listed in the complete proof and bound in the producer JSON.

## Count and projector contradiction

Let \(A\) be the complete seven-row matrix: the six descending ordinary deletion-polynomial coefficients followed by twice the quadratic field norm. Its full target and an exact integer row multiplier are

\[
b=(59,118,-413,-838,168,528,0)^{\mathsf T},
\qquad
\lambda=(45,0,0,3,4,-1,1).
\]

In the type order \(I\), the certificate gives

\[
\lambda A=(0,0,0,57,0,57,0,57),
\qquad
\lambda b=285.
\]

Thus, with \(d=n_{117}\), \(f=n_{190}\), \(h=n_{379}\), every possible realization satisfies \(d+f+h=5\).

The raw resolvent identity and the frozen quadratic square roots give a common coordinate switch in which

\[
S+5I=G+\tfrac12uu^{\mathsf T}+16P_{11}+18P_{13},
\qquad
u_i=\varepsilon_i\alpha_{t(i)},
\qquad
\alpha=(0,0,1,0,1,1,0,2).
\]

Here \(P_7=uu^{\mathsf T}/24\) has rank one, while the repeated projectors \(P_{11}\) and \(P_{13}\) retain their full dimensions 11 and 4. The signs \(\varepsilon_i\) remain free after the common quadratic switch. The proof checks all eight diagonal entries and uses only the five fixed kernel pairs

\[
G_{117,117}=\frac{19}{7},\quad
G_{190,190}=\frac{27}{14},\quad
G_{379,379}=\frac{13}{7},\quad
G_{117,190}=\frac{15}{7},\quad
G_{190,379}=\frac{12}{7}.
\]

Positive semidefiniteness gives three global capacities. The type-117 block is \(18P_{13}[117]=4I_d-12J_d/7\), so \(d\le2\). Within either type-190 \(P_7\)-sign class of size \(k\), the residual block is \(4I_k-10J_k/7\), so each class has at most two coordinates and \(f\le4\). Any type-379 pair with equal \(P_7\) signs violates the \(P_{13}\) Cauchy--Schwarz bound, so \(h\le2\).

For a type-190/type-379 pair, the same bound forces opposite \(P_7\) signs. If both types occur, all coordinates of each type must lie in a single sign class, giving \(f\le2\) and \(h\le1\).

For a type-117/type-190 pair, Cauchy--Schwarz is saturated at \((P_{13})_{ij}=-4/63\). In a Gram representation this forces \(v_{190}=-v_{117}/2\). If both types occur, all type-117 vectors coincide; their required distinct-coordinate inner product contradicts coincidence, giving \(d\le1\). All type-190 vectors then coincide as well, and the remaining block is

\[
16P_{11}[190]=4I_f-\tfrac32J_f-\tfrac12\varepsilon\varepsilon^{\mathsf T}.
\]

Its all-ones quadratic form is at most \(4f-3f^2/2\), which is negative for every integer \(f\ge3\). Thus coexistence of types 117 and 190 also gives \(f\le2\).

These implications cover every nonnegative occurrence pattern:

| Occurrence condition | Upper bound on \(d+f+h\) |
| --- | --- |
| \(f=0\) | \(2+0+2=4\) |
| \(f,h>0\) | \(1+2+1=4\) |
| \(f>0\), \(d=h=0\) | 4 |
| \(d,f>0\), \(h=0\) | \(1+2+0=3\) |

Every bound contradicts \(d+f+h=5\). The complete retained leaf therefore has no Seidel realization. The completed independent numerical audit verifies the scalar certificate and entire retained domain. With the inherited coverage, this gives the source-80 parent exclusion.

## Verification record

The [producer](spectral_quadratic_field_pair_support_80_preflight.py) passed complete static review at SHA-256 `53b458a02095dff18a51867f2f0cc132101284899be179752806df8ff5155e38`. The independent checker arithmetic core had already been frozen and independently reviewed before this single authorized producer launch:

```sh
/usr/bin/time -p uv --cache-dir /tmp/equiangular-uv-cache run python research/equiangular-lines-dimension-18/work/spectral_quadratic_field_pair_support_80_preflight.py > research/equiangular-lines-dimension-18/work/spectral_quadratic_field_pair_support_80_preflight_run.log 2>&1
```

The command exited 0 with `assessment_complete=true`, `producer_certificate_complete=true` and no `incomplete_reason`. Its [run log](spectral_quadratic_field_pair_support_80_preflight_run.log) records 0.165197 process CPU seconds through imports and JSON writing, and 0.165315 through output hashing. The actual `time -p` result was real 0.25, user 0.19 and system 0.03 seconds. The producer used a 1.5-second working deadline and a two-second total CPU limit through output.

The [producer JSON](spectral_quadratic_field_pair_support_80_preflight.json) is frozen at SHA-256 `b80ac2cca7ccc04266e04597cdff0d8a3758c4788c403368ce75872169df3c0d`. It binds all six full input files, all 281 inherited leaf identities and statuses, and the entire retained domain. It reconstructs the raw \(F\)-polynomial, \(\chi,m,h_t\), the derivative target, every retained field-square and norm identity, the full count matrix, row multiplier and affine equality space. It verifies all eight rational and weighted quadratic projector diagonals, the five approved kernel pairs, twelve fixed scalar pair alternatives, four conditional type-190 alternatives and the exact capacity contradiction.

The [independent checker](spectral_quadratic_field_pair_support_80_preflight_audit.py) was prepared from raw records and the separately reviewed proof without reading, importing or replaying the producer implementation. Its arithmetic core was frozen and independently reviewed before the producer ran. Only the data comparator and producer-output hash binding were then added. The final checker received complete static review at SHA-256 `86efc627541199da9dd83eee32f675cf17e46c65c49fb4198c4887cd9749ebf4` and a separate explicit authorization for this single launch:

```sh
UV_CACHE_DIR=/private/tmp/source80-independent-audit-uv /usr/bin/time -p uv run --no-project --python /usr/bin/python3 research/equiangular-lines-dimension-18/work/spectral_quadratic_field_pair_support_80_preflight_audit.py b80ac2cca7ccc04266e04597cdff0d8a3758c4788c403368ce75872169df3c0d > research/equiangular-lines-dimension-18/work/spectral_quadratic_field_pair_support_80_preflight_audit_run.log 2>&1
```

It exited 0 with `audit_complete=true`, `assessment_complete=true`, `parent_excluded=true` and no failure. The audit JSON is frozen at SHA-256 `b3d514b57fa217a1d25ec8dcb941cc2d2d26eb018f10fc497115829455521015`. It independently reconstructs the raw characteristic/minimal/deletion polynomials and derivative target, all eight retained field-square identities and norms, the full seven-row count certificate, every rational and weighted quadratic projector diagonal, exactly the five selected kernel pairs and all capacity/saturation implications. It independently computes the rank-five affine equality space and compares all numerical evidence used from the frozen producer output.

The [audit run log](spectral_quadratic_field_pair_support_80_preflight_audit_run.log) records 0.222120 process CPU seconds before JSON and 0.225823 through JSON writing and hashing. Actual `time -p` was real 0.60, user 0.34 and system 0.09 seconds. The checker used a 1.5-second working deadline and a two-second total process CPU limit through output.

There was exactly one producer run and one independent audit run, with no retry. Their final recorded checkpoints sum to 0.391138 process CPU seconds, including imports, JSON writing and output hashing. Final completion-line printing, interpreter teardown and launcher overhead are excluded from these checkpoints; the separate `time -p` records retain the actual enclosing launch measurements. The producer's pending-independent-audit fields remain frozen as historical output. The separate completed audit records the final exclusion.

No LP, count-vector enumeration, global sign assignment search, full type-pair scan, new field-square classification, factorization or prior-certificate replay is part of this new certificate. The five selected pair lemmas use fixed scalar alternatives only. Source 80 belongs to B27; the completed B25 and B26 artifacts remain frozen.
