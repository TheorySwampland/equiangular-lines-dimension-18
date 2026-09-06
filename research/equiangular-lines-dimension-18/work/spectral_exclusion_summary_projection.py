"""B17 incremental frozen-source union; no old mathematical checks rerun.

The B16 audit supplies the complete prior union and classification.  New
exclusions must cover entire parent spectra.  The two-core geometry relies on
its frozen mathematical review documents; the rank-two screen additionally
requires its final independent machine audit and complete parent records.
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import time

from spectral_exclusion_summary_next import Input, indexed, key, sha, unique


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_projection"
SOURCE = "spectral_general_enum.json"
BASE = "spectral_exclusion_summary_tail.json"
BASE_AUDIT = "spectral_exclusion_summary_tail_audit.json"
BASE_INPUT = "spectral_exclusion_summary_tail_input.json"
GEOMETRY = "spectral_rank_one_two_core.json"
PROJECTOR_AUDIT = "spectral_rank_one_two_core_projector_audit.json"
SCREEN = "spectral_low_rank_projection_screen.json"
SCREEN_AUDIT = "spectral_low_rank_projection_screen_audit.json"
PROFILE = "spectral_low_rank_projection_profile.json"
PROFILE_AUDIT = "spectral_low_rank_projection_profile_audit.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
BASE_SHA = "fd8b6a573b041e18546d1d7cd1de9f413d3dc4ef1b1e3e73c5a14f2dc47b1293"
BASE_AUDIT_SHA = "2c588867a3e9b25b74bdbfe3edaea6d4c1210e29002990aab7e761287a6dbb63"
GEOMETRY_FILE_SHA = {
    "spectral_rank_one_two_core.py": "1637c602da3640ba4a2d5b9a23400eb9a9a4f154de62455234b405ee5336deda",
    GEOMETRY: "80db19a9cb7884295ecede37c468a1a3073a79cf858390ad16cf4b56793f8499",
    "spectral_rank_one_two_core.md": "24030126c2a39971ca30a622d78928a891b62776181aceebf044fa6dadc093b4",
    "spectral_rank_one_two_core_audit.md": "32654931fefc58e6d049db4d4a0c974c91a9d2a7fee926780df578bce6d1ec0b",
    "spectral_rank_one_two_core_code_audit.md": "a72b57ce8a9a8c78d1187363e4c3ba64fa4685cb8418a3bd0645db8910a000e3",
    "spectral_rank_one_two_core_projector_audit.py": "baa5ce878bc8b10949de557e349bbd8ab0ad20eed709a6f8dc54911350525ef2",
    PROJECTOR_AUDIT: "1fee8e391b3436ab9fad984c85a8a350b6066c6d0e926e358be9727a7a55865b",
    "spectral_rank_one_two_core_projector_audit.md": "df5c2cd631dca891b5053958c5eb8903ae9367df9f473b2926a291d66f40efa4",
}
TOP_INPUT = [SOURCE, BASE, BASE_AUDIT, BASE_INPUT, GEOMETRY,
             PROJECTOR_AUDIT, SCREEN, SCREEN_AUDIT, PROFILE, PROFILE_AUDIT]


def product(left, right):
    answer = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            answer[i + j] += a * b
    return answer


def preload_base_production(inputs):
    """Use the B16 original bytes for names referenced by newer screen inputs."""
    base_input = inputs.json(BASE_INPUT)
    if inputs.snapshot is None:
        for name, entry in base_input["embedded_utf8_file"].items():
            raw = entry["content"].encode()
            assert sha(raw) == entry["sha256"]
            inputs.cache[name] = raw
            inputs.checked_sha256[name] = sha(raw)
    return base_input


def assess(inputs, final_screen_hash):
    inputs.check(SOURCE, SOURCE_SHA)
    inputs.check(BASE, BASE_SHA)
    inputs.check(BASE_AUDIT, BASE_AUDIT_SHA)
    inputs.check_map(GEOMETRY_FILE_SHA)
    inputs.check_map(final_screen_hash)
    base_input = preload_base_production(inputs)
    data = {name: inputs.json(name) for name in TOP_INPUT}
    source, base, base_audit = data[SOURCE], data[BASE], data[BASE_AUDIT]
    geometry, projector = data[GEOMETRY], data[PROJECTOR_AUDIT]
    screen, screen_audit = data[SCREEN], data[SCREEN_AUDIT]
    profile, profile_audit = data[PROFILE], data[PROFILE_AUDIT]
    assert source["complete"] is True
    coefficients = {i: r["coefficient"] for i, r in enumerate(source["polynomial"], 1)}
    all_id = set(coefficients)
    assert len(all_id) == source["polynomial_count"] == 1718
    keys = {i: key(c) for i, c in coefficients.items()}
    unique(list(keys.values()))
    assert base_audit["audit_complete"] is True and base_audit["freeze_recommended"] is True
    inputs.check_map(base_audit["artifact_sha256"])
    inputs.check_map(base_audit["previous_twelve_file_sha256"])
    inputs.check("spectral_exclusion_summary_tail_audit.py", base_audit["audit_script_sha256"])
    assert base_input["input_sha256"] == base["input_sha256"]
    for name, entry in base_input["embedded_utf8_file"].items():
        assert sha(entry["content"].encode()) == entry["sha256"] == base_input["input_sha256"][name]
        inputs.check(name, entry["sha256"])
    for name in base_input["external_file"]:
        inputs.check(name, base_input["input_sha256"][name])
    assert base["summary_complete"] is True and base["source_enumeration_complete"] is True
    assert base["source_sha256"] == base_audit["source_sha256"] == SOURCE_SHA
    base_rows = indexed(base["candidate"], keys)
    assert set(base_rows) == all_id
    for i, row in base_rows.items():
        assert row["F_coefficient_descending"] == coefficients[i]
    previous_excluded = unique(base["excluded_source_id"])
    previous_remaining = unique(base["remaining_source_id"])
    assert len(previous_excluded) == 1125 and len(previous_remaining) == 593
    assert previous_excluded | previous_remaining == all_id and not previous_excluded & previous_remaining
    old_methods = {m: unique(ids) for m, ids in base["method_source_id"].items()}
    assert set.union(*old_methods.values()) == previous_excluded
    assert sum(map(len, old_methods.values())) == 1125

    # Integer-spectrum index 12 and broad-spectrum index 689 denote one parent.
    # Completeness of the geometry is represented by finite coverage fields
    # and the pinned proof reviews, not by a nonexistent audit_complete field.
    inputs.check_map(geometry["input_sha256"])
    inputs.check_map(projector["input_sha256"])
    rank_one = inputs.json("spectral_rank_one.json")
    rank_one_audit = inputs.json("spectral_rank_one_audit.json")
    upper = inputs.json("upper_integer_spectrum.json")
    assert rank_one["assessment_complete"] is True and rank_one_audit["audit_complete"] is True
    inputs.check_map(rank_one_audit["artifact_sha256"])
    inputs.check_map(rank_one["input_sha256"])
    assert rank_one["input_sha256"] == rank_one_audit["input_sha256"]
    assert rank_one["input_sha256"][SOURCE] == SOURCE_SHA
    assert geometry["complete"] is True
    assert geometry["general_source_id"] == projector["general_source_id"] == 689
    assert geometry["excluded_integer_spectrum_id"] == projector["excluded_integer_spectrum_id"] == [12]
    assert geometry["excluded_general_source_id"] == projector["excluded_general_source_id"] == [689]
    upper_parent = next(r for r in upper["candidate"] if r["id"] == 12)
    rank_parent = next(r for r in rank_one["candidate"] if r["integer_spectrum_id"] == 12)
    rank_checked = next(r for r in rank_one_audit["candidate"] if r["integer_spectrum_id"] == 12)
    assert rank_parent["general_source_id"] == rank_checked["general_source_id"] == 689
    assert geometry["spectrum"] == upper_parent["spectrum"] == rank_parent["spectrum"] == {"-5": 41, "7": 1, "10": 1, "11": 13, "15": 3}
    identity_polynomial = product([2, 1], [1, 2])
    for _ in range(3):
        identity_polynomial = product(identity_polynomial, [1, -2])
    identity_polynomial += [0] * 12
    assert identity_polynomial == coefficients[689]
    assert [i for i, c in coefficients.items() if c == identity_polynomial] == [689]
    assert 689 in previous_remaining
    ordinary_name = base_rows[689]["ordinary_record_file"]
    inputs.check(ordinary_name, base_rows[689]["ordinary_record_sha256"])
    ordinary_parent = inputs.json(ordinary_name)
    assert ordinary_parent["complete"] is True and ordinary_parent["F_coefficient"] == identity_polynomial
    assert ordinary_parent["deck_size"] == upper_parent["deletion_deck_size"] == rank_parent["deletion_deck_size"] == 19
    assert len(ordinary_parent["deck"]) == len(upper_parent["deletion_deck"]) == 19
    assert set(map(tuple, ordinary_parent["deck"])) == set(map(tuple, upper_parent["deletion_deck"]))
    assert rank_parent["joint_class_count"] == len(rank_parent["joint_class"]) == 3
    assert rank_parent["rationally_feasible_joint_class_index"] == [0, 1, 2]
    assert rank_checked["excluded"] is False
    assert [r["joint_index"] for r in geometry["joint"]] == [0, 1, 2]
    for r, previous in zip(geometry["joint"], rank_parent["joint_class"]):
        assert r["excluded"] is True
        assert r["allowed_deletion_index"] == previous["allowed_deletion_index"]
        assert r["squarefree_class"] == previous["squarefree_class_by_simple_eigenvalue"]
        assert r["integer_configuration_count"] == len(r["configuration"])
    assert [r["integer_configuration_count"] for r in geometry["joint"]] == [1, 19, 3]
    assert projector["integer_spectrum_id"] == 12 and projector["joint_class_count"] == 3
    assert projector["full_integer_configuration_count"] == [1, 19, 3]
    assert projector["excluded_joint_class_index"] == [0, 1, 2] and projector["retained_joint_class_index"] == []
    assert projector["independent_projector_diagonal_reconstruction"] is True
    geometry_excluded = {689}

    # The screen may conclude on a parent only after its complete joint-class
    # assessment and the independent audit of the exact saved record.
    assert screen_audit["audit_complete"] is True
    inputs.check_map(screen["input_sha256"])
    inputs.check_map(screen_audit["artifact_sha256"])
    inputs.check_map(screen_audit["independent_prerequisite_sha256"])
    inputs.check_map(screen_audit["checkpoint_sha256"])
    inputs.check_map(screen_audit["ordinary_record_sha256"])
    inputs.read("spectral_low_rank_projection_condition.md")
    assert screen_audit["artifact_sha256"][SCREEN] == sha(inputs.read(SCREEN))
    assert screen_audit["input_sha256"] == screen["input_sha256"]
    assert profile["classification_complete"] is True and profile["quadratic_projector_profile_complete"] is True
    assert profile_audit["audit_complete"] is True
    assert profile_audit["profile_classification_complete"] is True
    assert profile_audit["quadratic_projector_profile_complete"] is True
    inputs.check_map(profile_audit["artifact_sha256"])
    inputs.check_map(profile["input_sha256"])
    assert profile_audit["input_sha256"] == profile["input_sha256"]
    assert unique(profile["selected_source_id"]) == unique(profile_audit["selected_source_id"]) == unique(base["no_simple_integer_source_id"])
    selected = unique(screen["selected_source_id"])
    completed = unique(screen["completed_source_id"])
    pending = unique(screen["pending_source_id"])
    assert len(selected) == screen["selected_count"] == 95
    assert selected == unique(profile["rank_two_applicable_source_id"])
    assert selected == unique(profile_audit["rank_two_applicable_source_id"]) == unique(screen_audit["selected_source_id"])
    assert selected == completed | pending and not completed & pending
    assert completed == unique(screen_audit["completed_source_id"])
    assert screen["assessment_complete"] == (not pending)
    assert screen_audit["audited_assessment_complete"] == screen["assessment_complete"]
    assert unique(screen_audit["pending_source_id"]) == pending
    assert screen["fragment_complete"] is True
    assert selected <= previous_remaining and selected <= unique(base["no_simple_integer_source_id"])
    metadata = indexed(screen["candidate"], keys)
    checked_screen = indexed(screen_audit["candidate"], keys)
    assert set(metadata) == set(checked_screen) == completed
    assert screen["completed_count"] == screen_audit["completed_count"] == len(completed)
    assert screen_audit["checkpoint_sha256"] == {r["record_file"]: r["record_sha256"] for r in metadata.values()}
    assert screen_audit["ordinary_record_sha256"] == {r["ordinary_record_file"]: r["ordinary_record_sha256"] for r in metadata.values()}
    screen_excluded = unique(screen["excluded_source_id"])
    assert screen_excluded == unique(screen_audit["excluded_source_id"])
    assert screen_excluded <= completed
    assert unique(screen["retained_source_id"]) == completed - screen_excluded
    assert unique(screen_audit["retained_source_id"]) == completed - screen_excluded
    for i, row in metadata.items():
        checked = checked_screen[i]
        assert row["complete"] is True and checked["complete"] is True
        assert checked["projection_certificate_coverage_complete"] is True
        assert checked["joint_certificate_coverage_complete"] is True
        name = row["record_file"]
        inputs.check(name, row["record_sha256"])
        record = inputs.json(name)
        assert record["format"] == 1 and record["complete"] is True and record["source_id"] == i
        assert record["input_sha256"] == screen["input_sha256"]
        inner = record["candidate"]
        assert inner["source_id"] == i and inner["complete"] is True
        assert row["record_file"] == checked["record_file"] and row["record_sha256"] == checked["record_sha256"]
        assert row["ordinary_record_file"] == inner["ordinary_record_file"] == base_rows[i]["ordinary_record_file"]
        assert row["ordinary_record_sha256"] == inner["ordinary_record_sha256"] == base_rows[i]["ordinary_record_sha256"]
        assert checked["ordinary_record_file"] == inner["ordinary_record_file"]
        assert checked["ordinary_record_sha256"] == inner["ordinary_record_sha256"]
        assert Path(inner["ordinary_record_file"]).stem == keys[i]
        assert row["excluded"] == inner["excluded"] == checked["excluded"] == (i in screen_excluded)
        assert row["rank_two_projection_count"] == len(inner["rank_two_projection"])
    assert sum(r["rank_two_projection_count"] for r in metadata.values()) == screen["completed_rank_two_projection_count"]

    added = geometry_excluded | screen_excluded
    assert not geometry_excluded & screen_excluded and not added & previous_excluded
    methods = {**old_methods, "two_core_geometry": geometry_excluded, "rank_two_projection": screen_excluded}
    excluded = previous_excluded | added
    remaining = all_id - excluded
    simple = unique(base["simple_integer_source_id"])
    no_simple = unique(base["no_simple_integer_source_id"])
    assert remaining <= simple | no_simple
    assert 36 in remaining, "Integer spectrum 8 is not excluded by this evidence"
    candidate = []
    for i in sorted(all_id):
        row = dict(base_rows[i])
        row["previous_summary_status"] = base_rows[i]["status"]
        row["exclusion_method"] = [m for m in methods if i in methods[m]]
        row["status"] = "excluded" if i in excluded else "ordinary-feasible"
        row["remain"] = i in remaining
        row["two_core_geometry_excluded"] = i == 689
        row["rank_two_projection_status"] = ("excluded" if i in screen_excluded else "retained" if i in completed
                                             else "pending" if i in pending else "outside-selected-95")
        row["rank_two_projection_parent_complete"] = i in completed
        if i in completed:
            row["projection_record_file"] = metadata[i]["record_file"]
            row["projection_record_sha256"] = metadata[i]["record_sha256"]
        candidate.append(row)
    return {
        "format_version": 1, "frozen_batch": "B17", "summary_complete": True,
        "scope": "Incremental audited union on the complete 1718-source, inheriting B16 and adding full-parent two-core geometry and the independently audited rank-two projection screen",
        "source_file": SOURCE, "source_sha256": SOURCE_SHA,
        "source_enumeration_complete": True, "source_count": 1718,
        "baseline_summary_file": BASE, "baseline_summary_sha256": BASE_SHA,
        "baseline_audit_file": BASE_AUDIT, "baseline_audit_sha256": BASE_AUDIT_SHA,
        "previous_eighteen_summary_files_unchanged": True,
        "baseline_excluded_count": 1125, "baseline_remaining_count": 593,
        "new_excluded_source_id": sorted(added), "new_excluded_count": len(added),
        "exclusion_method_count": {m: len(v) for m, v in methods.items()},
        "method_source_id": {m: sorted(v) for m, v in methods.items()},
        "new_method_overlap_with_baseline_count": 0, "new_methods_mutual_overlap_count": 0,
        "unconditional_excluded_count": len(excluded), "remaining_count": len(remaining),
        "remaining_ordinary_feasible_count": len(remaining), "ordinary_pending_count": 0,
        "ordinary_completed_count": 1214, "ordinary_excluded_count": 572,
        "ordinary_rationally_feasible_count": 642,
        "deletion_complete": False, "admissible_deletion_complete": True,
        "simple_integer_classification_domain_count": 642,
        "simple_integer_spectrum_count": 289, "no_simple_integer_spectrum_count": 353,
        "remaining_simple_integer_count": len(remaining & simple),
        "remaining_no_simple_integer_count": len(remaining & no_simple),
        "integer_alias": {"integer_spectrum_id": 12, "general_source_id": 689,
                          "F_coefficient_descending": identity_polynomial, "spectrum_key": keys[689]},
        "geometry_deletion_deck_count": 19, "geometry_joint_class_count": 3,
        "geometry_integer_configuration_count": [1, 19, 3],
        "geometry_audit_completion_mode": "The code audit is Markdown only; the projector JSON has no audit_complete flag. Full coverage is encoded by all three excluded joint classes, no retained class, 19 complete deletion types, and the eight pinned proof/review artifacts.",
        "geometry_proof_dependency": sorted(GEOMETRY_FILE_SHA),
        "integer_spectrum_8_general_source_36_remains": True,
        "projection_selected_count": 95, "projection_completed_count": len(completed),
        "projection_assessment_complete": screen["assessment_complete"],
        "projection_completed_source_id": sorted(completed), "projection_pending_source_id": sorted(pending),
        "projection_excluded_source_id": sorted(screen_excluded),
        "projection_rank_two_factor_count": screen["completed_rank_two_projection_count"],
        "evidence_pair": {"baseline": [BASE, BASE_AUDIT],
                          "two_core_geometry": [GEOMETRY, PROJECTOR_AUDIT],
                          "rank_two_projection": [SCREEN, SCREEN_AUDIT]},
        "conditional_geometric_cases_counted_as_new_spectra": False,
        "excluded_from_union_scope": ["730/a0 conditional geometry", "triangle H2 conditional geometry", "integer spectrum 8 conditional cases"],
        "lp_or_old_mathematical_verification_rerun": False,
        "source_identity_polynomial_expansion_only": True,
        "matrix_existence_status": "unsolved",
        "limitation": "Only full-parent spectrum exclusions are unioned. Retained projection classes or deletion-type unions are rational necessary relaxations, not integral compatible matrices; source and assessment completeness do not resolve Seidel matrix existence.",
        "status_count": dict(sorted(Counter(r["status"] for r in candidate).items())),
        "excluded_source_id": sorted(excluded), "remaining_source_id": sorted(remaining),
        "candidate": candidate,
    }


def markdown(result):
    method_rows = "\n".join(f"| `{m}` | {n} |" for m, n in result["exclusion_method_count"].items())
    hashes = "\n".join(f"| `{n}` | `{result['input_sha256'][n]}` |" for n in TOP_INPUT)
    return fr"""# 投影筛选的冻结谱排除联合

