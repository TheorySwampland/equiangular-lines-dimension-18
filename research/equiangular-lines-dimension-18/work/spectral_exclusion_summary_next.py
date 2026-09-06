"""Prepare/replay the next frozen exclusion union; no mathematical solves.

This file does not read moving production outputs until explicitly run.
Initial freeze requires the four final hashes from the producer/auditor freeze
notifications.  Default replay uses the next input bundle's embedded manifest
and audit.  The six previous summary artifacts are immutable dependencies.
"""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import time


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_next"
SOURCE = "spectral_general_enum.json"
MANIFEST = "spectral_deletion_resume.json"
DELETION_AUDIT = "spectral_deletion_resume_audit.json"
HIGHER = "spectral_higher_congruence.json"
OLD = "spectral_exclusion_summary.json"
OLD_AUDIT = "spectral_exclusion_summary_audit.json"
OLD_INPUT = "spectral_exclusion_summary_input.json"
EXTENSION = "spectral_rank_one_extension.json"
EXTENSION_AUDIT = "spectral_rank_one_extension_audit.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
OLD_SHA = "0514ff45b33deb99dac6ddc8cdcc825aef9edf223a4441d81900bbc8953a1d0a"
OLD_AUDIT_SHA = "25291e0051ab121b56e50d99c967ed13e9c0fc279902a426c6a98b06d69210ab"
TOP_INPUT = [SOURCE, MANIFEST, DELETION_AUDIT, HIGHER, OLD, OLD_AUDIT,
             OLD_INPUT, EXTENSION, EXTENSION_AUDIT]
METHOD = ["ordinary_deletion", "higher_congruence", "rank_one_general",
          "rank_one_odd", "rank_one_odd_parity", "rank_one_extension"]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def key(coefficient):
    return sha(json.dumps(coefficient, separators=(",", ":")).encode())


def unique(values):
    result = set(values)
    assert len(result) == len(values), "Duplicate identity"
    return result


class Input:
    def __init__(self, snapshot=None):
        self.snapshot = snapshot
        self.cache = {}
        self.checked_sha256 = {}

    def read(self, name):
        assert not Path(name).is_absolute() and ".." not in Path(name).parts
        if name not in self.cache:
            embedded = {} if self.snapshot is None else self.snapshot["embedded_utf8_file"]
            if name in embedded:
                raw = embedded[name]["content"].encode("utf-8")
                assert sha(raw) == embedded[name]["sha256"]
            else:
                raw = (WORK / name).read_bytes()
            digest = sha(raw)
            if self.snapshot is not None:
                assert digest == self.snapshot["input_sha256"][name], name
            self.cache[name] = raw
            self.checked_sha256[name] = digest
        return self.cache[name]

    def json(self, name):
        return json.loads(self.read(name))

    def check(self, name, digest):
        assert sha(self.read(name)) == digest, name

    def check_map(self, value):
        for name, digest in value.items():
            self.check(name, digest)


def indexed(rows, keys, list_id=False):
    result = {}
    for row in rows:
        ids = unique(row["source_id"]) if list_id else [row["source_id"]]
        for i in ids:
            assert i in keys and i not in result
            if "spectrum_key" in row:
                assert row["spectrum_key"] == keys[i]
            result[i] = row
    return result


