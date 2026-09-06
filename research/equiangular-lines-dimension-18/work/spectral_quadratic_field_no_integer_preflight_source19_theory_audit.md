# Source19 quadratic residual audit

The proposed source19 exclusion passes this independent hand review. On its only surviving B22 leaf, the complete count system forces at least four coordinates of deletion type107. A principal block of a positive semidefinite residual has room for at most two. The other two B22 leaves and every earlier inherited projection alternative are accounted for below.

This review reads the full exploration [entry](../ENTRY.md), the frozen [B22 frame](spectral_quadratic_field_frame.json), [field profile](spectral_quadratic_field_profile.json), and [complete independent audit](spectral_quadratic_field_audit.json), together with their named source19 input records and the [quadratic field theory audit](spectral_quadratic_field_theory_audit.md). All displayed mathematical derivations and certificate evaluations are by hand. Execution was restricted to reading raw records and computing SHA-256 digests; no mathematical program, LP, enumeration, field-square search, or old auditor was executed. Only this new note was written.

## Input identity

The source19 ordinary record is [the record with spectrum key `fe8aff9d…1429fb`](spectral_deletion_resume_record/fe8aff9db86721ab9ea258812f3ef7731e2d4b895d802617de5ea220491429fb.json). Its original source identity is 19, its complete ordinary deletion deck has 139 types, and its six full coefficient targets are

\[
(59,59,-472,-562,272,320).
\]

The actual characteristic polynomial and full square-free minimal polynomial are

\[
\chi_S(x)=(x+5)^{41}(x-9)^2(x-11)^{10}(x-13)^4q(x),
\qquad q(x)=x^2-25x+138,
\]

\[
m(x)=(x+5)(x-9)(x-11)(x-13)q(x).
\]

The quadratic has discriminant 73, with \(8^2<73<9^2\), and characteristic-polynomial multiplicity one. Its two real roots therefore have rank-one projectors. In contrast, the projector ranks at 9, 11, and 13 are respectively 2, 10, and 4; no rank-one assertion is made for those factors. The normalized deletion transform uses the entire degree-six polynomial \(m\):

