# General source 24: an odd inner product

This hand argument excludes source ID 24 of the complete 1,718-spectrum enumeration. Source IDs are one-based: the source polynomial is `polynomial[23]` in `spectral_general_enum.json`, not `polynomial[24]` and not entry 24 of a separate integer-spectrum list. The argument uses the complete frozen ordinary and rank-one domains, followed by exact count equations and orthogonality. It does not establish the nonexistence of all 59-line systems; the other surviving spectra remain a separate problem. The frozen B26 summary and all earlier artifacts are unchanged.

The full [research entry](../ENTRY.md) and the current [B26 summary](spectral_exclusion_summary_last_quadratic.md) were read before this argument. No research literature was searched. The only computation used here reads existing JSON fields and hashes; no mathematical program, new enumeration, optimization, or sign search was run.

## Spectrum and complete inherited domain

The source has

\[
F(t)=2(t-3/2)(t+3)(t-1)^5t^{10},
\]

with descending coefficients

\[
(2,-7,-4,55,-110,103,-48,9,0,0,0,0,0,0,0,0,0,0).
\]

Since \(t=(\lambda(S)-11)/2\), and the reconstruction adds one more eigenvalue 11, the hypothetical Seidel spectrum is

\[
\operatorname{spec}(S)=
\{(-5)^{(41)},5^{(1)},11^{(11)},13^{(5)},14^{(1)}\}.
\]

Thus \(S+5I\) is positive semidefinite of rank 18, and 5 and 14 are distinct simple eigenvalues.

The B26 record binds the complete ordinary deck to

`spectral_deletion_resume_record/4730dc4afc0f40aa8751a901afa75c0a30ea6d6d636f0668537bc1ad431db883.json`.

That record has 31 types, indexed from 0 to 30. Its target is

\[
D=(59,177,-236,-486,396).
\]

The source-24 entry in [the general rank-one artifact](spectral_rank_one_general.json) has simple eigenvalue order \((14,5)\). It records the following complete joint-class list. The indicated classes are the squarefree classes of the positive rank-one polynomial diagonals.

| Joint class | Squarefree class at \((14,5)\) | Complete allowed type list | Inherited status |
| --- | --- | --- | --- |
| 0 | \((3,1)\) | \([1,6]\) | Infeasible |
| 1 | \((3,2)\) | \([1,13]\) | Infeasible |
| 2 | \((3,3)\) | \([1,21]\) | Infeasible |
| 3 | \((3,6)\) | \([1,2,16,24]\) | Retained |
| 4 | \((3,15)\) | \([1,8]\) | Infeasible |

For completeness, the inherited infeasibility certificates have an immediate hand check. The row multiplier \((9,0,0,3,2)\) vanishes on types 1, 6, 13, and 21, while its value on \(D\) is \(-135\). The row multiplier \((9,0,0,2,1)\) vanishes on types 1 and 8, while its value on \(D\) is \(-45\). The required type vectors, other than the four retained types displayed below, are

\[
h_6=(1,3,-4,-7,6),\quad h_{13}=(1,3,-4,-5,3),
\]

\[
h_{21}=(1,3,-4,-3,0),\qquad h_8=(1,3,-4,-6,3).
\]

The source-24 entry in [the support artifact](spectral_projection_support.json) has exactly two cases: case 0 is the ordinary 31-type domain; case 1 is the rank-one restriction from joint class 3 and retains all four types \([1,2,16,24]\). Both are marked not excluded, and the parent is complete. The ordinary case is the necessary unconstrained domain checked in addition to the rank-one case; it is not an alternative that can bypass rank-one constraints. Thus every actual matrix must occur in the single retained four-type joint domain.

## Full affine count space

In the retained order \((1,2,16,24)\), the four complete deletion vectors are

\[
h_1=(1,3,-4,-9,9),\quad
h_2=(1,3,-4,-8,6),
\]

\[
h_{16}=(1,3,-4,-4,0),\quad
h_{24}=(1,3,-4,-3,3).
\]

Write their nonnegative integer counts as \((a,b,c,d)\). The complete five-row count equation is