def assess(inputs, freeze_hash):
    inputs.check(SOURCE, SOURCE_SHA)
    inputs.check(OLD, OLD_SHA)
    inputs.check(OLD_AUDIT, OLD_AUDIT_SHA)
    for name, digest in freeze_hash.items():
        inputs.check(name, digest)
    data = {name: inputs.json(name) for name in TOP_INPUT}
    source, manifest, audit, higher, old, old_audit, old_input, extension, extension_audit = [data[n] for n in TOP_INPUT]
    assert source["complete"] is True
    coefficients = {i: row["coefficient"] for i, row in enumerate(source["polynomial"], 1)}
    all_id = set(coefficients)
    assert len(all_id) == source["polynomial_count"] == 1718
    keys = {i: key(c) for i, c in coefficients.items()}
    unique(list(keys.values()))

    # Inherit the previous audited union without rerunning its mathematics or
    # confusing its embedded old production bytes with the new live filenames.
    assert old_audit["audit_complete"] is True and old_audit["freeze_recommended"] is True
    inputs.check_map(old_audit["artifact_sha256"])
    inputs.check("spectral_exclusion_summary_audit.py", old_audit["audit_script_sha256"])
    assert old["summary_complete"] is True and old["source_enumeration_complete"] is True
    assert old["source_sha256"] == old_audit["source_sha256"] == SOURCE_SHA
    assert old["unconditional_excluded_count"] == 1028 and old["remaining_count"] == 690
    assert old_input["input_sha256"] == old["input_sha256"]
    for name, entry in old_input["embedded_utf8_file"].items():
        assert sha(entry["content"].encode()) == entry["sha256"] == old_input["input_sha256"][name]
    for name in old_input["external_file"]:
        inputs.check(name, old_input["input_sha256"][name])
    old_rows = indexed(old["candidate"], keys)
    assert set(old_rows) == all_id
    for i, row in old_rows.items():
        assert row["F_coefficient_descending"] == coefficients[i]
    inherited = {method: unique(old["method_source_id"][method]) for method in METHOD[2:5]}
    assert [len(inherited[m]) for m in METHOD[2:5]] == [17, 11, 3]
    inherited_union = set.union(*inherited.values())
    assert len(inherited_union) == 31

    assert audit["complete"] is True
    for row in [manifest, audit]:
        assert row["source_sha256"] == SOURCE_SHA
        assert row["source_snapshot_complete"] is True
        assert row["source_full_spectrum_coverage"] is True
        assert row["admissible_full_spectrum_coverage"] is True
        assert row["congruence_evidence_file"] == HIGHER
        inputs.check(HIGHER, row["congruence_evidence_sha256"])
    inputs.check(MANIFEST, audit["manifest_sha256"])
    assert manifest["endpoint_conditional_fields_used"] is False
    assert manifest["input_candidate_count"] == manifest["input_unique_spectrum_count"] == 1718
    assert manifest["duplicate_input_count"] == 0
    assert higher["source_file"] == SOURCE and higher["source_sha256"] == SOURCE_SHA
    assert higher["source_enumeration_complete"] is True and higher["filter_complete"] is True
    congruence = unique(higher["excluded_source_id"])
    assert len(congruence) == 504
    assert congruence == unique(old["method_source_id"]["higher_congruence"])
    assert congruence == unique([row["source_id"] for row in higher["excluded"]])
    for row in higher["excluded"]:
        assert row["spectrum_key"] == keys[row["source_id"]]
    ordinary_excluded = unique(manifest["excluded_source_id"])
    ordinary_feasible = unique(manifest["rationally_feasible_source_id"])
    pending = unique(manifest["admissible_pending_source_id"])
    complete = ordinary_excluded | ordinary_feasible
    parts = [ordinary_excluded, ordinary_feasible, pending, congruence]
    assert set.union(*parts) == all_id and sum(map(len, parts)) == len(all_id)
    assert unique(manifest["unprocessed_source_id"]) == pending | congruence
    assert unique(manifest["admissible_source_id"]) == all_id - congruence
    assert len(complete) >= 1124
    assert manifest["completed_unique_count"] == manifest["admissible_completed_unique_count"] == audit["complete_record_count"] == audit["admissible_completed_count"] == len(complete)
    assert audit["excluded_count"] == len(ordinary_excluded)
    assert audit["rationally_feasible_count"] == len(ordinary_feasible)
    assert manifest["admissible_pending_unique_count"] == audit["admissible_pending_count"] == manifest["remaining_to_enumerate"] == audit["remaining_to_enumerate"] == len(pending)
    for row in [manifest, audit]:
        assert unique(row["congruence_excluded_source_id"]) == congruence
        assert unique(row["admissible_pending_source_id"]) == pending
        assert row["admissible_deletion_complete"] == (not pending)
        assert row["deletion_complete"] == (complete == all_id)
    assert manifest["all_input_spectra_processed"] == (complete == all_id)
    assert audit["combined_unconditional_excluded_count"] == len(ordinary_excluded | congruence)
    manifest_rows = indexed(manifest["candidate"], keys, True)
    audit_rows = indexed(audit["candidate"], keys, True)
    assert set(manifest_rows) == all_id and set(audit_rows) == complete
    for i, row in manifest_rows.items():
        assert row["congruence_admissible"] == (i not in congruence)
        assert row["pending_enumeration"] == (i in pending)
        assert row["complete"] == (i in complete)
        if i not in complete:
            continue
        checked = audit_rows[i]
        name = row["record_file"]
        assert Path(name).stem == keys[i]
        inputs.check(name, checked["record_sha256"])
        record = inputs.json(name)
        assert record["complete"] is True
        assert record["spectrum_key"] == keys[i] and record["F_coefficient"] == coefficients[i]
        status = "infeasible" if i in ordinary_excluded else "rationally feasible"
        assert row["configuration_status"] == checked["status"] == record["configuration"]["status"] == status
        assert row["deck_size"] == checked["deck_size"] == record["deck_size"] == len(record["deck"])
    old_complete = {i for i, row in old_rows.items() if row["ordinary_deletion_complete"]}
    assert len(old_complete) == 1124 and old_complete <= complete
    for i in old_complete:
        assert old_rows[i]["ordinary_record_file"] == manifest_rows[i]["record_file"]
        assert old_rows[i]["ordinary_record_sha256"] == audit_rows[i]["record_sha256"]

    # A globally interrupted extension remains incomplete.  Individual parent
    # exclusions are admitted only from the independent audit's complete rows.
    assert extension["assessment_complete"] is False
    assert extension_audit["audit_complete"] is True
    assert extension_audit["audited_assessment_complete"] is False
    assert extension["input_sha256"][SOURCE] == SOURCE_SHA
    inputs.check_map(extension["input_sha256"])
    inputs.check_map(extension["input_record_sha256"])
    inputs.check_map(extension_audit["artifact_sha256"])
    inputs.check_map(extension_audit["independent_selection_input_sha256"])
    assert extension_audit["artifact_sha256"][EXTENSION] == sha(inputs.read(EXTENSION))
    assert extension_audit["input_sha256"] == extension["input_sha256"]
    assert extension_audit["input_record_sha256"] == extension["input_record_sha256"]
    selected = unique(extension["selected_source_id"])
    unfinished = unique(extension["unprocessed_source_id"])
    deferred = unique(extension["deferred_odd_only_at_least_nine_distinct_source_id"])
    extension_rows = indexed(extension["candidate"], keys)
    verified_extension = indexed(extension_audit["candidate"], keys)
    assessed = set(extension_rows)
    assert selected == assessed | unfinished and not assessed & unfinished
    assert not selected & deferred
    assert len(selected) == extension["selected_count"] == 55
    assert len(assessed) == extension["completed_count"] == 39
    assert len(unfinished) == 16 and len(deferred) == 59
    assert extension["interrupted_source_id"] == 593 and 593 in unfinished
    assert extension_audit["selected_count"] == 55
    assert extension_audit["completed_count"] == 39
    assert unique(extension_audit["selected_source_id"]) == selected
    assert unique(extension_audit["unprocessed_source_id"]) == unfinished
    assert unique(extension_audit["deferred_odd_only_at_least_nine_distinct_source_id"]) == deferred
    assert extension_audit["interrupted_source_id"] == 593
    assert set(verified_extension) == unique(extension_audit["completed_source_id"]) == assessed
    extension_excluded = unique(extension["excluded_source_id"])
    assert extension_excluded == unique(extension["new_excluded_source_id"])
    assert extension_excluded == unique(extension_audit["excluded_source_id"])
    assert len(extension_excluded) == 9
    assert extension_excluded <= assessed <= ordinary_feasible
    assert unique(extension["retained_source_id"]) == assessed - extension_excluded
    assert unique(extension_audit["retained_source_id"]) == assessed - extension_excluded
    square = unique(extension["excluded_by_square_class_source_id"])
    parity = unique(extension["new_excluded_by_primitive_parity_source_id"])
    assert len(square) == 8 and len(parity) == 1
    assert unique(extension_audit["excluded_by_square_class_source_id"]) == square
    assert unique(extension_audit["new_excluded_by_primitive_parity_source_id"]) == parity
    assert square | parity == extension_excluded and not square & parity
    for i, row in extension_rows.items():
        checked = verified_extension[i]
        assert checked["complete"] is True
        assert checked["base_certificate_coverage_complete"] is True
        assert checked["primitive_support_certificate_coverage_complete"] is True
        assert row["excluded"] == checked["excluded"] == (i in extension_excluded)
        assert row["excluded_by_square_class"] == checked["excluded_by_square_class"] == (i in square)
        assert row["excluded_by_primitive_parity"] == checked["excluded_by_primitive_parity"] == (i in parity)
        assert row["record_file"] == checked["record_file"] == manifest_rows[i]["record_file"]
        assert row["record_sha256"] == checked["record_sha256"] == audit_rows[i]["record_sha256"]
        assert Path(row["record_file"]).stem == keys[i]

    methods = {"ordinary_deletion": ordinary_excluded, "higher_congruence": congruence,
               **inherited, "rank_one_extension": extension_excluded}
    rank_union = inherited_union | extension_excluded
    assert len(rank_union) == 40 and rank_union <= ordinary_feasible
    excluded = set.union(*methods.values())
    assert len(excluded) == sum(map(len, methods.values()))
    assert unique(old["excluded_source_id"]) <= excluded
    remaining = all_id - excluded
    assert remaining == (ordinary_feasible - rank_union) | pending
    candidate = []
    for i in sorted(all_id):
        method = [m for m in METHOD if i in methods[m]]
        deletion_status = ("excluded" if i in ordinary_excluded else "ordinary-feasible" if i in ordinary_feasible
                           else "pending" if i in pending else "not-enumerated-congruence-excluded")
        extension_status = ("excluded" if i in extension_excluded else "retained" if i in assessed
                            else "unprocessed" if i in unfinished else "deferred" if i in deferred else "not-selected")
        row = {"source_id": i, "F_coefficient_descending": coefficients[i], "spectrum_key": keys[i],
               "status": "excluded" if method else deletion_status, "remain": i in remaining,
               "exclusion_method": method, "ordinary_deletion_status": deletion_status,
               "ordinary_deletion_complete": i in complete,
               "rank_one_extension_status": extension_status,
               "rank_one_extension_parent_complete": i in assessed,
               "previous_summary_status": old_rows[i]["status"]}
        if i in complete:
            row["ordinary_record_file"] = manifest_rows[i]["record_file"]
            row["ordinary_record_sha256"] = audit_rows[i]["record_sha256"]
        candidate.append(row)
    return {
        "format_version": 1, "summary_complete": True,
        "scope": "Next frozen union of six unconditional full-spectrum necessary-condition exclusion methods; static identity, completion and hash verification only",
        "source_file": SOURCE, "source_sha256": SOURCE_SHA,
        "source_enumeration_complete": True, "source_full_spectrum_coverage": True,
        "source_scope": source["scope"], "source_count": 1718,
        "spectrum_key_definition": "SHA-256 of UTF-8 json.dumps(F_coefficient_descending,separators=(',',':')); one-based source polynomial position",
        "previous_summary_file": OLD, "previous_summary_sha256": OLD_SHA,
        "previous_summary_audit_file": OLD_AUDIT, "previous_summary_audit_sha256": OLD_AUDIT_SHA,
        "previous_1124_complete_records_preserved_byte_for_byte": True,
        "deletion_complete": manifest["deletion_complete"],
        "admissible_deletion_complete": manifest["admissible_deletion_complete"],
        "ordinary_completed_count": len(complete), "ordinary_excluded_count": len(ordinary_excluded),
        "ordinary_rationally_feasible_count": len(ordinary_feasible), "pending_count": len(pending),
        "extension_assessment_complete": False, "extension_selected_count": 55,
        "extension_parent_complete_count": 39, "extension_unprocessed_count": 16,
        "extension_deferred_count": 59, "extension_excluded_count": 9,
        "extension_completed_source_id": sorted(assessed),
        "extension_unprocessed_source_id": sorted(unfinished), "extension_deferred_source_id": sorted(deferred),
        "extension_interrupted_source_id": 593,
        "extension_completion_rule": "Producer candidate rows have no complete field; only the 39 rows independently marked complete by the matching extension audit are admitted. All 16 unprocessed selected parents and 59 deferred spectra remain unassessed by this extension.",
        "exclusion_method_count": {m: len(methods[m]) for m in METHOD},
        "pairwise_exclusion_overlap_count": {a + " & " + b: len(methods[a] & methods[b])
                                            for j, a in enumerate(METHOD) for b in METHOD[j + 1:]},
        "unconditional_excluded_count": len(excluded), "remaining_count": len(remaining),
        "remaining_ordinary_feasible_count": len(ordinary_feasible - rank_union),
        "remaining_pending_count": len(pending), "rank_one_excluded_union_count": 40,
        "all_rank_one_exclusions_in_ordinary_feasible": True,
        "newly_completed_ordinary_source_id": sorted(complete - old_complete),
        "newly_excluded_since_previous_summary_source_id": sorted(excluded - unique(old["excluded_source_id"])),
        "status_count": dict(sorted(Counter(r["status"] for r in candidate).items())),
        "excluded_source_id": sorted(excluded), "remaining_source_id": sorted(remaining),
        "remaining_ordinary_feasible_source_id": sorted(ordinary_feasible - rank_union),
        "pending_source_id": sorted(pending),
        "method_source_id": {m: sorted(methods[m]) for m in METHOD},
        "evidence_pair": {"ordinary_deletion": [MANIFEST, DELETION_AUDIT],
                          "higher_congruence": [HIGHER, DELETION_AUDIT],
                          "inherited_rank_one_31": [OLD, OLD_AUDIT],
                          "rank_one_extension": [EXTENSION, EXTENSION_AUDIT]},
        "conditional_structure_exclusions_used": False,
        "conditional_structure_not_counted": ["conditional graph q=46", "general graph searches", "C4 and local three-dimensional structure obstructions"],
        "linear_programs_rerun": False, "decks_reenumerated": False,
        "certificate_arithmetic_rerun": False, "matrix_existence_status": "unsolved",
        "limitation": "A remaining or ordinary-feasible spectrum is not a Seidel realization. Source, summary, ordinary-deletion and extension completion flags describe different scopes. Extension incompleteness does not invalidate the individually complete audited parent exclusions, and its unprocessed/deferred parents are never counted as excluded.",
        "candidate": candidate,
    }


