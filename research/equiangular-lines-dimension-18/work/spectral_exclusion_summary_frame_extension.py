"""Freeze/replay the B21 full-parent projection-frame extension union.

The B20 summary audit must be frozen before the initial run. This program
checks frozen identities, audited leaf coverage and sets, without mathematics.
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import resource

from spectral_exclusion_summary_next import Input, indexed, key, sha, unique


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_frame_extension"
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
BASE_PREFIX = "spectral_exclusion_summary_frame"
BASE, BASE_AUDIT, BASE_INPUT = [BASE_PREFIX + suffix for suffix in [".json", "_audit.json", "_input.json"]]
BASE_SHA = "ac1d20ec8784e6220cad33cc4db35dd74a6650c7c4020592eba8d86ded88906a"
BASE_INPUT_SHA = "f72c6dac2e9ed314c8c349ff71a55e33cadf5771532f310deced9a276d524d31"
EVIDENCE_PREFIX = "spectral_number_field_projection_frame_extension"
EVIDENCE, EVIDENCE_AUDIT = EVIDENCE_PREFIX + ".json", EVIDENCE_PREFIX + "_audit.json"
FIELD = "spectral_number_field_squareclass_extension.json"
FIELD_AUDIT = "spectral_number_field_squareclass_extension_audit.json"
METHOD = "number_field_projection_frame_extension"
TOP_INPUT = [SOURCE, BASE, BASE_AUDIT, BASE_INPUT, FIELD, FIELD_AUDIT, EVIDENCE, EVIDENCE_AUDIT]


def by_id(rows):
    result = {row["source_id"]: row for row in rows}
    assert len(result) == len(rows), "Repeated source ID"
    return result


def load_baseline(inputs, baseline_audit_sha256):
    assert len(baseline_audit_sha256) == 64 and all(c in "0123456789abcdef" for c in baseline_audit_sha256)
    inputs.check(SOURCE, SOURCE_SHA)
    inputs.check(BASE, BASE_SHA)
    inputs.check(BASE_INPUT, BASE_INPUT_SHA)
    inputs.check(BASE_AUDIT, baseline_audit_sha256)
    snapshot = inputs.json(BASE_INPUT)
    if inputs.snapshot is None:
        for name, entry in snapshot["embedded_utf8_file"].items():
            raw = entry["content"].encode()
            assert sha(raw) == entry["sha256"]
            inputs.cache[name] = raw
            inputs.checked_sha256[name] = entry["sha256"]
    source, base, audit = inputs.json(SOURCE), inputs.json(BASE), inputs.json(BASE_AUDIT)
    assert source["complete"] is True
    assert audit["audit_complete"] is True and audit["freeze_recommended"] is True
    old_files = dict(audit["previous_thirty_six_file_sha256"])
    assert len(old_files) == 36
    old_files.update(audit["artifact_sha256"])
    old_files[BASE_AUDIT] = baseline_audit_sha256
    old_files[BASE_PREFIX + "_audit.py"] = audit["audit_script_sha256"]
    assert len(old_files) == 42
    inputs.check_map(old_files)
    assert base["input_sha256"] == snapshot["input_sha256"]
    assert len(snapshot["input_sha256"]) == base["checked_input_file_count"] == 2057
    for name, entry in snapshot["embedded_utf8_file"].items():
        assert sha(entry["content"].encode()) == entry["sha256"] == snapshot["input_sha256"][name]
        inputs.check(name, entry["sha256"])
    inputs.check_map(snapshot["input_sha256"])
    assert set(snapshot["external_file"]) == set(snapshot["input_sha256"]) - set(snapshot["embedded_utf8_file"])
    assert base["summary_complete"] is True and base["source_enumeration_complete"] is True
    assert base["source_sha256"] == audit["source_sha256"] == SOURCE_SHA
    coefficient = {i: row["coefficient"] for i, row in enumerate(source["polynomial"], 1)}
    all_id = set(coefficient)
    assert len(all_id) == source["polynomial_count"] == 1718
    keys = {i: key(values) for i, values in coefficient.items()}
    unique(list(keys.values()))
    rows = indexed(base["candidate"], keys)
    assert set(rows) == all_id
    for i, row in rows.items():
        assert row["F_coefficient_descending"] == coefficient[i]
    excluded, remaining = unique(base["excluded_source_id"]), unique(base["remaining_source_id"])
    assert len(excluded) == base["unconditional_excluded_count"] == audit["unconditional_excluded_count"] == 1640
    assert len(remaining) == base["remaining_count"] == audit["remaining_count"] == 78
    assert excluded | remaining == all_id and not excluded & remaining
    methods = {name: unique(ids) for name, ids in base["method_source_id"].items()}
    assert set.union(*methods.values()) == excluded and sum(map(len, methods.values())) == len(excluded)
    for i, row in rows.items():
        assert row["remain"] == (i in remaining)
        assert set(row["exclusion_method"]) == {name for name, ids in methods.items() if i in ids}
    simple = {i for i, row in rows.items() if row["simple_integer_classification"] == "has-simple-integer-root"}
    no_simple = {i for i, row in rows.items() if row["simple_integer_classification"] == "no-simple-integer-root"}
    assert len(simple) == 289 and len(no_simple) == 353 and not simple & no_simple
    assert remaining <= simple | no_simple
    assert len(remaining & simple) == base["remaining_simple_integer_count"] == 59
    assert len(remaining & no_simple) == base["remaining_no_simple_integer_count"] == 19
    high_only = unique(base["profile_high_degree_only_source_id"])
    assert len(high_only) == 258
    assert len(high_only & remaining) == base["remaining_high_degree_only_count"] == 2
    assert len((no_simple & remaining) - high_only) == base["remaining_no_simple_integer_with_simple_quadratic_count"] == 17
    assert base["ordinary_pending_count"] == 0
    assert base["admissible_deletion_complete"] is True and base["deletion_complete"] is False
    return {"base": base, "audit": audit, "snapshot": snapshot, "old_file_sha256": old_files,
            "coefficient": coefficient, "keys": keys, "all_id": all_id, "rows": rows,
            "excluded": excluded, "remaining": remaining, "methods": methods,
            "simple": simple, "no_simple": no_simple, "high_only": high_only}


def ordinary_identity(inputs, baseline, i, filename, digest):
    row = baseline["rows"][i]
    assert filename == row["ordinary_record_file"] and digest == row["ordinary_record_sha256"]
    assert Path(filename).stem == baseline["keys"][i]
    inputs.check(filename, digest)
    ordinary = inputs.json(filename)
    assert ordinary["complete"] is True and ordinary["F_coefficient"] == baseline["coefficient"][i]
    assert len(ordinary["deck"]) == ordinary["deck_size"]
    return ordinary


def check_extension(inputs, baseline):
    data, audit = inputs.json(EVIDENCE), inputs.json(EVIDENCE_AUDIT)
    field, field_audit = inputs.json(FIELD), inputs.json(FIELD_AUDIT)
    assert field["assessment_complete"] is True and field_audit["audit_complete"] is True
    assert audit["audit_complete"] is True and audit["failure"] is None
    for flag in ["audited_assessment_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"]:
        assert audit[flag] is True
    assert data["assessment_complete"] is True
    assert data["active_source_id"] is None and data["active_leaf_identity"] is None and audit["active_source_id"] is None
    for flag in ["uses_parent_union_as_lp_domain", "combines_alternative_leaves", "support_moment_intervals_added_to_lp"]:
        assert data[flag] is False
    inputs.check(EVIDENCE_PREFIX + ".py", data["producer_sha256"])
    inputs.check(EVIDENCE_PREFIX + "_audit.py", audit["auditor_sha256"])
    inputs.check("upper_spectrum.py", data["phase_one_solver_sha256"])
    assert audit["expected_producer_sha256"] == data["producer_sha256"]
    assert audit["expected_output_sha256"] == sha(inputs.read(EVIDENCE))
    inputs.check_map(data["input_sha256"])
    inputs.check_map(audit["verified_input_sha256"])
    assert audit["verified_input_sha256"] == {**data["input_sha256"],
            EVIDENCE_PREFIX + ".py": data["producer_sha256"], EVIDENCE: audit["expected_output_sha256"]}
    selected, completed, pending = [unique(data[name + "_source_id"]) for name in ["selected", "completed", "pending"]]
    assert selected == unique(audit["selected_source_id"]) == unique(field["retained_source_id"])
    assert selected == unique(baseline["base"]["family_coverage"]["number_field_squareclass_extension"]["retained_source_id"])
    assert completed == unique(audit["completed_source_id"]) == selected and not pending
    assert audit["pending_source_id"] == audit["producer_pending_source_id"] == []
    incoming_order = [row["source_id"] for row in field["candidate"] if not row["excluded"]]
    assert data["completed_source_id"] == audit["completed_source_id"] == audit["producer_completed_source_id"] == audit["selected_input_order_source_id"] == incoming_order
    metadata, verified = by_id(data["candidate"]), by_id(audit["candidate"])
    prior_rows, prior_checked = by_id(field["candidate"]), by_id(field_audit["candidate"])
    assert set(metadata) == set(verified) == selected and len(selected) == audit["completed_parent_count"] == 37
    excluded, retained = unique(data["excluded_source_id"]), unique(data["retained_source_id"])
    assert excluded == unique(audit["excluded_source_id"]) and retained == unique(audit["retained_source_id"])
    assert excluded | retained == selected and not excluded & retained
    assert len(excluded) == 30 and retained == {93, 120, 146, 164, 235, 280, 408}
    leaf_count = farkas = primal = old_union_count = old_weighted_count = new_union_count = new_weighted_count = frame_rows = 0
    for i in incoming_order:
        row, checked, prior, old_checked = metadata[i], verified[i], prior_rows[i], prior_checked[i]
        assert row["complete"] is True and checked["audit_complete"] is True
        assert prior["complete"] is True and old_checked["audit_complete"] is True and prior["excluded"] is False
        assert checked["complete_feasible_class_coverage_verified"] is True
        ordinary_identity(inputs, baseline, i, row["ordinary_record_file"], row["ordinary_record_sha256"])
        for name in ["ordinary_record_file", "ordinary_record_sha256", "old_norm_record_file", "old_norm_record_sha256",
                     "minimal_polynomial_descending", "factor_polynomial_descending", "factor_degree"]:
            assert row[name] == prior[name]
        for name in ["minimal_polynomial_descending", "factor_polynomial_descending", "factor_degree"]:
            assert row[name] == checked[name]
        base_row = baseline["rows"][i]
        assert row["old_norm_record_file"] == base_row["resultant_extension_record_file"]
        assert row["old_norm_record_sha256"] == base_row["resultant_extension_record_sha256"]
        inputs.check(row["old_norm_record_file"], row["old_norm_record_sha256"])
        wrapper = inputs.json(row["old_norm_record_file"])
        assert wrapper["complete"] is True and wrapper["source_id"] == i
        inputs.check_map(wrapper["input_sha256"])
        norm = wrapper["candidate"]
        assert norm["complete"] is True and norm["source_id"] == i and norm["excluded"] is False
        assert norm["ordinary_record_file"] == row["ordinary_record_file"]
        assert norm["ordinary_record_sha256"] == row["ordinary_record_sha256"]
        assert norm["minimal_polynomial_descending"] == row["minimal_polynomial_descending"]
        expected = []
        assert len(prior["branch"]) == len(old_checked["branch"])
        for old_branch, old_branch_checked in zip(prior["branch"], old_checked["branch"]):
            j = old_branch["norm_joint_class_index"]
            old_joint = norm["joint_class"][j]
            assert j in norm["rationally_feasible_joint_class_index"]
            assert old_branch["old_allowed_deletion_index"] == old_joint["allowed_deletion_index"]
            k = old_joint["inherited_branch_index"]
            inherited = norm["inherited_branch"][k]
            identity = {"inherited_branch_index": k, "support_case_index": inherited["support_case_index"],
                        "family": inherited["family"], "source_file": inherited["source_file"],
                        "source_sha256": inherited["source_sha256"], "projection_joint_class_index": inherited["joint_class_index"]}
            assert old_branch["inherited_projection_identity"] == old_branch_checked["inherited_projection_identity"] == identity
            assert old_branch_checked["full_projection_source_and_support_case_binding_verified"] is True
            assert old_branch_checked["complete_class_coverage_verified"] is True
            assert len(old_branch["subbranch"]) == len(old_branch_checked["subbranch"])
            for sub, sub_checked in zip(old_branch["subbranch"], old_branch_checked["subbranch"]):
                assert sub["allowed_deletion_index"] == sub_checked["allowed_deletion_index"]
                assert sub["configuration"]["status"] == sub_checked["status"]
                if sub["configuration"]["status"] == "rationally feasible":
                    block = old_branch["permitted_class_block"][sub["number_field_class_index"]]
                    expected.append({"norm_joint_class_index": j, "number_field_class_index": sub["number_field_class_index"],
                                     "inherited_projection_identity": identity, "allowed_deletion_index": sub["allowed_deletion_index"],
                                     "representative_deletion_index": block["representative_deletion_index"]})
        assert expected and len(row["branch"]) == len(checked["branch"]) == len(expected)
        before, after, parent_primal = set(), set(), 0
        for branch, branch_checked, incoming in zip(row["branch"], checked["branch"], expected):
            for name, value in incoming.items():
                assert branch[name] == branch_checked[name] == value
            for flag in ["full_projection_source_and_support_case_binding_verified", "square_root_source_and_square_identity_verified",
                         "trace_form_and_inverse_verified", "all_frame_outer_products_and_target_verified", "first_three_ordinary_rows_universal_verified"]:
                assert branch_checked[flag] is True
            allowed = unique(branch["allowed_deletion_index"])
            assert set(map(int, branch["beta_ascending"])) == allowed
            assert len(branch["frame_column_by_allowed_index"]) == len(allowed)
            assert len(branch["frame_target"]) == len(branch["frame_upper_triangle_coordinate"]) == branch_checked["full_frame_row_count"]
            status = branch["configuration"]["status"]
            assert status == branch_checked["configuration"]["status"] and status in {"infeasible", "rationally feasible"}
            before.update(allowed)
            old_weighted_count += len(allowed)
            frame_rows += branch_checked["full_frame_row_count"]
            if status == "rationally feasible":
                parent_primal += 1
                primal += 1
                after.update(allowed)
                new_weighted_count += len(allowed)
            else:
                farkas += 1
            leaf_count += 1
        assert row["before_frame_union_deletion_index"] == checked["before_frame_union_deletion_index"] == prior["retained_union_deletion_index"] == sorted(before)
        assert row["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == sorted(after)
        assert row["excluded"] == checked["excluded"] == (parent_primal == 0) == (i in excluded)
        old_union_count += len(before)
        new_union_count += len(after)
    assert leaf_count == data["completed_frame_leaf_count"] == audit["field_branch_count"] == audit["frozen_feasible_field_leaf_count"] == 44
    assert old_union_count == data["completed_input_union_type_count"] == audit["allowed_type_union_count"] == audit["frozen_input_union_type_count"] == 631
    assert old_weighted_count == data["completed_input_leaf_weighted_type_count"] == audit["allowed_type_count_with_branch_multiplicity"] == audit["frozen_input_leaf_weighted_type_count"] == 710
    assert new_union_count == data["retained_union_type_count"] == audit["retained_union_type_count"] == 81
    assert new_weighted_count == data["retained_leaf_weighted_type_count"] == audit["retained_leaf_weighted_type_count"] == 86
    assert farkas == data["farkas_certificate_count"] == audit["farkas_certificate_count"] == 36
    assert primal == data["rational_witness_count"] == audit["rational_witness_count"] == 8
    assert frame_rows == audit["frame_row_count"] == 361
    return {"data": data, "audit": audit, "selected": selected, "completed": completed, "pending": pending,
            "excluded": excluded, "retained": retained, "metadata": metadata, "verified": verified,
            "coverage": {"parent_count": 37, "field_leaf_count": leaf_count, "frame_row_count": frame_rows,
                         "before_frame_union_type_count": old_union_count, "before_frame_leaf_weighted_type_count": old_weighted_count,
                         "retained_union_type_count": new_union_count, "retained_leaf_weighted_type_count": new_weighted_count,
                         "farkas_certificate_count": farkas, "rational_witness_count": primal,
                         "positive_square_certificate_count": audit["positive_square_certificate_count"],
                         "fractional_rational_witness_count": audit["fractional_rational_witness_count"]}}


def combine(baseline, family, baseline_audit_sha256):
    raw = family["excluded"]
    prior_overlap = raw & baseline["excluded"]
    selected_prior_overlap = family["selected"] & baseline["excluded"]
    assert prior_overlap == {89, 200, 211, 295, 471, 625}
    assert selected_prior_overlap == prior_overlap | {93, 408}
    added = raw - baseline["excluded"]
    assigned = baseline["excluded"] | raw
    remaining = baseline["all_id"] - assigned
    assert len(added) == 24 and len(assigned) == 1664 and len(remaining) == 54
    assert len(remaining & baseline["simple"]) == 40 and len(remaining & baseline["no_simple"]) == 14
    assert len(remaining & baseline["high_only"]) == 2
    assert len((remaining & baseline["no_simple"]) - baseline["high_only"]) == 12
    methods = {name: set(ids) for name, ids in baseline["methods"].items()}
    assert METHOD not in methods
    methods[METHOD] = added
    assert set.union(*methods.values()) == assigned and sum(map(len, methods.values())) == len(assigned)
    candidate = []
    for i in sorted(baseline["all_id"]):
        row = dict(baseline["rows"][i])
        row["previous_summary_file"] = BASE
        row["previous_summary_status"] = row["status"]
        row["previous_new_parent_exclusion_evidence"] = row.get("new_parent_exclusion_evidence", [])
        row["exclusion_method"] = [name for name, ids in methods.items() if i in ids]
        row["new_parent_exclusion_evidence"] = [METHOD] if i in raw else []
        row["new_evidence_repeats_baseline_exclusion"] = i in prior_overlap
        row["status"] = "excluded" if i in assigned else "ordinary-feasible"
        row["remain"] = i in remaining
        row[METHOD + "_status"] = "excluded" if i in raw else "retained" if i in family["completed"] else "outside-selected-scope"
        row[METHOD + "_parent_complete"] = i in family["completed"]
        row[METHOD + "_parent_independently_audited"] = i in family["verified"]
        if i in family["completed"]:
            row[METHOD + "_source_file"] = EVIDENCE
            row[METHOD + "_retained_union_deletion_index"] = family["metadata"][i]["retained_union_deletion_index"]
        candidate.append(row)
    return {"format_version": 1, "frozen_batch": "B21", "summary_complete": True,
            "source_file": SOURCE, "source_sha256": SOURCE_SHA, "source_enumeration_complete": True, "source_count": 1718,
            "baseline_summary_file": BASE, "baseline_summary_sha256": BASE_SHA,
            "baseline_audit_file": BASE_AUDIT, "baseline_audit_sha256": baseline_audit_sha256,
            "previous_forty_two_summary_files_unchanged": True,
            "baseline_excluded_count": 1640, "baseline_remaining_count": 78,
            "new_method_priority_order": [METHOD], "new_excluded_source_id": sorted(added), "new_excluded_count": 24,
            "raw_new_evidence_source_id": {METHOD: sorted(raw)}, "new_method_source_id": {METHOD: sorted(added)},
            "new_evidence_raw_exclusion_count": len(raw), "new_evidence_union_count": len(raw),
            "new_evidence_duplicate_count": 0, "new_evidence_overlap_source_id": {},
            "new_evidence_already_excluded_source_id": sorted(prior_overlap), "new_evidence_already_excluded_count": len(prior_overlap),
            "selected_evidence_already_excluded_source_id": sorted(selected_prior_overlap),
            "selected_evidence_already_excluded_count": len(selected_prior_overlap),
            "deduplication_rule": "Thirty distinct raw parent exclusions minus six previously excluded parents gives twenty-four new parents",
            "exclusion_method_count": {name: len(ids) for name, ids in methods.items()},
            "method_source_id": {name: sorted(ids) for name, ids in methods.items()},
            "unconditional_excluded_count": 1664, "remaining_count": 54,
            "remaining_ordinary_feasible_count": 54, "ordinary_pending_count": 0,
            "ordinary_completed_count": 1214, "ordinary_excluded_count": 572, "ordinary_rationally_feasible_count": 642,
            "deletion_complete": False, "admissible_deletion_complete": True,
            "simple_integer_classification_domain_count": 642, "simple_integer_spectrum_count": 289, "no_simple_integer_spectrum_count": 353,
            "remaining_simple_integer_count": 40, "remaining_no_simple_integer_count": 14,
            "profile_high_degree_only_source_id": sorted(baseline["high_only"]),
            "remaining_high_degree_only_count": 2, "remaining_no_simple_integer_with_simple_quadratic_count": 12,
            "inherited_simple_integer_classification_recomputed": False, "conditional_geometric_cases_counted_as_new_spectra": False,
            "lp_or_old_mathematical_verification_rerun": False, "matrix_existence_status": "unsolved",
            "status_count": dict(sorted(Counter(row["status"] for row in candidate).items())),
            "excluded_source_id": sorted(assigned), "remaining_source_id": sorted(remaining), "candidate": candidate}


def assess(inputs, final_evidence, baseline_audit_sha256):
    required = {EVIDENCE_PREFIX + suffix for suffix in [".py", ".json", ".md", "_audit.py", "_audit.json", "_audit.md",
                                                       "_theory_audit.md", "_run.log", "_time.txt", "_audit_run.log", "_audit_time.txt"]}
    assert set(final_evidence) == required
    baseline = load_baseline(inputs, baseline_audit_sha256)
    inputs.check_map(final_evidence)
    family = check_extension(inputs, baseline)
    result = combine(baseline, family, baseline_audit_sha256)
    result.update({"scope": "B21 fixed union: B20 plus the one frozen and independently audited mixed-factor number-field projection-frame extension",
                   "fixed_new_evidence_file_sha256": dict(sorted(final_evidence.items())),
                   "family_coverage": {METHOD: {"source_file": EVIDENCE, "audit_file": EVIDENCE_AUDIT,
                       "selected_source_id": sorted(family["selected"]), "completed_source_id": sorted(family["completed"]),
                       "pending_source_id": sorted(family["pending"]), "excluded_source_id": sorted(family["excluded"]),
                       "retained_source_id": sorted(family["retained"]), "assessment_complete": True, "independent_audit_complete": True,
                       "producer_independent_audit_complete_at_write": family["data"]["independent_audit_complete"], **family["coverage"]}},
                   "whole_parent_completion_gate": "Every incoming feasible field leaf of a parent must be separately verified by the exact frozen independent audit",
                   "excluded_from_union_scope": ["conditional K3 geometry", "source69 single-row branch exclusions without a whole-parent exclusion", "later quadratic or frame extension batches"],
                   "limitation": "Surviving rational counts and projected frames do not establish integer multiplicities, compatible signs or Seidel matrices."})
    return result, baseline["snapshot"]


def markdown(result):
    methods = "\n".join(f"| `{name}` | {count} |" for name, count in result["exclusion_method_count"].items())
    hashes = "\n".join(f"| `{name}` | `{result['input_sha256'][name]}` |" for name in TOP_INPUT)
    coverage = result["family_coverage"][METHOD]
    return f"""# 混合数域投影帧扩展的冻结谱排除联合