\[
\begin{pmatrix}
1&1&1&1\\
3&3&3&3\\
-4&-4&-4&-4\\
-9&-8&-4&-3\\
9&6&0&3
\end{pmatrix}
\begin{pmatrix}a\\b\\c\\d\end{pmatrix}
=
\begin{pmatrix}59\\177\\-236\\-486\\396\end{pmatrix}.
\]

The second and third rows are multiples of the first. The first, fourth, and fifth rows, restricted to the first three columns, have determinant 6. Thus the full system has rank three and affine dimension one. Solving these three rows gives its entire real affine solution space:

\[
(a,b,c,d)=(14,45,0,0)+d(-3,4,-2,1).
\]

For a direct elimination, add eight times the first row to the fourth, and subtract six times the first row from the fifth. This gives

\[
-a+4c+5d=-14,\qquad 3a-6c-3d=42.
\]

Hence \(a=14+2c+d=14+4c+5d\), so \(c+2d=0\). Nonnegativity of the complete four counts therefore forces

\[
\boxed{(n_1,n_2,n_{16},n_{24})=(14,45,0,0).}
\]

The zero coordinates follow from the full affine system and nonnegativity. They are not removed because they happen to be zero in a saved feasible witness.

## The two simple projectors

Let \(P_{14}\) and \(P_5\) be the orthogonal projectors onto the simple eigenspaces of \(S\). Their required diagonals can be checked directly from the deletion vectors, without using a saved choice of eigenvector signs.

For \(T=(S-11I)/2\), the monic squarefree polynomial is

\[
q(t)=(t+8)(t+3)t(t-1)(t-3/2),
\]

and the diagonal resolvent at type \(j\) is \(h_j(t)/q(t)\). Since

\[
q'(3/2)=\frac{513}{16},\qquad q'(-3)=-270,
\]

the residue formula gives

\[
(P_{14})_{jj}=\frac{16h_j(3/2)}{513},\qquad
(P_5)_{jj}=-\frac{h_j(-3)}{270}.
\]

Here \(j\) labels the deletion type of an actual coordinate; each occurrence of a type has the same diagonal. Evaluation on all four allowed types yields

| Type | \(171(P_{14})_{jj}\) | \(45(P_5)_{jj}\) |
| --- | ---: | ---: |
| 1 | 9 | 0 |
| 2 | 1 | 1 |
| 16 | 1 | 4 |
| 24 | 25 | 4 |

Because both projectors have rank one, choose real eigenvectors \(x,y\) such that

\[
P_{14}=\frac{xx^T}{171},\qquad
P_5=\frac{yy^T}{45}.
\]

For example, take unit eigenvectors and multiply them by \(\sqrt{171}\) and \(\sqrt{45}\), respectively. The diagonal table then forces the entries of \(x\) and \(y\) to be integers with precisely the displayed squared magnitudes; their signs are the actual coordinate signs, left arbitrary.

Let \(U\) be the fourteen type-1 coordinates and \(V\) the forty-five type-2 coordinates. The full count result gives

\[
|x_i|=3,\quad y_i=0\quad(i\in U),\qquad
|x_i|=|y_i|=1\quad(i\in V).
\]

Consequently

\[
x^Ty=\sum_{i\in V}x_iy_i
\equiv45\equiv1\pmod2.
\]

On the other hand, \(S\) is real symmetric and \(Sx=14x\), \(Sy=5y\). Orthogonality of distinct eigenspaces gives \(x^Ty=0\), a contradiction. This excludes the entire retained joint class and hence source 24.

## Frozen input identity

The following SHA-256 digests were checked by reading the current files. The source-24 ordinary-record digest also agrees with its saved binding in B26, the rank-one artifact, and the support artifact.

| Input | SHA-256 |
| --- | --- |
| `spectral_general_enum.json` | `6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e` |
| Source-24 ordinary record named above | `5861401ec8cf59b36ee0f3d3940698020eeb9080675d58e0615b6530e3b9e702` |
| `spectral_rank_one_general.json` | `81e61946830d3d701c0328512bdc55fa0eae8e313a73f820b21d801e394b2eef` |
| `spectral_projection_support.json` | `a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64` |

The inherited completeness and branch classifications are those of the frozen, independently audited artifacts. The new argument is the explicit complete affine count derivation followed by the odd inner-product contradiction.
