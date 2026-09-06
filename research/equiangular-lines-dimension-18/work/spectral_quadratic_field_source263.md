# Source 263 projector closure

The last source-263 field leaf is incompatible with the simple eigenspace at 7 and the rank available on its type-32 block. A coordinate of type 1099 would force individual signs that contradict the complete count equations. After that type is removed, the count equations either require at least 37 type-32 coordinates in a block that can hold at most 36, or force a single count vector whose rational/quadratic orthogonality equation has odd parity.

This B27 source-263 exclusion has passed the [independent theory audit](spectral_quadratic_field_source263_theory_audit.md), the [exact scalar production](spectral_quadratic_field_source263.json), and the [independent arithmetic audit](spectral_quadratic_field_source263_numeric_audit.json). The final audit verifies the entire new certificate and the complete inherited scope of six branches and 319 joint leaves. It inherits the 318 previously excluded leaves by their frozen bindings and excludes the unique retained leaf using the complete fourteen-type system below.

## Inherited leaf

The characteristic polynomial is

\[
\chi_S(x)=(x+5)^{41}(x-7)(x-11)^{12}(x-13)^2(x-15)q(x),
\qquad q(x)=x^2-25x+146.
\]

The frozen [tail frame](spectral_quadratic_field_tail_frame.json), [field profile](spectral_quadratic_field_tail_profile.json), and [complete independent audit](spectral_quadratic_field_tail_audit.json) cover six inherited source-263 branches and all 319 field leaves, retaining exactly one leaf. Its identity is inherited branch 4, support case 5, family rank_one, source file spectral_rank_one_odd.json, source SHA-256 669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e, projection joint class 11, field-class vector [0], and joint leaf 0. Other leaves are excluded by the inherited complete tail audit, whose arithmetic is not replayed here.

The complete allowed type order is

\[
I=(0,1,32,57,75,83,148,229,363,605,696,755,926,1099).
\]

The ordinary record is spectral_deletion_resume_record/09461edfc7966761280bf1db0b498b1874c001f6e2cbe20a2daea6fd36e390a0.json, SHA-256 a0566e311e7fa7731af3abc13b1d6e2295503449e35ac7da089ead5cb799194d. All fourteen columns are used, including types absent from the frozen fractional feasible witness.

## Complete count system

Write the occurrence counts in order \(I\) as

\[
(a,b,c,d,e,f,g,h,i,j,k,l,m,n).
\]

Here \(b\) is a count variable; the field basis used later is denoted \(\eta\). The following table gives all eight entries of each allowed column. Its first seven entries are the original ordinary deletion coefficients in descending order, and its last entry is the scaled quadratic norm row.

| Type | Variable | \(R_0\) | \(R_1\) | \(R_2\) | \(R_3\) | \(R_4\) | \(R_5\) | \(R_6\) | \(R_7\) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | \(a\) | 1 | 0 | -10 | 0 | 27 | 0 | -12 | 5 |
| 1 | \(b\) | 1 | 0 | -10 | 1 | 23 | 2 | -8 | -2 |
| 32 | \(c\) | 1 | 0 | -10 | 1 | 27 | -3 | -16 | -5 |
| 57 | \(d\) | 1 | 0 | -10 | 2 | 23 | -7 | 0 | -1 |
| 75 | \(e\) | 1 | 0 | -10 | 2 | 23 | -2 | -8 | 16 |
| 83 | \(f\) | 1 | 0 | -10 | 2 | 24 | -7 | -4 | -18 |
| 148 | \(g\) | 1 | 0 | -10 | 3 | 18 | 1 | -4 | -2 |
| 229 | \(h\) | 1 | 0 | -10 | 3 | 22 | -6 | -4 | -31 |
| 363 | \(i\) | 1 | 0 | -10 | 4 | 18 | -3 | -4 | 16 |
| 605 | \(j\) | 1 | 0 | -10 | 5 | 17 | -7 | 0 | -31 |
| 696 | \(k\) | 1 | 0 | -10 | 5 | 20 | -16 | 0 | 20 |
| 755 | \(l\) | 1 | 0 | -10 | 6 | 12 | 0 | 0 | -4 |
| 926 | \(m\) | 1 | 0 | -10 | 7 | 12 | -6 | -4 | -5 |
| 1099 | \(n\) | 1 | 0 | -10 | 9 | 12 | -12 | 0 | 50 |
| Target | | 59 | 0 | -590 | 78 | 1508 | -152 | -768 | 0 |

