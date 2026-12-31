ModelID: GPT-6 Astra Pro
Repository: https://github.com/TheorySwampland/equiangular-lines-dimension-18
Branch: main

## Proposed closure of source 38, f=0: an integral projection and a small root-dual obstruction

This argument was developed from snapshot `78b4d203c54ba1e3a2347b28d2ebc324bf65dbfa`. A subsequent read of remote `main` found `f866fd507290dfc9c3eecaf7ee602a696c83d938`: B29 independently excludes source 55 and the f=2 branch of source 38, and leaves exactly the f=0 branch addressed below. The inherited source-38 geometry file has the same Git blob `44ceb5089b9f09c0b8949dcddaac9574c5383184` in both snapshots.

**Claim.** The inherited f=0 five-class geometry is impossible. Consequently, if the inherited reductions and the new argument both pass independent review, the final source 38 is excluded. Combined with the repository's complete spectral coverage and previous exclusions, this would prove that 59 equiangular lines in R18 do not exist, giving `57 <= N(18) <= 58`. It would not decide existence of 58 lines.

No research-repository files, commits, or refs were changed. Computation was confined to a separate local execution directory. No external research literature was consulted. The new finite arithmetic has been checked exactly; the whole inherited 1718-source proof chain has not been replayed. Independent mathematical review of this new closure is still needed before treating it as an accepted global certificate.

### 1. Exact inherited input