## 结果

本记录固定 **B21** 的完整 1718 谱源，继承 B20 的 **1640** 项排除。新增一组完整且独立审计的父谱证据，去重后新增 **24** 项，共排除 **1664** 谱，剩余 **54 = 40 含简单整数根 + 14 无简单整数根** 谱。全部存留谱仍有普通有理删除见证；普通删除待办为 0。

| 排除方法 | 唯一归属谱数 |
| --- | ---: |
{methods}

完整逐谱系数键、当前状态、本批全部证据及历史状态见 [{PREFIX}.json]({PREFIX}.json)。历史七批共四十二份 summary 文件保持原字节；普通有理谱的 289/353 简单整数根分类沿已审来源继承，没有重算。

## 去重

[混合数域投影帧扩展](spectral_number_field_projection_frame_extension.md) 的固定范围是旧数域扩展的 **37** 个存留父谱，共 **44** 个完整可行数域叶。原始排除 **30** 父、保留 **7** 父。

其原始排除中，**89、200、211、295、471、625** 六父已经被 B20 支撑证据排除，因此本批新增为 **30−6=24**。37 个选定父谱中另有 **93、408** 已在 B20 被排除但通过本次帧条件；这两者也不能回到全局存留。选定范围的历史重叠八父与原始排除的历史重叠六父分别记录，全部原始证明保留。

