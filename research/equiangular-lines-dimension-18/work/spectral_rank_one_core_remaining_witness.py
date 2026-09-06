"""Two exactly verified simultaneous orthogonality examples, without a graph claim."""

import hashlib
import json
from pathlib import Path
import signal
import time


ROOT = Path(__file__).resolve().parent
SOURCE_SHA = "7acc6544af32e2a43e254e68158b80d58053e80d496c7e5e461b6c19b998069e"


def timeout(signum, frame):
    raise TimeoutError("Eight-CPU-second witness budget expired")


def main():
    started = time.process_time()
    signal.signal(signal.SIGPROF, timeout)
    signal.setitimer(signal.ITIMER_PROF, 8)
    output = {
        "source_sha256": SOURCE_SHA,
        "scope": "One retained integer configuration per remaining joint class; witnesses demonstrate orthogonality only, never a Seidel realization",
        "budget_cpu_seconds": 8, "group": [],
    }
    try:
        from sage.all import MixedIntegerLinearProgram

        raw = (ROOT / "spectral_rank_one_core_remaining.json").read_bytes()
        assert hashlib.sha256(raw).hexdigest() == SOURCE_SHA
        source = json.loads(raw)
        for group in source["group"]:
            candidate = next(row for row in group["integer_configuration"] if row[-1] == 5)
            record = {
                "joint_class_index": group["joint_class_index"],
                "ordered_deletion_index": group["ordered_deletion_index"],
                "unsigned_coordinate": group["unsigned_coordinate"],
                "integer_configuration": candidate[:-1],
                "status": "not established",
            }
            output["group"].append(record)
            model = MixedIntegerLinearProgram(maximization=False, solver="GLPK")
            variable = model.new_variable(integer=True, nonnegative=True)
            columns = []
            for j, ((a, b, c), n) in enumerate(zip(group["unsigned_coordinate"], candidate[:-1])):
                if not n:
                    continue
                for first in ((1, -1) if b else (1,)):
                    for second in ((1, -1) if c else (1,)):
                        columns.append((j, first, second))
            var = [variable[j] for j in range(len(columns))]
            model.set_objective(0)
            model.solver_parameter("timelimit", 2.0)
            for j, n in enumerate(candidate[:-1]):
                if n:
                    model.add_constraint(model.sum(var[k] for k, row in enumerate(columns) if row[0] == j) == n)
            for coordinate in range(3):
                coefficient = []
                for j, first, second in columns:
                    a, b, c = group["unsigned_coordinate"][j]
                    coefficient.append((a * b * first, a * c * second, b * c * first * second)[coordinate])
                model.add_constraint(model.sum(c * v for c, v in zip(coefficient, var)) == 0)
            extra = False
            if group["joint_class_index"] == 2:
                j = group["ordered_deletion_index"].index(322)
                if candidate[j] == 4:
                    extra = True
                    model.add_constraint(model.sum(second * var[k] for k, (i, first, second) in enumerate(columns) if i == j) == 0)
                    model.add_constraint(model.sum(first * second * var[k] for k, (i, first, second) in enumerate(columns) if i == j) == 0)
            try:
                model.solve()
                values = model.get_values(variable)
                count = [int(round(values[k])) for k in range(len(columns))]
                assert all(n >= 0 and abs(values[k] - n) < 1e-6 for k, n in enumerate(count))
                assert all(sum(n for (i, first, second), n in zip(columns, count) if i == j) == expected
                           for j, expected in enumerate(candidate[:-1]))
                vector = [[], [], []]
                signed_count = []
                for (j, first, second), n in zip(columns, count):
                    if not n:
                        continue
                    a, b, c = group["unsigned_coordinate"][j]
                    signed_count.append([group["ordered_deletion_index"][j], first, second, n])
                    for row, value in zip(vector, (a, b * first, c * second)):
                        row.extend([value] * n)
                assert all(len(row) == 59 for row in vector)
                gram = [[sum(a * b for a, b in zip(first, second)) for second in vector] for first in vector]
                expected = [[norm if i == j else 0 for j in range(3)] for i, norm in enumerate(group["integer_vector_norm"])]
                assert gram == expected
                if extra:
                    heavy = [row for row in signed_count if row[0] == 322]
                    assert sum(second * n for q, first, second, n in heavy) == 0
                    assert sum(first * second * n for q, first, second, n in heavy) == 0
                record.update({
                    "status": "exact simultaneous orthogonality witness",
                    "sign_count_q_epsilon7_epsilon15_count": signed_count,
                    "integer_vector": vector, "gram": gram,
                    "q322_equals_4_additional_core_balance": extra,
                    "acceptance": "Rounded numerical integer proposal checked against every integer count, norm, and cross inner product",
                })
            except TimeoutError:
                raise
            except Exception as error:
                record["solver_exception"] = type(error).__name__
    except TimeoutError:
        output["interrupted"] = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    output["elapsed_cpu_seconds"] = time.process_time() - started
    (ROOT / "spectral_rank_one_core_remaining_witness.json").write_text(json.dumps(output, separators=(",", ":")) + "\n")
    print(json.dumps({"elapsed_cpu_seconds": output["elapsed_cpu_seconds"],
                      "group": [{"joint_class_index": row["joint_class_index"], "status": row["status"]}
                                for row in output["group"]]}))


if __name__ == "__main__":
    main()
