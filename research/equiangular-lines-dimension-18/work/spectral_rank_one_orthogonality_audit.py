#!/usr/bin/env python3
"""Independent certificate audit of the joint rank-one congruence profile.

Only the Python standard library is used.  No producer function, modular
solver, LP solver or integer-count solver is imported or called.  A hard
two-process-CPU-second timer covers input parsing and every verification.

Mathematical basis: switching an odd-order Seidel matrix to an Euler graph
gives S*1 = 2*1 modulo four at order 59.  Each odd-integer eigenvector then
has coordinate sum zero modulo four.  Thus a fixed virtual all-one column
may be included in the sign equations.  For integer magnitudes a_ij,
changing the sign of entry ij changes a pair product by 2*a_ij*a_ik modulo
four.  We independently build these sign-variable incidence columns over
F_2 and enumerate their annihilator, rather than use the producer's induced
graph-degree implementation.

If binary odd supports have a relation, the relation must split according
to eigenvalue modulo four.  Indeed, h=sum(u_j)/2 is integral, and reduction
of (S-lambda_0 I)h=sum((lambda_j-lambda_0)/2)u_j modulo two gives a constant
vector on the left and an even-weight vector on the right.  Since 59 is
odd, both vanish.  Therefore sum(h_i) is even; orthogonality also implies
sum(norm(u_j))=4*norm(h), which is divisible by eight.  Odd common factors
in a column have square one modulo eight, so removing the common power
of two is sufficient for these tests.
"""

import signal
from time import process_time


START = process_time()
CPU_LIMIT = 2.0


def stop_at_limit(*_):
    raise TimeoutError("Independent audit exceeded its two CPU second limit")


signal.signal(signal.SIGPROF, stop_at_limit)
signal.setitimer(signal.ITIMER_PROF, CPU_LIMIT)

from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from math import gcd, isqrt
from pathlib import Path


WORK = Path(__file__).parent
PRODUCER = "spectral_rank_one_orthogonality_profile"


def order_two(value):
    assert isinstance(value, int) and value > 0
    exponent = 0
    while value % 2 == 0:
        value //= 2
        exponent += 1
    return exponent


def support_relations(indices, masks, width):
    """XOR whole support columns, independently of rowwise dot products."""
    columns = [sum(1 << position for position, index in enumerate(indices)
                   if masks[index] & (1 << j)) for j in range(width)]
    answer = []
    for subset in range(1, 1 << width):
        support = 0
        for j, column in enumerate(columns):
            if subset & (1 << j):
                support ^= column
        if support == 0:
            answer.append(subset)
    return answer


def sign_annihilator(patterns, width):
    """Build each sign-variable coefficient column, then brute-force its dual."""
    edges = list(combinations(range(width + 1), 2))
    incidence = set()
    for pattern in patterns:
        active = {0} | {j + 1 for j in range(width) if pattern & (1 << j)}
        for vertex in active - {0}:
            column = 0
            for edge_index, (left, right) in enumerate(edges):
                if vertex in (left, right) and left in active and right in active:
                    column |= 1 << edge_index
            incidence.add(column)
    annihilator = []
    for edge_subset in range(1, 1 << len(edges)):
        if all((edge_subset & column).bit_count() % 2 == 0 for column in incidence):
            annihilator.append([list(edge) for j, edge in enumerate(edges)
                                if edge_subset & (1 << j)])
    return annihilator


