# Integer-eight projection code audit

This independent audit checks the finite coefficient enumeration, conditional moment profile, and saved projection witness in `spectral_rank_two_integer_eight.py` and its JSON. The scope is a necessary rank-two projection profile for integer spectrum 8, corresponding to general source 36. It does not construct or exclude a complete Seidel matrix.

## Fingerprint

| File | SHA-256 |
| --- | --- |
| `spectral_rank_two_integer_eight.py` | `bb046fd921e4c10b446355ba3e11d0e3cd843e8f2ba742b84f3c3cfee32f4acb` |
| `spectral_rank_two_integer_eight.json` | `df37ff699bc6dc772fe4e3c58285a541060fb0d3f831b1c49becf458aa63911f` |

The two saved input fingerprints match `upper_integer_spectrum.json` and `spectral_rank_one.json`. The integer and general source IDs and the sole retained joint class agree with those records. The audit did not import or execute the author module, and the Python and JSON fingerprints were unchanged afterward. No earlier certificate, exclusion list, or production file was modified.

## Coefficient enumeration

The original allowed deletion indices are zero-based:

`[1, 3, 5, 8, 9, 12, 15, 16]`.

An independent Fraction elimination used all six original coefficient equations. In that order, write the count vector as $(c_1,c_3,h_5,h_8,c_9,u,h_{15},v)$. Its pivot columns are 0, 1, 2, and 4, and the complete reduced system is

$$
\begin{aligned}
c_1&=10+h_8+u+2h_{15}+2v,\\
c_3&=23-h_8-u-h_{15}-v,\\
h_5&=2-h_8-h_{15},\\
c_9&=24-u-h_{15}-2v.
\end{aligned}
$$

The other two reduced rows are zero. Nonnegativity gives $h_8+h_{15}\leq2$, $u\leq24$, and $v\leq12$. Therefore the author's ranges for the heavy counts and `range(58)` for $u,v$ are exhaustive. Each free tuple gives one unique pivot tuple.

The independent enumeration enlarged the $u,v$ ranges to 0 through 59, checked every nonnegative candidate against all six original coefficient equations, and compared the resulting set with every saved record. It found exactly 948 distinct configurations and minimum $c_1=10$. All saved parameter fields agree with their count vectors.

Direct polynomial evaluation also reproduced the eight saved values of $z$, $P_{ii}$, and $14(E_9)_{ii}$ from the original deletion coefficients. This calculation did not use the author's Horner function.

## Conditional moment profile

An independent enlarged integer search reproduced every root-direction entry, the positive minor square classes `[5, 10, 15, 35, 55]`, and the trace-divisible classes `[5, 10, 15]`. In the class-15 branch, the direction table allows neither diagonal 22 nor diagonal 28, so $u=h_{15}=0$. Exactly 39 of the original configurations meet this condition.

For each of those 39 configurations, the independent calculation enumerated every partition $p+r+s=v$ and every $0\leq q\leq h$, then imposed the original aggregate equations $a^{\mathsf T}a=600$, $b^{\mathsf T}b=40$, and $a^{\mathsf T}z=0$. It obtained exactly 31 magnitude allocations drawn from 17 original count vectors, agreeing entry-for-entry with the saved allocation data.

For each allocation, independent loops enumerated the signed sums $R,S,Q$ over their full attainable ranges with the correct parities. They recovered $L$ from

$$
L+2R+S+3Q=0
$$

and tested the second original equation

$$
-3L+4R+7S+Q=0.
$$

A sum of $n$ signs is attainable exactly when its absolute value is at most $n$ and its parity equals $n$. Imposing this criterion for all four groups gives precisely the 138 distinct aggregate signed sums recorded in the JSON. Equivalently, the two equations imply $S=-R-Q$ and $L=-R-2Q$, explaining why the author's smaller two-loop enumeration is exhaustive. These are aggregate sums, not classifications of coordinate arrangements or graph orbits.

## Projection witness

The saved coordinate array has length 59, with its only heavy entries at zero-based indices 57 and 58. Its source-count vector is exactly `[26, 14, 0, 2, 10, 0, 0, 7]`, and all six original coefficient sums agree with the source target. Each saved diagonal agrees with its assigned deletion polynomial.

The independent audit formed every entry of

$$
P=\frac{aa^{\mathsf T}+15bb^{\mathsf T}}2.
$$

All numerators are even, so the full $59\times59$ matrix is integral. Direct integer matrix multiplication verified $P^2=300P$, and direct products verified $Pz=0$, $\operatorname{tr}P=600$, symmetry, and $P_{ij}\equiv2z_i z_j\pmod5$ for every entry.

The vector products are $a^{\mathsf T}a=600$, $b^{\mathsf T}b=40$, $a^{\mathsf T}b=0$, and $a^{\mathsf T}z=b^{\mathsf T}z=0$. The displayed Gram formula therefore proves positive semidefiniteness; the two nonzero orthogonal vectors prove rank exactly two. Thus $P/300$ is a rank-two orthogonal projection with the stated necessary arithmetic properties. This does not identify it as an eigenspace of an already constructed Seidel matrix.

Each saved heavy neighbor list contains 15 distinct light-coordinate indices. Their intersection is exactly `{50, 51, 52}`. Setting the corresponding row entries to -1, every other off-diagonal entry to +1, and the diagonal entry to zero independently verifies all six specified row equations: the rows at indices 57 and 58 each satisfy $Sz=10z$, $Sa=15a$, and $Sb=15b$. These two rows are mutually consistent. No assertion is made about the remaining 57 rows.

## Scope and result

All independent arithmetic checks passed in 0.027306 CPU seconds, within the requested two-second limit. The result fields correctly report 948 configurations, minimum count 10, 39 configurations after the conditional norm test, 17 after the projection moments, 31 magnitude allocations, and 138 aggregate signed sums. The flags `seidel_realization_found: false` and `integer_spectrum_excluded: false` correctly delimit the result.

The geometric justification of the earlier square-class eliminations remains a dependency on the accompanying mathematical argument. In addition, `t_three_internal_edge_count: [54]` is inserted as literal metadata by this version of the program; it is not derived or checked by its arithmetic assertions. Its mathematical source is the $t=3$ argument in [the independent mathematical audit](spectral_rank_two_integer_eight_audit.md), which eliminates the earlier alternatives $e=52$ and $e=53$. This code audit identifies that dependency and does not independently certify the graph-edge argument. The projection and partial-row checks above require no such graph claim.