\[
h_i(x)=32Q_i((x-11)/2),
\qquad (P_\lambda)_{jj}=\frac{h_i(\lambda)}{m'(\lambda)}
\quad\text{when coordinate }j\text{ has type }i.
\]

The following current digests were read directly. The B22 audit's `artifact_sha256` agrees with both producer digests, and its verified input manifests agree with every listed inherited input digest.

| Artifact | SHA-256 |
| --- | --- |
| B22 frame | `a4ebd099284b8c711ff8c1a39360dfb738f5ee9f4a5a41b366cd9968469f61c0` |
| B22 field profile | `8b9d54ec4ce517de4e17906bd9e2e545db8510792d2c68fc6da64ed094743ce4` |
| B22 independent audit | `9f4465bbdd6f21a3b14cc1ca485846180f8d5aebbb49e8ecd79f6cf6d2ef4158` |
| Source19 ordinary record | `ef85a8fe3a6ee7180bcdd6f484c9dc75a2aa73edd9c6fbf162c9c9ff342ebf90` |
| Source19 rank-two projection record | `4fddebe7eaaeda10598789cb7c84c758fcecfceb2e436f52d4d91111a0a56599` |
| Projection support record | `a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64` |
| Independent projection support audit | `030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b` |
| Resultant squareclass factor profile | `23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff` |

The complete B22 audit reports `audit_complete`, `profile_audit_complete`, `frame_audit_complete`, and `complete_frozen_incoming_scope_verified` as true, with no pending source and no failure. Its source19 entry records three verified field leaves, one surviving inherited branch, and one earlier support-rejected branch. This audit uses that already independently checked incoming classification; it does not reenumerate the original spectral or deletion search.

## Count identity

The surviving leaf has the exact identity

\[
(\text{inherited branch},\text{support case},\text{old joint class},
\text{field class},\text{joint leaf})=(0,1,0,0,0)
\]

and original deletion order \(I=(1,4,10,49,82,107)\). Its complete seven-row column table is as follows. The first six entries are the coefficients of \(Q_i\), in descending degree order, and the last entry is the scaled signed field norm.

| Type \(i\) | Full column \(A_i\) |
| --- | --- |
| 1 | \((1,1,-8,-11,4,7,3)^{\mathsf T}\) |
| 4 | \((1,1,-8,-10,3,4,-6)^{\mathsf T}\) |
| 10 | \((1,1,-8,-9,0,0,8)^{\mathsf T}\) |
| 49 | \((1,1,-8,-8,7,7,27)^{\mathsf T}\) |
| 82 | \((1,1,-8,-6,6,0,4)^{\mathsf T}\) |
| 107 | \((1,1,-8,-5,7,4,-54)^{\mathsf T}\) |

Write \(A=(A_1,A_4,A_{10},A_{49},A_{82},A_{107})\). Every actual count vector satisfies

\[
An=b,
\qquad b=(59,59,-472,-562,272,320,0)^{\mathsf T},
\qquad n_i\ge0.
\]

Use the integer row multiplier

\[
\ell=(-236,0,0,-38,-2,-27,5).
\]

Direct evaluation on all six full columns gives

\[
\ell A=(0,0,146,0,0,-438).
\]

For example, the type10 evaluation is \(-236+342+40=146\); the type107 evaluation is \(-236+190-14-108-270=-438\). The target evaluation is

\[
\ell b=-236(59)-38(-562)-2(272)-27(320)
=-13924+21356-544-8640=-1752.
\]

Consequently

\[
146n_{10}-438n_{107}=-1752,
\qquad \boxed{n_{10}-3n_{107}=-12}.
\]

Since \(n_{10}\ge0\), putting \(f=n_{107}\) gives \(f\ge4\). This lower bound holds already for nonnegative real solutions of the complete count equations. It needs neither integrality nor a claim that a particular affine parametrization exhausts those equations.

## Projection bound

The type107 deletion polynomial is

\[
Q_{107}(y)=y^5+y^4-8y^3-5y^2+7y+4.
\]

Its relevant evaluations are

\[
Q_{107}(-1)=0,\qquad Q_{107}(0)=4,\qquad Q_{107}(1)=0.
\]

The full minimal-polynomial derivatives are

\[
\begin{aligned}
m'(9)&=14(-2)(-4)(-6)=-672,\\
m'(11)&=16(2)(-2)(-16)=1024,\\
m'(13)&=18(4)(2)(-18)=-2592.
\end{aligned}
\]

Thus, on every type107 coordinate,

\[
(P_9)_{jj}=0,\qquad (P_{11})_{jj}=\frac{128}{1024}=\frac18,
\qquad (P_{13})_{jj}=0.
\]

Let \(q(\theta)=0\), with conjugate root \(\bar\theta=25-\theta\). The saved root \(\beta_{107}=13-\theta\) is consistent with the frozen residue data because

\[
(13-\theta)^2=31-\theta,
\qquad (-117+15\theta)(31-\theta)=-1557+207\theta=h_{107}(\theta).
\]

The last expression is nonzero because \(\theta\) is irrational. The conjugate-sign rule in the B22 theory audit therefore applies.

For completeness, the required common switch can be proved directly on the type107 coordinates. Let \(J\) be that set, with \(|J|=f\), and choose an actual coordinate \(r\in J\), possible because \(f\ge4\). All diagonal entries of \(P_\theta\) on \(J\) are the same nonzero value \(w_{107}\). Rank one gives

\[
\left(\frac{(P_\theta)_{jr}}{w_{107}}\right)^2=1
\quad(j\in J).
\]

The ratios belong to \(\mathbb Q(\theta)\), so each is a rational sign \(\varepsilon_j\in\{1,-1\}\). Conjugation fixes these signs. A single rational diagonal sign matrix \(D\), using \(D_{jj}=\varepsilon_j\) on \(J\), therefore makes both conjugate projector blocks constant:

\[
(DP_\theta D)[J,J]=w_{107}\mathbf1\mathbf1^{\mathsf T},
\qquad
(DP_{\bar\theta}D)[J,J]=\bar w_{107}\mathbf1\mathbf1^{\mathsf T}.
\]

This uses the same coordinate signs at both embeddings. The signs at coordinates outside \(J\) can be arbitrary. Set \(\widetilde S=DSD\) and write all projectors below after this same switch. The weighted quadratic contribution

\[
C=(\theta+5)P_\theta+(\bar\theta+5)P_{\bar\theta}
\]

is constant on \(J\times J\). Its constant is determined without field division: the diagonal spectral identity for \(\widetilde S+5I\) gives

\[
C_{jj}=5-14(P_9)_{jj}-16(P_{11})_{jj}-18(P_{13})_{jj}
=5-2=3.
\]

Hence \(C[J,J]=3\mathbf1\mathbf1^{\mathsf T}\). Now define

\[
R=\widetilde S+5I-C=14P_9+16P_{11}+18P_{13}\succeq0.
\]

On \(J\), its diagonal entries equal 2. For distinct \(j,k\in J\), switching preserves the Seidel condition, so

\[
R_{jk}=\widetilde S_{jk}-3\in\{-4,-2\}.
\]

Positivity of the principal block yields

\[
0\le\mathbf1^{\mathsf T}R[J,J]\mathbf1
\le2f-2f(f-1)=2f(2-f).
\]

Since \(f>0\), this implies \(f\le2\), contradicting the count lower bound \(f\ge4\). The entire retained B22 leaf is therefore excluded, without any search over coordinate signs or integer count vectors.

## Coverage

The frozen [source19 rank-two record](spectral_low_rank_projection_screen_record/source-19.json) has four old joint classes. The B22 record refines the surviving support case of old joint class0 into exactly three field leaves and records no omitted all-zero leaf. The following argument accounts separately for each alternative.

| Old joint class | Original deletion domain | Disposition |
| --- | --- | --- |
| 0, field leaf0 | \(1,4,10,49,82,107\) | New count/residual contradiction above |
| 0, field leaf1 | \(8\) | Signed norm forces \(n_8=0\); count row forces \(n_8=59\) |
| 0, field leaf2 | \(27\) | Signed norm forces \(n_{27}=0\); count row forces \(n_{27}=59\) |
| 1, support case2 | \(0,9,28,29,35,56,93\) | Rank-two eigenvalue9 support contradiction below |
| 2 | \(45\) | Existing full ordinary Farkas certificate checked below |
| 3 | \(12,30,50,55\) | Existing full ordinary Farkas certificate checked below |

The three field classes are also directly consistent with the saved square certificates. Relative to type1, the six retained roots are

\[
1,\quad (13-\theta)/3,\quad (19-\theta)/3,
\quad3,\quad(\theta-7)/3,\quad13-\theta.
\]

Their signed norms, multiplied by 3, are exactly the final row \((3,-6,8,27,4,-54)\). The two other references have rational ratios \(h_8/h_1=11/3\), \(h_{27}/h_1=19/3\), and \(h_{27}/h_8=19/11\). None is a square in \(\mathbb Q(\sqrt{73})\): neither the indicated reduced rational number nor that number divided by 73 is a rational square, as their reduced numerators 11 and 19 lie strictly between consecutive integer squares. There is no zero type in this branch. These identities agree with the complete independent field-partition audit.

For each singleton B22 leaf, the saved full certificate is \((-1,0,0,1,-1,-1,23)\). Its single column evaluates to zero for both type8 and type27, and its common target evaluation is

\[
-59-562-272-320=-1213<0.
\]

For old joint class1, the support record and its independent audit identify support case2 as excluded at the eigenvalue9 factor. A direct hand reconstruction gives the same result. On its seven listed types, \(Q_i(-1)\) is \(-3\) precisely at types35 and56 and is zero at the other five. Since \(m'(9)=-672\), the nonzero projector diagonal is \(32(-3)/(-672)=1/7\). As \(\operatorname{tr}P_9=2\), its coordinate support has exactly 14 elements.

A positive semidefinite projector has zero row and column wherever its diagonal vanishes. Thus the two eigenvectors at eigenvalue9 are supported on those 14 coordinates, and the corresponding principal Seidel submatrix has eigenvalue9 with multiplicity at least two. Its other twelve eigenvalues have sum \(-18\), because its trace is zero, and sum of squares

\[
14\cdot13-2\cdot9^2=20.
\]

Cauchy–Schwarz would require \(18^2\le12\cdot20\), or \(324\le240\), a contradiction. This independently confirms the inherited support rejection without repeating its support search.

For old joint class2, the saved ordinary certificate is \((-6,0,0,6,13,-6)\). Its type45 column evaluates to

\[
-6+6(-8)+13(6)-6(4)=0,
\]

whereas its target evaluates to \(-2110\). For old joint class3, the saved ordinary certificate is \((12,0,0,1,-1,-1)\). Its four column evaluations in order \((12,30,50,55)\) are \((2,3,4,0)\), and its target evaluation is \(708-562-272-320=-446\). Both are complete nonnegative-column Farkas contradictions.

The frozen incoming classification therefore leaves no unassessed source19 alternative. This is a complete exclusion of source19 within that audited incoming spectral classification. It does not itself settle any other source or the global 59-line existence question, and it does not mutate the frozen B22 records or any global exclusion summary.