## 结果

本记录固定 **B17** 的完整 1718 谱源。继承 B16 的 **1125** 项排除，新增 **{result['new_excluded_count']}** 项互不重叠的完整父谱排除后，共排除 **{result['unconditional_excluded_count']}** 谱，剩余 **{result['remaining_count']} = {result['remaining_simple_integer_count']} 含简单整数根 + {result['remaining_no_simple_integer_count']} 无简单整数根** 谱，全部仍有普通有理见证。普通删除待枚举谱为 0。

| 排除方法 | 谱数 |
| --- | ---: |
{method_rows}

完整逐谱系数键、排除方法、`remain` 和投影筛选状态见 [`spectral_exclusion_summary_projection.json`](spectral_exclusion_summary_projection.json)。历史三批共十八个 summary 文件不改；后续结果不回写本批快照。

## 完整父谱与编号

**整数谱编号 12 与一般谱源编号 689 是同一谱，只计一个新增排除。** 其谱为 \((-5)^{{41}},7,10,11^{{13}},15^3\)，源多项式为 `F(t)=(2t+1)(t+2)(t−2)^3t^12`。展开降幂系数后，1718 源中唯一匹配位置为一基编号 689。其全部 19 个删除类型与普通记录一致，旧 rank-one 所保留的三个联合平方类全部覆盖，完整整数配置数分别为 `[1,19,3]`，三类均被几何证明排除。

