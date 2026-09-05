"""Statically audit the resumable deletion manifest and every complete record.

Run after the writer stops:
    UV_CACHE_DIR=/tmp/equiangular-uv-cache DOT_SAGE=/tmp/equiangular-sage \
    uv run --no-project /usr/local/bin/sage -python \
        research/equiangular-lines-dimension-18/work/spectral_deletion_resume_audit.py \
        --seconds 10

An independent shared lock prevents auditing a moving manifest.  The current
manifest fingerprint is measured afresh; fixed historical and schema-migration
checkpoints anchor the evidence.  A later run's prior checkpoint is checked by
its manifest and audit fingerprints without changing those fixed anchors.
No deletion search or linear program is run.  Saved deck completeness relies
on the separately reviewed generator; this checks provenance, recovery state,
normalization, every saved dual certificate, and every primal witness.
"""

import argparse
from collections import Counter
import fcntl
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import time

from sage.all import QQ, PolynomialRing


SOURCE_NAME = "spectral_general_enum.json"
SOURCE_SHA256 = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
PREVIOUS_SOURCE_NAME = "spectral_checkpoint/strong-1620.json"
PREVIOUS_SOURCE_SHA256 = "f699044ff326fb370880176844fad4f790327dd7cc4cc39efd34388a417378c1"
SEED_NAME = "spectral_general_deletion_result.json"
SEED_SHA256 = "296bdcbe9678699d2599064d289c87aee9eb9909a013649af825ff5c3f72fff8"
ENDPOINT_NAME = "local_graph_endpoint_deletion.json"
ENDPOINT_SHA256 = "da7e867348e9a45f9d2c3d985ef0acb16b0f79639dccc985fc33ff247276b75b"
CONGRUENCE_NAME = "spectral_higher_congruence.json"
CONGRUENCE_SHA256 = "2fd588eea68696d58f75e7572e0cc42383a8226e019433535bc78d88c2fee6cb"
SCHEMA_MANIFEST_SHA256 = "4c7519b9acc19d7ae83e804b5945745629a8e7225a4b5d14d36671fb221141c3"
SCHEMA_AUDIT_SHA256 = "c754a6eca743517a3d9eb8fd63e4e908971f9ea064897caa6ff6c95e3bd7f79d"
PREVIOUS_MANIFEST_SHA256 = "7c4361fb1fbf2396fb89ae8bd23e03eb4dfd8c6227aa69076d1a0078cb8f4ae0"
PREVIOUS_AUDIT_SHA256 = "50d65505e64a4985e9d28b688881d409c2747b0f05ae5cea51aa0e560b3bb7e8"
PRE_EXTENSION_MANIFEST_SHA256 = "dab08fabf65f3e706766e78e095647094a726fe6929c5ecd58f74d97d8f7b6de"
PRE_EXTENSION_AUDIT_SHA256 = "abd0efc1d5812316ae8ad1b09ed5e3a19994d2b5b89f4ef8eeabb7a7e11015f5"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def coefficient_key(coefficient):
    return digest(json.dumps(coefficient, separators=(",", ":")).encode("utf-8"))