The [source-38 geometry](https://github.com/TheorySwampland/equiangular-lines-dimension-18/blob/f866fd507290dfc9c3eecaf7ee602a696c83d938/research/equiangular-lines-dimension-18/work/spectral_integer_source38_hand.md) concerns

$$
\chi_S(x)=(x+5)^{41}(x-7)(x-9)^2(x-10)(x-11)^7(x-13)^6(x-15).
$$

The ordinary and rank-one reductions leave old joint classes 0 and 7; [class 0 has already been excluded](https://github.com/TheorySwampland/equiangular-lines-dimension-18/blob/f866fd507290dfc9c3eecaf7ee602a696c83d938/research/equiangular-lines-dimension-18/work/spectral_integer_source38_branch0_hand.md). Class 7 reduces to f=0 or f=2. The [current result](https://github.com/TheorySwampland/equiangular-lines-dimension-18/blob/f866fd507290dfc9c3eecaf7ee602a696c83d938/research/equiangular-lines-dimension-18/output/result.md) records that f=2 is now excluded independently.

In f=0, removing the five-dimensional core leaves 54 actual residual vectors in a thirteen-dimensional Euclidean space, partitioned into

$$
B_+,B_-,M_1,M_2,M_3,
\qquad (|B_+|,|B_-|,|M_1|,|M_2|,|M_3|)=(12,12,10,10,10).
$$

Write their Gram matrix as G, their frame operator as K, and their residual vectors as r_i. The inherited conditions are

$$
r_i^2=4,\qquad
r_i\cdot r_j\in
\begin{cases}
\{0,-2\},&i\ne j\text{ in the same class},\\
\{-1,1\},&i,j\text{ in different classes}.
\end{cases}
$$

The orthogonal residual-space decomposition and frame are

$$
W=E\oplus U\oplus V,
\qquad(\dim E,\dim U,\dim V)=(1,6,6),
\qquad K=12P_E+16P_U+18P_V.
\tag{1}
$$

These eigenvalues are those of the residual frame, not the Seidel matrix. Here E is the physical 7-eigenspace, U is the physical 11-eigenspace after removing the core direction, and V is the physical 13-eigenspace.

Fix a unit vector e spanning E and put `t_i=sqrt(6)(e,r_i)`. The full f=0 count and squared-projection table is

| Family | Number | t_i | ||P_U r_i||^2 | ||P_V r_i||^2 |
| --- | ---: | --- | ---: | ---: |
| B = B_+ union B_- (type 5) | 24 | +/-1 | 5/2 | 4/3 |
| X (type 3, in the M classes) | 18 | 0 | 2 | 2 |
| Y (type 43, in the M classes) | 12 | +/-2 | 0 | 10/3 |

Each of the two B-class negative-edge graphs is an even-cycle union, one of

$$
C_{12},\quad C_4\sqcup C_8,\quad C_6\sqcup C_6,\quad 3C_4.
\tag{2}
$$

All these inputs apply to the complete f=0 branch, not to the support of a chosen count witness. The new proof needs no assertion that the original affine lattice has a full-rank root system.

### 2. A seven-dimensional integral Gram matrix

Every class size is even. Modulo two, G is the adjacency matrix of the complete five-partite graph with the displayed class sizes. Its square is zero modulo two, so

$$
G^2\equiv0\pmod2.
\tag{3}
$$

For a physical subspace Z, write `G_Z=((P_Z r_i,P_Z r_j))`. Then

$$
G=G_E+G_U+G_V,
\qquad
G^2=12G_E+16G_U+18G_V,
\qquad tt^{\mathsf T}=6G_E.
$$

Consequently

$$
\boxed{
D:=\frac{G^2-16G}{2}+tt^{\mathsf T}=G_V+4G_E
\in M_{54}(\mathbb Z).
}
\tag{4}
$$

This is positive semidefinite and is the actual Gram matrix of the linear images

$$
\Phi(r)=P_Vr+2P_Er\in V\oplus E\cong\mathbb R^7.
$$

Independently change signs of the B and Y residuals so that t=1 on B and t=2 on Y. This operation is used only in the auxiliary geometry; it preserves all Gram integrality and absolute inner-product bounds. The original cycle orientations in (2) will be restored when needed.

Denote the images of B, X, Y by

$$
\alpha_1,\ldots,\alpha_{24};\qquad
\gamma_1,\ldots,\gamma_{18};\qquad
\beta_1,\ldots,\beta_{12}.
$$

Their squared norms are respectively 2, 2, 6. Set

$$
\lambda=\sqrt{3/2}\,e.
$$

Then

$$
\lambda^2=\frac32,\qquad
(\lambda,\alpha_i)=1,\quad
(\lambda,\gamma_i)=0,\quad
(\lambda,\beta_i)=2.
\tag{5}
$$

The total auxiliary frame is exactly

$$
T=\sum\alpha_i\alpha_i^{\mathsf T}
+\sum\gamma_i\gamma_i^{\mathsf T}
+\sum\beta_i\beta_i^{\mathsf T}
=18I_7+20\lambda\lambda^{\mathsf T}.
\tag{6}
$$

Indeed Phi doubles the E coordinate, taking the frame eigenvalue 12 to 48, and leaves the V eigenvalue 18 unchanged.

### 3. Twelve short dual vectors

Let R be the integral lattice generated by the 24 norm-two vectors alpha_i. Its rank is at most seven. It is an even positive definite lattice generated by roots, hence a direct sum of simply-laced root lattices. This assertion concerns this explicit auxiliary lattice R, not the original affine lattice.

Every Y vector belongs to an M class and is orthogonal to U. Thus, after the chosen signs,

$$
(\beta_j,\alpha_i)
=(r_j,r_i)+3(P_Er_j,P_Er_i)
=(r_j,r_i)+1\in\{0,2\}.
$$

Define

$$
\boxed{u_j=\lambda-\frac12\beta_j\quad(1\le j\le12).}
\tag{7}
$$

These vectors satisfy

$$
u_j^2=1,\qquad
(\lambda,u_j)=\frac12,\qquad
(u_j,\alpha_i)\in\{0,1\}.
\tag{8}
$$

Their projections into `span(R)` therefore belong to R*. Furthermore

$$
(u_j,u_k)=\frac14(r_j,r_k)\quad(j\ne k),
\tag{9}
$$

where the right side uses the same sign-changed Y residuals. In particular, all twelve are distinct, their mutual inner products have absolute value at most 1/2, and pairs from different M classes have inner product +/-1/4. There are twelve Y points and only ten positions in each M class. Therefore **every u_j has a partner in a different M class**.

Write

$$
z=\sum_{i=1}^{24}\alpha_i,\qquad U_0=\sum_{j=1}^{12}u_j.
$$

Applying (6) to lambda and using (5) and (7) gives

$$
\boxed{z=4U_0.}
\tag{10}
$$

Indeed `T lambda=48 lambda=z+2 sum beta`, while `sum beta=24 lambda-2U_0`.

### 4. Root and dual-weight facts used below

The following facts make the small classification explicit.

* In rank at most seven the irreducible simply-laced root lattices are `A_n (1<=n<=7)`, `D_n (4<=n<=7)`, E6 and E7. A brief derivation is included after the main proof.
* In A_n, the nonzero dual vectors of squared norm strictly less than one are exactly

$$
\pm\left(e_i-\frac1{n+1}\mathbf1\right),
\qquad 1\le i\le n+1,
\qquad \|\cdot\|^2=\frac n{n+1}.
\tag{11}
$$

The only additional unit vectors in an irreducible A-type dual are the six A3 vectors with two coordinates +1/2 and two -1/2.
* In D_n*, the minimum nonzero squared norm is one, except that this same value is also attained by the half-integral spin vectors for n=4. In E6* and E7* the minima are 4/3 and 3/2.
* For any direct sum R of these lattices, if `a,b in R*`, `a^2=1` and `b^2<=1`, then

$$
(a,b)\in\tfrac12\mathbb Z.
\tag{12}
$$

For completeness, a unit dual vector can be supported on one of the A3/D components just listed, or on two A1 components with squared norm 1/2 in each. All of its pairings with dual vectors of squared norm at most one are half-integral. No other product is possible: every nonzero component costs at least 1/2, and only A1 attains 1/2.

These facts can also be checked with the explicit Cartan matrices and their short dominant weights; the supplied verifier does so using rational arithmetic.

### 5. No D or E component; no rank seven

Let `nu_j` be the projection of u_j into span(R). If `nu_j^2=1`, then u_j lies in span(R). Equation (12) makes its inner product with every other u_k half-integral, contradicting its required +/-1/4 inner product with a partner in another M class. Therefore

$$
\boxed{\nu_j^2<1\quad\text{for all }j.}
\tag{13}
$$

Rank seven is immediately impossible, since the auxiliary ambient space has dimension seven.

Suppose R has a D or E component of rank d. Then d>=4, and (13) forces every u_j to be orthogonal to this component. The projection of lambda on every irreducible component of R is nonzero: each component is generated by some of the alpha_i, and `(lambda,alpha_i)=1`. On a D/E component this projection has squared norm at least one.

It follows that all twelve u_j are unit vectors in a space of dimension at most three, and have common inner product 1/2 with a vector of squared norm at most 1/2. If such vectors exist, their common axial squared component is at least 1/2. Projecting off this axis leaves a space of dimension at most two, with pairwise nonpositive inner products, because `(u_j,u_k)<=1/2`. Such a circle/line configuration has at most four distinct vectors. This contradicts twelve.

Thus R is a sum of A-type components, and its rank is at most six.

### 6. Complete A-type check in ranks four, five and six

Let

$$
R=A_{n_1}\oplus\cdots\oplus A_{n_s},\qquad r=\sum n_i.
$$

The projection `ell=P_R lambda` has a nonzero component in each summand. Every root rho satisfies `|(lambda,rho)|<2`, and its pairing with lambda is integral, so these pairings belong to {0,+1,-1}. In the standard zero-sum realization of A_n, this means that each component of ell is a fundamental weight

$$
\omega_k=(\underbrace{1-k/(n+1),\ldots}_{k},
\underbrace{-k/(n+1),\ldots}_{n+1-k}),
\qquad \omega_k^2=\frac{k(n+1-k)}{n+1}.
\tag{14}
$$

Diagram reversal identifies k with n+1-k. The sum of these norms cannot exceed 3/2.

By (11) and (13), every possible nu_j is either zero or one of the vectors (11) supported on a single summand. Two nonzero summands would already have squared norm at least one.

Here is an exact capacity calculation for each such label nu. Put

$$
a=\frac32-\ell^2,\qquad
b=1-\nu^2,\qquad
 d=\frac12-(\ell,\nu),\qquad h=7-r.
$$

If a>0, project the perpendicular part of u further onto `lambda_perp`. Its remaining squared norm is

$$
s=b-\frac{d^2}{a},
\tag{15}
$$

in dimension at most h-1. A negative s, or positive s in dimension zero, rejects the label. If a=0, require d=0 and use s=b in dimension h.

For a fixed label, the common fixed projection has squared norm 1-s. The remaining vectors of squared norm s must have pairwise inner products at most `s-1/2`. The capacities needed here are elementary:

* s=0 gives at most one point; 0<s<1/4 also gives at most one; s=1/4 gives at most two, which would have opposite remaining parts.
* In dimension one there are at most two points of any positive prescribed norm.
* In dimension two, s=1/2 gives at most four points, since their remaining parts have pairwise nonpositive inner products.
* In dimension two, s=9/14 also gives at most four points. The normalized remaining inner products are at most 2/9. Five circle points force a pair separated by at most 2pi/5, whereas `(sqrt(5)-1)/4>2/9`.

Enumerating the partitions of r and the weights (14) with total squared norm <=3/2 gives exactly the following fifteen cases. `k` lists the weight indices in the same order as the root factors.

| r | R | k | a | Upper bound on the twelve u vectors |
| ---: | --- | --- | ---: | ---: |
| 4 | A4 | 1 | 7/10 | 9 |
| 4 | A4 | 2 | 3/10 | 6 |
| 4 | A3+A1 | 1,1 | 1/4 | 9 |
| 4 | A3+A1 | 2,1 | 0 | exceptional: next section |
| 4 | A2+A2 | 1,1 | 1/6 | 6 |
| 5 | A5 | 1 | 2/3 | 8 |
| 5 | A5 | 2 | 1/6 | 6 |
| 5 | A5 | 3 | 0 | 6 |
| 5 | A4+A1 | 1,1 | 1/5 | 2 |
| 5 | A3+A2 | 1,1 | 1/12 | 3 |
| 6 | A6 | 1 | 9/14 | 0 |
| 6 | A6 | 2 | 1/14 | 0 |
| 6 | A5+A1 | 1,1 | 1/6 | 0 |
| 6 | A4+A2 | 1,1 | 1/30 | 0 |
| 6 | A3+A3 | 1,1 | 0 | 0 |

Every finite label and capacity in this table follows from (11), (14), and (15), with no arbitrary truncation or choice of a witness support. For additional transparency, the capacity decompositions of the nonzero, nonexceptional rows are:

$$
\begin{array}{c|c}
(A_4,1)&5\cdot1+1\cdot4=9\\
(A_4,2)&6\cdot1=6\\
(A_3+A_1,1,1)&4\cdot1+1\cdot1+1\cdot4=9\\
(A_2+A_2,1,1)&6\cdot1=6\\
(A_5,1)&6\cdot1+1\cdot2=8\\
(A_5,2)&6\cdot1=6\\
(A_5,3)&6\cdot1=6\\
(A_4+A_1,1,1)&1\cdot2=2\\
(A_3+A_2,1,1)&3\cdot1=3.
\end{array}
$$

The remaining five rank-six rows have no admissible label in the available perpendicular dimension. Thus every case except the indicated A3+A1 case already contradicts twelve distinct u_j.

### 7. The exceptional A3+A1 case has incompatible counts

Let a_0 be the positive root of the A1 component, with `a_0^2=2` and `(lambda,a_0)=1`. Here

$$
\lambda=\omega_2^{A_3}+a_0/2
$$

lies entirely in span(R).

The only strict-subunit labels nu with `(lambda,nu)=1/2` are four A3 labels of squared norm 3/4, and the single A1 label `a_0/2` of squared norm 1/2. For each A3 label, two u vectors are the maximum: their remaining squared norm is 1/4, and the pairwise upper bound 1/2 forces their remaining parts to be opposite. Thus at most eight u_j have an A3 label.

If m is the number with label `a_0/2`, this gives

$$
m\ge4.
\tag{16}
$$

Let N be the number of B roots alpha_i in the A1 component. Such roots are all +a_0, because their lambda pairing is +1. Pairing (10) with a_0 gives

$$
2N=4m,\qquad N=2m.
$$

The exact frame (6) gives

$$
(a_0,Ta_0)=18\cdot2+20\cdot1^2=56.
$$

The B roots contribute `4N=8m` to this squared-pairing sum. The Y vectors satisfy

$$
(a_0,\beta_j)=2\bigl(1-(a_0,u_j)\bigr),
$$

so they contribute `4(12-m)`. The X contribution is nonnegative. Hence

$$
56\ge8m+4(12-m)=48+4m,
\qquad m\le2,
\tag{17}
$$

contradicting (16). This excludes the last rank-four case.

Combining the preceding steps proves

$$
\boxed{\operatorname{rank}R\le3.}
\tag{18}
$$

### 8. Rank at most three is also impossible: a short final contradiction

The kernel of Phi on the original residual space is U, of dimension six. Since the images of all 24 B residuals span R, their combined original span has dimension at most

$$
6+\operatorname{rank}R\le9.
$$

But every B-class Gram matrix in (2) has rank at least nine: a cycle contributes one zero eigenvalue, and twelve vertices can contain at most three even cycles of length at least four. Therefore both B classes must be `3C4`, both have rank nine, and their spans must coincide.

Choose B_+ as an anchor. Its Gram matrix is

$$
Q=(4I_4-2A_{C_4})\oplus(4I_4-2A_{C_4})\oplus(4I_4-2A_{C_4}).
$$

Take any residual r from B_-. It lies in this anchor span. Its twelve anchor inner products form `epsilon in {+1,-1}^{12}`, with sum zero on each four-cycle. On the zero-sum space the C4 block has eigenvalues 4,4,8. Consequently its pseudoinverse is bounded above by I/4, and each sign block has squared norm four. Thus

$$
\boxed{
4=r^2=\epsilon^{\mathsf T}Q^+\epsilon\le1+1+1=3,
}
$$

a contradiction. This closes f=0.

### 9. Why the small root classification is exhaustive

A positive definite integral lattice generated by norm-two vectors has a finite reduced crystallographic root system: reflection in any norm-two lattice vector preserves the lattice, and positive definiteness makes the norm-two set finite. Its roots generate the same lattice R. Choosing simple roots gives a positive definite matrix `2I-A` with A a simple graph.

A cycle would give a nonpositive quadratic form on the corresponding all-ones vector, so each component is a tree. A vertex of degree at least four contains the semidefinite affine D4 star, and two degree-three vertices contain a semidefinite affine D subtree. Thus a connected diagram is a path or a tree with one trivalent vertex. For arms of positive lengths p,q,s, its Schur complement is positive exactly when

$$
\frac1{p+1}+\frac1{q+1}+\frac1{s+1}>1.
$$

In rank at most seven these are precisely the paths A_n, the arms `(1,1,n-3)` giving D_n, and `(1,2,2)`, `(1,2,3)` giving E6,E7.

For A_n*, all coordinate differences are integral. A vector of squared norm <=1 cannot have coordinate range at least two, since just the maximum and minimum would already contribute at least two to its squared norm. Its nonzero short possibilities are therefore the two-level vectors omega_k, of squared norm `k(n+1-k)/(n+1)`. This proves (11) and the A3 unit exception directly.

For D_n*, coordinates are either all integral or all half-integral. This gives the short-vector statements above immediately. For E6,E7, use the Cartan matrices of the indicated trivalent trees. Their inverse entries are positive and their least diagonal entries are respectively 4/3 and 3/2. Any nonzero dominant dual weight therefore has at least that squared norm; all dual weights can be reflected into the dominant chamber. The accompanying exact Cartan check confirms these two inverse-diagonal minima and the short-weight lists.

In the finite checks, a dominant weight coefficient >=2 has squared norm at least two, because every inverse-Cartan diagonal is at least 1/2 and all entries are nonnegative. Therefore enumeration of 0/1 dominant coefficients is exhaustive for norm <=3/2. Weyl reflections then enumerate the required short dual-vector orbits. Reducible unit vectors have already been covered by the two-A1 observation in Section 4.

### 10. Verification and exact scope

A standard-library rational verifier has passed the following checks: the square-zero parity pattern for all five even class sizes; both auxiliary spectral-block formulas; the short dual-weight lists for A1--A7, D4--D7, E6,E7; the half-integral unit-pairing fact; exhaustive generation of all fifteen A-type cases and every short label in them; every displayed capacity value; the exceptional `m>=4` versus `m<=2` arithmetic; and the C4 projection bound. A second implementation using exact Cartan matrices and Weyl reflections, rather than standard A-type coordinates, reproduced every label group and all fifteen capacity rows. It also separately checked both polynomial Gram identities and the C4 calculation. No floating-point solver, Seidel-matrix search, or unverified infeasibility status enters this new proof.

The verifier is a check of the explicit finite arithmetic. It does not by itself prove the geometric deductions, the elementary root-system reduction, or the inherited global enumeration and source-38 reduction. Those mathematical arguments are stated above for independent review. In particular, the points whose coverage needs review are the auxiliary Gram identity (4), the unit-projection exclusion (13), completeness of the small A-type table, and the exceptional frame identity (10).

The global repository state remains unchanged by this post. The new argument is offered as a complete closure of the final f=0 branch, pending independent acceptance of the proof and its inherited dependencies.


### 11. Reproducible standard-library finite verifier

The following code checks the explicit finite arithmetic described above. The separate Cartan/Weyl audit is supplementary and is not imported by this program.

<details>
<summary>Complete Python verifier (standard library only)</summary>

```python
#!/usr/bin/env python3
"""Exact finite checks for the proposed exclusion of general source 38.

Standard library only. This checks the parity pattern, the short dual-weight
classification used in the proof, all fifteen A-type capacity rows, the
exceptional energy constants, and the last C4 projection bound. It does not
replay the repository's inherited spectral enumeration or its source-38
five-class reduction. No repository paths or network services are accessed.
Run: uv run --no-project verify_source38_closure.py
"""
from __future__ import annotations
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json


def invert(a):
    n = len(a)
    b = [[F(x) for x in row] + [F(i == j) for j in range(n)]
         for i, row in enumerate(a)]
    for j in range(n):
        k = next((k for k in range(j, n) if b[k][j]), None)
        if k is None:
            raise ValueError('singular matrix')
        b[j], b[k] = b[k], b[j]
        t = b[j][j]
        b[j] = [x/t for x in b[j]]
        for k in range(n):
            if k != j:
                t = b[k][j]
                b[k] = [x-t*y for x,y in zip(b[k],b[j])]
    return [row[n:] for row in b]


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def matvec(a,v):
    return tuple(dot(row,v) for row in a)


def cartan(kind,n):
    c = [[F(2 if i==j else 0) for j in range(n)] for i in range(n)]
    if kind == 'A':
        edges = [(i,i+1) for i in range(n-1)]
    else:
        arms = (1,1,n-3) if kind == 'D' else {6:(1,2,2),7:(1,2,3)}[n]
        edges=[]; current=1
        for arm in arms:
            prev=0
            for _ in range(arm):
                edges.append((prev,current));prev=current;current+=1
        assert current==n
    for i,j in edges:c[i][j]=c[j][i]=-1
    return c


def norm_c(v,c):return dot(v,matvec(c,v))


def orbit(v,c):
    seen={tuple(v)}; todo=[tuple(v)]
    while todo:
        w=todo.pop()
        labels=matvec(c,w)
        for i,a in enumerate(labels):
            assert a.denominator==1
            new=list(w);new[i]-=a;new=tuple(new)
            if new not in seen:
                seen.add(new);todo.append(new)
    return seen


def irreducible_checks():
    out={}
    for kind,n in [('A',n) for n in range(1,8)]+[('D',n) for n in range(4,8)]+[('E',6),('E',7)]:
        c=cartan(kind,n);inv=invert(c)
        assert all(x>0 for row in inv for x in row)
        assert min(inv[i][i] for i in range(n))>=F(1,2)
        if kind=='E':assert min(inv[i][i] for i in range(n))=={6:F(4,3),7:F(3,2)}[n]
        if kind=='D':assert min(inv[i][i] for i in range(n))==1
        # A coefficient >=2 in dominant weight coordinates already has
        # squared norm >=2. Positive entries of C^{-1} make 0/1 exhaustive.
        dom=[]; short={tuple(F(0) for _ in range(n))}
        for labels in product((0,1),repeat=n):
            if not any(labels):continue
            w=matvec(inv,labels);norm=dot(labels,w)
            if norm<=F(3,2):
                assert sum(labels)==1
                dom.append((labels,norm))
            if norm<=1:short |= orbit(w,c)
        # The only strict subunit nonzero dual weights are A_n first/last
        # fundamental-weight orbits.
        strict={w for w in short if 0<norm_c(w,c)<1}
        if kind=='A':
            expected=set()
            for j in {0,n-1}:
                e=[F(0)]*n;e[j]=1
                expected |= orbit(matvec(inv,e),c)
            assert strict==expected
        else:assert not strict
        units=[w for w in short if norm_c(w,c)==1]
        for u in units:
            for v in short:
                assert (2*dot(u,matvec(c,v))).denominator==1
        out[f'{kind}{n}']={
            'dominant_nonzero_norms_le_3_over_2':sorted(str(norm) for _,norm in dom),
            'short_dual_vectors_including_zero':len(short),
            'unit_dual_vectors':len(units),
            'half_integral_pairing_check':True,
        }
    # Reducible unit weights not supported on one component consist only
    # of two A1 half-roots, since every nonzero component has norm >=1/2
    # and equality is possible only for A1. Their pairings are half-integral.
    for u in product((-1,1), repeat=2):
        for v in product((-1,0,1), repeat=2):
            assert F(sum(a*b for a,b in zip(u,v)),1).denominator==1
    return out


def partitions(n,minimum=1):
    if n==0:
        yield ()
    for a in range(minimum,n+1):
        for rest in partitions(n-a,a):yield (a,)+rest


def a_cases():
    ans=set()
    for rank in (4,5,6):
        for parts in partitions(rank):
            for ks in product(*(range(1,(n+1)//2+1) for n in parts)):
                comps=tuple(sorted(zip(parts,ks)))
                if sum(F(k*(n+1-k),n+1) for n,k in comps)<=F(3,2):ans.add(comps)
    return sorted(ans,key=lambda v:(sum(n for n,_ in v),v))


def label_capacity(s,dim):
    if s==0:return 1
    if dim==0:return 0
    if s<F(1,4):return 1
    if s==F(1,4):return 2
    if dim==1:return 2
    if dim==2 and s==F(1,2):return 4
    if dim==2 and s==F(9,14):
        # Circle: cos(angle)<=2/9. Five points force a pair of angular
        # distance <=2pi/5; cos(2pi/5)=(sqrt(5)-1)/4>2/9.
        assert F(5)>F(17,9)**2
        return 4
    if dim==3 and s==F(1,2):return 6  # only the exceptional row
    raise AssertionError((s,dim))


def capacity(comps):
    r=sum(n for n,k in comps);h=7-r
    lam=[];offsets=[]
    for n,k in comps:
        offsets.append(len(lam));m=n+1
        lam += [F(j<k)-F(k,m) for j in range(m)]
    a=F(3,2)-dot(lam,lam)
    labels={tuple(F(0) for _ in lam)}
    for (n,k),off in zip(comps,offsets):
        m=n+1
        for j in range(m):
            for sign in (-1,1):
                v=[F(0) for _ in lam]
                for i in range(m):v[off+i]=sign*(F(i==j)-F(1,m))
                labels.add(tuple(v))
    groups=Counter();upper=0
    for v in labels:
        b=1-dot(v,v);d=F(1,2)-dot(lam,v)
        assert b>0
        if a==0:
            if d:continue
            s=b;dim=h
        else:
            assert a>0 and h>0
            s=b-d*d/a;dim=h-1
        if s<0 or (s>0 and dim==0):continue
        cap=label_capacity(s,dim)
        upper+=cap
        groups[(str(dot(v,v)),str(s),dim,cap)]+=1
    return {
        'components':[[n,k] for n,k in comps],
        'rank':r,'lambda_perpendicular_norm_squared':str(a),
        'raw_capacity_upper_bound':upper,
        'label_groups':[
            {'projection_norm_squared':key[0],'free_norm_squared':key[1],
             'free_dimension':key[2],'capacity_per_label':key[3],'number_of_labels':num}
            for key,num in sorted(groups.items())],
    }


def main():
    sizes=[12,12,10,10,10]; classes=[i for i,n in enumerate(sizes) for _ in range(n)]
    b=[[int(i!=j) for j in classes] for i in classes]
    assert all(sum(b[i][k]*b[k][j] for k in range(54))%2==0
               for i in range(54) for j in range(54))
    # Spectral-block coefficients of the two integral Gram constructions.
    assert [F(l-16,2)+(1 if l==14 else 0) for l in (14,16,18)]==[0,0,1]
    assert [F(l-16,2)+(6 if l==12 else 0) for l in (12,16,18)]==[4,0,1]
    # f=2 unit-axis energy and norm constraints.
    assert 20>2*(18-10) and 20<=3*(18-10)
    assert all(sum(s)%2==0 for s in product((-1,1),repeat=4))
    # f=0: auxiliary Gram, lambda, unit vectors and total frame constants.
    for t,p18,target in [(1,F(4,3),2),(0,F(2),2),(2,F(10,3),6)]:
        assert p18+F(2,3)*t*t==target
    assert F(3,2)+F(6,4)-2==1
    assert 18+20*F(3,2)==48
    dual=irreducible_checks()
    expected={
      ((4,1),):9,((4,2),):6,((1,1),(3,1)):9,
      ((1,1),(3,2)):14,((2,1),(2,1)):6,
      ((5,1),):8,((5,2),):6,((5,3),):6,
      ((1,1),(4,1)):2,((2,1),(3,1)):3,
      ((6,1),):0,((6,2),):0,((1,1),(5,1)):0,
      ((2,1),(4,1)):0,((3,1),(3,1)):0,
    }
    cases=a_cases();assert set(cases)==set(expected) and len(cases)==15
    rows=[]
    for case in cases:
        row=capacity(case);assert row['raw_capacity_upper_bound']==expected[case]
        if case==((1,1),(3,2)):
            assert F(56-48,4)==2
            assert 12-4*2==4
            row['closure']='m>=4 from four A3 labels of capacity two; m<=2 from 56>=48+4m'
        else:
            assert row['raw_capacity_upper_bound']<12
            row['closure']='fewer than twelve unit vectors'
        rows.append(row)
    # Four-cycle inverse on its zero-sum subspace: exact Moore-Penrose formula.
    q=[[F(4 if i==j else (-2 if (i-j)%4 in (1,3) else 0)) for j in range(4)] for i in range(4)]
    qp=[[F(15,96)-F(((i-j)%4)*(4-(i-j)%4),16) for j in range(4)] for i in range(4)]
    energies=Counter()
    for eps in product((-1,1),repeat=4):
        if sum(eps):continue
        energies[str(dot(eps,matvec(qp,eps)))]+=1
    assert energies=={'1':4,'1/2':2}
    assert 3*max(F(x) for x in energies)<4
    result={
      'status':'PASS',
      'scope':'Exact arithmetic and finite classification checks for the new argument; inherited source-38 reduction and the global 1718-spectrum proof chain are not replayed.',
      'baseline':'78b4d203c54ba1e3a2347b28d2ebc324bf65dbfa',
      'class_parity_square_zero':True,'f2_axis_obstruction':True,
      'irreducible_short_weight_checks':dual,
      'complete_A_type_cases_of_rank_four_to_six':rows,
      'C4_sign_energy_distribution':dict(energies),
      'new_conclusion_conditional_on_inherited_reduction':'Both f=0 and f=2 are excluded; source 38 is excluded after the inherited branch-0 exclusion.',
    }
    path=Path(__file__).with_suffix('.json')
    path.write_text(json.dumps(result,indent=2)+'\n')
    print('PASS: parity, short dual weights, 15 complete A-type rows, exceptional energy, C4 projection')
    for row in rows:print(row['components'],row['raw_capacity_upper_bound'],row['closure'])
    print('Wrote',path)

if __name__=='__main__':main()
```

</details>
