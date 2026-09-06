# Unrestricted numerical construction attempt

Status: a completed bounded experiment, 2026-09-06. Eighteen numerical runs found no near candidate for 59 equiangular lines in dimension 18. The best inspected hard Gram matrix has distance about 13.5868 from the positive semidefinite rank-at-most-18 set, or relative Frobenius error 0.194157. **This is a heuristic search result and supplies no nonexistence evidence.**

The experiment does not fix a Latin core, retain the known 57-line configuration, or restrict vectors to its lattice. It was authorized as an initial single-core experiment within 60 CPU seconds. The two optimization invocations used approximately 31.3922 and 20.4379 process CPU seconds including numerical-library imports, for a total of 51.8301 seconds. Independent checkpoint verification passed all 18 best states and the six saved sphere states; its final run took 0.259 CPU seconds and included the source and input hash chain. Including both audit invocations, recorded optimization and verification remained below 53 CPU seconds.

## File

| File | Purpose |
| --- | --- |
| [constructive_search.py](constructive_search.py) | Main AP, DR, and sphere optimizer; bounded continuation entry point |
| [constructive_search.json](constructive_search.json) | First 13 runs, seeds, parameters, objective history, environment, source and checkpoint hashes |
| [constructive_search.npz](constructive_search.npz) | First invocation's floating iterates, hard integer Grams, PSD projections, and best unit vectors |
| [constructive_search_followup.py](constructive_search_followup.py) | Fixed five-run diagnostic using smaller DR parameters and two saved states |
| [constructive_search_followup.json](constructive_search_followup.json) | Five follow-up runs and the exact input hashes |
| [constructive_search_followup.npz](constructive_search_followup.npz) | Follow-up checkpoints, including the overall best inspected Gram |
| [constructive_search_audit.py](constructive_search_audit.py) | Independent numerical checkpoint verification without importing either optimizer |
| [constructive_search_audit.json](constructive_search_audit.json) | Audit results and source/checkpoint hashes |

No earlier direct numerical construction script was found in the local work directory. The default `uv` Python did not contain NumPy; the already installed Sage Python supplied Python 3.14.3, NumPy 2.4.4 and SciPy 1.17.1. No dependency installation or internet access was needed.

## Objective and algorithm

For scaled representatives of squared norm five, a putative construction has Gram matrix

\[
M=5I_{59}+S,\qquad S_{ii}=0,\quad S_{ij}\in\{-1,1\},
\]

with \(M\succeq0\) and \(\operatorname{rank}M\le18\). Every hard matrix in this domain satisfies

\[
\operatorname{tr}M=295,\qquad \|M\|_F^2=4897.
\]

Let \(P_A\) symmetrize a matrix, set its diagonal to five and round every off-diagonal entry to its sign, with zero rounded to \(+1\). Let \(P_B\) project a symmetric matrix onto the positive semidefinite rank-at-most-18 set by retaining its 18 largest positive eigenvalues and setting all others to zero. Eigenvalues are ordered by their value, not their absolute value.

The reported hard-matrix objective is

\[
J(M)=\|M-P_B(M)\|_F^2,
\]

and the relative error is \(\sqrt{J(M)/4897}\). The script computes \(P_B(M)\) from the hard matrix itself whenever it records this objective.

Two matrix schemes were tried:

* Ordinary alternating projection: \(M_{k+1}=P_A(P_B(M_k))\). An unchanged sign matrix terminates that run; a positive objective at such a fixed point is a stalled search, not a construction.
* Relaxed Douglas–Rachford iteration:

    \[
    A_k=P_A(X_k),\quad B_k=P_B(2A_k-X_k),\quad
    X_{k+1}=X_k+\beta(B_k-A_k).
    \]

    The floating iterate \(X_k\) is not constrained to have diagonal five. Its iteration residual \(\|B_k-A_k\|_F\) is recorded separately from the hard objective \(J(P_A(X_k))\). The best hard objective is inspected every 25 iterations and at the final state, with an additional inspection for a tiny iteration residual. Thus “best” means best among the inspected states, not a claim that every intermediate hard matrix was ranked.

