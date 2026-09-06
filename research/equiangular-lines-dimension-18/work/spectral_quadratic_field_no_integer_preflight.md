# Source 12 quadratic projector capacity

Source 12 is excluded: its only retained field leaf forces five vertices of deletion type 47, while positivity of the residual spectral projector permits at most three. The [independent theory audit](spectral_quadratic_field_no_integer_preflight_theory_audit.md) and [sole independent arithmetic audit](spectral_quadratic_field_no_integer_preflight_numeric_audit.json) both pass. Canonical source-union bookkeeping is separate.

The proof uses the actual repeated eigenspaces at 9, 11, and 13. Their coordinate signs and internal bases remain unrestricted. A common coordinate switch for the two simple quadratic conjugates makes the quadratic contribution constant on each deletion-type block.

## Complete retained scope

The frozen [B22 frame](spectral_quadratic_field_frame.json) and [complete independent audit](spectral_quadratic_field_audit.json) cover both source-12 field leaves. The retained leaf has inherited branch index 0, support case 1, family `rank_two`, source file `spectral_low_rank_projection_screen_record/source-12.json`, old projection joint class 5, field class vector `[0]`, and joint leaf index 0. Its complete allowed ordinary deletion indices are

\[
I=(0,4,6,10,47).
\]

Joint leaf 1 has field class vector `[1]` and sole type 25; its audited ordinary and norm equations are incompatible. There is no omitted all-zero leaf or support-rejected branch at this stage. Earlier branch and deletion completeness remain inherited from the frozen B22 audit chain. The new preflight retains both complete leaf identities and all five allowed columns; it does not select a subset from the saved feasible witness.

The actual characteristic and square-free minimal polynomials are

\[
\chi_S(x)=(x+5)^{41}(x-9)^3(x-11)^7(x-13)^6q(x),
\qquad q(x)=x^2-23x+118,
\]

\[
m(x)=(x+5)(x-9)(x-11)(x-13)q(x).
\]

The rational projectors have ranks (41,3,7,6), and the two quadratic eigenprojectors each have rank one.

## Complete count equation

In type order (I), write (n=(a,b,c,d,e)^{\mathsf T}). The complete ordinary coefficient system and quadratic signed-norm row give

\[
A n=t,
\qquad
A=\begin{pmatrix}
1&1&1&1&1\\
2&2&2&2&2\\
-5&-5&-5&-5&-5\\
-10&-9&-9&-8&-7\\
2&2&2&0&4\\
6&3&5&0&5\\
4&-3&-14&7&36
\end{pmatrix},
\qquad
t=\begin{pmatrix}59\\118\\-295\\-518\\116\\196\\0\end{pmatrix}.
\]

The ordinary rows give

\[
d=e+1,\qquad a=3e-12,\qquad c=29-4e,\qquad b=41-e.
\]

The final row is (114e-570=0), so the complete real count space consists of

\[
\boxed{n=(3,36,9,6,5)^{\mathsf T}.}
\]

A direct multiplier certificate for the decisive count is

\[
y=\frac1{228}(362,0,0,47,17,11,2),
\qquad yA=(0,0,0,0,1),\qquad yt=5.
\]

Thus (n_{47}=5) is forced by all permitted columns, independently of the saved feasible witness.

## Common quadratic switch

For (q(\theta)=0), the frozen field class gives the amplitudes

\[
(\beta_0,\beta_4,\beta_6,\beta_{10},\beta_{47})
=\left(1,-\frac52+\frac\theta4,6-\frac\theta2,\frac92-\frac\theta4,3\right),
\]

\[
h_i(\theta)=h_0(\theta)\beta_i^2,
\qquad
h_i(x)=32Q_i\!\left(\frac{x-11}{2}\right).
\]