def markdown(result):
    rows = "\n".join(f"| `{m}` | {n} |" for m, n in result["exclusion_method_count"].items())
    hashes = "\n".join(f"| `{n}` | `{result['input_sha256'][n]}` |" for n in TOP_INPUT)
    return fr"""# 下一份冻结谱排除联合清单

## 结果

同一份完整的 **1718** 谱源中，六项无条件全谱必要条件筛选联合排除 **{result['unconditional_excluded_count']}** 谱，尚有 **{result['remaining_count']} = {result['remaining_ordinary_feasible_count']} 普通有理可行 + {result['remaining_pending_count']} 待普通删除枚举**。六组排除两两不交。

| 排除方法 | 谱数 |
| --- | ---: |
{rows}

本次普通删除批次为 **{result['ordinary_completed_count']} = {result['ordinary_excluded_count']} 排除 + {result['ordinary_rationally_feasible_count']} 有理可行**。旧 1124 项完整记录逐字节保持。旧 rank-one 的 **31** 项沿用已冻结联合清单及其独立审计，本次扩展增加 **9 = 8 平方类 + 1 原始奇根奇偶** 项，合计 **40** 项；这 40 谱全部属于普通有理可行部分。

全部 1718 谱的编号、原始降幂系数、系数 SHA-256 键、排除方法、`remain`、普通删除状态及扩展状态见 [`spectral_exclusion_summary_next.json`](spectral_exclusion_summary_next.json)。旧六个 `spectral_exclusion_summary*` 文件保持原字节，本次使用独立的新文件。

## 扩展的完成边界

扩展批次的 `assessment_complete` 明确保留 **false**。其 55 个选定父谱中，只有 **39** 个拥有独立审计确认完整的逐父证据；其中排除 9 个、保留 30 个。另 **16** 个未处理父谱，包括已丢弃中断计算的编号 **593**，不计入排除。另有 **59** 个延后处理谱，不属于本次 55 个选定父谱，单独记录为 `deferred`。

生产扩展的候选行本身没有 `complete` 字段；程序使用匹配的新扩展审计中逐父的完整标志和完全一致的 39 项覆盖清单，不把旧 `_source_audit.json` 基线审计误作新扩展证明。普通删除已完成而 rank-one 扩展未处理的谱，仍可标记为 `ordinary-feasible`，其 `rank_one_extension_status=unprocessed` 另行保留。

## 来源与重放

源编号是一基多项式位置；谱键是原始降幂系数的紧凑 JSON 字节 SHA-256。程序逐项核对新生产与审计、所有完整记录、原冻结联合清单与审计、扩展及其真正新审计之间的编号、系数键、哈希和完成语义，不重新运行 LP、删除枚举或数学证书核验。

[`spectral_exclusion_summary_next_input.json`](spectral_exclusion_summary_next_input.json) 内嵌本次最终生产 manifest 与 audit 的原始 UTF-8 字节，并固定其余证据文件名和哈希。默认重放优先读此新快照，后续生产更新不会改变本次结果：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_exclusion_summary_next.py
```

| 顶层输入 | SHA-256 |
| --- | --- |
{hashes}

## 语义

本次 `summary_complete=true` 与源 `source_enumeration_complete=true` 均不表示矩阵存在性已解决。普通删除 `deletion_complete={str(result['deletion_complete']).lower()}`、`admissible_deletion_complete={str(result['admissible_deletion_complete']).lower()}` 分别对应全源和同余适用子集，扩展 `assessment_complete=false` 则对应另外的选定父谱集合。

**矩阵存在性仍未解决。** `ordinary-feasible` 只表示有理删除计数见证，未保证整数计数、符号兼容或 Seidel 矩阵实现。一般图搜索、条件 \(q=46\) 图排除及 C4 或局部三维结构排除均未计入本次全谱排除。
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-input", action="store_true")
    for name in ["manifest", "audit", "extension", "extension-audit"]:
        parser.add_argument("--" + name + "-sha256")
    args = parser.parse_args()
    started = time.process_time()
    snapshot_path = WORK / (PREFIX + "_input.json")
    if args.freeze_input:
        assert not snapshot_path.exists(), "Refusing to replace an existing frozen next input"
        digest = [args.manifest_sha256, args.audit_sha256, args.extension_sha256, args.extension_audit_sha256]
        assert all(digest), "Final producer and auditor freeze hashes are required"
        freeze_hash = dict(zip([MANIFEST, DELETION_AUDIT, EXTENSION, EXTENSION_AUDIT], digest))
        inputs = Input()
    else:
        inputs = Input(json.loads(snapshot_path.read_bytes()))
        freeze_hash = inputs.snapshot["final_freeze_sha256"]
    result = assess(inputs, freeze_hash)
    if args.freeze_input:
        snapshot = {
            "format_version": 1,
            "scope": "Permanent next input; independent of the unchanged previous six summary files",
            "frozen_ordinary_completed_count": result["ordinary_completed_count"],
            "final_freeze_sha256": freeze_hash,
            "embedded_utf8_file": {n: {"sha256": sha(inputs.read(n)), "content": inputs.read(n).decode()}
                                   for n in [MANIFEST, DELETION_AUDIT]},
            "input_sha256": dict(sorted(inputs.checked_sha256.items())),
            "external_file": sorted(set(inputs.checked_sha256) - {MANIFEST, DELETION_AUDIT}),
            "replay_rule": "Read embedded final production bytes; verify all external frozen files. Never refresh from moving production outputs.",
        }
        snapshot_path.write_text(json.dumps(snapshot, indent=2) + "\n")
    else:
        assert inputs.checked_sha256 == inputs.snapshot["input_sha256"]
    result["input_snapshot_file"] = snapshot_path.name
    result["input_snapshot_sha256"] = sha(snapshot_path.read_bytes())
    result["summary_script_sha256"] = sha(Path(__file__).read_bytes())
    result["input_sha256"] = dict(sorted(inputs.checked_sha256.items()))
    result["checked_input_file_count"] = len(inputs.checked_sha256)
    (WORK / (PREFIX + ".json")).write_text(json.dumps(result, indent=2) + "\n")
    (WORK / (PREFIX + ".md")).write_text(markdown(result))
    print(json.dumps({"summary_complete": True, "ordinary_completed_count": result["ordinary_completed_count"],
                      "excluded_count": result["unconditional_excluded_count"],
                      "remaining_count": result["remaining_count"], "status_count": result["status_count"],
                      "extension_assessment_complete": False,
                      "cpu_seconds": time.process_time() - started}, indent=2))


if __name__ == "__main__":
    main()