The rows \(R_1=0\) and \(R_2=-10R_0\) are redundant. The remaining six rows give the complete affine solution with free variables \(d,f,g,i,j,k,l,m\):

\[
\begin{aligned}
h&=2-d-f-j-k,\\
b&=1+3d+2f+6k-g-3l,\\
e&=29-14d-9f-5g-6i-5j-29k+3l-15m,\\
n&=-3+3d+2f+g+i+j+6k-l+3m,\\
c&=40-d-f-g-i-j-4k-4m,\\
a&=-10+9d+6f+5g+5i+5j+21k+15m.
\end{aligned}
\]

Every count is a nonnegative integer. These formulas describe the entire count system, rather than a chosen feasible support. In particular, the full system has the integer solution

\[
(5,1,36,0,14,0,0,2,0,0,0,0,1,0),
\]

so count integrality alone is insufficient.

Two direct full-column identities make the recovery of the affine solution especially transparent. With the row ordering above, the multiplier

\[
\frac1{82}(-136,0,0,6,8,-3,25/4,-1)
\]

evaluates to the indicator of types \(57,83,229,605,696\), with target two. Hence

\[
d+f+h+j+k=2.
\]

The multiplier

\[
(48,0,0,-4,-2,-1,-1/2,0)
\]

gives the identity

\[
c+d+f+g+i+j+4k+4m=40.
\]

These solve for \(h\) and \(c\). The remaining four equations \(R_0,R_3,R_5,R_6\) have a minor of determinant 24 on the columns \(a,b,e,n\). They therefore uniquely solve for these four counts, giving the displayed formulas. Substitution verifies all eight original rows, so the full coefficient rank is six and the affine dimension is eight.

## Projector interface

Use the common coordinate switch supplied by the quadratic field certificate. Let \(\theta^2-25\theta+146=0\) and put \(\eta=(13-\theta)/5\). The field amplitudes have coefficient rows