The third method allows all 59 unit vectors in \(\mathbb R^{18}\) to vary simultaneously. For raw columns \(y_i\), put \(u_i=y_i/\|y_i\|\) and minimize

\[
f(Y)=\frac{1}{\binom{59}{2}}\sum_{i<j}
\left(|u_i^{\mathsf T}u_j|-\frac15\right)^2.
\]

The implementation supplies the analytic gradient to L-BFGS-B, including the chain rule through each column normalization. If \(U\) is the matrix of unit columns and \(E\) is the off-diagonal matrix \(U^{\mathsf T}U-\tfrac15\operatorname{sign}(U^{\mathsf T}U)\), then

\[
\nabla_U f=\frac{4UE}{59\cdot58}.
\]

The gradient with respect to each \(y_i\) removes the radial component and divides by \(\|y_i\|\). A directional finite-difference check passed before optimization. The objective is differentiable away from zero pairings; assigning a sign at zero specifies the implementation without removing its nonsmoothness. Hard Grams are inspected initially, every 250 function evaluations, and at the best sphere state. Optimizer convergence only describes its stopping criterion.

## Schedule and seed

The initial invocation had a 57-second process CPU ceiling, with 0.75 seconds reserved for output. It used two AP runs, six DR runs and five sphere runs. The AP runs reached sign fixed points almost immediately, and the sphere optimizations also stopped well before their individual five-second ceilings. This left room inside the original 60-second allowance for a fixed follow-up: one warm sphere run, three independent smaller-\(\beta\) DR runs, and one DR run from the earlier best floating iterate. The follow-up had a separate 23-second ceiling and used approximately 20.438 seconds.

| Method or initialization | Seed | \(\beta\) | Best inspected hard distance \(\sqrt J\) |
| --- | --- | --- | --- |
| AP, random sign matrix | 202609060000 | — | 21.883232 |
| AP, random sign matrix | 202609060001 | — | 21.810392 |
| DR, random sign matrix | 202609060010 | 0.5 | 15.182626 |
| DR, random sign matrix | 202609060011 | 1.0 | 22.401365 |
| DR, random sign matrix | 202609060012 | 1.5 | 29.918672 |
| DR, random sign matrix | 202609060013 | 0.5 | 15.148584 |
| DR, random sign matrix | 202609060014 | 1.0 | 22.032663 |
| DR, random sign matrix | 202609060015 | 1.5 | 29.730711 |
| Sphere, random unit columns | 202609060020 | — | 20.462376 |
| Sphere, random unit columns | 202609060021 | — | 19.664597 |
| Sphere, random unit columns | 202609060022 | — | 20.478666 |
| Sphere, random unit columns | 202609060023 | — | 19.707892 |
| Sphere, random unit columns | 202609060024 | — | 20.165646 |
| Sphere, first invocation's best PSD projection | 202609060030, no random draws | — | 14.986111 |
| DR, random sign matrix | 202609060031 | 0.1 | 13.742439 |
| DR, random sign matrix | 202609060032 | 0.2 | 13.881732 |
| DR, random sign matrix | 202609060033 | 0.3 | 14.314884 |
| DR, first invocation's best floating iterate | inherited 202609060013 | 0.1 | **13.586833** |

Each independent DR run was allowed five process CPU seconds. The first six completed 20,799 to 21,127 iterations; the follow-up DR runs completed 20,769 to 21,069. The AP runs stopped after three and five updates. Each random sphere run used 53 to 101 function evaluations; the warm sphere run used 47. The JSON records exact per-run counts and stopping reasons.

## Best saved state

The overall best inspected hard matrix is `best_gram` in `constructive_search_followup.npz`. It occurred at follow-up iteration 13,075, starting from first-run iteration 15,625 with the relaxation changed from \(0.5\) to \(0.1\). This is a warm start at an earlier best state, not continuation from the first run's final iteration.

Its measured values are:

| Quantity | Value |
| --- | --- |
| Squared spectral objective \(J\) | 184.602034149 |
| Frobenius distance \(\sqrt J\) | 13.586833117 |
| Relative Frobenius distance | 0.194157061 |
| Smallest hard-Gram eigenvalue | \(-3.151595518\) |
| Largest absolute discarded eigenvalue | 4.373560620 |
| Smallest retained eigenvalue | 5.997439827 |
| RMS absolute-angle error after normalizing its rank-18 projection | 0.051911649 |
| Maximum absolute-angle error after that normalization | 0.209595617 |

The target absolute normalized pairing is 0.2. These errors are plainly far from the numerical promotion threshold: all first 41 ordered hard-Gram eigenvalues must have absolute value at most \(10^{-7}\), and the 42nd must be at least one. That threshold only triggers an exact check; it does not certify a candidate itself. No inspected state met it, so no exact rational rank or PSD computation was performed on these search outputs.

If a future inspected state passes the gate, the provided verifier performs rational Schur elimination on its exact integer Gram. A positive semidefinite result of rank at most 18 would be an exact construction certificate. The initial budget reserve is not a general bound on the cost of that exceptional branch; no such branch was used in this experiment.

## Checkpoint and reproduction

The NPZ files contain, for every run, its final floating state, the iterate at its best inspected hard matrix, that integer matrix, and the PSD projection of that same matrix. The global best additionally includes unit vectors obtained by normalizing that projection. These are distinct objects; the reflected-point projection used inside DR is not substituted for the projection of the best hard matrix.

Each JSON supplies the seed, RNG state after initialization, method parameters, iteration or evaluation count, objective history, stopping reason, environment and SHA-256 hashes. The follow-up also verifies its input checkpoint hash and records the source report and driver hashes. The independent audit recomputes the numerical invariants from the saved arrays without importing the optimization code.

For DR and AP, the saved current floating matrix permits direct continuation with the same update rule in the same floating-point environment. For sphere optimization, the saved parameter matrix permits a warm start only: the L-BFGS curvature history and line-search state are not saved. A budget-interrupted sphere state may be the last function-evaluation point rather than the last accepted optimizer step. None of the six sphere runs in this experiment used the budget-interruption exit.

From the repository root, the original commands were:

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/lacia-constructive-sage OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/constructive_search.py --cpu-seconds 57
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/lacia-constructive-sage OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/constructive_search_followup.py
```

The scripts also set all OpenBLAS, OMP, MKL, Accelerate, NumExpr and BLIS thread-limit variables to one before importing NumPy or SciPy. Full numerical-library configuration is preserved in the report. The process CPU measurements include those imports; wall time and process CPU time are separate fields.

Re-running a time-limited experiment may complete a different number of iterations because of system load and numerical-library versions. Fixed seeds, recorded iteration numbers and full saved states identify the actual trial, and the audit checks its stored objective independently. Re-running the original commands overwrites their own output files; preserve the frozen artifacts when a fresh experiment is intended. A separate continuation can use a new output stem, for example:

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache DOT_SAGE=/private/tmp/lacia-constructive-sage uv run --no-project /usr/local/bin/sage -python research/equiangular-lines-dimension-18/work/constructive_search.py --cpu-seconds 5 --resume-stem research/equiangular-lines-dimension-18/work/constructive_search_followup --resume-run 4 --output-stem research/equiangular-lines-dimension-18/work/constructive_search_resume
```

This continuation command is an example and was not executed. The generic continuation entry point does not itself revalidate the saved hash; the separate checkpoint audit provides that check.

## Information gained and limit

Within this small sample, ordinary AP rapidly reached nonzero-distance fixed points; the random sphere optimizations also stopped at substantial error. Smaller DR parameters performed better than 0.5, 1.0 and 1.5, and the saved best state could be improved by both a sphere warm start and a lower-parameter DR warm start. This provides a reproducible algorithmic comparison and usable starting states for a future authorized experiment. It is not a statistical comparison over the entire search landscape.

The best state remains far from a rank-18 PSD sign Gram, and no promising approximate construction emerged. The experiment does not remove a spectral, clique, pillar or lattice branch from the mathematical problem. Further generic random restarts have no demonstrated priority over exploiting the structural restrictions already established elsewhere in the project.
