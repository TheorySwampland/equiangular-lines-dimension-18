"""Generic row-pattern LP proposals with all-coordinate exact acceptance.

The frozen fast_phase_one wrapper requires deletion normalization and is not
used here. Its independently verified generic recovery/verification helpers
are reused. Every variable is instantiated explicitly before any constraint.
"""

from fractions import Fraction as F
import hashlib
from pathlib import Path

from sage.all import MixedIntegerLinearProgram

from spectral_configuration_fast import (
    configure_solver, primal_from_support, try_dual, verify_configuration,
)
from upper_spectrum import phase_one as exact_phase_one


FROZEN_FAST_SHA = "1755192aa517d196d4d420843e0dd8b70227e54c0c8dc6575312e94816d8aa9d"
assert hashlib.sha256(Path(__file__).with_name("spectral_configuration_fast.py").read_bytes()).hexdigest() == FROZEN_FAST_SHA


def phase_one(deck, target, solver_seconds=0.5):
    assert all(type(value) is int or isinstance(value, F) for value in target)
    target = [F(value) for value in target]
    assert len(target) >= 3 and target[1:3] == [0, 0]
    assert deck and any(target)
    assert all(len(column) == len(target) and column[1:3] == [0, 0]
               and all(type(x) is int for x in column) for column in deck)
    coordinates = [0] + list(range(3, len(target)))
    scales = [max(1, abs(target[j].numerator), *(abs(column[j]) for column in deck))
              for j in coordinates]
    failure = []
    try:
        model = MixedIntegerLinearProgram(maximization=False, solver="GLPK")
        count = model.new_variable(nonnegative=True)
        variables = [count[i] for i in range(len(deck))]
        model.set_objective(0)
        for coordinate, scale in zip(coordinates, scales):
            model.add_constraint(model.sum(
                (column[coordinate] / scale) * variable
                for column, variable in zip(deck, variables)
            ) == float(target[coordinate] / scale))
        configure_solver(model, solver_seconds)
        model.solve()
        backend = model.get_backend()
        support = [i for i in range(len(deck)) if backend.get_col_stat(i) == 1]
        result = primal_from_support(deck, target, support)
        if result is not None and verify_configuration(deck, target, result):
            result["fast_path"] = "generic primal basis"
            return result
    except Exception as error:
        failure.append({"stage": "generic primal", "exception": type(error).__name__})
    try:
        result = try_dual(deck, target, coordinates, scales, solver_seconds)
        if result is not None and verify_configuration(deck, target, result):
            result["fast_path"] = "generic dual basis"
            return result
    except Exception as error:
        failure.append({"stage": "generic dual", "exception": type(error).__name__})
    result = exact_phase_one(deck, target)
    assert verify_configuration(deck, target, result)
    result["fast_path"] = "exact fallback"
    result["numerical_proposal_failure"] = failure
    return result
