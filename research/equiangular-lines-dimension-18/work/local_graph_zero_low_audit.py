"""Independent bounded audit of the conditional 730-edge a=0 closure.

The full source is scanned by an integer Horner remainder recurrence, without
importing the producer. Existing standard-library audit routines reconstruct
source 86 and verify its archived square-class certificates. No source spectrum
is newly excluded by this conditional geometric branch closure.
"""

import signal
import time

STARTED_CPU = time.process_time()
BUDGET_CPU_SECONDS = 2


def expire(signum, frame):
    raise TimeoutError("Two-second independent audit CPU limit reached")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integer_remainder(coefficient):
    """Return scaled remainder A*t+B modulo 2*t*t+5*t-2.

    After k descending coefficients, the prefix remainder is (A*t+B)/2**k.
    Multiplication by t uses 2*t*t=2-5*t; no division or fractions occur.
    """
    a = b = 0
    denominator = 1
    for c in coefficient:
        denominator *= 2
        a, b = 2 * b - 5 * a, 2 * a + denominator * c
    return a, b


def audit(result):
    from fractions import Fraction as Q
    from hashlib import sha256
    import json
    from pathlib import Path

    work = Path(__file__).resolve().parent
    expected = {
        "spectral_general_enum.json": "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e",
        "spectral_exclusion_summary_tail.json": "fd8b6a573b041e18546d1d7cd1de9f413d3dc4ef1b1e3e73c5a14f2dc47b1293",
        "spectral_exclusion_summary_tail_audit.json": "2c588867a3e9b25b74bdbfe3edaea6d4c1210e29002990aab7e761287a6dbb63",
        "local_graph_zero_low_verify.py": "ac276768c23fe7e9f276000f140d48ce41e132e45596e412fd40af0da6cd7579",
        "local_graph_zero_low_verify.json": "0face4a65bc4983816dd97e221eb88dc81edc62f5f2d6669525b148acf5ff4e7",
        "spectral_rank_one_odd.py": "839ef550a6500354edfa53fed791850e9a65d4af45f14c7ef12aa966c2af38fa",
        "spectral_rank_one_odd.json": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
        "spectral_rank_one_odd_audit.py": "16d3154986c03bd5f469d9a8b61b3eacb966dd9cd782fa03fb9643647e257a6c",
        "spectral_rank_one_odd_audit.json": "3c956ae78b189783dba84ca8109ce67d5e0f3718d0e7308eeaf5f606faa8080a",
        "spectral_rank_one_extension_audit.py": "4ffc01e63a606f39f67be03042dd9b827c9a6511937f0832281164bcb9f99bb3",
        "spectral_rank_one_general_audit.py": "e41903a4a5fb77a76fe769f75ea51fa9ab874253b727faa41fe563df90756fe7",
        "spectral_deletion_resume_record/217c04ff242bbe3fe8c6dee24d64f12f20deaa4ec642e8f3b1ff56a9fea792c5.json": "9a89fcb62908d75c89925ecb39db94847ba508936cdbab4ef19b8e8ee7f5a6ba",
    }
    raw = {}

    def bind(name, expected_digest):
        if name not in raw:
            raw[name] = (work / name).read_bytes()
        digest = sha256(raw[name]).hexdigest()
        require(digest == expected_digest, "raw-byte hash: " + name)
        result["input_sha256"][name] = digest
        return json.loads(raw[name]) if name.endswith(".json") else None

    data = {name: bind(name, digest) for name, digest in expected.items()}
    source = data["spectral_general_enum.json"]
    summary = data["spectral_exclusion_summary_tail.json"]
    summary_audit = data["spectral_exclusion_summary_tail_audit.json"]
    producer = data["local_graph_zero_low_verify.json"]
    odd = data["spectral_rank_one_odd.json"]
    old_audit = data["spectral_rank_one_odd_audit.json"]
    for name, digest in odd["input_sha256"].items():
        data[name] = bind(name, digest)
    require(odd["input_sha256"] == old_audit["input_sha256"], "odd input provenance")
    for name, digest in old_audit["artifact_sha256"].items():
        bind(name, digest)
    for name, digest in producer["input_sha256"].items():
        bind(name, digest)
    result["audit_program_sha256"] = sha256(Path(__file__).read_bytes()).hexdigest()
    result["completed_check"].append("all producer, source, certificate and audit byte bindings")

    require(source["complete"] and source["polynomial_count"] == len(source["polynomial"]) == 1718,
            "complete 1718-polynomial source")
    require(summary["summary_complete"] and summary["source_enumeration_complete"]
            and summary["source_full_spectrum_coverage"] and summary_audit["audit_complete"],
            "complete source summary and existing summary audit")
    require(summary["source_sha256"] == summary_audit["source_sha256"]
            == expected["spectral_general_enum.json"], "summary source identity")
    require(summary_audit["artifact_sha256"]["spectral_exclusion_summary_tail.json"]
            == expected["spectral_exclusion_summary_tail.json"], "summary audit binding")
    meta = {entry["source_id"]: entry for entry in summary["candidate"]}
    require(len(summary["candidate"]) == len(meta) == summary["source_count"] == 1718
            and sorted(meta) == list(range(1, 1719)), "full unique metadata coverage")
    matches = []
    for source_id, polynomial in enumerate(source["polynomial"], 1):
        coefficient = polynomial["coefficient"]
        require(all(type(c) is int for c in coefficient), "integer polynomial coefficients")
        key = sha256(json.dumps(coefficient, separators=(",", ":")).encode()).hexdigest()
        require(coefficient == meta[source_id]["F_coefficient_descending"]
                and key == meta[source_id]["spectrum_key"], "source and metadata identity")
        if integer_remainder(coefficient) == (0, 0):
            matches.append(source_id)
        result["scanned_source_count"] = source_id
    require(matches == [86] == producer["matched_source_id"], "unique independently scanned match")
    require(producer["factor_scan_complete"] and producer["source_count"] == 1718,
            "producer complete scan")
    result["matched_source_id"] = matches
    result["factor_scan_complete"] = True
    result["completed_check"].append("integer recurrence scan of all 1718 source polynomials")

    table = []
    for delta in range(11):
        m_d = 10 - delta
        m_dz = 10 * 26 - 2 * m_d
        m_z = 730 - m_d - m_dz
        trace_d = 10 * 4
        trace_z = 48 * Q(19, 4)
        square_d = 10 * 4 ** 2 + 2 * m_d * (-2) ** 2
        square_z = (48 * Q(19, 4) ** 2 + 2 * m_z * Q(-5, 4) ** 2
                    + 2 * (48 * 47 // 2 - m_z) * Q(3, 4) ** 2)
        cross = 10 * 48
        a = square_d - Q(trace_d ** 2, 16)
        b = cross - Q(trace_d * trace_z, 16)
        c = square_z - Q(trace_z ** 2, 16)
        require((a, b, c) == (140 - 8 * delta, -90, 63 - 2 * delta),
                "independently reconstructed centered Gram")
        norm = a + 2 * b + c
        determinant = a * c - b * b
        require(norm.denominator == determinant.denominator == 1, "integer scalar table")
        table.append({"delta": delta, "sum_centered_squared_norm": int(norm),
                      "centered_determinant": int(determinant)})
    require(table == producer["framework_scalar_table"], "producer scalar table")
    require([row["delta"] for row in table if row["sum_centered_squared_norm"] >= 0
             and row["centered_determinant"] >= 0] == [0], "only delta zero")
    # det((x+5)I-K) and then x=2t+11, computed from K's entries.
    frame_trace = 11 + 16
    frame_determinant = 11 * 16 - (-2) ** 2
    seidel = [1, 10 - frame_trace, 25 - 5 * frame_trace + frame_determinant]
    transformed = [4, 44 + 2 * seidel[1], 121 + 11 * seidel[1] + seidel[2]]
    require(seidel == [1, -17, 62] == producer["forced_seidel_factor_descending"], "core Seidel factor")
    require(transformed == [4, 10, -4] and [c // 2 for c in transformed]
            == producer["forced_normalized_primitive_factor_descending"], "normalized primitive factor")
    result["framework_scalar_table"] = table
    result["framework_scalar_audit_complete"] = True
    result["completed_check"].append("centered framework table rebuilt from Gram entries")

    saved_list = [entry for entry in odd["candidate"] if entry["source_id"] == 86]
    old_list = [entry for entry in old_audit["candidate"] if entry["source_id"] == 86]
    require(len(saved_list) == len(old_list) == 1, "unique archived source 86")
    saved, old = saved_list[0], old_list[0]
    require(odd["assessment_complete"] and odd["interrupted_source_id"] is None
            and odd["selected_count"] == odd["completed_count"] == len(odd["candidate"])
            and old_audit["audit_complete"], "complete inherited odd assessment")
    require(saved["excluded"] and old["excluded"] and 86 in odd["excluded_source_id"]
            and 86 in old_audit["excluded_source_id"], "86 already excluded")
    require(meta[86]["status"] == "excluded" and meta[86]["exclusion_method"] == ["rank_one_odd"],
            "summary exclusion method")
    record_name = saved["record_file"]
    record_digest = expected[record_name]
    require(record_digest == saved["record_sha256"] == old["record_sha256"]
            == odd["input_record_sha256"][record_name] == old_audit["input_record_sha256"][record_name]
            == meta[86]["ordinary_record_sha256"], "ordinary record multiway hash binding")
    require(record_name == old["record_file"] == meta[86]["ordinary_record_file"], "ordinary record path")
    manifest = data["spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594.json"]
    frozen = data["spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594-audit.json"]
    require(frozen["complete"] and frozen["source_sha256"] == manifest["source_sha256"]
            == expected["spectral_general_enum.json"], "original record source binding")
    require(frozen["manifest_sha256"] == result["input_sha256"][
        "spectral_deletion_resume_checkpoint/source-6dbe5caf043b-594.json"], "original manifest binding")
    key = meta[86]["spectrum_key"]
    original_meta = [entry for entry in manifest["candidate"] if entry["spectrum_key"] == key]
    original_audit = [entry for entry in frozen["candidate"] if entry["spectrum_key"] == key]
    require(len(original_meta) == len(original_audit) == 1, "original unique metadata")
    require(original_meta[0]["complete"] and original_meta[0]["source_id"] == [86]
            and original_meta[0]["record_file"] == record_name
            and original_meta[0]["configuration_status"] == "rationally feasible", "original ordinary metadata")
    require(original_audit[0]["source_id"] == [86] and original_audit[0]["record_sha256"] == record_digest
            and original_audit[0]["status"] == "rationally feasible", "original ordinary audit metadata")
    record = data[record_name]
    require(record["complete"] and record["configuration"]["status"] == "rationally feasible"
            and record["F_coefficient"] == source["polynomial"][85]["coefficient"]
            and record["spectrum_key"] == key, "ordinary deck completeness and identity")

    from spectral_rank_one_extension_audit import rebuild_profile
    from spectral_rank_one_general_audit import audit_candidate

    profile = rebuild_profile(source, [86])[86]
    audited = audit_candidate(saved, record, profile)
    require(audited == old, "independent reconstruction agrees with the full archived source 86 audit")
    require(audited["deletion_deck_size"] == audited["reconstructed_diagonal_count"] == 96
            and audited["joint_branch_count"] == audited["verified_farkas_count"] == 4
            and audited["verified_farkas_column_count"] == 85
            and audited["verified_rational_witness_count"] == 0 and audited["excluded"],
            "complete 96-diagonal, four-branch, 85-column exclusion")
    require(producer["all_matches_previously_excluded"] and producer["remaining_matched_source_id"] == [],
            "producer conditional conclusion")
    result["source_86_audit"] = audited
    result["source_86_original_metadata"] = {
        "source_id": 86, "spectrum_key": key, "record_file": record_name,
        "record_sha256": record_digest, "ordinary_status": "rationally feasible",
        "existing_global_exclusion_method": "rank_one_odd",
    }
    result["completed_check"].append("source 86 minimal polynomial, all diagonals, square classes and Farkas branches")
    result["conditional_a0_branch_closed"] = True
    result["audit_complete"] = True


def main():
    result = {
        "scope": "Independent closure audit of the conditional 730-edge a=0 geometric branch only",
        "audit_complete": False, "conditional_a0_branch_closed": False,
        "new_global_spectrum_exclusion": [], "input_sha256": {}, "completed_check": [],
        "scanned_source_count": 0, "factor_scan_complete": False,
        "framework_scalar_audit_complete": False,
        "scan_method": "Integer Horner recurrence in Q[t]/(2t^2+5t-2), stored with power-of-two denominator",
        "uses_producer_code_sage_or_lp_solver": False,
        "reused_standard_library_auditor": [
            "spectral_rank_one_extension_audit.rebuild_profile",
            "spectral_rank_one_general_audit.audit_candidate",
        ],
        "single_process": True, "single_thread": True,
        "budget_cpu_seconds": BUDGET_CPU_SECONDS,
        "limitation": "The geometric reduction is proved separately. This audit does not re-enumerate spectra or deletion decks, search graphs, infer a 730-edge base, or address a=1,2,3. Only source 86's inherited exclusion is arithmetically reconstructed.",
    }
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, BUDGET_CPU_SECONDS - (time.process_time() - STARTED_CPU)))
    try:
        audit(result)
    except TimeoutError as error:
        result["partial_reason"] = str(error)
    except Exception as error:
        result["error"] = type(error).__name__ + ": " + str(error)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    result["elapsed_cpu_seconds"] = time.process_time() - STARTED_CPU
    from pathlib import Path
    import json
    output = Path(__file__).with_suffix(".json")
    with output.open("x") as stream:
        stream.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in [
        "audit_complete", "conditional_a0_branch_closed", "scanned_source_count", "elapsed_cpu_seconds"
    ]}, indent=2))
    if "error" in result:
        print(result["error"])


if __name__ == "__main__":
    main()
