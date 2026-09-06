# Source-102 independent hand audit

**Independent hand review: PASS.** The entire retained source-102 domain forces the simple 9-eigenvector to have exactly seven nonzero coordinate positions. A Seidel eigenvector with eigenvalue 9 requires at least ten such positions. This contradiction excludes the full retained leaf and, with the frozen completed incoming coverage, the source-102 parent spectrum.

This is a hand proof with raw-record and metadata verification. No new mathematical program, numerical certificate checker, LP, polynomial factorization, count enumeration or sign assignment search was executed for this review. The source-80 and other previously frozen evidence remains unchanged.

## Complete inherited scope

The frozen [extension-tail frame](spectral_quadratic_field_extension_tail_frame.json), [profile](spectral_quadratic_field_extension_tail_profile.json) and [independent audit](spectral_quadratic_field_extension_tail_audit.json) agree on every source-102 leaf identity, allowed type list and status. The incoming audit has `audit_complete=true`, `profile_audit_complete=true`, `frame_audit_complete=true`, `complete_frozen_incoming_scope_verified=true` and `all_selected_parents_audited=true`. Its source-102 profile and frame assessments are both `pass`.

The entire incoming field scope is:

| Inherited branch | Support case | Original rank-one joint class | Field leaf count | Retained leaf |
| --- | --- | --- | --- | --- |
| 0 | 1 | 0 | 46 | None |
| 1 | 2 | 46 | 37 | Leaf 0, field class \([0]\) |

The two branches contain 83 field leaves in total. All 82 other leaves have audited infeasible status. Every leaf's complete identity, type list and status was joined to the independent audit, and both branch domains were joined to the original [odd rank-one record](spectral_rank_one_odd.json). The profile, frame and audit have empty all-zero omission lists in both branches.

The separately rejected support case 3, original odd rank-one joint class 65, is recorded consistently in the profile and audit. It is not one of the 83 field leaves. The earlier [odd-parity audit](spectral_rank_one_odd_parity_audit.json) retains original classes \(0,46,65\) after excluding \(11,38,47,57\); the [projection-support audit](spectral_projection_support_audit.json) verifies the subsequent rejection of class 65. These are frozen incoming conclusions. The corresponding earlier mathematical certificates were not replayed.

The unique retained identity is inherited branch 1, support case 2, family `rank_one`, original projection joint class 46 in `spectral_rank_one_odd.json`, joint leaf 0 and field-class list \([0]\). Its complete type order is

\[
I=(0,11,78,107,125,322,389,411,467,726,845,984).
\]

The proof uses all twelve types. It does not restrict to the six types appearing in the saved rational witness.

## Raw polynomial normalization

The [ordinary source record](spectral_deletion_resume_record/73b318c99fbf344bdc127e9e1f7d9b86ceea512ae06bd8a1e20f1e2d9380add1.json) is complete, contains 1039 deletion types, and records original source ID 102. The frozen factor profile gives

\[
\begin{aligned}
q(x)&=x^2-23x+122,\\
\chi(x)&=(x+5)^{41}(x-11)^{13}(x-9)(x-13)(x-17)q(x),\\
m(x)&=(x+5)(x-11)(x-9)(x-13)(x-17)q(x).
\end{aligned}
\]

In particular, 9 has multiplicity one, \(\deg m=7\), and the common deletion factor is

\[
D(x)=\frac{\chi(x)}{m(x)}=(x+5)^{40}(x-11)^{12}.
\]

Direct hand expansion of the displayed minimal-polynomial product gives the saved descending coefficients

\[
(1,-68,1827,-23690,130839,115648,-4354747,13346190).
\]

Put \(y=(x-11)/2\). The raw normalized minimal polynomial is

\[
\begin{aligned}
f(y)=\frac{m(11+2y)}{128}
&=(y+8)y(y+1)(y-1)(y-3)\left(y^2-\frac y2-\frac52\right)\\
&=y^7+\frac92y^6-30y^5-5y^4+89y^3+\frac12y^2-60y.
\end{aligned}
\]

Its descending coefficients agree with every entry of the ordinary record's `squarefree` field. Independently, the raw \(F\)-polynomial has the hand-verified product

\[
F(y)=2y^{12}(y+1)(y-1)(y-3)\left(y^2-\frac y2-\frac52\right).
\]

The factor multiplying \(y^{12}\) expands as \(2y^5-7y^4-4y^3+22y^2+2y-15\), matching all six leading raw coefficients and all twelve trailing zeros. Thus the raw parent identity is

\[
\chi(11+2y)=2^{59}(y+8)^{41}\frac{yF(y)}2.
\]

For each ordinary type, write its monic degree-six polynomial as \(Q_t(y)\). The actual reduced deletion polynomial is

\[
h_t(x)=64Q_t\!\left(\frac{x-11}{2}\right),
\qquad
\chi_{S\setminus i}(x)=D(x)h_{t(i)}(x).
\]

The scale 64 follows from \(\deg h_t=6\) and monicity. It must accompany the variable change when computing a projector diagonal.

The complete ordinary target can also be reconstructed by hand, without the saved count witness:

\[
T(y)=f'(y)+40\frac{f(y)}{y+8}+12\frac{f(y)}y.
\]

The three terms have descending coefficient vectors

\[
\begin{aligned}
f' &: (7,27,-150,-20,267,1,-60),\\
40f/(y+8) &: (40,-140,-80,440,40,-300,0),\\
12f/y &: (12,54,-360,-60,1068,6,-720).
\end{aligned}
\]

Their sum is the entire stored target

\[
(59,-59,-590,360,1375,-293,-780).
\]

## Every retained projector diagonal

