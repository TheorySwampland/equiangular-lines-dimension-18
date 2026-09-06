"""Budgeted exact rank-one screening of a frozen 33-spectrum subclass.

Other eigenvalues may be nonintegral. This reads the permanent 594-record
manifest and its matching audit, and verifies every consumed record hash.
"""

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import signal
import time

from sage.all import QQ, PolynomialRing

from spectral_rank_one import evaluate, squarefree_part
from upper_spectrum import phase_one


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired


def assess(item, record, variable):
    source_id, factor, simple, integral = item
    degree = int(factor.degree()) - 1
    minimal = 2 ** (degree + 1) * factor((variable - 11) / 2)
    assert minimal.is_monic() and all(value.denominator() == 1 for value in minimal)
    assert [str(value) for value in factor.list()[::-1]] == [str(QQ(value)) for value in record["squarefree"]]
    deck = record["deck"]
    target = [Fraction(value) for value in record["target"]]
    groups = [(tuple(range(len(deck))), [])]
    roots = []
    for eigenvalue in simple:
        projector, remainder = minimal.quo_rem(variable - eigenvalue)
        assert remainder == 0 and all(value.denominator() == 1 for value in projector)
        derivative = int(projector(eigenvalue))
        assert derivative != 0
        sign = 1 if derivative > 0 else -1
        trace = abs(derivative)
        diagonal = [sign * 2 ** degree * evaluate(poly, Fraction(eigenvalue - 11, 2))
                    for poly in deck]
        assert all(value.denominator == 1 and value >= 0 for value in diagonal)
        diagonal = [int(value) for value in diagonal]
        classes = [squarefree_part(value) if value else 0 for value in diagonal]
        parity = [int(projector(0)) % 2, int(projector(1)) % 2]
        assert all(value % 2 == parity[0] for value in diagonal)
        is_all_one = parity == [1, 0]
        if eigenvalue % 2 == 0:
            assert is_all_one
        allowed_class = set()
        class_status = []
        for square_class in sorted(set(classes) - {0}):
            reason = None
            if trace % square_class:
                reason = "square class does not divide the rank-one trace"
            elif is_all_one and trace // square_class < 59:
                reason = "59 nonzero odd integer squares exceed the available norm"
            elif is_all_one and trace // square_class % 8 != 3:
                reason = "the norm is not a sum of 59 odd squares modulo eight"
            else:
                allowed_class.add(square_class)
            class_status.append({"squarefree_class": square_class, "discard_reason": reason})
        roots.append({
            "eigenvalue": eigenvalue,
            "projector_polynomial_descending": [int(value) for value in projector.list()[::-1]],
            "projector_value_mod_two_at_zero_one": parity,
            "projector_matrix_mod_two_is_J": is_all_one,
            "minimal_polynomial_derivative": derivative,
            "positive_rank_one_trace": trace,
            "diagonal": diagonal,
            "squarefree_class": classes,
            "class_status": class_status,
        })
        following = []
        for indices, signature in groups:
            for square_class in sorted({classes[index] for index in indices} & allowed_class):
                allowed = tuple(index for index in indices if classes[index] in (0, square_class))
                following.append((allowed, signature + [square_class]))
        groups = following
    configurations = []
    for indices, signature in groups:
        result = phase_one([deck[index] for index in indices], target)
        if result["status"] == "rationally feasible":
            result["witness"] = [[indices[index], value] for index, value in result["witness"]]
        configurations.append({"squarefree_class_by_simple_eigenvalue": signature,
                               "allowed_deletion_index": list(indices),
                               "configuration": result})
    feasible = [index for index, group in enumerate(configurations)
                if group["configuration"]["status"] == "rationally feasible"]
    return {
        "source_id": source_id,
        "entire_spectrum_integral": integral,
        "simple_integer_eigenvalue": simple,
        "minimal_polynomial_descending": [int(value) for value in minimal.list()[::-1]],
        "deletion_deck_size": len(deck),
        "root": roots,
        "joint_class": configurations,
        "rationally_feasible_joint_class_index": feasible,
        "excluded": not feasible,
    }