本路七个存留为 source 93、120、146、164、235、280、408。扣除已经全局排除的 93、408，仅其中五个属于当前全局存留；其余全局存留来自本次范围之外。新方法唯一归属 24 父，与全部继承方法两两不交。

## 完整父谱证据

生产及独审完整覆盖 **{coverage['parent_count']}** 父、**{coverage['field_leaf_count']}** 个旧可行数域叶，输入删除类型的逐父并集为 **{coverage['before_frame_union_type_count']}**，按叶带重为 **{coverage['before_frame_leaf_weighted_type_count']}**。所有备选叶保持独立；从旧范数联合索引，经紧凑继承索引及支撑 case，核对原投影来源文件、SHA-256 和来源内联合编号，再核对完整有序删除列表。

[理论与结构审计](spectral_number_field_projection_frame_extension_theory_audit.md) 继承并核对完整投影帧必要性：使用整个最小多项式及真实一次的不可约谱因子，同一数域平方类内的坐标符号在所有嵌入下固定；参考类型无须出现。[独立数值审计](spectral_number_field_projection_frame_extension_audit.md) 验证 **{coverage['positive_square_certificate_count']}** 个非参考根证书、**{coverage['frame_row_count']}** 个完整帧行、**{coverage['farkas_certificate_count']}** 份 Farkas 证书及 **{coverage['rational_witness_count']}** 份有理见证，其中 **{coverage['fractional_rational_witness_count']}** 份含非整数计数。

