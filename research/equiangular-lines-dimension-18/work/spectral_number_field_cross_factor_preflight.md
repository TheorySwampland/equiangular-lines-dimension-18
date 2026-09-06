# Number-field cross-factor preflight

The complete ordinary-plus-frame equality system fixes the source-120 count vector uniquely. The other five examined leaves have affine dimensions 1, 4, 5, 3, and 4. The source-146 norm-0 equations also force the occurrence count \(n_{121}=1/2\), a direct integrality obstruction for that leaf, subject to independent verification of the extracted equality. Source 146 has a separate surviving norm-3 leaf, so this does not exclude the parent.

This preflight covers only the five canonical surviving parents 120, 146, 164, 235, and 280, with their six complete feasible leaves. The frame-extension output also retains sources 93 and 408, but they were excluded through other routes; only their metadata was read and no rank calculation was run for them. Source 93 has the simple rational eigenvalue 9. Source 408 has no simple rational eigenvalue and inherits a rank-two quadratic branch.

## Frozen input

The [projection-frame extension](spectral_number_field_projection_frame_extension.json) has SHA-256 `0724b5219b7aa7531eba5d97ccc67147315c714d14aac5465906ae2eebdf36f7`; its [complete independent audit](spectral_number_field_projection_frame_extension_audit.json) has SHA-256 `e3bec94895be768651144fb8b157499a20b5fabc9e6ac59588fa3125edf02802`. Both completion flags and their output binding were checked.

The inherited rational rank-one data are [spectral_rank_one_odd.json](spectral_rank_one_odd.json), SHA-256 `669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e`, and [its audit](spectral_rank_one_odd_audit.json), SHA-256 `3c956ae78b189783dba84ca8109ce67d5e0f3718d0e7308eeaf5f606faa8080a`. The frame leaf's full inherited identity was matched to the audited leaf and to the indicated original projection joint class. The ordinary records were checked against their stored digests, their targets against the frame auditor's reconstructed targets, and their identities against the rational rank-one source.

All six leaves have number-field class 0 and cubic selected factor. Their numbering below is local to this note.

| Leaf | Source | Norm class | Original support case | Projection class | Allowed type count | Ordinary rows | Frame rows | Full rank | Equality affine dimension |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L1 | 120 | 0 | 1 | 0 | 6 | 6 | 6 | 6 | 0 |
| L2 | 146 | 0 | 1 | 0 | 9 | 7 | 6 | 8 | 1 |
| L3 | 146 | 3 | 2 | 1 | 12 | 7 | 6 | 8 | 4 |
| L4 | 164 | 0 | 1 | 0 | 13 | 7 | 6 | 8 | 5 |
| L5 | 235 | 9 | 2 | 1 | 11 | 7 | 6 | 8 | 3 |
| L6 | 280 | 7 | 6 | 5 | 11 | 7 | 6 | 7 | 4 |

Every coefficient rank equals its augmented rank. The counts refer to all inherited ordinary rows and all six frame rows, with no rows omitted by a solver. The frozen witness for each leaf was separately checked against every original row. No LP was called.

## Complete domain and parameter

All indices in this section are the original deletion-type indices. Every displayed parametrization describes the full rational equality solution space; nonnegative and integer count restrictions have not been searched.

For L1, the allowed order and unique count vector are

\[
I_1=(0,11,26,71,215,295),\qquad
n=(14,29,9,4,3,0).
\]

For L2, use \(I_2=(0,3,10,11,12,44,56,58,121)\) and \(t=n_{56}\). The full affine solution is

\[
n=(59/2+t,\ 2,\ 9/2-t,\ 19/2-t,\ 4,\ 1,\ t,\ 8,\ 1/2).
\]

In particular, the nonintegral value of \(n_{121}\) is independent of the free parameter. No integer-count enumeration is needed to verify an exact row-space certificate for this equality.

For L3, the allowed order is \(I_3=(0,2,3,10,12,16,25,29,44,101,110,132)\). Put \((t,u,v,w)=(n_{29},n_{101},n_{110},n_{132})\). The remaining coordinates are

\[
\begin{aligned}
n_0&=20+u+2v+2w,& n_2&=10+t-v+w,\\
n_3&=2-t-w,& n_{10}&=4-u,\\
n_{12}&=-4+t+u+v+2w,& n_{16}&=16-t-u-2v-2w,\\
n_{25}&=10-t-v-3w,& n_{44}&=1-u.
\end{aligned}
\]

For L4, the allowed order is \(I_4=(0,1,11,19,20,28,29,45,74,144,181,233,267)\). Put \((t,u,v,w,s)=(n_{74},n_{144},n_{181},n_{233},n_{267})\). Then

\[
\begin{aligned}
n_0&=10+2t+4u+2v+2w+2s,& n_1&=4-2t-3u+w+s,\\
n_{11}&=4-u,& n_{19}&=21-t-2u-v-w-s,\\
n_{20}&=14-u-2v-2w,& n_{28}&=8+u-w-3s,\\
n_{29}&=-4-t+w+2s,& n_{45}&=2+t+u-w-2s.
\end{aligned}
\]

For L5, the allowed order is \(I_5=(1,9,10,33,82,169,261,338,360,434,519)\). Put \((t,u,v)=(n_{360},n_{434},n_{519})\). Then

\[
\begin{aligned}
n_1&=-5-t+5u+5v,& n_9&=34-v,\\
n_{10}&=25+t-5u-3v,& n_{33}&=2+t-u,\\
n_{82}&=2-2v,& n_{169}&=-t,\\
n_{261}&=-3-t+u+v,& n_{338}&=4-u-v.
\end{aligned}
\]

