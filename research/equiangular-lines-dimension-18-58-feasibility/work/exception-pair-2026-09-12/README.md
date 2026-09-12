# Minimum four-exception pair certificate

This directory rules out shape `(2,1,1)` for a negative five-core attaining the **global minimum** exception count four in a 58-line, dimension-at-most-18, cosine-1/5 configuration. It does not rule out the four-distinct shape, the negative-six branch, or general 58-line existence.

## Replay

From this directory:

```text
uv run --no-project python replay.py
uv run --no-project --with sympy python replay.py --audit
```

The default replay needs only Python 3.10+ and its standard library. The optional audit needs SymPy; it is not silently marked as run when omitted. In an environment with SymPy already installed, use `uv run --no-project python replay.py --audit`.

`model.py` regenerates all signatures, symmetry orbits, necessary linear conditions and three moment matrices. `certificate.json.zlib.b64` is a losslessly encoded JSON certificate; `verify.py` decodes it and checks its rational Gram factors and a strict upper bound with exact coefficient-error correction. Numerical search is not part of verification. The decompressed certificate can be produced with `replay.py --export-certificate`.

`audit.py` independently reconstructs the physical inverse Gram, every structural inequality and all weighted moment coefficients over ordered endpoint pairs. Its small actual configurations check the PSD kernels, not the global four-exception minimum hypothesis.

General coverage is proved in `proof.md`. Prior global core existence and the five-to-four reduction are inherited from `../five-clique-2026-09-12/` and `../core-exchange-2026-09-12/`; they are not rerun by default. The old 59 theorem is used only in the inherited zero/one-exception existence reduction. No spectrum ledger or previous solver output is required by this certificate.

Verification result JSON files are outputs, never accepted as proof inputs. No Lean formalization or independent subagent research is asserted.
