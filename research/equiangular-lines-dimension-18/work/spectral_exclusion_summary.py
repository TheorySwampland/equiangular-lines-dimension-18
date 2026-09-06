"""Replay the frozen 1718-spectrum exclusion union without mathematical solves.

The --freeze-input mode is a one-time creation of a permanent input bundle.
Default execution always reads its embedded 1124-result manifest and audit,
even if the live production files have advanced.  All other inputs and every
complete deletion record are pinned by SHA-256 and must remain available.
Only the standard library is imported; no LP, root enumeration, or producer
module is run.  Assertions deliberately fail closed on inconsistent evidence.
"""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import time


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary"
SOURCE = "spectral_general_enum.json"
MANIFEST = "spectral_deletion_resume.json"
DELETION_AUDIT = "spectral_deletion_resume_audit.json"
HIGHER = "spectral_higher_congruence.json"
GENERAL = "spectral_rank_one_general.json"
ODD = "spectral_rank_one_odd.json"
PARITY = "spectral_rank_one_odd_parity.json"
GENERAL_AUDIT = "spectral_rank_one_general_audit.json"
ODD_AUDIT = "spectral_rank_one_odd_audit.json"
PARITY_AUDIT = "spectral_rank_one_odd_parity_audit.json"
EXPECTED_SOURCE_SHA256 = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
EXPECTED_MANIFEST_SHA256 = "fcf968daf8f76d3ed58d91ebeba0ce1a1a561c146557f7ed39fdbf3a7e7c49a9"
EXPECTED_PARITY_SHA256 = "338b4f85e3619ab4c1efb0644b0a5e628501a737e001e61983434c79ea2010d6"
EXPECTED_PARITY_AUDIT_SHA256 = "b0a40fc2f71f11e523fd8086cbc8fdfc8c061a92afbfd6f96a2059df53f585e9"
TOP_INPUT = [SOURCE, MANIFEST, DELETION_AUDIT, HIGHER, GENERAL,
             GENERAL_AUDIT, ODD, ODD_AUDIT, PARITY, PARITY_AUDIT]