A direct consequence of these recorded equations illustrates the distinction between equality dimension and nonnegative countspace dimension. Nonnegativity of \(n_{360},n_{169}\) forces \(t=0\). Then \(n_{82}\ge0\) gives \(v\le1\), \(n_{33}\ge0\) gives \(u\le2\), and \(n_{261}\ge0\) gives \(u+v\ge3\). Hence \((t,u,v)=(0,2,1)\), fixing the full nonnegative count vector to

\[
n=(10,33,12,0,0,0,0,1,0,2,1).
\]

This is an algebraic consequence of the preflight RREF, not a second numerical pass or a cross-factor sign test. It has been reported for separate coordination and verification.

For L6, the allowed order is \(I_6=(0,13,21,24,36,249,393,711,742,874,933)\). Put \((t,u,v,w)=(n_{249},n_{711},n_{874},n_{933})\). Then

\[
\begin{aligned}
n_0&=8+t-u+2v,& n_{13}&=14+2u+3v+2w,\\
n_{21}&=26-t-u-3v-w,& n_{24}&=-5+u+w,\\
n_{36}&=4-t-3v-w,& n_{393}&=10-2u-2w,\\
n_{742}&=2.
\end{aligned}
\]

These formulas are supplied to support later bounds on the entire countspace, rather than searches restricted to a single stored witness.

## Rational eigenvector magnitude data

The old rank-one record stores the positive projector diagonals \(D_i\), a selected positive squarefree class \(\delta\), and the simple rational eigenvalue \(\lambda\). It does not store an explicit vector of magnitudes. The old square-class certification guarantees that every positive \(D_i/\delta\) in the permitted branch is an integer square. Thus a future step may reconstruct \(a_i=\sqrt{D_i/\delta}\), verify it by re-squaring, and optionally divide by one nonzero magnitude. This is reconstruction of certified data, not a new square-class decision. Zero diagonals give \(a_i=0\).

The following table gives the exact certified-square data, in the corresponding complete allowed order \(I_k\). No square roots were extracted in this numerical preflight.

| Leaf | Rational eigenvalue \(\lambda\) | Class \(\delta\) | \(D_i/\delta\), in full allowed order |
| --- | --- | --- | --- |
| L1 | 13 | 1 | (64, 0, 0, 64, 0, 0) |
| L2 | 7 | 1 | (0, 0, 0, 256, 0, 0, 256, 256, 256) |
| L3 | 7 | 2 | (0, 64, 0, 0, 0, 64, 64, 64, 0, 64, 256, 256) |
| L4 | 7 | 1 | (64, 64, 64, 0, 576, 64, 256, 256, 0, 256, 1024, 1024, 0) |
| L5 | 15 | 2 | (0, 64, 0, 0, 64, 64, 0, 64, 64, 64, 256) |
| L6 | 9 | 2 | (0, 64, 0, 0, 256, 256, 64, 0, 64, 576, 256) |
| L6 | 15 | 1 | (0, 256, 0, 0, 256, 256, 256, 0, 256, 0, 256) |

Source 280's old root order is \((9,15)\), with branch classes \((2,1)\). Other spectral metadata lists these linear factors in the opposite order; any future join must use the eigenvalue, not positional coincidence.

## Prospective cross-factor condition

After switching the cubic eigenvector to coordinates \(\beta_{t(v)}\), a \(\lambda\)-eigenvector has coordinates \(\sigma_v a_{t(v)}\), with signs that may differ between vertices of the same type. Symmetry and distinct eigenvalues imply

\[
\sum_i z_i a_i\beta_i=0\quad\text{in }K,
\qquad
z_i=\sum_{v:t(v)=i}\sigma_v,
\qquad
|z_i|\le n_i,
\qquad z_i\equiv n_i\pmod2.
\]

There is no self-coordinate subtraction. The same integer sign-sum vector must work at every cubic embedding. After clearing rational power-basis denominators, reduction modulo 2 gives the prospective necessary condition \(\sum_i n_i c_i\equiv0\pmod2\). A rational zero vector alone does not solve the integer parity requirement. Source 280 needs separate relative-sign vectors for its two rational eigenvalues; compatibility between those two eigenvectors requires further information.

L1 is immediately small for a later exact sign test: its counts are fixed and only two types have nonzero rational-eigenvector magnitude. Its cubic coefficients are already stored, so no field square-root computation is required. L5's nonnegative count uniqueness also suggests a small later test once that consequence has been independently checked. L3, L4, and L6 require bounds on their full free count parameters before any exhaustive sign enumeration is scheduled. Naively assigning each free count an independent value from 0 to 59 would produce unnecessary large boxes; the displayed affine relations should be used first.

## Cost and limit

Exactly one read-only standard-library Python pass was run through `uv` with a one-process-CPU-second timer including imports. It performed exact `Fraction` row reduction, full ordinary/frame witness checks, hash and identity checks, and extraction of the existing rank-one diagonal and class data. Its pre-output checkpoint was 0.075103 CPU seconds and its checkpoint after stdout output was 0.075265 seconds. These exclude the `uv` launcher and do not measure complete process exit.

The program ran from standard input and wrote no Python or JSON file. This note is the only repository file created by the preflight. No LP, integer-count enumeration, bounded sign solve, parity test, new square-root extraction, or graph search was run. The cross-factor necessity and branch-binding cautions also received an independent read-only theoretical review; the new rank results were not re-run numerically in that review.