代码审查只有 Markdown，投影审计 JSON 也没有 `audit_complete` 字段；程序没有虚构这些字段，而是核对三类全部排除、无保留类、完整删除覆盖及八份已冻结的证明和独立审查文件。几何正确性继承这些完整审查，本程序不重证其数学论证。投影证明是在假设整个候选 Seidel 谱成立后导出矛盾，并非仅排除一个可选条件情况。

95 谱的 rank-two 筛选来自 B16 的 353 个无简单整数根谱；本次已完成 **{result['projection_completed_count']}** 父谱，检查 **{result['projection_rank_two_factor_count']}** 个秩二因子，`assessment_complete={str(result['projection_assessment_complete']).lower()}`。只有真正独立审计确认完整的逐父记录才能贡献排除。每份 metadata 先绑定完整投影记录，再由其普通记录路径、哈希和系数键绑定原父谱；不把删点类型或某个联合分支的排除计成父谱排除。

730/a0、triangle H2 及整数谱 8 的条件几何情况均不计新增谱。整数谱 8（一般源 36）仍未被本联合排除。

## 来源与重放

所有源编号都是 1718 源多项式列表的一基位置，谱键为原始降幂系数的紧凑 JSON 字节 SHA-256。程序核对旧 1125 集合、两个新增集合、原始系数和审计指纹，并拒绝任何重复计数。新的输入快照保留 B16 最终普通生产字节及全部外部证据哈希；不依赖未来移动的生产文件：