def descending(polynomial):
    return [polynomial[index] for index in range(polynomial.degree(), -1, -1)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=30)
    args = parser.parse_args()
    started = time.monotonic()

    def budget_check():
        if time.monotonic() - started > args.seconds:
            raise TimeoutError("Static resume audit budget exhausted")

    work = Path(__file__).parent
    record_directory = work / "spectral_deletion_resume_record"
    # The writer holds an exclusive lock for its whole invocation.  Failure
    # here is intentional: rerun after it exits rather than inspect mixed state.
    # A clean checkout omits this ignored runtime file.  Creating an empty
    # lock file does not alter any mathematical evidence or checkpoint data.
    lock = (record_directory / ".writer.lock").open("a")
    fcntl.flock(lock.fileno(), fcntl.LOCK_SH | fcntl.LOCK_NB)
    source_raw = (work / SOURCE_NAME).read_bytes()
    previous_source_raw = (work / PREVIOUS_SOURCE_NAME).read_bytes()
    seed_raw = (work / SEED_NAME).read_bytes()
    endpoint_raw = (work / ENDPOINT_NAME).read_bytes()
    congruence_raw = (work / CONGRUENCE_NAME).read_bytes()
    assert digest(source_raw) == SOURCE_SHA256
    assert digest(previous_source_raw) == PREVIOUS_SOURCE_SHA256
    assert digest(seed_raw) == SEED_SHA256
    assert digest(endpoint_raw) == ENDPOINT_SHA256
    assert digest(congruence_raw) == CONGRUENCE_SHA256
    source = json.loads(source_raw)
    previous_source = json.loads(previous_source_raw)
    seed = json.loads(seed_raw)
    endpoint = json.loads(endpoint_raw)
    congruence = json.loads(congruence_raw)
    manifest_raw = (work / "spectral_deletion_resume.json").read_bytes()
    manifest = json.loads(manifest_raw)
    assert manifest["format_version"] == 3
    assert manifest["source_file"] == SOURCE_NAME and manifest["source_sha256"] == SOURCE_SHA256
    assert manifest["seed_file"] == SEED_NAME and manifest["seed_sha256"] == SEED_SHA256
    assert source["complete"] is manifest["source_snapshot_complete"] is True
    assert manifest["source_full_spectrum_coverage"] is True
    assert "global_spectrum_coverage" not in manifest
    assert "frontier" not in source
    assert source["polynomial_count"] == len(source["polynomial"]) == 1718
    assert previous_source["complete"] is False
    assert previous_source["polynomial_count"] == len(previous_source["polynomial"]) == 1698
    assert seed["completed_count"] == len(seed["candidate"]) == 235
    assert endpoint["complete"] is True and len(endpoint["candidate"]) == 3
    assert manifest["endpoint_file"] == ENDPOINT_NAME
    assert manifest["endpoint_sha256"] == ENDPOINT_SHA256
    assert manifest["endpoint_configuration_field"] == "configuration"
    assert manifest["endpoint_conditional_fields_used"] is False
    assert manifest["source_enumeration_scope"] == source["scope"]
    assert manifest["congruence_evidence_file"] == CONGRUENCE_NAME
    assert manifest["congruence_evidence_sha256"] == CONGRUENCE_SHA256
    assert manifest["necessary_condition"] == "F(t) == (1+2*t)*h(t)^2 mod 4, where h^2 == F mod 2"
    assert manifest["congruence_method"] == "spectral_higher_congruence.obstruction"
    assert congruence["source_file"] == SOURCE_NAME
    assert congruence["source_sha256"] == SOURCE_SHA256
    assert congruence["source_enumeration_complete"] is congruence["filter_complete"] is True
    assert congruence["source_count"] == 1718
    assert congruence["retained_count"] == 1214 and congruence["excluded_count"] == 504
    assert congruence["deletion_snapshot"]["sha256"] == SCHEMA_MANIFEST_SHA256
    assert congruence["deletion_snapshot"]["completed_unique_count"] == 594
    history = [row for row in manifest["source_history"]
               if row["source_sha256"] == PREVIOUS_SOURCE_SHA256]
    assert len(history) == 1
    historical = history[0]
    assert historical["source_file"] == PREVIOUS_SOURCE_NAME
    assert historical["source_full_spectrum_coverage"] is False
    assert historical["input_candidate_count"] == 1698
    assert historical["completed_unique_count"] == 490
    assert historical["manifest_archive"] == "spectral_deletion_resume_checkpoint/source-f699044ff326-490.json"
    assert historical["audit_archive"] == "spectral_deletion_resume_checkpoint/source-f699044ff326-490-audit.json"
    previous_manifest_raw = (work / historical["manifest_archive"]).read_bytes()
    previous_audit_raw = (work / historical["audit_archive"]).read_bytes()
    assert digest(previous_manifest_raw) == historical["manifest_sha256"] == PREVIOUS_MANIFEST_SHA256
    assert digest(previous_audit_raw) == historical["audit_sha256"] == PREVIOUS_AUDIT_SHA256
    previous_manifest = json.loads(previous_manifest_raw)
    previous_audit = json.loads(previous_audit_raw)
    assert previous_manifest["source_sha256"] == previous_audit["source_sha256"] == PREVIOUS_SOURCE_SHA256
    assert previous_audit["manifest_sha256"] == PREVIOUS_MANIFEST_SHA256
    assert previous_manifest["completed_unique_count"] == previous_audit["complete_record_count"] == 490
    preserved_records = {row["spectrum_key"]: row["record_sha256"]
                         for row in previous_audit["candidate"]}
    assert len(previous_audit["candidate"]) == len(preserved_records) == 490
    schema_checkpoint = manifest["schema_migration_checkpoint"]
    assert schema_checkpoint["format_version"] == 2
    assert schema_checkpoint["source_file"] == SOURCE_NAME
    assert schema_checkpoint["source_sha256"] == SOURCE_SHA256
    assert schema_checkpoint["source_full_spectrum_coverage"] is True
    assert schema_checkpoint["input_candidate_count"] == 1718
    assert schema_checkpoint["completed_unique_count"] == 594
    assert schema_checkpoint["manifest_archive"] == "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594-format2.json"
    assert schema_checkpoint["audit_archive"] == "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594-format2-audit.json"
    schema_manifest_raw = (work / schema_checkpoint["manifest_archive"]).read_bytes()
    schema_audit_raw = (work / schema_checkpoint["audit_archive"]).read_bytes()
    assert digest(schema_manifest_raw) == schema_checkpoint["manifest_sha256"] == SCHEMA_MANIFEST_SHA256
    assert digest(schema_audit_raw) == schema_checkpoint["audit_sha256"] == SCHEMA_AUDIT_SHA256
    schema_manifest = json.loads(schema_manifest_raw)
    schema_audit = json.loads(schema_audit_raw)
    assert schema_manifest["format_version"] == 2
    assert schema_manifest["source_sha256"] == schema_audit["source_sha256"] == SOURCE_SHA256
    assert schema_audit["manifest_sha256"] == SCHEMA_MANIFEST_SHA256
    assert schema_manifest["completed_unique_count"] == schema_audit["complete_record_count"] == 594
    assert len(schema_manifest["excluded_source_id"]) == schema_audit["excluded_count"] == 195
    assert len(schema_manifest["rationally_feasible_source_id"]) == schema_audit["rationally_feasible_count"] == 399
    assert manifest["source_history"] == schema_manifest["source_history"]
    schema_records = {row["spectrum_key"]: row["record_sha256"]
                      for row in schema_audit["candidate"]}
    assert len(schema_audit["candidate"]) == len(schema_records) == 594

    # The original 491-record anchor is immutable even when a later run points
    # prior_run_checkpoint at a newer manifest.
    pre_extension = schema_manifest["prior_run_checkpoint"]
    assert pre_extension["source_file"] == SOURCE_NAME and pre_extension["source_sha256"] == SOURCE_SHA256
    assert pre_extension["source_full_spectrum_coverage"] is True
    assert pre_extension["input_candidate_count"] == 1718 and pre_extension["completed_unique_count"] == 491
    assert pre_extension["manifest_archive"] == "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-491.json"
    pre_manifest_raw = (work / pre_extension["manifest_archive"]).read_bytes()
    pre_audit_raw = (work / pre_extension["audit_archive"]).read_bytes()
    assert digest(pre_manifest_raw) == pre_extension["manifest_sha256"] == PRE_EXTENSION_MANIFEST_SHA256
    assert digest(pre_audit_raw) == pre_extension["audit_sha256"] == PRE_EXTENSION_AUDIT_SHA256
    pre_manifest = json.loads(pre_manifest_raw)
    pre_audit = json.loads(pre_audit_raw)
    assert pre_manifest["source_sha256"] == pre_audit["source_sha256"] == SOURCE_SHA256
    assert pre_audit["manifest_sha256"] == PRE_EXTENSION_MANIFEST_SHA256
    assert pre_manifest["completed_unique_count"] == pre_audit["complete_record_count"] == 491
    assert len(pre_manifest["excluded_source_id"]) == 143
    assert len(pre_manifest["rationally_feasible_source_id"]) == 348
    assert manifest["source_history"] == pre_manifest["source_history"]
    pre_extension_records = {row["spectrum_key"]: row["record_sha256"]
                             for row in pre_audit["candidate"]}
    assert len(pre_audit["candidate"]) == len(pre_extension_records) == 491

    prior_run = manifest["prior_run_checkpoint"]
    assert prior_run["source_file"] == SOURCE_NAME and prior_run["source_sha256"] == SOURCE_SHA256
    assert prior_run["source_full_spectrum_coverage"] is True
    assert prior_run["input_candidate_count"] == 1718
    prior_manifest_raw = (work / prior_run["manifest_archive"]).read_bytes()
    prior_audit_raw = (work / prior_run["audit_archive"]).read_bytes()
    assert digest(prior_manifest_raw) == prior_run["manifest_sha256"]
    assert digest(prior_audit_raw) == prior_run["audit_sha256"]
    prior_manifest = json.loads(prior_manifest_raw)
    prior_audit = json.loads(prior_audit_raw)
    assert prior_manifest["source_sha256"] == prior_audit["source_sha256"] == SOURCE_SHA256
    assert prior_audit["manifest_sha256"] == prior_run["manifest_sha256"]
    assert prior_manifest["completed_unique_count"] == prior_audit["complete_record_count"] == prior_run["completed_unique_count"]
    assert 491 <= prior_run["completed_unique_count"] <= manifest["completed_unique_count"]
    assert prior_manifest["source_history"] == manifest["source_history"]
    if prior_manifest["format_version"] >= 3:
        assert prior_manifest["schema_migration_checkpoint"] == schema_checkpoint
    prior_run_records = {row["spectrum_key"]: row["record_sha256"]
                         for row in prior_audit["candidate"]}
    assert len(prior_audit["candidate"]) == len(prior_run_records) == prior_run["completed_unique_count"]
    origin_input = {}
    for name, fingerprint, data in (
        (SOURCE_NAME, SOURCE_SHA256, source),
        (PREVIOUS_SOURCE_NAME, PREVIOUS_SOURCE_SHA256, previous_source),
    ):
        positions = {}
        for identifier, row in enumerate(data["polynomial"], 1):
            positions.setdefault(coefficient_key(row["coefficient"]), []).append(identifier)
        origin_input[(name, fingerprint)] = positions
    assert set(origin_input[(PREVIOUS_SOURCE_NAME, PREVIOUS_SOURCE_SHA256)]) <= set(
        origin_input[(SOURCE_NAME, SOURCE_SHA256)])

    ring = PolynomialRing(QQ, "t")
    t = ring.gen()
    details = {}
    congruence_evidence = {row["spectrum_key"]: row for row in congruence["excluded"]}
    assert len(congruence["excluded"]) == len(congruence_evidence) == 504
    congruence_excluded = []
    admissible = []
    for identifier, entry in enumerate(source["polynomial"], 1):
        budget_check()
        coefficient = entry["coefficient"]
        assert len(coefficient) == 18 and coefficient[:3] == [2, -7, -4]
        assert all(type(value) is int for value in coefficient)
        key = coefficient_key(coefficient)
        if key in details:
            assert details[key]["coefficient"] == coefficient
            details[key]["source_id"].append(identifier)
            continue
        residual = ring(list(reversed(coefficient)))
        # Use polynomial-ring multiplication rather than importing the
        # production coefficient-array filter.  Check the inverse identity
        # through degree 18, including its extra highest coefficient.
        binary_root = sum((int(residual[2 * index]) % 2) * t ** index for index in range(9))
        inverse_defect = (1 - 2 * t) * residual - binary_root ** 2
        congruence_pass = all(int(inverse_defect[index]) % 4 == 0 for index in range(19))
        predicted = (1 + 2 * t) * binary_root ** 2
        failures = [index for index in range(18)
                    if int(residual[index] - predicted[index]) % 4]
        assert congruence_pass == (not failures)
        obstruction = None
        if failures:
            exponent = max(failures)
            obstruction = {
                "binary_root_ascending": [int(binary_root[index]) for index in range(9)],
                "exponent": exponent,
                "actual_coefficient": int(residual[exponent]),
                "actual_mod_four": int(residual[exponent]) % 4,
                "required_mod_four": int(predicted[exponent]) % 4,
            }
            assert congruence_evidence[key] == {
                "source_id": identifier, "spectrum_key": key, "obstruction": obstruction}
            congruence_excluded.append(identifier)
        else:
            assert key not in congruence_evidence
            admissible.append(identifier)
        reduced = ring(list(reversed(entry["residual_coefficient"])))
        assert all(reduced(root) != 0 for root in (0, 1, -1))
        assert residual == reduced * t ** entry["zero_multiplicity"] * (
            t - 1) ** entry["plus_one_multiplicity"] * (t + 1) ** entry["minus_one_multiplicity"]
        parent = (t + 8) ** 41 * t * residual / 2
        assert parent.degree() == 59 and parent.is_monic()
        assert parent[58] == QQ(649) / 2
        assert parent[58] ** 2 - 2 * parent[57] == QQ(10561) / 4
        forced = parent.gcd(parent.derivative())
        assert forced.is_monic() and all(value.denominator() == 1 for value in forced)
        squarefree = parent // forced
        assert parent == forced * squarefree
        assert residual(-8) != 0
        distinct = int(residual.degree() - residual.gcd(residual.derivative()).degree()
                       + 1 + int(residual(0) != 0))
        assert distinct == squarefree.degree()
        eleven = int(parent.valuation(t))
        assert eleven == entry["zero_multiplicity"] + 1
        details[key] = {"coefficient": coefficient, "source_id": [identifier],
                        "parent": parent, "forced": forced, "squarefree": squarefree,
                        "distinct": distinct, "eleven": eleven,
                        "congruence_admissible": congruence_pass,
                        "congruence_obstruction": obstruction}
    assert len(details) == manifest["input_unique_spectrum_count"] == 1718
    assert len(congruence_excluded) == manifest["congruence_excluded_unique_count"] == 504
    assert congruence_excluded == manifest["congruence_excluded_source_id"] == congruence["excluded_source_id"]
    assert len(admissible) == manifest["admissible_unique_count"] == 1214
    assert admissible == manifest["admissible_source_id"] == congruence["retained_source_id"]
    assert manifest["admissible_full_spectrum_coverage"] is True
    assert manifest["input_candidate_count"] == 1718 and manifest["duplicate_input_count"] == 0
    order = sorted(details, key=lambda key: (details[key]["distinct"], details[key]["source_id"][0], key))
    assert [row["spectrum_key"] for row in manifest["candidate"]] == order
    manifest_by_key = {row["spectrum_key"]: row for row in manifest["candidate"]}
    assert len(manifest_by_key) == len(details)
    seed_by_key = {coefficient_key(row["F_coefficient"]): row for row in seed["candidate"]}
    assert len(seed_by_key) == 235 and set(seed_by_key) <= set(details)
    migration = {row["spectrum_key"]: row for row in manifest["seed_migration"]}
    assert len(manifest["seed_migration"]) == len(migration) == manifest["seed_complete_count"] == 235
    assert set(migration) == set(seed_by_key)
    for key, old in seed_by_key.items():
        assert old["complete"] is True
        assert migration[key]["original_source_id"] == old["source_id"]
        assert migration[key]["current_source_id"] == details[key]["source_id"]
    endpoint_by_key = {
        coefficient_key(row["F_coefficient"]): (index, row)
        for index, row in enumerate(endpoint["candidate"], 1)
    }
    assert len(endpoint_by_key) == 3 and set(endpoint_by_key) <= set(details)
    unconditional = {key: value for key, value in endpoint_by_key.items()
                     if value[1]["configuration"]["status"] == "infeasible"}
    assert len(unconditional) == 2
    endpoint_migration = {row["spectrum_key"]: row for row in manifest["endpoint_migration"]}
    assert len(manifest["endpoint_migration"]) == len(endpoint_migration) == 2
    assert set(endpoint_migration) == set(unconditional)
    for key, (_, evidence) in unconditional.items():
        assert endpoint_migration[key]["original_source_id"] == evidence["previous_snapshot_id"]
        assert endpoint_migration[key]["current_source_id"] == details[key]["source_id"]
        assert endpoint_migration[key]["source_candidate_index"] == endpoint_by_key[key][0]
        assert type(endpoint_migration[key]["already_complete_on_load"]) is bool
    skipped = {row["spectrum_key"]: row for row in manifest["endpoint_skipped"]}
    assert len(manifest["endpoint_skipped"]) == len(skipped) == 1
    assert set(skipped) == set(endpoint_by_key) - set(unconditional)
    for key, row in skipped.items():
        position, evidence = endpoint_by_key[key]
        assert row["source_candidate_index"] == position
        assert row["original_source_id"] == evidence["previous_snapshot_id"] == 7
        assert row["ordinary_configuration_status"] == evidence["configuration"]["status"] == "rationally feasible"

    report = []
    excluded = []
    feasible = []
    unprocessed = []
    admissible_pending = []
    status_count = Counter()
    origin_count = Counter()
    histogram = Counter()
    completed_keys = set()
    interrupted = manifest["last_run"]["interrupted_spectrum_key"]
    retry_keys = set(manifest["retry_from_start_spectrum_key"])
    assert len(retry_keys) == len(manifest["retry_from_start_spectrum_key"])
    assert retry_keys <= set(details)
    for key in order:
        budget_check()
        detail = details[key]
        summary = manifest_by_key[key]
        assert summary["source_id"] == detail["source_id"]
        assert summary["distinct_eigenvalue_count"] == detail["distinct"]
        assert summary["eleven_multiplicity"] == detail["eleven"]
        assert summary["congruence_admissible"] is detail["congruence_admissible"]
        if detail["congruence_admissible"]:
            assert "congruence_obstruction" not in summary
        else:
            assert summary["congruence_obstruction"] == detail["congruence_obstruction"]
        assert summary["pending_enumeration"] is (
            not summary["complete"] and detail["congruence_admissible"])
        path = record_directory / (key + ".json")
        if not path.exists():
            assert summary["complete"] is False
            assert summary["retry_from_start"] == (key in retry_keys)
            unprocessed.extend(detail["source_id"])
            if detail["congruence_admissible"]:
                admissible_pending.extend(detail["source_id"])
            continue
        # A complete record on disk must be present in the rebuilt manifest,
        # even if an earlier run died after its atomic record replacement.
        assert summary["complete"] is True
        assert detail["congruence_admissible"] is True
        assert summary["record_file"] == f"spectral_deletion_resume_record/{key}.json"
        raw = path.read_bytes()
        if key in preserved_records:
            assert digest(raw) == preserved_records[key], (key, "Historical complete record changed")
        if key in pre_extension_records:
            assert digest(raw) == pre_extension_records[key], (key, "Pre-extension complete record changed")
        if key in schema_records:
            assert digest(raw) == schema_records[key], (key, "Pre-migration complete record changed")
        if key in prior_run_records:
            assert digest(raw) == prior_run_records[key], (key, "Prior-run complete record changed")
        record = json.loads(raw)
        assert record["complete"] is True
        assert record["spectrum_key"] == key == coefficient_key(record["F_coefficient"])
        assert record["F_coefficient"] == detail["coefficient"]
        assert record["distinct_eigenvalue_count"] == detail["distinct"]
        assert record["eleven_multiplicity"] == detail["eleven"]
        squarefree = detail["squarefree"]
        assert descending(squarefree) == list(map(QQ, record["squarefree"]))
        target_polynomial, remainder = detail["parent"].derivative().quo_rem(detail["forced"])
        assert remainder == 0
        assert descending(target_polynomial) == list(map(QQ, record["target"]))
        target = list(map(Fraction, record["target"]))
        assert target[0] == 59
        degree = detail["distinct"] - 1
        initial = [QQ(1), squarefree[degree] - QQ(11) / 2,
                   squarefree[degree - 1] - QQ(11) * squarefree[degree] / 2 + QQ(179) / 4]
        assert initial == record["initial"]
        deck = record["deck"]
        assert len(deck) == len({tuple(child) for child in deck}) == record["deck_size"] == summary["deck_size"]
        assert all(len(child) == degree + 1 and child[:3] == record["initial"]
                   and all(type(value) is int for value in child) for child in deck)
        origin = record["origin"]
        assert origin["kind"] == summary["origin_kind"]
        if origin["kind"] == "imported_complete":
            assert key in seed_by_key
            old = seed_by_key[key]
            assert origin["source_file"] == SEED_NAME and origin["source_sha256"] == SEED_SHA256
            assert origin["original_source_id"] == old["source_id"]
            assert all(record[name] == value for name, value in old.items() if name != "source_id")
        elif origin["kind"] == "enumerated_complete":
            lineage = (origin["source_file"], origin["source_sha256"])
            assert lineage in origin_input and key in origin_input[lineage]
            assert origin["source_id_at_enumeration"] == origin_input[lineage][key]
            assert record["enumeration_seconds"] >= 0
            if key not in schema_records:
                assert origin["enumeration_engine"] in ("interval", "aa", "verify")
                assert origin["configuration_engine"] in ("exact", "verified")
                if origin["enumeration_engine"] == "aa":
                    assert origin["configuration_engine"] == "exact"
        else:
            assert origin["kind"] == "imported_unconditional_complete"
            assert key in unconditional
            source_index, evidence = unconditional[key]
            assert origin["source_file"] == ENDPOINT_NAME and origin["source_sha256"] == ENDPOINT_SHA256
            assert origin["source_candidate_index"] == source_index
            assert origin["original_source_id"] == evidence["previous_snapshot_id"]
            assert origin["configuration_field"] == "configuration"
            for name in ("complete", "squarefree", "initial", "node_count", "deck_size",
                         "deck", "target", "configuration", "F_coefficient"):
                assert record[name] == evidence[name]
            assert not any(name in record for name in (
                "forced_core_child", "forced_core_child_in_deck", "remaining_54_target",
                "remaining_54_configuration"))
        configuration = record["configuration"]
        status = configuration["status"]
        assert status == summary["configuration_status"]
        row = {"spectrum_key": key, "source_id": detail["source_id"],
               "record_sha256": digest(raw), "deck_size": len(deck),
               "origin_kind": origin["kind"], "status": status}
        if "enumeration_engine" in origin:
            row["enumeration_engine"] = origin["enumeration_engine"]
        if "configuration_engine" in origin:
            row["configuration_engine"] = origin["configuration_engine"]
        if status == "infeasible":
            certificate = configuration["certificate"]
            assert len(certificate) == len(target) and all(type(value) is int for value in certificate)
            assert all(sum(a * b for a, b in zip(child, certificate)) >= 0 for child in deck)
            margin = sum(a * b for a, b in zip(target, certificate))
            assert margin == Fraction(configuration["margin"]) < 0
            row["target_margin"] = str(margin)
            excluded.extend(detail["source_id"])
        elif status == "rationally feasible":
            witness = [(index, Fraction(value)) for index, value in configuration["witness"]]
            assert len({index for index, _ in witness}) == len(witness)
            assert all(0 <= index < len(deck) and value >= 0 for index, value in witness)
            assert all(sum(value * deck[index][column] for index, value in witness) == expected
                       for column, expected in enumerate(target))
            assert sum(value for _, value in witness) == 59
            row["witness_support"] = len(witness)
            feasible.extend(detail["source_id"])
        else:
            assert status == "empty deck" and not deck
            excluded.extend(detail["source_id"])
        status_count[status] += 1
        origin_count[origin["kind"]] += 1
        histogram[detail["distinct"]] += 1
        completed_keys.add(key)
        report.append(row)

    assert set(seed_by_key) <= completed_keys
    assert set(unconditional) <= completed_keys
    assert set(preserved_records) <= completed_keys
    assert set(pre_extension_records) <= completed_keys
    assert set(schema_records) <= completed_keys
    assert set(prior_run_records) <= completed_keys
    # The C7 endpoint's conditional 54-deletion obstruction must not replace
    # its unchanged ordinary, rationally feasible seed record.
    assert all(manifest_by_key[key]["configuration_status"] == "rationally feasible"
               for key in skipped)
    assert len(completed_keys) == manifest["completed_unique_count"]
    assert manifest["completed_input_count"] == len(excluded) + len(feasible)
    assert manifest["all_input_spectra_processed"] == (len(completed_keys) == len(details))
    assert manifest["deletion_complete"] == manifest["all_input_spectra_processed"]
    assert manifest["admissible_completed_unique_count"] == len(completed_keys)
    assert manifest["admissible_pending_unique_count"] == manifest["remaining_to_enumerate"] == len(admissible_pending)
    assert manifest["admissible_pending_source_id"] == admissible_pending
    assert manifest["admissible_deletion_complete"] is (not admissible_pending)
    assert len(completed_keys) + len(admissible_pending) == 1214
    assert set(unprocessed) == set(congruence_excluded) | set(admissible_pending)
    assert set(congruence_excluded).isdisjoint(admissible_pending)
    assert {str(key): value for key, value in sorted(histogram.items())} == manifest[
        "completed_distinct_eigenvalue_histogram"]
    assert sorted(excluded) == manifest["excluded_source_id"]
    assert sorted(feasible) == manifest["rationally_feasible_source_id"]
    assert unprocessed == manifest["unprocessed_source_id"]
    assert len(excluded) + len(feasible) + len(unprocessed) == 1718
    assert set(excluded).isdisjoint(feasible)
    assert set(excluded + feasible).isdisjoint(unprocessed)
    assert set(excluded + feasible + unprocessed) == set(range(1, 1719))
    if interrupted is not None:
        assert interrupted in details and interrupted not in completed_keys
        assert manifest["last_run"]["interrupted_source_id"] == details[interrupted]["source_id"]
    else:
        assert manifest["last_run"]["interrupted_source_id"] is None
    last = manifest["last_run"]
    assert last["enumeration_engine"] == manifest["enumeration_engine"]
    assert last["enumeration_engine"] in ("interval", "aa", "verify")
    assert last["configuration_engine"] == manifest["configuration_engine"]
    assert last["configuration_engine"] in ("exact", "verified")
    if last["enumeration_engine"] == "aa":
        assert last["configuration_engine"] == "exact"
    inherited = set(last["inherited_retry_spectrum_key"])
    assert inherited <= set(details)
    assert retry_keys == (inherited - completed_keys) | ({interrupted} if interrupted else set())
    assert retry_keys.isdisjoint(completed_keys)
    assert all(details[key]["congruence_admissible"] for key in retry_keys)
    assert sorted(identifier for key in retry_keys for identifier in details[key]["source_id"]) == manifest[
        "retry_from_start_source_id"]
    assert last["loaded_existing_count"] + last["imported_now_count"] == last["initial_complete_count"]
    assert last["seed_imported_now_count"] + last["endpoint_imported_now_count"] == last["imported_now_count"]
    assert last["endpoint_imported_now_count"] == sum(
        not row["already_complete_on_load"] for row in endpoint_migration.values())
    assert last["initial_complete_count"] + last["new_complete_count"] == len(completed_keys)
    assert len(last["new_complete_source_id"]) == last["new_complete_count"]
    new_source_id = {tuple(indices) for indices in last["new_complete_source_id"]}
    assert len(new_source_id) == last["new_complete_count"]
    assert all(tuple(indices) in {tuple(details[key]["source_id"]) for key in completed_keys}
               for indices in last["new_complete_source_id"])
    for row in report:
        if tuple(row["source_id"]) in new_source_id:
            assert row["origin_kind"] == "enumerated_complete"
            assert row["enumeration_engine"] == last["enumeration_engine"]
            assert row["configuration_engine"] == last["configuration_engine"]
    assert manifest["cumulative_extension_seconds"] >= 0 and last["elapsed_seconds"] >= 0
    assert manifest["cumulative_extension_seconds"] >= previous_manifest["cumulative_extension_seconds"]
    assert manifest["cumulative_extension_seconds"] >= prior_manifest["cumulative_extension_seconds"]
    assert manifest["cumulative_extension_seconds"] >= schema_manifest["cumulative_extension_seconds"]
    extra_files = sorted(path.name for path in record_directory.glob("*.json") if path.stem not in details)
    temporary_files = sorted(path.name for path in record_directory.glob("*.tmp"))
    budget_check()
    result = {
        "complete": True,
        "scope": "Complete 1718-spectrum input: independent same-root modulo-four filtering, separate deletion and admissible-deletion coverage, immutable historical records, and every complete record's static evidence",
        "source_sha256": SOURCE_SHA256,
        "seed_sha256": SEED_SHA256,
        "manifest_sha256": digest(manifest_raw),
        "source_snapshot_complete": True,
        "source_full_spectrum_coverage": True,
        "deletion_complete": manifest["deletion_complete"],
        "admissible_deletion_complete": manifest["admissible_deletion_complete"],
        "admissible_full_spectrum_coverage": True,
        "enumeration_engine": manifest["enumeration_engine"],
        "configuration_engine": manifest["configuration_engine"],
        "congruence_evidence_file": CONGRUENCE_NAME,
        "congruence_evidence_sha256": CONGRUENCE_SHA256,
        "necessary_condition": manifest["necessary_condition"],
        "congruence_excluded_count": len(congruence_excluded),
        "combined_unconditional_excluded_count": len(set(excluded) | set(congruence_excluded)),
        "congruence_excluded_source_id": congruence_excluded,
        "admissible_count": len(admissible),
        "admissible_completed_count": len(completed_keys),
        "admissible_pending_count": len(admissible_pending),
        "admissible_pending_source_id": admissible_pending,
        "remaining_to_enumerate": len(admissible_pending),
        "decks_reenumerated": False,
        "linear_programs_rerun": False,
        "input_count": 1718,
        "previous_input_count": 1698,
        "previous_source_sha256": PREVIOUS_SOURCE_SHA256,
        "previous_manifest_archive": historical["manifest_archive"],
        "previous_manifest_sha256": PREVIOUS_MANIFEST_SHA256,
        "previous_audit_archive": historical["audit_archive"],
        "previous_audit_sha256": PREVIOUS_AUDIT_SHA256,
        "previous_complete_records_preserved_byte_for_byte": len(preserved_records),
        "prior_run_checkpoint": prior_run,
        "prior_run_complete_records_preserved_byte_for_byte": len(prior_run_records),
        "pre_extension_complete_records_preserved_byte_for_byte": len(pre_extension_records),
        "schema_migration_checkpoint": schema_checkpoint,
        "pre_migration_complete_records_preserved_byte_for_byte": len(schema_records),
        "seed_migration_count": 235,
        "endpoint_source_sha256": ENDPOINT_SHA256,
        "unconditional_endpoint_migration_count": 2,
        "conditional_endpoint_not_imported": sorted(set(endpoint_by_key) - set(unconditional)),
        "complete_record_count": len(report),
        "excluded_count": len(excluded),
        "rationally_feasible_count": len(feasible),
        "unprocessed_count": len(unprocessed),
        "configuration_status": dict(status_count),
        "record_origin": dict(origin_count),
        "interrupted_spectrum_key": interrupted,
        "retry_from_start_spectrum_key": sorted(retry_keys),
        "retry_from_start_source_id": manifest["retry_from_start_source_id"],
        "ignored_record_outside_input": extra_files,
        "ignored_temporary_file": temporary_files,
        "elapsed_seconds": time.monotonic() - started,
        "candidate": report,
    }
    (work / "spectral_deletion_resume_audit.json").write_text(json.dumps(result, indent=2) + "\n")
    fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
    lock.close()
    print(f"PASS: 1718 coefficient keys, 235 seed migrations, and two ordinary endpoint exclusions; "
          f"{len(report)} complete records audited.")
    print(f"PASS: excluded={len(excluded)}, rationally feasible={len(feasible)}, unprocessed={len(unprocessed)}; "
          f"elapsed={result['elapsed_seconds']:.3f}s")
    print(f"PASS: modulo-four excluded={len(congruence_excluded)}, admissible={len(admissible)}, "
          f"admissible pending={len(admissible_pending)}; all 594 pre-migration records unchanged")


if __name__ == "__main__":
    main()
