# Fast configuration audit

This independent audit concerns a numerical proposal followed by exact certification of the rational deletion configuration problem. It does not enumerate deletion decks, alter the frozen deletion record, or prove matrix realization.

## Input check

The frozen manifest is `spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594-format2.json`, with SHA-256 `4c7519b9acc19d7ae83e804b5945745629a8e7225a4b5d14d36671fb221141c3`. Its frozen audit has SHA-256 `c754a6eca743517a3d9eb8fd63e4e908971f9ea064897caa6ff6c95e3bd7f79d`.

An independent standard-library check verified all 594 complete record hashes against the frozen audit, all record and polynomial dimensions, monicity, and the proportionality of the first three coefficient equations. It also rechecked every stored witness or separating certificate against the complete original coefficient vectors. The records comprise 243,701 deletion polynomials, 399 rationally feasible configurations, and 195 infeasible configurations. There are no empty decks in this frozen set. This static check took 0.229 seconds and ran no linear program.

## Certificate condition

Write the original deletion polynomials as columns of a rational matrix $A$, and the original derivative target as $b$. A primal certificate is an exactly rational vector $w$ with $w\geq0$ and $Aw=b$. The verifier must check every original row, including the three fixed coefficients, and must validate or combine repeated support indices rather than silently overwrite them.

A dual certificate is an exactly rational vector $y$ satisfying $A^{\mathsf T}y\geq0$ and $b^{\mathsf T}y<0$. These conditions prove infeasibility: a putative $w\geq0$ with $Aw=b$ would give $b^{\mathsf T}y=w^{\mathsf T}A^{\mathsf T}y\geq0$. A numerical feasibility status, negative floating objective, or approximately satisfied inequality does not establish either certificate.

Positive row scaling is harmless only when reversed correctly. The prototype first selects the leading coefficient and coefficient indices 3 onward; the discarded equations 1 and 2 are proportional to the leading equation under its checked input contract. If the floating problem uses $A'=D^{-1}A_I$ and $b'=D^{-1}b_I$ for this selected row set $I$ and a positive diagonal rational matrix $D$, a dual direction $z$ becomes the original certificate by placing $D^{-1}z$ in coordinates $I$ and zero in coordinates 1 and 2. Verification against the original $A,b$ checks this conversion as well.

## Basis recovery

The installed Sage GLPK backend publicly exposes `get_col_stat` and `get_row_stat`. The documented statuses are basic `1`, nonbasic at the lower bound `2`, nonbasic at the upper bound `3`, nonbasic free `4`, and nonbasic fixed `5`. The relevant local source is `/var/tmp/sage-10.9-current/local/lib/python3.14/site-packages/sage/numerical/backends/glpk_backend.pyx`, lines 2693–2785. `simplex_or_intopt="simplex_only"` selects the simplex solution and basis; `timelimit` is in seconds, while `timelimit_simplex` is in milliseconds.

A two-variable GLPK check found that Sage's high-level `add_constraint(expression >= 0)` can install the backend row as `-expression <= 0`. Consequently an active deck inequality can have upper-bound status `3`, not just lower-bound status `2`. Because both bounds represent zero in this dual model, statuses `2`, `3`, and `5` all recover the original equation $A'_{\cdot k}^{\mathsf T}z=0$. Coordinate variable statuses retain their usual lower/upper interpretation. The toy columns $(1,1)^{\mathsf T},(1,2)^{\mathsf T}$ with target $(1,3)^{\mathsf T}$ return $z=(1,-1/2)^{\mathsf T}$, whose target margin is $-1/2$.

For the primal problem with nonnegative unbounded structural variables, retaining every basic structural column includes degenerate zero variables and avoids dropping tiny positive values by thresholding. Solving the corresponding original coefficient equations over the rationals reconstructs a candidate. Exact nonnegativity and all original equalities still decide acceptance.