```sh
UV_CACHE_DIR=/private/tmp/equiangular-uv-cache uv run --no-project python research/equiangular-lines-dimension-18/work/spectral_exclusion_summary_projection.py
```

| 顶层输入 | SHA-256 |
| --- | --- |
{hashes}

## 语义

普通删除仍为 `admissible_deletion_complete=true`、`deletion_complete=false`：1214 个同余适用谱全部完成，504 个同余排除谱没有删除 deck。旧 642 普通有理谱的 289/353 简单整数根分类原样继承，不重新分类。

**矩阵存在性仍未解决。** 保留的有理投影配置或允许删除类型联合只是必要条件，不能替代整数计数、符号兼容或 Seidel 矩阵实现。本次只做来源、身份、完整范围和集合运算审计；不运行 LP 或旧数学求解。
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-input", action="store_true")
    parser.add_argument("--screen-sha256")
    parser.add_argument("--screen-audit-sha256")
    args = parser.parse_args()
    started = time.process_time()
    snapshot_path = WORK / (PREFIX + "_input.json")
    if args.freeze_input:
        assert not snapshot_path.exists(), "Refusing replacement of a frozen projection input"
        assert args.screen_sha256 and args.screen_audit_sha256, "Final screen and independent audit hashes required"
        final_screen_hash = {SCREEN: args.screen_sha256, SCREEN_AUDIT: args.screen_audit_sha256}
        inputs = Input()
    else:
        inputs = Input(json.loads(snapshot_path.read_bytes()))
        final_screen_hash = inputs.snapshot["final_screen_sha256"]
    result = assess(inputs, final_screen_hash)
    if args.freeze_input:
        previous = inputs.json(BASE_INPUT)
        snapshot = {"format_version": 1, "frozen_batch": "B17",
                    "scope": "Incremental projection evidence with all eighteen prior summary files unchanged",
                    "final_screen_sha256": final_screen_hash,
                    "embedded_utf8_file": previous["embedded_utf8_file"],
                    "input_sha256": dict(sorted(inputs.checked_sha256.items())),
                    "external_file": sorted(set(inputs.checked_sha256) - set(previous["embedded_utf8_file"])),
                    "replay_rule": "Use unchanged embedded B16 ordinary bytes and pinned external evidence; never refresh from live production files"}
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
    print(json.dumps({"summary_complete": True, "new_excluded_count": result["new_excluded_count"],
                      "excluded_count": result["unconditional_excluded_count"],
                      "remaining_count": result["remaining_count"],
                      "remaining_simple_integer_count": result["remaining_simple_integer_count"],
                      "remaining_no_simple_integer_count": result["remaining_no_simple_integer_count"],
                      "cpu_seconds": time.process_time() - started}, indent=2))


if __name__ == "__main__":
    main()