An actual type-0 reference exists since (n_0=3). The simple quadratic projector supplies one coordinate sign, fixed by conjugation; the same switch therefore applies at both embeddings. Put (E_q=E_\theta+E_{23-\theta}), (G=(S+5I)E_q), and (w=h_0(\theta)/m'(\theta)). After that switch,

\[
G_{uv}=\operatorname{Tr}_{\mathbb Q(\theta)/\mathbb Q}
\bigl((\theta+5)w\beta_{t(u)}\beta_{t(v)}\bigr).
\]

No corresponding type-constant description is assumed for any repeated rational projector.

## Capacity contradiction

The type-47 ordinary polynomial is

\[
Q_{47}(y)=y^5+2y^4-5y^3-7y^2+4y+5.
\]

Its values are (Q_{47}(-1)=Q_{47}(1)=0) and (Q_{47}(0)=5). Since

\[
m'(11)=16\cdot2\cdot(-2)\cdot(-14)=896,
\]

the type-47 projector diagonals are

\[
(E_9)_{vv}=(E_{13})_{vv}=0,
\qquad (E_{11})_{vv}=\frac{160}{896}=\frac5{28}.
\]

The first two zero diagonals force their entire projector rows to vanish by positive semidefiniteness. The spectral decomposition is

\[
S+5I=G+14E_9+16E_{11}+18E_{13}.
\]

It gives (G_{vv}=5-16(5/28)=15/7) on type 47. The common amplitude (\beta_{47}=3) makes this the value of its entire quadratic block. Thus the positive semidefinite matrix (R=14E_9+16E_{11}+18E_{13}), restricted to (k) such vertices, has diagonal (20/7) and off-diagonal entries at most (1-15/7=-8/7). Consequently

\[
0\le\mathbf1^{\mathsf T}R[47]\mathbf1
\le\frac{20k-8k(k-1)}7
=\frac{4k(7-2k)}7.
\]

This permits at most three vertices. The forced count (k=5) gives the negative upper bound

\[
\boxed{\mathbf1^{\mathsf T}R[47]\mathbf1\le-\frac{60}{7}<0,}
\]

which excludes the sole retained leaf and hence source 12.

## Exact artifact and execution

The [producer](spectral_quadratic_field_no_integer_preflight.py) reconstructs the complete count matrix, an exact left inverse, the full minimal polynomial and multiplicity-weighted target, all five original deletion transforms and frozen quadratic square identities, all fifteen unordered quadratic kernel entries, and every allowed type's rational-projector diagonals. It saves the [complete certificate](spectral_quadratic_field_no_integer_preflight.json), including the direct multiplier and negative capacity value. Its incoming SHA-256 map binds the frozen B22 producers, profile, frame and audit, the original ordinary and low-rank records, factor metadata and support audits, and the finalized theory note.

The separately written [independent arithmetic checker](spectral_quadratic_field_no_integer_preflight_numeric_audit.py) reconstructs the original data and verifies the saved certificate without importing the producer, a producer helper, an old executable auditor, a field package, or an LP solver. Its [audit record](spectral_quadratic_field_no_integer_preflight_numeric_audit.json) supplies independent arithmetic acceptance; the producer's historical independent-audit flag remains false.

The numerical passes are authorized only for source 12. Each is limited to one CPU second, including imports and output; the producer has a 0.75-second working deadline. No new square classification, LP, factorization, count enumeration, sign assignment search, or arithmetic on another parent is included. Source 334's separate pure-hand readiness calculation and the full nine-parent metadata inventory are recorded in the [readiness note](spectral_quadratic_field_no_integer_preflight_readiness.md).

The producer completed its sole run normally. The independent checker also completed its sole run successfully: `audit == "pass"`, `audit_complete`, `parent_excluded`, and `complete_incoming_coverage_verified` are true, and the failure field is null. The checker verifies both complete incoming leaf identities, five field-square identities, all fifteen kernel entries, every projector diagonal and trace, the entire count matrix and its rank, the saved left inverse and direct count multiplier, and the capacity contradiction.

| Pass | Python CPU before final output | Python CPU including output | External user + system CPU |
| --- | ---: | ---: | ---: |
| Production | 0.155557 s | 0.156276 s | 0.15 s |
| Independent audit | 0.046230 s | 0.046525 s | 0.05 s |
| Total | 0.201787 s | 0.202801 s | 0.20 s |

The production [run log](spectral_quadratic_field_no_integer_preflight_run.log) and [timing record](spectral_quadratic_field_no_integer_preflight_time.txt) report normal completion. The independent checker's [run log](spectral_quadratic_field_no_integer_preflight_numeric_audit_run.log) reports successful completion; its outer `/usr/bin/time -l` [timing record](spectral_quadratic_field_no_integer_preflight_numeric_audit_time.txt) then reports a denied `sysctl kern.clockrate` query while gathering extended timing statistics. That wrapper returned status 1 after the successful mathematical process. The checker was not rerun, and its completed audit JSON remains valid. Final completion-line output and launcher overhead are outside the saved Python after-output checkpoint.

The frozen producer JSON has SHA-256 `246dee291de1d5ccf1c2cde8ab6a2480d54119501d90b97f41236c6cf0287658`; the independent audit JSON has SHA-256 `b3fa55c2dee636675a8ccd286dc15d33bcd492582fce7e7ed165f06930d778a2`. Exact invocations and all final artifact identities are recorded in the [execution record](spectral_quadratic_field_no_integer_preflight_execution.md). Read-only metadata inspection, static AST checking, and hand theory review are separate from the two numerical-pass measurements. No other mathematical program ran in this scoped task.