def small_counterexample():
    supports = [(0, 1, 2, 3), (0, 1, 4, 5), (0, 1, 6, 7)]
    binary = [sum(1 << i for i in support) for support in supports]
    assert all(len(support) == 4 for support in supports)
    assert all((a & b).bit_count() == 2 for a, b in combinations(binary, 2))
    for subset in range(1, 8):
        value = 0
        for j, support in enumerate(binary):
            if subset & (1 << j):
                value ^= support
        assert value != 0
    pairs = list(combinations(range(3), 2))
    counts = [0, 0, 0]
    witness = [None, None, None]
    joint_mod_four = 0
    for signs in range(1 << 12):
        vectors = [[0] * 8 for _ in range(3)]
        for j, support in enumerate(supports):
            for offset, coordinate in enumerate(support):
                vectors[j][coordinate] = -1 if signs & (1 << (4 * j + offset)) else 1
        dots = [sum(a * b for a, b in zip(vectors[j], vectors[k])) for j, k in pairs]
        for pair_index, value in enumerate(dots):
            if value == 0:
                counts[pair_index] += 1
                if witness[pair_index] is None:
                    j, k = pairs[pair_index]
                    witness[pair_index] = [vectors[j], vectors[k]]
        joint_mod_four += all(value % 4 == 0 for value in dots)
    assert counts == [2048, 2048, 2048] and joint_mod_four == 0
    return {"ambient_dimension": 59, "displayed_coordinate_count": 8,
            "remaining_coordinates_zero": 51,
            "support_zero_based": [list(support) for support in supports],
            "binary_support_rank": 3, "enumerated_sign_assignment_count": 4096,
            "pair_exact_orthogonal_assignment_count": counts,
            "pair_exact_orthogonal_witness": witness,
            "joint_mod_four_orthogonal_assignment_count": joint_mod_four}