The twelve ordinary columns all begin with \((1,-1,-10)\). Writing the remaining four coefficients as \((a,b,c,d)\),

\[
Q_t(y)=y^6-y^5-10y^4+ay^3+by^2+cy+d,
\qquad
Q_t(-1)=-8-a+b-c+d.
\]

Every full seven-entry column was matched directly between the ordinary deck and retained frame. The evaluations in this table were checked by hand:

| Type \(t\) | \((a,b,c,d)\) | \(Q_t(-1)\) | \(h_t(9)\) | \((P_9)_{ii}\) |
| --- | --- | --- | --- | --- |
| 0 | \((5,22,0,-9)\) | 0 | 0 | 0 |
| 11 | \((5,25,-4,-16)\) | 0 | 0 | 0 |
| 78 | \((6,25,-5,-16)\) | 0 | 0 | 0 |
| 107 | \((7,17,-2,-4)\) | 0 | 0 | 0 |
| 125 | \((7,18,-6,-1)\) | 8 | 512 | \(1/7\) |
| 322 | \((8,17,-11,-4)\) | 8 | 512 | \(1/7\) |
| 389 | \((8,18,-7,-1)\) | 8 | 512 | \(1/7\) |
| 411 | \((8,19,-7,-10)\) | 0 | 0 | 0 |
| 467 | \((9,13,-8,-4)\) | 0 | 0 | 0 |
| 726 | \((10,14,-13,-1)\) | 8 | 512 | \(1/7\) |
| 845 | \((10,19,-13,-6)\) | 8 | 512 | \(1/7\) |
| 984 | \((12,13,-15,0)\) | 8 | 512 | \(1/7\) |

For the denominator, direct evaluation of the minimal-polynomial product gives

\[
m'(9)=(14)(-2)(-4)(-8)(-4)=3584,
\]

where \(q(9)=-4\). This agrees with the saved derivative in both the factor profile and original rank-one record. Equivalently, \(f'(-1)=56\) and \(m'(9)=64f'(-1)\). The resolvent residue identity therefore gives

\[
(P_9)_{ii}=\frac{h_{t(i)}(9)}{m'(9)}
=\frac{64Q_{t(i)}(-1)}{3584}
=\frac{Q_{t(i)}(-1)}{56}.
\]

## Seven positions contradict eigenvalue nine

Let \(n_t\) be the number of coordinate positions of deletion type \(t\). In the full eight-row count system, including the unused norm row, take

\[
\lambda=(1,-1,1,-1,1,-1,1,0).
\]

Its column evaluations in order \(I\) are

\[
\lambda A=(0,0,0,0,8,8,8,0,0,8,8,8),
\]

and its target evaluation is

\[
\lambda b=59+59-590-360+1375+293-780=56.
\]

Consequently every count vector in the full retained domain obeys

\[
n_{125}+n_{322}+n_{389}+n_{726}+n_{845}+n_{984}=7.
\]

There are six positive **type labels**, but the equation counts seven **coordinate positions**. Each label may occur repeatedly or be absent. This identity holds for the entire domain, including the five positive labels absent from the saved rational witness.

Since 9 is a simple eigenvalue, write \(P_9=vv^{\mathsf T}\) with \(Sv=9v\) and \(\|v\|=1\). The table and count identity show that \(v\) is supported on exactly seven positions and each nonzero entry has absolute value \(1/\sqrt7\). For any supported position \(i\), the Seidel conditions \(S_{ii}=0\) and \(|S_{ij}|=1\) yield

\[
\frac9{\sqrt7}=|9v_i|
=\left|\sum_{j\ne i}S_{ij}v_j\right|
\le\frac6{\sqrt7},
\]

which is impossible. The other 52 coordinates contribute zero to this sum.

More generally, if a Seidel eigenvector has support size \(k\), choosing a coordinate of maximum absolute value gives \(|\lambda|\le k-1\). Thus eigenvalue 9 requires at least ten positions. The full leaf forces seven, independently of any choice of signs or a count witness.

The complete incoming audit accounts for every other branch and leaf. Hence the source-102 parent spectrum is excluded within that inherited spectral/deletion framework.

## Frozen input record

The following full-file digests were checked during this read-only review. The extension-tail audit binds the raw ordinary record, factor profile and original rank-one record, as well as the full frame and profile.

| Input | SHA-256 |
| --- | --- |
| Extension-tail frame | `308dc41a92a939a7f52d06856de14e290322e6721235964fd1df24a4f447482f` |
| Extension-tail profile | `0b6159ecfe0696bb5b66e5d91fa853aec23e9089d8bd661253c8bbd0fd1038ff` |
| Extension-tail independent audit | `2cb140ac225b4c053e31750eb0cbc367a5f03dff7fcf03aeebf06bddbe612380` |
| Source-102 ordinary record | `3c71e32a95f340fb1f4aa8d1841d0805a2c0deeb42131849eb7b4674da4c35bf` |
| Factor profile | `23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff` |
| Original odd rank-one record | `669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e` |
| Odd-parity record | `338b4f85e3619ab4c1efb0644b0a5e628501a737e001e61983434c79ea2010d6` |
| Odd-parity independent audit | `b0a40fc2f71f11e523fd8086cbc8fdfc8c061a92afbfd6f96a2059df53f585e9` |
| Projection-support record | `a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64` |
| Projection-support independent audit | `030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b` |

Tool use was limited to file reads, SHA-256 checks, JSON metadata joins and writing this audit. Polynomial expansions, target reconstruction, the twelve evaluations, projector normalization and the support contradiction were verified by hand. This document records independent mathematical review; it does not claim a new numerical audit execution.
