# Number-field projection frame theory audit

The proposed frame identity is a necessary condition for a rational symmetric matrix with a simple irreducible spectral factor. The argument remains valid when the chosen square-class representative does not occur among the actual coordinates. The signs must be chosen in the number field before taking embeddings. There are at most \(d(d+1)/2\) rational linear count equations; these contain the previous \(d\) field-residue equations, but strict improvement is not guaranteed for every deletion deck.

This is an independent theoretical audit. It performs no numerical experiment, polynomial factorization, certificate verification, or parent-spectrum exclusion. In particular, it does not certify any implementation or add a spectrum to a frozen exclusion summary.

## Hypothesis

Let \(S\in\operatorname{Sym}_s(\mathbb Q)\), let \(\chi\) be its characteristic polynomial, and let \(m\) be its entire minimal polynomial. Symmetry implies that \(m\) is square-free. Let \(q\in\mathbb Q[x]\) be a monic irreducible factor of degree \(d\) which occurs with multiplicity one in \(\chi\). Put \(K=\mathbb Q(\theta)\), where \(q(\theta)=0\). All embeddings of \(K\) are real.

Define the polynomial matrix

\[
B(x)=m(x)(xI-S)^{-1}.
\]

Here \(m(S)=0\) is essential: replacing the entire minimal polynomial by \(q\) does not in general produce this polynomial matrix. At each root \(\lambda\) of \(q\), spectral decomposition gives

\[
B(\lambda)=m'(\lambda)E_\lambda,
\]

where \(E_\lambda\) is the orthogonal projector onto the one-dimensional \(\lambda\)-eigenspace. Square-freeness of \(m\) alone does not imply this rank-one property; multiplicity one in \(\chi\) is required.

For each permitted coordinate type \(t\), let \(h_t(\theta)\in K\) be the corresponding diagonal value of \(B(\theta)\). In deletion-polynomial notation, these values are obtained from \(h_t=\chi_t/(\chi/m)\); this quotient is a polynomial for an actual principal deletion. Suppose a fixed nonzero reference \(h_r(\theta)\) and elements \(\beta_t\in K\) satisfy

\[
h_t(\theta)=h_r(\theta)\beta_t^2.
\]

Zero types are included by setting \(\beta_t=0\). Write