def main():
    work = Path(__file__).parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=58)
    parser.add_argument("--output", type=Path, default=work / "spectral_rank_one_general.json")
    args = parser.parse_args()
    assert 0 < args.seconds <= 60
    manifest_name = "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594.json"
    audit_name = "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594-audit.json"
    names = [manifest_name, audit_name, "spectral_general_enum.json", "spectral_rank_one.json"]
    raw = {name: (work / name).read_bytes() for name in names}
    source = json.loads(raw["spectral_general_enum.json"])
    manifest = json.loads(raw[manifest_name])
    audit = json.loads(raw[audit_name])
    previous = json.loads(raw["spectral_rank_one.json"])
    assert source["complete"] and source["polynomial_count"] == 1718
    assert manifest["completed_unique_count"] == 594 and len(manifest["rationally_feasible_source_id"]) == 399
    assert audit["complete"] and audit["manifest_sha256"] == hashlib.sha256(raw[manifest_name]).hexdigest()
    assert audit["source_sha256"] == manifest["source_sha256"] == hashlib.sha256(raw["spectral_general_enum.json"]).hexdigest()
    record_manifest = {entry["source_id"][0]: entry for entry in manifest["candidate"] if entry["complete"]}
    record_hash = {entry["spectrum_key"]: entry["record_sha256"] for entry in audit["candidate"]}
    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    selected = []
    for source_id in manifest["rationally_feasible_source_id"]:
        f = ring(list(reversed(source["polynomial"][source_id - 1]["coefficient"])))
        reduced = t * f
        factors = list(reduced.factor())
        simple = []
        for factor, multiplicity in factors:
            if factor.degree() == 1 and multiplicity == 1:
                eigenvalue = 11 - 2 * factor[0] / factor[1]
                if eigenvalue.denominator() == 1:
                    simple.append(int(eigenvalue))
        if not any(value % 2 == 0 for value in simple):
            continue
        assert f(-8) != 0
        minimal_normalized = (t + 8) * reduced.radical().monic()
        simple.sort(key=lambda value: (value % 2, value))
        selected.append((source_id, minimal_normalized, simple,
                         all(factor.degree() == 1 for factor, _ in factors)))
    assert len(selected) == 33 and sum(not item[3] for item in selected) == 21
    selected.sort(key=lambda item: item[0])
    completed = []
    input_record_hash = {}
    interrupted_id = None
    started = time.process_time()
    old_handler = signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, args.seconds)
    try:
        for item in selected:
            source_id = item[0]
            meta = record_manifest[source_id]
            record_raw = (work / meta["record_file"]).read_bytes()
            digest = hashlib.sha256(record_raw).hexdigest()
            assert digest == record_hash[meta["spectrum_key"]]
            record = json.loads(record_raw)
            assert record["complete"] and record["configuration"]["status"] == "rationally feasible"
            assert record["F_coefficient"] == source["polynomial"][source_id - 1]["coefficient"]
            result = assess(item, record, t)
            result["record_file"] = meta["record_file"]
            result["record_sha256"] = digest
            input_record_hash[meta["record_file"]] = digest
            completed.append(result)
            print("source", source_id, "classes", len(result["joint_class"]),
                  "feasible", len(result["rationally_feasible_joint_class_index"]), flush=True)
    except BudgetExpired:
        interrupted_id = source_id
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old_handler)
    excluded = [entry["source_id"] for entry in completed if entry["excluded"]]
    known = set(previous["excluded_general_source_id"])
    result = {
        "scope": "Rank-one joint square-class necessary tests on every spectrum with a simple even integer eigenvalue among the permanently frozen 399 rational deletion survivors; other eigenvalues may be nonintegral",
        "input_sha256": {name: hashlib.sha256(content).hexdigest() for name, content in raw.items()},
        "input_record_sha256": input_record_hash,
        "selected_source_id": [item[0] for item in selected],
        "selected_count": 33,
        "nonintegral_spectrum_selected_count": 21,
        "completed_count": len(completed),
        "assessment_complete": len(completed) == len(selected),
        "interrupted_source_id": interrupted_id,
        "excluded_source_id": excluded,
        "previous_integer_rank_one_exclusion_source_id": sorted(known),
        "new_excluded_source_id": sorted(set(excluded) - known),
        "new_nonintegral_excluded_source_id": [entry["source_id"] for entry in completed
                                                 if entry["excluded"] and not entry["entire_spectrum_integral"]],
        "retained_source_id": [entry["source_id"] for entry in completed if not entry["excluded"]],
        "candidate": completed,
        "elapsed_cpu_seconds": time.process_time() - started,
        "budget_cpu_seconds": args.seconds,
        "limitation": "Only the frozen 33-spectrum subclass is assessed; retained rational count configurations are not Seidel realizations",
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("candidate", "input_record_sha256")}, indent=2))


if __name__ == "__main__":
    main()