全部父谱与叶均完成，无失败或待办；只有一父的全部旧可行叶均矛盾才计为父谱排除。新保留域明确记录为逐父并集 **{coverage['retained_union_type_count']}**、按叶带重 **{coverage['retained_leaf_weighted_type_count']}**，与输入域分开。source 146 保留两个叶，其余本路存留父各一叶。

生产 JSON 的 `independent_audit_complete=false` 保留写出时的状态；本汇总以随后冻结的独立审计 `audit_complete=true`、完整输入范围标记及逐父审计完成标记为依据。所有十一份最终生产、审计、证明和计时日志均固定哈希。此处继承已审数学，不重新计算根、迹形式、LP 或证书。

## 来源与重放

源编号为固定 1718 多项式列表的一基位置；谱键为完整原始降幂系数紧凑 JSON 字节的 SHA-256。输入快照继承 B20 的 2057 项已固定输入与普通生产嵌入字节，并绑定四十二份历史 summary 及本批十一份最终证据。默认重放读取冻结快照，不跟随后续生产状态。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/{PREFIX}.py
```

| 顶层输入 | SHA-256 |
| --- | --- |
{hashes}

## 语义

普通删除保持 `admissible_deletion_complete=true`、`deletion_complete=false`：1214 个同余适用谱完成，504 个同余排除谱没有删除 deck。无简单整数根的 14 个存留中，2 个仅有高次简单因子，12 个含简单二次因子。

条件 K3 几何和 source 69 的单条行分支排除没有关闭完整父谱，不增加本批全局排除数。`summary_complete` 只表示本次固定证据的完整联合及范围核对。

**矩阵存在性仍未解决。** 有理计数、支撑大小或投影帧的存留都不能替代整数重数、共同符号和 Seidel 矩阵实现。本汇总仅核对来源、身份、审计覆盖与集合。
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-input", action="store_true")
    parser.add_argument("--evidence-sha256-file", type=Path)
    parser.add_argument("--baseline-audit-sha256")
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (3, 3))
    snapshot_path = WORK / (PREFIX + "_input.json")
    if args.freeze_input:
        assert not snapshot_path.exists(), "Refusing replacement of a frozen B21 input"
        assert args.evidence_sha256_file is not None and args.baseline_audit_sha256 is not None
        final_evidence = json.loads(args.evidence_sha256_file.read_bytes())
        baseline_audit_sha256 = args.baseline_audit_sha256
        inputs = Input()
    else:
        inputs = Input(json.loads(snapshot_path.read_bytes()))
        final_evidence = inputs.snapshot["final_evidence_sha256"]
        baseline_audit_sha256 = inputs.snapshot["baseline_audit_sha256"]
    result, previous_snapshot = assess(inputs, final_evidence, baseline_audit_sha256)
    if args.freeze_input:
        snapshot = {"format_version": 1, "frozen_batch": "B21", "scope": "B20 baseline plus exactly one B21 full-parent projection-frame extension",
                    "baseline_audit_sha256": baseline_audit_sha256,
                    "final_evidence_sha256": dict(sorted(final_evidence.items())),
                    "new_method_priority_order": result["new_method_priority_order"],
                    "embedded_utf8_file": previous_snapshot["embedded_utf8_file"],
                    "input_sha256": dict(sorted(inputs.checked_sha256.items())),
                    "external_file": sorted(set(inputs.checked_sha256) - set(previous_snapshot["embedded_utf8_file"])),
                    "replay_rule": "Frozen ordinary embedded bytes take precedence; every external byte sequence retains its original hash"}
        snapshot_path.write_text(json.dumps(snapshot, indent=2) + "\n")
    else:
        assert inputs.checked_sha256 == inputs.snapshot["input_sha256"]
        assert result["new_method_priority_order"] == inputs.snapshot["new_method_priority_order"]
    result["input_snapshot_file"] = snapshot_path.name
    result["input_snapshot_sha256"] = sha(snapshot_path.read_bytes())
    result["summary_script_sha256"] = sha(Path(__file__).read_bytes())
    result["input_sha256"] = dict(sorted(inputs.checked_sha256.items()))
    result["checked_input_file_count"] = len(inputs.checked_sha256)
    (WORK / (PREFIX + ".json")).write_text(json.dumps(result, indent=2) + "\n")
    (WORK / (PREFIX + ".md")).write_text(markdown(result))
    usage = resource.getrusage(resource.RUSAGE_SELF)
    cpu = usage.ru_utime + usage.ru_stime
    assert cpu < 3
    print(json.dumps({"summary_complete": True, "new_excluded_count": 24, "excluded_count": 1664, "remaining_count": 54,
                      "remaining_simple_integer_count": 40, "remaining_no_simple_integer_count": 14,
                      "checked_input_file_count": result["checked_input_file_count"],
                      "cpu_seconds_including_import_before_output": cpu}, indent=2))


if __name__ == "__main__":
    main()