\[
\begin{aligned}
r_I={}&((1,0),(0,1),(1,-2),(1,2),(2,-1),(0,3),(0,1),\\
&\phantom{(}(1,-4),(2,-1),(1,-4),(2,1),(2,-3),(1,-2),(4,-3))
\end{aligned}
\]

in the basis \((1,\eta)\). The weighted quadratic contribution is

\[
C=(S+5I)Q,
\qquad
C_{xy}=r_{t(x)}^{\mathsf T}\frac15
\begin{pmatrix}2&1\\1&1\end{pmatrix}r_{t(y)}.
\]

For the rational eigenspaces define

\[
U=12P_7,\qquad V=16P_{11},\qquad W=18P_{13},\qquad T=20P_{15}.
\]

Then \(S+5I=C+U+V+W+T\). Their ranks are at most \(1,12,2,1\), respectively. The simple eigenspace at 7 has individual coordinate signs \(\sigma_x\in\{\pm1\}\), with

\[
(P_7)_{xy}=\frac{\alpha_{t(x)}\alpha_{t(y)}}{120}\sigma_x\sigma_y,
\qquad
\alpha_I=(0,2,1,1,2,1,3,2,3,3,2,4,4,4).
\]

The signs are not assumed constant within a type. The repeated eigenspaces at 11 and 13 retain arbitrary Gram vectors.

| Type | \(C_{xx}\) | \(U_{xx}\) | \(V_{xx}\) | \(W_{xx}\) | \(T_{xx}\) |
|---|---:|---:|---:|---:|---:|
| 0 | \(2/5\) | 0 | 3 | \(8/5\) | 0 |
| 1 | \(1/5\) | \(2/5\) | 2 | \(12/5\) | 0 |
| 32 | \(2/5\) | \(1/10\) | 4 | 0 | \(1/2\) |
| 57 | 2 | \(1/10\) | 0 | \(12/5\) | \(1/2\) |
| 75 | 1 | \(2/5\) | 2 | \(8/5\) | 0 |
| 83 | \(9/5\) | \(1/10\) | 1 | \(8/5\) | \(1/2\) |
| 148 | \(1/5\) | \(9/10\) | 1 | \(12/5\) | \(1/2\) |
| 229 | 2 | \(2/5\) | 1 | \(8/5\) | 0 |
| 363 | 1 | \(9/10\) | 1 | \(8/5\) | \(1/2\) |
| 605 | 2 | \(9/10\) | 0 | \(8/5\) | \(1/2\) |
| 696 | \(13/5\) | \(2/5\) | 0 | 0 | 2 |
| 755 | 1 | \(8/5\) | 0 | \(12/5\) | 0 |
| 926 | \(2/5\) | \(8/5\) | 1 | 0 | 2 |
| 1099 | \(17/5\) | \(8/5\) | 0 | 0 | 0 |

These diagonals come from the full minimal polynomial

\[
m(x)=(x+5)(x-7)(x-11)(x-13)(x-15)q(x)
\]

and the original deletion transforms \(h_i(x)=64d_i((x-11)/2)\). Its derivative values are

\[
m'(7)=-46080,\quad m'(11)=-4096,\quad
m'(13)=4320,\quad m'(15)=-5120.
\]

Consequently

\[
U_{xx}=-d_i(-2)/60,\quad V_{xx}=-d_i(0)/4,\quad
W_{xx}=4d_i(1)/15,\quad T_{xx}=-d_i(2)/4.
\]

## Absence of type 1099

For this type, \(V,W,T\) have zero diagonal, so their entire corresponding rows vanish. On two distinct type-1099 coordinates, the spectral identity would give

\[
S_{xy}=\frac{17}{5}+\frac85\sigma_x\sigma_y
\in\{5,9/5\},
\]

which is incompatible with \(S_{xy}\in\{\pm1\}\). Thus \(n\le1\).

Suppose \(n=1\), and let \(\varepsilon\) be the type-1099 sign. For a coordinate of type \(t\),

\[
S_{1099,x}=C_{1099,t}+\frac{2\alpha_t}{5}\varepsilon\sigma_x.
\]

The following table exhausts the possibilities. The sign ratio refers only to the simple 7-projector and is forced separately for each present coordinate.

| Other type | \(C_{1099,t}\) | \(2\alpha_t/5\) | Consequence |
|---|---:|---:|---|
| 0 | 1 | 0 | \(S=1\) |
| 1 | \(1/5\) | \(4/5\) | \(\sigma_x=\varepsilon\), \(S=1\) |
| 32 | \(3/5\) | \(2/5\) | \(\sigma_x=\varepsilon\), \(S=1\) |
| 57 | \(7/5\) | \(2/5\) | \(\sigma_x=-\varepsilon\), \(S=1\) |
| 75 | \(9/5\) | \(4/5\) | \(\sigma_x=-\varepsilon\), \(S=1\) |
| 83 | \(3/5\) | \(2/5\) | \(\sigma_x=\varepsilon\), \(S=1\) |
| 148 | \(1/5\) | \(6/5\) | \(\sigma_x=-\varepsilon\), \(S=-1\) |
| 229 | \(1/5\) | \(4/5\) | \(\sigma_x=\varepsilon\), \(S=1\) |
| 363 | \(9/5\) | \(6/5\) | Impossible |
| 605 | \(1/5\) | \(6/5\) | \(\sigma_x=-\varepsilon\), \(S=-1\) |
| 696 | \(11/5\) | \(4/5\) | Impossible |
| 755 | \(7/5\) | \(8/5\) | Impossible |
| 926 | \(3/5\) | \(8/5\) | \(\sigma_x=-\varepsilon\), \(S=-1\) |

In particular \(i=k=l=0\). Orthogonality of the simple 7-projector and the quadratic eigenspaces gives the full field identity

\[
\sum_t\alpha_t z_t\beta_t=0,
\qquad z_t=\sum_{x:\,t(x)=t}\sigma_x.
\]

Its constant coefficient, using the forced signs and the single type-1099 coordinate, is

\[
c-d-4e+2h-3j-4m+16=0.
\]

Substitution of the complete affine count formulas gives

\[
52d+33f+19g+14j+52m=56.
\]

The same formulas with \(n=1\) and \(i=k=l=0\) give

\[
3d+2f+g+j+3m=4.
\]

Subtracting fourteen times this last equation from the previous one yields

\[
5(2d+f+g+2m)=0.
\]

Nonnegativity forces \(d=f=g=m=0\), after which \(j=4\) and \(h=2-d-f-j=-2\). This is impossible. Therefore \(n=0\).

## Capacity of type 32

On its \(c\) coordinates, the positive semidefinite Gram matrix \(G=S+5I\) is the sum of the restricted matrices \(C,U,V,T\); the \(W\)-block vanishes. The common quadratic switch makes the entire \(C\)-block equal to \((2/5)J_c\), of rank at most one. The two simple rational projectors each have rank at most one, and the 11-projector has rank at most twelve. Hence

\[
\operatorname{rank}G\le1+1+12+1=15.
\]

Its diagonal entries are five and its off-diagonal entries are signs. Consequently

\[
\operatorname{tr}G=5c,
\qquad \operatorname{tr}(G^2)=25c+c(c-1)=c(c+24).
\]

Cauchy–Schwarz on its nonzero eigenvalues gives

\[
25c^2\le15c(c+24),
\]

so \(c\le36\) whenever \(c>0\); the zero case satisfies this bound as well. This uses the whole type block with arbitrary signs in the rational eigenspaces. No graph or Seidel assignment is constructed.

## Final count reduction

Now \(n=0\), so the complete affine identity gives

\[
l=-3+3d+2f+g+i+j+6k+3m.
\]

Substituting into the formula for \(b\) yields

\[
b=10-6d-4f-4g-3i-3j-12k-9m\ge0.
\]

Thus \(k=0\) and \(m\in\{0,1\}\). If \(m=0\), then

\[
3(d+f+g+i+j)\le6d+4f+4g+3i+3j\le10.
\]

Integrality gives \(d+f+g+i+j\le3\), so the full count formula forces

\[
c=40-(d+f+g+i+j)\ge37,
\]

contradicting the type-32 capacity.

Therefore \(m=1\). The same inequality becomes

\[
6d+4f+4g+3i+3j\le1,
\]

forcing \(d=f=g=i=j=0\). The full count vector is uniquely

\[
(a,b,c,d,e,f,g,h,i,j,k,l,m,n)
=(5,1,36,0,14,0,0,2,0,0,0,0,1,0).
\]

No support was discarded before these counts were forced.

## Parity contradiction

The two coefficient rows of the full rational-7/quadratic orthogonality equation, in the original fourteen-type order, are

\[
(0,0,1,1,4,0,0,2,6,3,4,8,4,16),
\]

\[
(0,2,-2,2,-2,3,3,-8,-3,-12,2,-12,-8,-12).
\]

At the forced count vector, these reduce to

\[
z_{32}+4z_{75}+2z_{229}+4z_{926}=0,
\]

\[
2z_1-2z_{32}-2z_{75}-8z_{229}-8z_{926}=0.
\]

Adding twice the first equation to the second and dividing by two gives

\[
z_1+3z_{75}-2z_{229}=0.
\]

Every \(z_t\) is a sum of \(n_t\) individual signs, so \(z_t\equiv n_t\pmod2\). Here \(n_1=1\), \(n_{75}=14\), and \(n_{229}=2\). The left side is therefore odd, contradicting its required value zero.

This excludes the entire retained source-263 leaf. Together with the complete inherited coverage and the independent arithmetic pass described below, it excludes source 263 as a whole.

## Verification scope

The [producer](spectral_quadratic_field_source263.py) and the separately authored [arithmetic auditor](spectral_quadratic_field_source263_numeric_audit.py) each received full static review before their sole execution. The independent auditor's complete source, including its arithmetic core, was frozen before the producer ran. Its count reconstruction uses the two direct fourteen-column row certificates and Cramer's rule on the prescribed four-by-four minor of determinant 24. Its field reconstruction uses two-by-two multiplication matrices and Newton power sums. The producer uses six-pivot elimination and direct quadratic-field arithmetic.

Both checks preserve all eight original count rows and all fourteen columns. The auditor verifies the entire original shifted polynomial, all source factors and multiplicities, the degree-seven minimal polynomial, the weighted ordinary target, all fourteen saved square identities, the normalized quadratic projectors, and all 56 rational projector diagonals. The count matrix has rank six and affine dimension eight. The only new weighted type-pair evaluations are the fourteen entries of the type-1099 cross row and the type-32 diagonal: fifteen entries in total. Both complete orthogonality rows, the type-1099 elimination, the type-32 capacity of 36, the forced count vector, and its terminal parity residue of one are verified. The auditor reconstructs and compares every field of the producer's certificate.

The producer binds 64 incoming files. The auditor verifies the same 64-file incoming map plus the frozen producer and its output, giving 66 input bindings. All six inherited branches and all 319 joint-leaf identities and statuses are compared with the complete frozen tail audit. Only the retained source-263 leaf receives new arithmetic. No count enumeration, sign-assignment search, graph construction, factorization, linear program, old-certificate replay, or other-parent arithmetic was run.

Both sole executions exited with status zero and reported a null failure. The producer reports `complete`, `assessment_complete`, `source263_excluded`, and `complete_frozen_incoming_scope_verified` as true. The independent output reports `audit` as `pass`, with `audit_complete`, `parent_excluded`, `source263_excluded`, `complete_frozen_incoming_scope_verified`, `entire_producer_certificate_compared`, and `original_F_polynomial_transform_verified` all true. The producer's saved `independent_audit_complete: false` records its historical pre-audit state; the separate independent output supplies the final audit result. The frozen hand-audit note also retains its accurate pre-execution wording.

## Execution record

Each program installed a two-second hard process CPU limit. Its 1.5-second working checks include imports, arithmetic, JSON serialization, and the output flush. The final file close and standard-output report follow the last internal CPU checkpoint; the external measurements below cover the whole command. The 1.5-second working checkpoint is therefore not described as a hard limit through process exit.

| Sole execution | Internal CPU before JSON output | Internal CPU after output flush | External real time | External user CPU | External system CPU |
|---|---:|---:|---:|---:|---:|
| Producer | 0.129340 s | 0.130116 s | 0.16 s | 0.11 s | 0.02 s |
| Independent auditor | 0.195884 s | 0.196359 s | 0.41 s | 0.18 s | 0.05 s |

The external user and system measurements give approximately 0.13 CPU seconds for the complete producer command and 0.23 CPU seconds for the complete audit command. Neither program was replayed.

The producer's exact standard-output record was:

```json
{"complete": true, "source_id": 263, "failure": null, "elapsed_cpu_seconds_including_import_after_output": 0.130116}
```

The auditor's exact standard-output record was:

```json
{"audit_complete": true, "source263_excluded": true, "failure": null, "cpu_seconds_including_import_and_output": 0.196359}
```

Both commands used `uv run --offline --no-project python`, with a temporary UV cache, and were measured by `/usr/bin/time -p`. The audit was given the exact producer and output SHA-256 values listed below through its two required command-line arguments.

## Artifact manifest

The five execution and independent-theory artifacts are frozen at the following SHA-256 values. This main note is finalized after both passes; its final hash belongs to the external six-file manifest and is not an input to either program.

| Artifact | SHA-256 |
|---|---|
| [Producer](spectral_quadratic_field_source263.py) | `35b0c68ef5d8652fd0a77a2600f4585e7ebb58754bb6699dfea37f56f9420d01` |
| [Producer output](spectral_quadratic_field_source263.json) | `5492fc86ffe4ed18fa9d6d22670e6889a33cf856ea76675d0ff68b003a5e1e9c` |
| [Independent theory audit](spectral_quadratic_field_source263_theory_audit.md) | `70ceea927946e732b25327a75fbf9d81e683934402b1f00873f6bc0fd1483e27` |
| [Independent arithmetic auditor](spectral_quadratic_field_source263_numeric_audit.py) | `919cca8757fa2b9ef93de0d1ee295b2e4d92bee23c6c4782a1651bf73bf267bb` |
| [Independent arithmetic output](spectral_quadratic_field_source263_numeric_audit.json) | `fa8dee47fd00afbfee96afd7584d15cdccf659d23b8eda6f1ab3c3a1f1a33029` |