\[
\beta_t=\sum_{a=0}^{d-1}(b_t)_a\theta^a,
\qquad b_t\in\mathbb Q^d,
\qquad
w=\frac{h_r(\theta)}{m'(\theta)}.
\]

The required hypothesis is that every actual nonzero coordinate type lies in this one field square class. A union of distinct nonzero square classes cannot be treated as a single branch with one common reference. Rank-one minors show that any actual matrix does lie in one such class, so an exhaustive class partition preserves all possible matrices.

## Sign and reference

Let \(t(i)\) be the type of actual coordinate \(i\), and abbreviate \(\beta_{t(i)}\) to \(\beta_i\). The matrix \(B(\theta)\) has rank one over \(K\). Choose an actual coordinate \(a\) with \(B_{aa}(\theta)\ne0\); such a coordinate exists because the corresponding real projector has rank one. This choice also gives \(\beta_a\ne0\).

For every coordinate with \(\beta_i\ne0\), define in \(K\)

\[
\varepsilon_i
=\frac{B_{ia}(\theta)}{h_r(\theta)\beta_i\beta_a}.
\]

The rank-one minor identity yields

\[
B_{ia}(\theta)^2
=B_{ii}(\theta)B_{aa}(\theta)
=h_r(\theta)^2\beta_i^2\beta_a^2,
\]

so \(\varepsilon_i^2=1\). Since \(K\) is a field of characteristic zero, \(\varepsilon_i\) is exactly \(+1\) or \(-1\), hence rational and fixed by every embedding. Also \(\varepsilon_a=1\). Another rank-one minor gives

\[
B_{ij}(\theta)
=\frac{B_{ia}(\theta)B_{aj}(\theta)}{B_{aa}(\theta)}
=h_r(\theta)\varepsilon_i\varepsilon_j\beta_i\beta_j.
\]

When \(\beta_i=0\), the first identity gives \(B_{ia}(\theta)=0\), and the second rank-one identity makes the entire row and column zero. One may then choose \(\varepsilon_i\) arbitrarily. These identities hold in \(K\), so the same signs apply simultaneously to every real embedding. Different coordinates of the same type may have different signs.

The reference type \(r\) need not occur: the argument uses the actual coordinate \(a\) as its anchor. No division by an occurrence count or by a zero type is used. Nonzero field elements remain nonzero under every embedding, so the anchor remains valid at every conjugate root.

## Trace form

For every embedding \(\sigma:K\hookrightarrow\mathbb R\), the actual anchor satisfies

\[
(E_{\sigma(\theta)})_{aa}
=\sigma(w)\sigma(\beta_a)^2>0.
\]

Indeed, the diagonal is nonnegative because the projector is positive semidefinite, and it is nonzero because \(h_{t(a)}(\theta)\) and \(m'(\theta)\) are nonzero field elements. Thus \(\sigma(w)>0\) for every embedding, even when the reference type is unused. For an independently enumerated admissible reference, the same positivity follows from ordinary interlacing together with nonvanishing; the actual-anchor argument establishes necessity without relying on an unused coordinate being present.

Define the rational symmetric matrix

\[
T_{ab}=\operatorname{Tr}_{K/\mathbb Q}
\left(w\theta^{a+b}\right),
\qquad 0\le a,b<d.
\]

For every nonzero coefficient vector \(c\in\mathbb Q^d\), the associated element \(z=\sum_a c_a\theta^a\) is nonzero, and

\[
c^{\mathsf T}Tc
=\sum_\sigma \sigma(w)\sigma(z)^2>0.
\]

Equivalently, if \(V_{\sigma,a}=\sigma(\theta)^a\), then

\[
T=V^{\mathsf T}\operatorname{diag}(\sigma(w))V.
\]

The Vandermonde matrix \(V\) is invertible, so \(T\) is positive definite as a real matrix and is invertible over \(\mathbb Q\).

## Frame identity

Let \(U\in\mathbb Q^{s\times d}\) have row \(i\) equal to \(\varepsilon_i b_{t(i)}^{\mathsf T}\). The projector onto the full \(q\)-spectral subspace is

\[
E_q=\sum_\sigma E_{\sigma(\theta)}.
\]

Its entries are obtained by taking the field trace of \(B(\theta)/m'(\theta)\). The sign identity therefore gives

\[
E_q=UTU^{\mathsf T}.
\]

The summands are mutually orthogonal rank-one projectors, so \(E_q\) has rank \(d\) and is idempotent. It follows that \(U\) has full column rank. Multiplying

\[
UTU^{\mathsf T}UTU^{\mathsf T}=UTU^{\mathsf T}
\]

on the left by any left inverse of \(U\) and on the right by its transpose gives

\[
T(U^{\mathsf T}U)T=T,
\qquad
U^{\mathsf T}U=T^{-1}.
\]

If \(n_t\) counts the actual coordinates of type \(t\), the signs disappear from this Gram matrix. Thus the proposed identity is valid:

\[
\boxed{\displaystyle
\sum_t n_t b_t b_t^{\mathsf T}=T^{-1}.}
\]

It holds for every actual matrix satisfying the stated branch hypotheses. It requires neither occurrence of the reference type nor occurrence of every permitted type. A zero type contributes the zero matrix. Changing any chosen \(\beta_t\) to \(-\beta_t\) leaves the count equation unchanged.

## Relation to the previous condition

Put \(N=\sum_t n_t b_t b_t^{\mathsf T}\). The frame identity is equivalent to

\[
VNV^{\mathsf T}
=\operatorname{diag}\left(\frac{1}{\sigma(w)}\right).
\]

Its diagonal equations are

\[
\sum_t n_t\sigma(\beta_t)^2=\frac{1}{\sigma(w)}.
\]

Together these are exactly the embeddings of the old field equation

\[
\sum_t n_t h_t(\theta)=m'(\theta).
\]

The off-diagonal equations additionally require

\[
\sum_t n_t\sigma(\beta_t)\tau(\beta_t)=0
\qquad(\sigma\ne\tau),
\]

which express orthogonality between distinct conjugate eigenvectors using the same coordinate signs. Although this embedding description uses algebraic coefficients, the original symmetric matrix equation has rational coefficients throughout.

There are at most \(d(d+1)/2\) scalar rational equations before taking linear dependencies on a particular type list into account. They imply the previous field equation and can add further restrictions. For \(d=1\) the two conditions coincide, and for larger \(d\) the available type columns can make some or all of the extra restrictions redundant. Therefore “stronger” should mean that the new system contains the old necessary conditions, with a possible strict strengthening, rather than a guaranteed increase for every branch.

## Audit conclusion

The derivation passes. Its necessary scope is a rational symmetric matrix, an irreducible factor of multiplicity one in the characteristic polynomial, the entire square-free minimal polynomial in the resolvent normalization, and one common field square class for all actual nonzero types. A true branch automatically has a positive definite trace form. If an artificial branch fails that positivity, it cannot contain such a matrix.

For a subsequent count feasibility test, every inherited alternative branch must retain its own permitted type list and its own complete field-class refinement. Infeasibility of the resulting necessary count system may exclude that branch; a parent-spectrum exclusion requires all its alternatives to be excluded. Feasible counts alone do not construct the signs or a Seidel matrix. No branch or parent is excluded by this theoretical audit itself.