For the bounded dual problem $\min b'^{\mathsf T}z$ subject to $A'^{\mathsf T}z\geq0$ and $-1\leq z_i\leq1$, nonbasic auxiliary rows identify active zero deck inequalities, while nonbasic structural columns identify the bounds $z_i=-1$ or $z_i=1$. These active equations can be solved over the rationals. A recovered vector need not retain the auxiliary box bound to be a valid separating certificate, but it must satisfy every original deck inequality and strictly separate the original target. Wrong numerical bases or failed rational reconstruction can only cause fallback if acceptance always passes through the exact verifier.

## Edge case

`upper_spectrum.phase_one` removes coefficient equations 1 and 2 because its deletion input has fixed proportional leading coefficients. Its final primal assertion checks all coordinates, but the wrapper should verify that normalization before invoking the unchanged routine. Malformed dimensions or inconsistent fixed coefficients must not produce an accepted certificate.

For a generic coefficient system, an empty deck has a feasible zero configuration exactly when every target coordinate is zero. The frozen spectral convention instead has $b_0=59$, so an empty deletion deck is an exclusion. A prototype should state which input contract it enforces and test the boundary separately; this frozen collection alone cannot exercise it.

## Implementation review

The reviewed `spectral_configuration_fast.py` has SHA-256 `1755192aa517d196d4d420843e0dd8b70227e54c0c8dc6575312e94816d8aa9d`. Its `exact_data` function checks the 59-to-58 normalization before any numerical proposal or exact fallback. Its verifier validates original row dimensions and exact integer entries before either branch, rejects repeated or invalid witness indices, and checks all original coefficient equalities or dual inequalities. Every accepted numerical proposal passes through that verifier. An unsuccessful proposal invokes the imported `upper_spectrum.phase_one`, whose returned certificate is independently verified again.

Two GLPK interface issues found during review were corrected: the dual basis recovery now accepts every relevant nonbasic zero-bound row status, and an unsupported `verbosity` solver option was removed. The initial eight-case comparison consequently exercised exact fallback on every case, while retaining correct verified results; the corrected comparison exercised four primal basis recoveries and four dual basis recoveries. No unverified numerical status was accepted in either run.

The revised implementation passed 29 focused checks covering:

* Valid primal and dual certificates; mutations in the fixed and free target coordinates.
* Duplicate, negative, out-of-range, and Boolean support indices; negative or floating weights; an empty witness against a nonzero target.
* Short and long polynomial rows; floating or fractional original coefficients; a floating target.
* Short or floating dual coefficients, an incorrect recorded margin, zero separation, and a negative deck inequality.
* Empty-deck semantics, rejection of a zero spectral target, and rejection of inconsistent fixed coefficients.
* Deliberately invalid numerical proposals followed by successful delegation to the unchanged exact fallback on a two-column example.

These checks ran no large linear program. The fallback check used only the two-column example.

## Saved result check

The independently checked `spectral_configuration_fast.json` has SHA-256 `a8d2c9b7e26d8c104194d4ac07883361a2cb959c187ee029a04825644462d3d3`. A separate standard-library calculation verified the source record hash for each of the eight entries and then rechecked all 16 stored baseline and accelerated certificates with `fractions.Fraction`, using the original polynomial and target coefficients. All eight statuses agree with the frozen record.

The primal examples are source IDs 244, 216, 214, and 208; the dual examples are 499, 484, 483, and 157. The corrected comparison took 11.326 seconds in total. Its measured exact baseline was 10.758 seconds and its measured accelerated path was 0.547 seconds, a ratio of approximately 19.67. Both comparisons together took 33.709 seconds of benchmark computation. The earlier GLPK API microchecks and static verification are separate from that benchmark measurement.

This establishes correct exact certificates and a local speed improvement on the selected eight frozen decks. It does not measure the whole 594-record collection, guarantee a speed improvement on a different deck, integrate the prototype into the deletion driver, or process any new spectrum. The deterministic exact acceptance conditions, rather than the sample timing, establish certificate validity.