METHOD = ["ordinary_deletion", "higher_congruence", "rank_one_general",
          "rank_one_odd", "rank_one_odd_parity"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def spectrum_key(coefficient):
    return sha(json.dumps(coefficient, separators=(",", ":")).encode())


def unique(values):
    result = set(values)
    assert len(result) == len(values), "Repeated source ID or spectrum key"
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
                data = embedded[name]["content"].encode("utf-8")
                assert sha(data) == embedded[name]["sha256"]
            else:
                data = (WORK / name).read_bytes()
            digest = sha(data)
            if self.snapshot is not None:
                assert digest == self.snapshot["input_sha256"][name], name
            self.cache[name] = data
            self.checked_sha256[name] = digest
        return self.cache[name]

    def json(self, name):
        return json.loads(self.read(name))

    def check(self, name, digest):
        assert sha(self.read(name)) == digest, name

    def check_dictionary(self, value):
        for name, digest in value.items():
            self.check(name, digest)


def assess(inputs):
    data = {name: inputs.json(name) for name in TOP_INPUT}
    source, manifest, audit, higher = [data[name] for name in TOP_INPUT[:4]]
    inputs.check(SOURCE, EXPECTED_SOURCE_SHA256)
    inputs.check(MANIFEST, EXPECTED_MANIFEST_SHA256)
    inputs.check(PARITY, EXPECTED_PARITY_SHA256)
    inputs.check(PARITY_AUDIT, EXPECTED_PARITY_AUDIT_SHA256)
    assert source["complete"] is True
    coefficient = {i: row["coefficient"] for i, row in enumerate(source["polynomial"], 1)}
    all_id = set(coefficient)
    assert len(all_id) == source["polynomial_count"] == 1718
    keys = {i: spectrum_key(value) for i, value in coefficient.items()}
    unique(list(keys.values()))

    # The audit's complete flag means its checks finished, not that all decks
    # were enumerated.  Preserve those distinct meanings throughout.
    assert audit["complete"] is True
    for row in [manifest, audit]:
        assert row["source_sha256"] == EXPECTED_SOURCE_SHA256
        assert row["source_snapshot_complete"] is True
        assert row["source_full_spectrum_coverage"] is True
        assert row["admissible_full_spectrum_coverage"] is True
        assert row["deletion_complete"] is False
        assert row["admissible_deletion_complete"] is False
        assert row["congruence_evidence_file"] == HIGHER
        inputs.check(HIGHER, row["congruence_evidence_sha256"])
    inputs.check(MANIFEST, audit["manifest_sha256"])
    assert manifest["completed_unique_count"] == audit["complete_record_count"] == 1124
    assert manifest["input_candidate_count"] == manifest["input_unique_spectrum_count"] == 1718
    assert manifest["duplicate_input_count"] == 0
    assert manifest["all_input_spectra_processed"] is False
    assert manifest["endpoint_conditional_fields_used"] is False
    for kind in ["seed", "endpoint"]:
        inputs.check(manifest[kind + "_file"], manifest[kind + "_sha256"])
    assert audit["seed_sha256"] == manifest["seed_sha256"]
    assert audit["endpoint_source_sha256"] == manifest["endpoint_sha256"]

    assert higher["source_file"] == SOURCE
    assert higher["source_sha256"] == EXPECTED_SOURCE_SHA256
    assert higher["source_enumeration_complete"] is True
    assert higher["filter_complete"] is True
    assert higher["source_count"] == 1718
    higher_id = unique(higher["excluded_source_id"])
    assert higher_id == unique([row["source_id"] for row in higher["excluded"]])
    for row in higher["excluded"]:
        assert row["spectrum_key"] == keys[row["source_id"]]
    assert len(higher_id) == higher["excluded_count"] == 504
    assert unique(higher["retained_source_id"]) == all_id - higher_id
    assert higher["retained_count"] == len(all_id - higher_id) == 1214
    for row in [manifest, audit]:
        assert unique(row["congruence_excluded_source_id"]) == higher_id

    ordinary_excluded = unique(manifest["excluded_source_id"])
    ordinary_feasible = unique(manifest["rationally_feasible_source_id"])
    pending = unique(manifest["admissible_pending_source_id"])
    assert len(ordinary_excluded) == audit["excluded_count"] == 493
    assert len(ordinary_feasible) == audit["rationally_feasible_count"] == 631
    assert len(pending) == audit["admissible_pending_count"] == 90
    assert pending == unique(audit["admissible_pending_source_id"])
    partition = [ordinary_excluded, ordinary_feasible, pending, higher_id]
    assert set.union(*partition) == all_id
    assert sum(map(len, partition)) == len(all_id)
    assert unique(manifest["unprocessed_source_id"]) == pending | higher_id
    assert unique(manifest["admissible_source_id"]) == all_id - higher_id
    assert audit["combined_unconditional_excluded_count"] == len(ordinary_excluded | higher_id)
    assert manifest["remaining_to_enumerate"] == audit["remaining_to_enumerate"] == 90

    manifest_by_id = {}
    for row in manifest["candidate"]:
        for i in unique(row["source_id"]):
            assert i not in manifest_by_id
            assert row["spectrum_key"] == keys[i]
            manifest_by_id[i] = row
    assert set(manifest_by_id) == all_id
    audit_by_id = {}
    for row in audit["candidate"]:
        for i in unique(row["source_id"]):
            assert i not in audit_by_id and row["spectrum_key"] == keys[i]
            audit_by_id[i] = row
    assert set(audit_by_id) == ordinary_excluded | ordinary_feasible
    for i, row in manifest_by_id.items():
        assert row["congruence_admissible"] == (i not in higher_id)
        assert row["pending_enumeration"] == (i in pending)
        assert row["complete"] == (i in audit_by_id)
        if not row["complete"]:
            continue
        verified = audit_by_id[i]
        name = row["record_file"]
        assert Path(name).stem == keys[i]
        inputs.check(name, verified["record_sha256"])
        record = inputs.json(name)
        assert record["complete"] is True
        assert record["F_coefficient"] == coefficient[i]
        assert record["spectrum_key"] == keys[i]
        status = "infeasible" if i in ordinary_excluded else "rationally feasible"
        assert row["configuration_status"] == verified["status"] == record["configuration"]["status"] == status
        assert row["deck_size"] == verified["deck_size"] == record["deck_size"] == len(record["deck"])

    rank_excluded = {}
    rank_selected = {}
    for name, audit_name, method, selected_count, excluded_count in [
        (GENERAL, GENERAL_AUDIT, "rank_one_general", 33, 17),
        (ODD, ODD_AUDIT, "rank_one_odd", 137, 11),
    ]:
        result, checked = data[name], data[audit_name]
        assert result["assessment_complete"] is True
        assert result["interrupted_source_id"] is None
        assert checked["audit_complete"] is True
        assert result["input_sha256"] == checked["input_sha256"]
        assert result["input_record_sha256"] == checked["input_record_sha256"]
        assert result["input_sha256"][SOURCE] == EXPECTED_SOURCE_SHA256
        for field in ["input_sha256", "input_record_sha256"]:
            inputs.check_dictionary(result[field])
        inputs.check_dictionary(checked["artifact_sha256"])
        assert checked["artifact_sha256"][name] == sha(inputs.read(name))
        selected = unique(result["selected_source_id"])
        excluded = unique(result["excluded_source_id"])
        assert selected == unique(checked["selected_source_id"])
        assert excluded == unique(checked["excluded_source_id"])
        assert len(selected) == result["selected_count"] == result["completed_count"] == selected_count
        assert len(excluded) == excluded_count
        assert excluded <= selected <= ordinary_feasible
        assert unique(result["retained_source_id"]) == unique(checked["retained_source_id"]) == selected - excluded
        candidate = {row["source_id"]: row for row in result["candidate"]}
        checked_candidate = {row["source_id"]: row for row in checked["candidate"]}
        assert len(candidate) == len(result["candidate"]) == len(checked_candidate) == len(checked["candidate"]) == selected_count
        assert set(candidate) == set(checked_candidate) == selected
        for i, row in candidate.items():
            other = checked_candidate[i]
            assert row["excluded"] == other["excluded"] == (i in excluded)
            assert row["record_file"] == other["record_file"] == manifest_by_id[i]["record_file"]
            assert row["record_sha256"] == other["record_sha256"] == audit_by_id[i]["record_sha256"]
            assert Path(row["record_file"]).stem == keys[i]
        rank_selected[method], rank_excluded[method] = selected, excluded

    parity, parity_audit, odd = data[PARITY], data[PARITY_AUDIT], data[ODD]
    assert parity["assessment_complete"] is True and parity_audit["audit_complete"] is True
    for row in [parity, parity_audit]:
        assert row["source_file"] == ODD and row["source_audit_file"] == ODD_AUDIT
        inputs.check(ODD, row["source_sha256"])
        inputs.check(ODD_AUDIT, row["source_audit_sha256"])
    assert parity_audit["producer_file"] == PARITY
    inputs.check(PARITY, parity_audit["producer_sha256"])
    parity_id = unique(parity["new_excluded_source_id"])
    assert parity_id == unique(parity_audit["new_excluded_source_id"]) == {92, 298, 330}
    assert unique(parity["previous_odd_rank_one_excluded_source_id"]) == rank_excluded["rank_one_odd"]
    assert unique(parity["retained_source_id"]) == rank_selected["rank_one_odd"] - rank_excluded["rank_one_odd"] - parity_id
    branch = {(row["source_id"], row["joint_class_index"]): row["excluded"] for row in parity["branch"]}
    assert len(branch) == len(parity["branch"]) == parity["checked_rational_branch_count"] == 411
    expected_branch = {(row["source_id"], j) for row in odd["candidate"]
                       for j in row["rationally_feasible_joint_class_index"]}
    checked_branch = {}
    assert unique([row["source_id"] for row in parity_audit["candidate"]]) == rank_selected["rank_one_odd"]
    for row in parity_audit["candidate"]:
        assert row["newly_excluded"] == (row["source_id"] in parity_id)
        for item in row["branch"]:
            key = (row["source_id"], item["joint_class_index"])
            assert key not in checked_branch
            checked_branch[key] = item["excluded"]
    assert set(branch) == expected_branch and checked_branch == branch
    assert sum(branch.values()) == parity["excluded_rational_branch_count"] == parity_audit["excluded_rational_branch_count"] == 59
    derived_parity_id = {i for i in odd["retained_source_id"]
                         if all(branch[(i, j)] for j in next(row for row in odd["candidate"] if row["source_id"] == i)["rationally_feasible_joint_class_index"])}
    assert derived_parity_id == parity_id
    rank_excluded["rank_one_odd_parity"] = parity_id

    methods = {"ordinary_deletion": ordinary_excluded, "higher_congruence": higher_id, **rank_excluded}
    excluded = set.union(*methods.values())
    extra_rank = set.union(*rank_excluded.values())
    assert len(extra_rank) == 31 and extra_rank <= ordinary_feasible
    assert len(excluded) == sum(map(len, methods.values())) == 1028
    remaining = all_id - excluded
    assert len(remaining) == 690
    assert remaining == (ordinary_feasible - extra_rank) | pending
    assert len(ordinary_feasible - extra_rank) == 600

    candidate = []
    for i in sorted(all_id):
        exclusion_method = [method for method in METHOD if i in methods[method]]
        if i in ordinary_excluded:
            deletion_status = "excluded"
        elif i in ordinary_feasible:
            deletion_status = "ordinary-feasible"
        elif i in pending:
            deletion_status = "pending"
        else:
            deletion_status = "not-enumerated-congruence-excluded"
        row = {"source_id": i, "F_coefficient_descending": coefficient[i], "spectrum_key": keys[i],
               "status": "excluded" if exclusion_method else deletion_status,
               "remain": i in remaining, "exclusion_method": exclusion_method,
               "ordinary_deletion_status": deletion_status,
               "ordinary_deletion_complete": manifest_by_id[i]["complete"],
               "rank_one_general_assessed": i in rank_selected["rank_one_general"],
               "rank_one_odd_assessed": i in rank_selected["rank_one_odd"],
               "rank_one_odd_parity_assessed": i in set(odd["retained_source_id"])}
        if i in audit_by_id:
            row["ordinary_record_file"] = manifest_by_id[i]["record_file"]
            row["ordinary_record_sha256"] = audit_by_id[i]["record_sha256"]
        candidate.append(row)

    return {
        "format_version": 1, "summary_complete": True,
        "scope": "Exact union of the five listed unconditional full-spectrum exclusions on the frozen complete 1718-spectrum source; static evidence and identity audit only",
        "source_file": SOURCE, "source_sha256": EXPECTED_SOURCE_SHA256,
        "source_enumeration_complete": True, "source_full_spectrum_coverage": True,
        "source_scope": source["scope"], "source_count": 1718,
        "spectrum_key_definition": "SHA-256 of UTF-8 json.dumps(F_coefficient_descending,separators=(',',':')); source_id is one-based source polynomial position",
        "duplicate_source_spectrum_count": 0,
        "deletion_complete": False, "admissible_deletion_complete": False,
        "ordinary_completed_count": 1124, "ordinary_excluded_count": 493,
        "ordinary_rationally_feasible_count": 631, "pending_count": 90,
        "exclusion_method_count": {method: len(methods[method]) for method in METHOD},
        "pairwise_exclusion_overlap_count": {left + " & " + right: len(methods[left] & methods[right])
                                            for pos, left in enumerate(METHOD) for right in METHOD[pos + 1:]},
        "unconditional_excluded_count": len(excluded), "remaining_count": len(remaining),
        "remaining_ordinary_feasible_count": 600, "remaining_pending_count": 90,
        "additional_rank_one_excluded_count": 31,
        "all_additional_rank_one_exclusions_in_original_ordinary_feasible": True,
        "status_count": dict(sorted(Counter(row["status"] for row in candidate).items())),
        "excluded_source_id": sorted(excluded), "remaining_source_id": sorted(remaining),
        "remaining_ordinary_feasible_source_id": sorted(ordinary_feasible - extra_rank),
        "pending_source_id": sorted(pending),
        "method_source_id": {method: sorted(methods[method]) for method in METHOD},
        "evidence_pair": {"ordinary_deletion": [MANIFEST, DELETION_AUDIT],
                          "higher_congruence": [HIGHER, DELETION_AUDIT],
                          "rank_one_general": [GENERAL, GENERAL_AUDIT],
                          "rank_one_odd": [ODD, ODD_AUDIT],
                          "rank_one_odd_parity": [PARITY, PARITY_AUDIT]},
        "source_chain": {PARITY: [ODD, SOURCE], PARITY_AUDIT: [ODD, SOURCE]},
        "higher_congruence_audit_note": "The frozen production deletion audit independently checks the same-root modulo-four filter and pins the higher-congruence artifact; there is no separate higher-congruence audit JSON",
        "conditional_structure_exclusions_used": False,
        "conditional_structure_not_counted": ["q=46 conditional graph obstructions", "C4/local-graph structure obstructions"],
        "linear_programs_rerun": False, "decks_reenumerated": False,
        "certificate_arithmetic_rerun": False,
        "matrix_existence_status": "unsolved",
        "limitation": "Remaining means not excluded by these five audited necessary-condition filters. Ordinary-feasible means a rational deletion-count witness only; integer counts, signs, and Seidel matrix realization are not established. Pending means the ordinary deletion deck is not complete. Source enumeration completeness and summary completeness do not assert matrix existence or nonexistence.",
        "candidate": candidate,
    }


def markdown(result):
    rows = "\n".join(f"| `{method}` | {count} |" for method, count in result["exclusion_method_count"].items())
    hashes = "\n".join(f"| `{name}` | `{result['input_sha256'][name]}` |" for name in TOP_INPUT)
    return fr"""# 冻结谱排除联合清单

## 结果

对同一份完整的 **1718** 谱源，五项已审计的无条件全谱筛选联合排除 **1028** 谱，尚有 **690** 谱未被这些筛选排除。五组排除两两不交。

| 排除方法 | 谱数 |
| --- | ---: |
{rows}

冻结的普通删除批次共有 **1124 = 493 排除 + 631 有理可行**。额外 rank-one 排除共有 **31 = 17 + 11 + 3**，全部来自这 631 个普通有理可行谱；因此未排除部分为 **690 = 600 普通有理可行 + 90 待枚举**。强同余的 504 项与普通删除的 493 项没有重叠。

[`spectral_exclusion_summary.json`](spectral_exclusion_summary.json) 为全部 1718 谱逐项保存源编号、原始降幂系数、系数 SHA-256 键、实际适用的排除方法、`remain`、普通删除状态以及记录指纹。`status` 的三个值为 `excluded`、`ordinary-feasible`、`pending`；已经额外排除的 rank-one 谱仍保留其原来的 `ordinary_deletion_status=ordinary-feasible`，以免丢失基线语义。

## 来源核对

源编号是 `spectral_general_enum.json` 中 `polynomial` 的一基位置。谱键为原始降幂系数列表按 `json.dumps(coefficient,separators=(',',':'))` 编码后所得 SHA-256。源系数键互异，所有生产记录、rank-one 候选与审计逐项映射到这些键；程序拒绝重复编号、来源漂移或状态不一致。

程序核对源的 `complete=true`、所有适用评估和审计的完成标志、每一匹配审计绑定的产物哈希，以及 1124 个完整删除记录的字节哈希、完整标志、系数键、状态和 deck 大小。rank-one 的输入与审计所列输入、产物及记录指纹也逐项匹配。奇根奇偶筛选先绑定冻结的 odd 批次及其审计，再由 odd 批次追溯至 1718 谱源；没有把其 `source_sha256` 错当成总源哈希。

强同余没有单独的 audit JSON；这里使用冻结生产删除审计中已完成的独立同余核对，以及其中绑定的 `congruence_evidence_sha256`。强同余产物的旧 `deletion_snapshot` 仅为当时交叉统计背景，不用它匹配本次 1124 批次。

| 顶层输入 | SHA-256 |
| --- | --- |
{hashes}

## 重放

[`spectral_exclusion_summary_input.json`](spectral_exclusion_summary_input.json) 永久保存本次 1124 项生产 manifest 和 audit 的**原始 UTF-8 字节内容及哈希**，并逐项列出其他全部输入的固定文件名和哈希。后续生产文件继续变化时，重放仍使用内嵌的本次字节；其他已冻结证据与完整记录必须继续存在并匹配固定哈希。程序不会自动改用更新的生产清单，也不会覆盖已有输入快照。

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_exclusion_summary.py
```

只在首次建立这份固定快照时使用 `--freeze-input`；默认重放生成确定性的 JSON 与本文，不运行 LP、删除 deck 枚举或生产模块。所有数学证书的有效性继承已冻结且匹配的审计；这里重新核对其来源、完整性、身份和集合运算，没有重新证明数学排除。

## 语义边界

`summary_complete=true` 只表示本次冻结输入的联合清单完整；源枚举的 `complete=true` 只表示所声明的必要谱源已枚举完整。普通删除的 `deletion_complete` 和 `admissible_deletion_complete` 仍为 **false**，90 谱仍待枚举。

未排除并不证明存在矩阵；`ordinary-feasible` 只表示已有有理删除计数见证，不保证整数计数、符号兼容或 Seidel 矩阵实现。**矩阵存在性仍未解决。** 本清单只纳入上表五项无条件全谱方法，没有把 \(q=46\) 条件图排除或 C4 等局部结构排除计入全谱排除。
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-input", action="store_true")
    args = parser.parse_args()
    started = time.process_time()
    snapshot_path = WORK / (PREFIX + "_input.json")
    if args.freeze_input:
        assert not snapshot_path.exists(), "Input snapshot already exists; refusing replacement"
        inputs = Input()
    else:
        inputs = Input(json.loads(snapshot_path.read_bytes()))
    result = assess(inputs)
    if args.freeze_input:
        snapshot = {
            "format_version": 1,
            "scope": "Permanent input freeze for the complete-1718-source, 1124-ordinary-result exclusion union",
            "frozen_ordinary_completed_count": 1124,
            "embedded_file_count": 2,
            "embedded_utf8_file": {name: {"sha256": sha(inputs.read(name)),
                                           "content": inputs.read(name).decode("utf-8")}
                                   for name in [MANIFEST, DELETION_AUDIT]},
            "input_sha256": dict(sorted(inputs.checked_sha256.items())),
            "external_file": sorted(set(inputs.checked_sha256) - {MANIFEST, DELETION_AUDIT}),
            "replay_rule": "Use embedded original UTF-8 bytes for manifest and audit; verify every other frozen input against its listed SHA-256. Never refresh implicitly from live production files.",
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
    print(json.dumps({"summary_complete": True, "source_count": 1718,
                      "excluded_count": result["unconditional_excluded_count"],
                      "remaining_count": result["remaining_count"],
                      "status_count": result["status_count"],
                      "checked_input_file_count": result["checked_input_file_count"],
                      "cpu_seconds": time.process_time() - started}, indent=2))


if __name__ == "__main__":
    main()