def main():
    raw_cache = {}
    parsed = {}
    consumed = {}

    def read(name, frozen=True):
        if name not in raw_cache:
            raw_cache[name] = (WORK / name).read_bytes()
            parsed[name] = json.loads(raw_cache[name])
        if frozen:
            consumed[name] = sha256(raw_cache[name]).hexdigest()
        return parsed[name]

    profile_name = PRODUCER + ".json"
    profile = read(profile_name, False)
    producer_hash = sha256((WORK / (PRODUCER + ".py")).read_bytes()).hexdigest()
    assert profile["source_sha256"] == producer_hash
    assert profile["status"] == "complete" and profile["interrupted_source_id"] is None

    candidates = {}
    labels = {}
    for family in ("general", "odd", "extension", "tail", "last"):
        source_name = "spectral_rank_one_" + family + ".json"
        audit_name = "spectral_rank_one_" + family + "_audit.json"
        source, previous_audit = read(source_name), read(audit_name)
        assert previous_audit["audit_complete"] is True
        assert previous_audit["artifact_sha256"][source_name] == consumed[source_name]
        for item in source["candidate"]:
            if family == "tail":
                checkpoint = read(item["record_file"])
                assert item["complete"] and checkpoint["complete"]
                assert consumed[item["record_file"]] == item["record_sha256"]
                assert previous_audit["checkpoint_sha256"][item["record_file"]] == item["record_sha256"]
                candidate = checkpoint["candidate"]
            else:
                candidate = item
            identifier = candidate["source_id"]
            assert identifier not in candidates
            candidates[identifier] = candidate
            labels[identifier] = family
    assert len(candidates) == 289

    parity_name = "spectral_rank_one_odd_parity.json"
    parity, parity_audit = read(parity_name), read("spectral_rank_one_odd_parity_audit.json")
    assert parity_audit["audit_complete"]
    assert parity_audit["producer_sha256"] == consumed[parity_name]
    parity_record = {(item["source_id"], item["joint_class_index"]): item for item in parity["branch"]}
    baseline = {}
    for identifier, candidate in candidates.items():
        rational = [j for j, branch in enumerate(candidate["joint_class"])
                    if branch["configuration"]["status"] == "rationally feasible"]
        assert rational == candidate["rationally_feasible_joint_class_index"]
        allowed = []
        for j in rational:
            branch = candidate["joint_class"][j]
            blocked = False
            if labels[identifier] != "general":
                blocked = any(root["eigenvalue"] % 2 and not any(
                    root["diagonal"][i] > 0
                    and order_two(root["diagonal"][i]) < order_two(root["positive_rank_one_trace"])
                    for i in branch["allowed_deletion_index"]) for root in candidate["root"])
            if labels[identifier] == "odd":
                assert parity_record[(identifier, j)]["excluded"] == blocked
            if not blocked:
                allowed.append(j)
        if "retained_joint_class_index_after_primitive_parity" in candidate:
            assert candidate["retained_joint_class_index_after_primitive_parity"] == allowed
        baseline[identifier] = allowed
    assert sum(not branches for branches in baseline.values()) == 49

    manifest_name = "spectral_rank_one_last_manifest.json"
    manifest, manifest_audit = read(manifest_name), read("spectral_rank_one_last_source_audit.json")
    assert manifest_audit["complete"]
    assert manifest_audit["manifest_sha256"] == consumed[manifest_name]
    ordinary_identifiers = set(manifest["rationally_feasible_source_id"])
    assert len(ordinary_identifiers) == 642 and set(candidates) <= ordinary_identifiers
    selected = sorted(identifier for identifier, candidate in candidates.items()
                      if baseline[identifier]
                      and sum(root["eigenvalue"] % 2 for root in candidate["root"]) >= 2)
    assert len(selected) == 37
    assert profile["selected_source_id"] == profile["completed_source_id"] == selected
    assert [item["source_id"] for item in profile["candidate"]] == selected
    assert [profile[key] for key in ("baseline_ordinary_rational_count", "baseline_simple_integer_count",
                                    "baseline_rank_one_excluded_count")] == [642, 289, 49]

    status_count = Counter()
    count_branch = count_layer = count_witness = count_certificate = count_rows = 0
    count_graph = count_relation = count_norm = count_amplitude = 0
    verified_candidates = []
    certificate_records = []
    empty_layer_branches = []
    excluded_parents = []
    retained_layer_data = {}
    for saved_candidate in profile["candidate"]:
        identifier = saved_candidate["source_id"]
        candidate = candidates[identifier]
        roots = candidate["root"]
        odd = [j for j, root in enumerate(roots) if root["eigenvalue"] % 2]
        width = len(odd)
        assert saved_candidate["eigenvalue"] == candidate["simple_integer_eigenvalue"]
        ordinary = read(candidate["record_file"])
        assert consumed[candidate["record_file"]] == candidate["record_sha256"]
        deck, target = ordinary["deck"], ordinary["target"]
        assert [item["joint_class_index"] for item in saved_candidate["branch"]] == baseline[identifier]
        parent_status = Counter()
        for saved_branch in saved_candidate["branch"]:
            count_branch += 1
            branch_index = saved_branch["joint_class_index"]
            branch = candidate["joint_class"][branch_index]
            delta = branch["squarefree_class_by_simple_eigenvalue"]
            assert saved_branch["squarefree_class"] == delta
            indices = branch["allowed_deletion_index"]
            magnitude, possible = [], []
            for j, root in enumerate(roots):
                trace = root["positive_rank_one_trace"]
                assert trace % delta[j] == 0
                values = {}
                for index in indices:
                    value = root["diagonal"][index]
                    assert value >= 0 and value % delta[j] == 0
                    amplitude = isqrt(value // delta[j])
                    assert delta[j] * amplitude * amplitude == value
                    values[index] = amplitude
                    count_amplitude += 1
                magnitude.append(values)
                if j in odd:
                    # Primitive odd support implies an even scaled squared norm.
                    layers = sorted({order_two(value) for value in values.values() if value
                                     and (trace // delta[j]) % (2 * 4 ** order_two(value)) == 0})
                else:
                    assert all(value % 2 == 1 for value in values.values())
                    layers = [0]
                possible.append(layers)
            assert saved_branch["possible_layer"] == possible
            expected_layers = list(product(*possible))
            assert [tuple(item["layer"]) for item in saved_branch["layer"]] == expected_layers
            if not expected_layers:
                assert any(not layers for layers in possible)
                empty_layer_branches.append([identifier, branch_index])
            retained_indices = []
            for layer_index, (layer, saved) in enumerate(zip(expected_layers, saved_branch["layer"])):
                count_layer += 1
                status = saved["status"]
                status_count[status] += 1
                parent_status[status] += 1
                norms = [root["positive_rank_one_trace"] // (delta[j] * 4 ** layer[j])
                         for j, root in enumerate(roots)]
                assert saved["scaled_norm"] == norms
                kept = [i for i in indices if all(magnitude[j][i] % (2 ** layer[j]) == 0
                                                 for j in range(len(roots)))]
                assert saved["initial_allowed_count"] == len(kept)
                scaled = {i: [magnitude[j][i] // (2 ** layer[j]) for j in range(len(roots))] for i in kept}
                masks = {i: sum((scaled[i][j] % 2) * (1 << offset) for offset, j in enumerate(odd)) for i in kept}

                def lacks_support():
                    return any(not any(masks[i] & (1 << j) for i in kept) for j in range(width))

                if lacks_support():
                    assert status == "missing_primitive_odd_support"
                    continue
                removed = []
                while True:
                    relations = support_relations(kept, masks, width)
                    remove = set()
                    for relation in relations:
                        first_group = [offset for offset, j in enumerate(odd)
                                       if relation & (1 << offset) and roots[j]["eigenvalue"] % 4 == 1]
                        remove.update(i for i in kept if sum(bool(masks[i] & (1 << j)) for j in first_group) % 2)
                    if not remove:
                        break
                    removed += sorted(remove)
                    kept = [i for i in kept if i not in remove]
                assert saved["removed_by_eigenvalue_relation"] == removed
                assert saved["allowed_deletion_index"] == kept
                count_relation += len(relations)
                if lacks_support():
                    assert status == "eigenvalue_relation_forces_empty_support"
                    continue
                bad = [relation for relation in relations
                       if sum(norms[j] for offset, j in enumerate(odd) if relation & (1 << offset)) % 8]
                count_norm += len(relations)
                if bad:
                    assert status == "support_relation_norm_mod_8" and saved["bad_relation"] == bad
                    continue

                rows, rhs, row_labels = [], [], []
                for position, wanted_raw in enumerate(target):
                    wanted = Fraction(wanted_raw)
                    entries = [Fraction(deck[i][position]) for i in kept]
                    denominator = wanted.denominator
                    for entry in entries:
                        denominator = denominator * entry.denominator // gcd(denominator, entry.denominator)
                    rows.append([int(entry * denominator) for entry in entries])
                    rhs.append(int(wanted * denominator))
                    row_labels.append({"kind": "deletion_coefficient", "position": position,
                                       "denominator": denominator})
                for j, root in enumerate(roots):
                    rows.append([scaled[i][j] ** 2 for i in kept])
                    rhs.append(norms[j])
                    row_labels.append({"kind": "scaled_norm", "eigenvalue": root["eigenvalue"]})

                if status != "integer_count_mod_8":
                    for left, right in combinations(range(width), 2):
                        rows.append([4 * scaled[i][odd[left]] * scaled[i][odd[right]] for i in kept])
                        rhs.append(0)
                        row_labels.append({"kind": "pair_orthogonality_mod_2", "odd_root_pair": [left, right]})
                    patterns = sorted({masks[i] for i in kept})
                    graphs = sign_annihilator(patterns, width)
                    assert saved["allowed_odd_pattern"] == patterns
                    assert saved["universal_dual_graph_count"] == len(graphs)
                    count_graph += len(graphs)
                    for graph in graphs:
                        entries = []
                        for i in kept:
                            coordinate = [1] + [scaled[i][j] for j in odd]
                            entries.append(2 * sum(coordinate[a] * coordinate[b] for a, b in graph))
                        rows.append(entries)
                        rhs.append(0)
                        row_labels.append({"kind": "joint_sign_mod_4", "graph_edges": graph})
                count_rows += len(rows)
                if status == "modularly_retained":
                    retained_indices.append(layer_index)
                    residue = {i: 0 for i in kept}
                    witness_indices = []
                    for i, value in saved["modular_count_witness"]:
                        assert i in residue and type(value) is int and 1 <= value <= 7
                        assert i not in witness_indices
                        witness_indices.append(i)
                        residue[i] = value
                    assert witness_indices == sorted(witness_indices)
                    for row, wanted in zip(rows, rhs):
                        assert sum(value * residue[i] for value, i in zip(row, kept)) % 8 == wanted % 8
                    count_witness += 1
                    base_length = len(target) + len(roots)
                    retained_layer_data[(identifier, branch_index, layer_index)] = {
                        "saved": saved, "odd": odd, "kept": kept, "scaled": scaled,
                        "rows": rows[:base_length], "rhs": rhs[:base_length]}
                else:
                    assert status in ("integer_count_mod_8", "joint_orthogonality_mod_8_system")
                    assert saved["row_label"] == row_labels
                    certificate = saved["modular_row_certificate"]
                    assert len(certificate) == len(rows)
                    assert all(type(value) is int and 0 <= value <= 7 for value in certificate)
                    for column in zip(*rows):
                        assert sum(a * b for a, b in zip(certificate, column)) % 8 == 0
                    separation = sum(a * b for a, b in zip(certificate, rhs)) % 8
                    assert separation != 0 and saved["target_residue"] == separation
                    certificate_records.append({"source_id": identifier, "joint_class_index": branch_index,
                                                "layer": list(layer), "status": status,
                                                "row_count": len(rows), "column_count": len(kept),
                                                "target_residue": separation})
                    count_certificate += 1
            assert saved_branch["retained_layer_index"] == retained_indices
            assert saved_branch["excluded"] == (not retained_indices)
        parent_excluded = all(item["excluded"] for item in saved_candidate["branch"])
        assert saved_candidate["excluded"] == parent_excluded
        if parent_excluded:
            excluded_parents.append(identifier)
        verified_candidates.append({"source_id": identifier, "branch_count": len(saved_candidate["branch"]),
                                    "layer_status_count": dict(sorted(parent_status.items())), "excluded": parent_excluded})

    assert count_branch == 169 and count_layer == 284
    assert count_witness == 261 and count_certificate == 1
    assert status_count == {"integer_count_mod_8": 1, "missing_primitive_odd_support": 22,
                            "modularly_retained": 261}
    assert dict(sorted(status_count.items())) == profile["layer_status_count"]
    assert excluded_parents == profile["new_excluded_source_id"] == []
    assert empty_layer_branches == [[55, 1]]
    assert [(item["source_id"], item["joint_class_index"], item["layer"])
            for item in certificate_records] == [(189, 7, [4, 4])]
    assert consumed == profile["input_sha256"]

    # The continuation divides every pair equation by the common power of
    # two in its products.  A common gcd computes that power independently
    # of the producer's minimum-valuation implementation.  Graph membership
    # is checked by scalar weighted degrees on every coordinate, instead of
    # the continuation producer's star-bitmask annihilator implementation.
    scaled_name = "spectral_rank_one_orthogonality_scaled"
    continuation = read(scaled_name + ".json", False)
    continuation_hash = sha256((WORK / (scaled_name + ".py")).read_bytes()).hexdigest()
    assert continuation["source_sha256"] == continuation_hash
    assert continuation["profile_sha256"] == sha256(raw_cache[profile_name]).hexdigest()
    assert continuation["profile_program_sha256"] == producer_hash
    assert continuation["input_sha256"] == consumed
    assert continuation["status"] == "complete" and continuation["interrupted_source_id"] is None
    assert continuation["selected_source_id"] == continuation["completed_source_id"] == selected
    assert [item["source_id"] for item in continuation["candidate"]] == selected
    scaled_seen = set()
    scaled_rows_checked = scaled_graph_count = scaled_pair_count = 0
    scaled_positive_division_count = scaled_zero_pair_count = old_witness_pass_count = 0
    scaled_parent_records = []
    for old_parent, new_parent in zip(profile["candidate"], continuation["candidate"]):
        identifier = new_parent["source_id"]
        assert [branch["joint_class_index"] for branch in new_parent["branch"]] == [
            branch["joint_class_index"] for branch in old_parent["branch"]]
        parent_layers = 0
        for old_branch, new_branch in zip(old_parent["branch"], new_parent["branch"]):
            branch_index = new_branch["joint_class_index"]
            assert [layer["profile_layer_index"] for layer in new_branch["layer"]] == old_branch["retained_layer_index"]
            for new_layer in new_branch["layer"]:
                key = (identifier, branch_index, new_layer["profile_layer_index"])
                assert key in retained_layer_data and key not in scaled_seen
                scaled_seen.add(key)
                data = retained_layer_data[key]
                old_layer, kept, odd, amplitudes = data["saved"], data["kept"], data["odd"], data["scaled"]
                assert new_layer["layer"] == old_layer["layer"]
                assert new_layer["allowed_deletion_index"] == kept
                width = len(odd)
                edges = [list(edge) for edge in combinations(range(width + 1), 2)]
                assert new_layer["edge"] == edges
                coordinates = [[1] + [amplitudes[i][j] for j in odd] for i in kept]
                normalized, powers = [], []
                for left, right in edges:
                    entries = [coordinate[left] * coordinate[right] for coordinate in coordinates]
                    common = 0
                    for entry in entries:
                        common = gcd(common, entry)
                    power = order_two(common) if common else None
                    powers.append(power)
                    if left == 0:
                        assert power == 0
                    if power is None:
                        assert all(entry == 0 for entry in entries)
                        normalized.append(entries)
                        scaled_zero_pair_count += 1
                    else:
                        divisor = 2 ** power
                        assert all(entry % divisor == 0 for entry in entries)
                        normalized.append([entry // divisor for entry in entries])
                        scaled_positive_division_count += power > 0
                assert new_layer["divided_power_of_two"] == powers
                graphs = []
                for graph in range(1, 1 << len(edges)):
                    chosen = [j for j in range(len(edges)) if graph & (1 << j)]
                    valid = True
                    for coordinate_index in range(len(kept)):
                        for vertex in range(1, width + 1):
                            degree = sum(normalized[j][coordinate_index] for j in chosen if vertex in edges[j])
                            if degree % 2:
                                valid = False
                                break
                        if not valid:
                            break
                    if valid:
                        graphs.append(chosen)
                assert new_layer["dual_graph_count"] == len(graphs)
                rows = list(data["rows"])
                rhs = list(data["rhs"])
                for entries in normalized:
                    rows.append([4 * entry for entry in entries])
                    rhs.append(0)
                for graph in graphs:
                    rows.append([2 * sum(normalized[j][position] for j in graph) for position in range(len(kept))])
                    rhs.append(0)
                old_counts = dict(old_layer["modular_count_witness"])
                old_passes = all(sum(value * old_counts.get(i, 0) for value, i in zip(row, kept)) % 8 == wanted % 8
                                 for row, wanted in zip(rows, rhs))
                assert new_layer["previous_witness_passes"] == old_passes
                old_witness_pass_count += old_passes
                assert new_layer["status"] == "modularly_retained"
                new_counts = {}
                for i, value in new_layer["modular_count_witness"]:
                    assert i in kept and i not in new_counts and type(value) is int and 1 <= value <= 7
                    new_counts[i] = value
                assert list(new_counts) == sorted(new_counts)
                for row, wanted in zip(rows, rhs):
                    assert sum(value * new_counts.get(i, 0) for value, i in zip(row, kept)) % 8 == wanted % 8
                scaled_rows_checked += len(rows)
                scaled_graph_count += len(graphs)
                scaled_pair_count += len(edges)
                parent_layers += 1
            assert new_branch["excluded"] == (not new_branch["layer"])
        assert new_parent["excluded"] == all(branch["excluded"] for branch in new_parent["branch"])
        assert new_parent["excluded"] is False
        scaled_parent_records.append({"source_id": identifier, "verified_layer_count": parent_layers})
    assert scaled_seen == set(retained_layer_data) and len(scaled_seen) == 261
    assert continuation["layer_status_count"] == {"modularly_retained": 261}
    assert continuation["new_excluded_source_id"] == []
    counterexample = small_counterexample()

    result = {"audit_complete": True, "independent_standard_library_verifier": True,
              "imports_producer_or_solver": False, "recomputes_modular_solutions": False,
              "scope_complete": True, "baseline_ordinary_rational_count": 642,
              "baseline_simple_integer_count": 289, "baseline_rank_one_excluded_count": 49,
              "selected_source_id": selected, "selected_count": len(selected),
              "verified_branch_count": count_branch, "verified_layer_count": count_layer,
              "layer_status_count": dict(sorted(status_count.items())),
              "verified_scaled_amplitude_count": count_amplitude,
              "verified_binary_support_relation_count": count_relation,
              "verified_relation_norm_congruence_count": count_norm,
              "independently_enumerated_universal_dual_graph_count": count_graph,
              "verified_modular_count_witness_count": count_witness,
              "verified_modular_row_certificate_count": count_certificate,
              "verified_z8_row_count": count_rows,
              "certificate": certificate_records,
              "branch_with_no_possible_primitive_layer": empty_layer_branches,
              "new_excluded_source_id": excluded_parents,
              "input_sha256": consumed,
              "artifact_sha256": {PRODUCER + ".py": producer_hash,
                                  profile_name: sha256(raw_cache[profile_name]).hexdigest(),
                                  scaled_name + ".py": continuation_hash,
                                  scaled_name + ".json": sha256(raw_cache[scaled_name + ".json"]).hexdigest(),
                                  Path(__file__).name: sha256(Path(__file__).read_bytes()).hexdigest()},
              "scaled_continuation": {"audit_complete": True, "scope_complete": True,
                                      "verified_layer_count": len(scaled_seen),
                                      "verified_modular_count_witness_count": len(scaled_seen),
                                      "verified_normalized_pair_count": scaled_pair_count,
                                      "positive_pair_division_count": scaled_positive_division_count,
                                      "identically_zero_pair_count": scaled_zero_pair_count,
                                      "independently_enumerated_weighted_dual_graph_count": scaled_graph_count,
                                      "verified_z8_row_count": scaled_rows_checked,
                                      "previous_witness_pass_count": old_witness_pass_count,
                                      "previous_witness_fail_but_new_witness_pass_count": len(scaled_seen) - old_witness_pass_count,
                                      "new_excluded_source_id": [], "candidate": scaled_parent_records},
              "finite_joint_sign_counterexample": counterexample,
              "candidate": verified_candidates,
              "cpu_budget_seconds": CPU_LIMIT,
              "limitation": "The 261 witnesses prove only feasibility of the recorded necessary count congruences; nonnegative integer counts, simultaneous signs and Seidel matrices are not established. No new parent spectrum is excluded."}
    result["elapsed_cpu_seconds"] = process_time() - START
    assert result["elapsed_cpu_seconds"] < CPU_LIMIT
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    signal.setitimer(signal.ITIMER_PROF, 0)
    print(json.dumps({key: result[key] for key in ("audit_complete", "selected_count", "verified_branch_count",
                                                 "verified_layer_count", "layer_status_count", "verified_modular_count_witness_count",
                                                 "verified_modular_row_certificate_count", "new_excluded_source_id",
                                                 "elapsed_cpu_seconds")}, indent=2))


if __name__ == "__main__":
    main()
