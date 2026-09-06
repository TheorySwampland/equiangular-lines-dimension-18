# Number-field frame row theory audit

The proposed source-69 row condition and its finite enumeration pass this independent theoretical review. Direct inspection of the frozen [projection-frame data](spectral_number_field_projection_frame.json) confirms that the frame equations plus the count equation fix one count vector in each of the two branches. Both proposed pivot sets have determinant \(1/2\), so solving for those pivots after enumerating the free coordinates covers the full space of possible row sums.

This audit uses exact symbolic algebra on the displayed frozen coefficients. No numerical script, row enumeration, factorization, solver, or new computational experiment was run. The prior [projection-frame audit](spectral_number_field_projection_frame_audit.json) records passing verification for the input frame and square-root data; that computational verification is inherited rather than repeated here. This note does not certify numerical enumeration totals or construct a Seidel matrix. The result addendum independently verifies the analytic contradiction excluding branch 1.

## Row condition

Let \(K=\mathbb Q(\theta)\), where the frozen simple irreducible factor for source 69 is

\[
q(x)=x^3-30x^2+279x-818.
\]

The [frame theory audit](spectral_number_field_projection_frame_theory_audit.md) gives coordinate signs \(\varepsilon_a\in\{\pm1\}\subset\mathbb Q\) such that a \(\theta\)-eigenvector has coordinate \(\varepsilon_a\beta_{t(a)}\). Write \(D=\operatorname{diag}(\varepsilon_a)\), \(S'=DSD\), and \(v_a=\beta_{t(a)}\). Then \(S'v=\theta v\). The same rational matrix \(D\) works at every embedding of \(K\): applying an embedding \(\sigma\) gives \(S'\sigma(v)=\sigma(\theta)\sigma(v)\). Choosing independent coordinate signs at different embeddings would not be justified.

For an actual coordinate \(a\) of type \(i\), define

\[
R_j=\sum_{\substack{b:\ t(b)=j\\b\ne a}}S'_{ab},
\qquad m_j=n_j-\delta_{ij}.
\]

The diagonal of a Seidel matrix is zero and every off-diagonal entry is \(\pm1\), so the necessary condition is

\[
\boxed{\quad
\sum_jR_j\beta_j=\theta\beta_i,
\qquad R_j\in\mathbb Z,
\qquad |R_j|\le m_j,
\qquad R_j\equiv m_j\pmod2.
\quad}
\]

For an isolated row, the bounds and parity are sufficient to realize each class sum: take \((m_j+R_j)/2\) positive entries in class \(j\). Compatibility between different rows and symmetry of the full matrix impose additional conditions.

Only types with \(n_i>0\) may be tested as actual row types. Rows of the same type have the same admissible set, but need not select the same signed-sum vector. If any present type has no admissible vector, the branch is impossible. If every present type has an admissible vector, this necessary condition alone gives no matrix construction.

## Count uniqueness

In branch 0, use the frozen order \((0,15,49,63,95,101,245)\). Exact elimination of the six frame rows gives

\[
\begin{aligned}
n_{95}&=2, &n_{49}&=5, &n_{101}&=5,\\
n_{15}+n_{63}+n_{245}&=17,\\
9n_{15}+11n_{63}+5n_{245}&=149,\\
n_0+81n_{15}+121n_{63}+25n_{245}&=1351.
\end{aligned}
\]

These are six independent equations. Adding \(\sum_jn_j=59\) first gives \(n_0=30\); the remaining equations reduce to \(2n_{15}+3n_{63}=32\) and \(7n_{15}+12n_{63}=112\). Thus the augmented rank is seven and the unique rational count vector is

\[
(n_0,n_{15},n_{49},n_{63},n_{95},n_{101},n_{245})
=(30,16,5,0,2,5,1).
\]

In branch 1, in order \((1,7,48,69,121,246)\), the frame rows are equivalent to

\[
n_7=11,\qquad n_{48}=3,\qquad n_{121}=6,
\qquad n_{246}=1,\qquad n_1+9n_{69}=78.
\]

These are five independent equations; the remaining frame row is redundant. Adding the total count gives \(n_1+n_{69}=38\), so the augmented rank is six and the unique rational count vector is

\[
(n_1,n_7,n_{48},n_{69},n_{121},n_{246})
=(33,11,3,5,6,1).
\]

The frozen audit verifies that these same vectors satisfy every inherited ordinary count equation. Consequently adding those equations cannot enlarge the countspace, and consistency is preserved. Countspace dimension zero here does not imply uniqueness of an individual row-sum vector.

## Exact row solve

Use the coefficient basis \((1,\theta,\theta^2)\). If \(\beta_i=u_i+v_i\theta+w_i\theta^2\), reduction modulo \(q\) gives the right-hand-side coefficient vector

\[
(r_0,r_1,r_2)
=(818w_i,\ u_i-279w_i,\ v_i+30w_i).
\]

In branch 0, the pivot columns \((0,15,49)\) form

\[
P_0=\begin{pmatrix}
1&-9&60\\
0&1&-23/2\\
0&0&1/2
\end{pmatrix},
\qquad \det P_0=\frac12.
\]

For free entries \((x,y,z,t)=(R_{63},R_{95},R_{101},R_{245})\), the unique pivot solution is

\[
\begin{aligned}
R_{49}&=2r_2-y-z,\\
R_{15}&=r_1+23r_2-x-y-t,\\
R_0&=r_0+9r_1+87r_2+2x-y-2z-4t.
\end{aligned}
\]

Here \(x=0\) because \(n_{63}=0\). In branch 1, the pivot columns \((1,7,121)\) form

\[
P_1=\begin{pmatrix}
1&46&56\\
0&-21/2&-23/2\\
0&1/2&1/2
\end{pmatrix},
\qquad \det P_1=\frac12.
\]

For free entries \((x,y,z)=(R_{48},R_{69},R_{246})\), the unique pivot solution is

\[
\begin{aligned}
R_{121}&=z-r_1-21r_2,\\
R_7&=r_1+23r_2-x-z,\\
R_1&=r_0+10r_1+118r_2-2x-3y+z.
\end{aligned}
\]

For each actual row type, enumerate every free entry in \(\{-m_j,-m_j+2,\ldots,m_j\}\), calculate the unique pivot solution exactly, and retain it precisely when every pivot is integral and satisfies its own bound and parity. Invertibility proves exhaustive coverage of all rational solutions before those restrictions, hence of all allowable integer row sums after filtering.

## Enumeration bound

The number of free tuples for actual row type \(i\) is exactly \(\prod_{j\in F}(n_j+1-\delta_{ij})\), before filtering the pivot solution.

| Branch | Actual row type | Free tuple count |
| --- | --- | --- |
| 0 | 0, 15, 49 | 36 |
| 0 | 95 | 24 |
| 0 | 101 | 30 |
| 0 | 245 | 18 |
| 1 | 1, 7, 121 | 48 |
| 1 | 48 | 36 |
| 1 | 69 | 40 |
| 1 | 246 | 24 |

Thus the advertised maxima of 36 and 48 are correct. Type 63 is absent and contributes only the forced free value zero; it is not an additional actual-row case. Both branch alternatives must be addressed before a source-69 exclusion follows.

## Result theory addendum

The short branch-1 contradiction in the [row result](spectral_number_field_frame_row.md) is correct. Type 246 has positive count one and \(\beta_{246}=\theta-11\), so its right-hand-side vector is \((r_0,r_1,r_2)=(0,-11,1)\). The exact pivot formula above gives

\[
R_{121}=R_{246}-10.
\]

Its sole type-246 coordinate is the row itself, hence \(R_{246}=0\). This forces \(R_{121}=-10\), contradicting \(|R_{121}|\le n_{121}=6\). Count uniqueness and the presence of this required row exclude the entire branch. This proof uses neither parity nor row enumeration.

The second reported obstruction is also correct. For type 121, the frozen vector \((56,-23/2,1/2)\) gives

\[
(r_0,r_1,r_2)=(409,-167/2,7/2),
\qquad R_{121}=R_{246}+10.
\]

Here \(R_{246}\in\{-1,1\}\), so \(R_{121}\in\{9,11\}\), violating the self-class bound \(|R_{121}|\le n_{121}-1=5\).

The stated scope is sound: exclusion of branch 1 alone does not exclude source 69, does not address source 256, and does not change a global parent-exclusion count. Branch-0 survival and the reported numbers of feasible patterns are numerical claims requiring their separate audit; this addendum makes no claim that the new numerical audit has passed. A surviving collection of isolated row patterns remains only a necessary-condition witness.
