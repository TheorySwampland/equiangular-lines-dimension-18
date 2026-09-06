"""Prepare the B25 metadata union; execution requires final root readiness.

The final B24 snapshot and all sixty-six historical summary files are frozen
inputs. No field classification, LP, producer or old mathematical audit runs.
"""

import resource
import signal
import time

if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CPU, (3, 3))

import argparse
from collections import Counter
import json
from pathlib import Path

from spectral_exclusion_summary_next import Input, indexed, key, sha, unique


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_pair_extension"
BASE_PREFIX = "spectral_exclusion_summary_pair_capacity"
BASE, BASE_INPUT, BASE_AUDIT = [BASE_PREFIX + suffix for suffix in (".json", "_input.json", "_audit.json")]
BASE_FILES = {
    BASE_PREFIX + ".py": "6c2115132c021f95753dcdc635d20097ca757497db178877637ac43e96374f66",
    BASE: "d3228d820264c8370eb5a00bf134b0c448b658e61b4dec25e4490ea9f64578c2",
    BASE_INPUT: "a3c46a8fbf35a0c5474ad0f89adfb836a5cf28c4e84a758a88331bd39dc5ec6a",
    BASE_PREFIX + ".md": "588fd672be1df064089fd8844e7ed98005acca9026e796a283d21927559c1516",
    BASE_PREFIX + "_audit.py": "db96f4ad07dedd8b730fcf04c0418d5a8d76271c73fb714fdf0bcb8bed9160f1",
    BASE_AUDIT: "5834b663ad4302a7bfe57529ea15622131f62334d3c1fb18c1161b0c11475fb8",
}
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
TAIL = "spectral_quadratic_field_tail"
PAIR164 = "spectral_number_field_pair_support_164_preflight"
PAIR280 = "spectral_number_field_pair_support_280_preflight"
PAIR12 = "spectral_quadratic_field_no_integer_preflight"
PAIR19 = "spectral_quadratic_field_no_integer_preflight_source19"
PAIR146 = "spectral_number_field_pair_support_146_closure"
COUNT217 = "spectral_quadratic_field_pair_support_217_preflight"
BORDER334 = "spectral_quadratic_field_no_integer_preflight_source334"
UPPER_BOUND_NAVIGATION = "../output/upper-bound.md"
UPPER_BOUND_NAVIGATION_SHA = "277f611f4195cbc7621257657c830ae647c453489d52123e427b655d079d5881"
SIXTY_CONDITIONAL_PROOF = {
    "regularization.md": "a1121e44f4a3065e67db375af2ee920f5f4cc7c9ae67672b8bbe72b08814486c",
    "regularization-cycle.md": "d652fcbc51619c54b768617e1574c9a2d7ec366d62e367715914be1d7140ab5c",
    "regularization-audit.md": "5b86e0aa762b7db80df9c81a4d126a586f56df0af5554af37e41a972eda4e1d1",
    "regularization-support-audit.md": "134e3a416b13da0d4e838d35c703499ca551a57e0a39a99ab6e11d6f12336653",
}
TAIL_ORDER = [80, 263, 282, 23]
BASE_R1_PENDING = {23, 80, 263, 282, 296, 586, 778, 1042}
R1_PENDING = {296, 586, 778, 1042}
CORE_METHOD = ["quadratic_field_norm_frame_tail", "number_field_pair_capacity_source164",
               "number_field_pair_capacity_source280", "quadratic_field_pair_capacity_no_integer"]
OPTIONAL_METHOD = {19: "quadratic_field_residual_capacity_source19", 146: "number_field_projected_graph_rank_source146", 217: "quadratic_field_count_integrality_source217",
                   334: "quadratic_field_border_to_sixty_source334"}
# All four additional proofs have final independent audits and root acceptance.
# The separate execution readiness guard remains false until the unique run GO.
ROOT_ACCEPTED_OPTIONAL_SOURCE_ID = [19, 146, 217, 334]
METHOD = CORE_METHOD + [OPTIONAL_METHOD[sid] for sid in ROOT_ACCEPTED_OPTIONAL_SOURCE_ID]
EXPECTED_CUT = [{282}, {164}, {280}, {12}] + [{sid} for sid in ROOT_ACCEPTED_OPTIONAL_SOURCE_ID]
TAIL_MANIFEST_SHA = "797c86d8ca41e104d577e740875c8da57090c73541565217943fff4e90223bcb"
PAIR280_MANIFEST_SHA = "2a878a7f349f4e356e1ae257e390e0a21e0fd45ba3638bf95a630cbd02f54fd4"
COUNT217_MANIFEST_SHA = "f6a55f3c5006ec76ff5f2181af64eeac737b9b828126e28dbbb690d862ec86d3"
FINAL_READINESS_ACCEPTED = True
# The remaining proof groups are bound only after their independent audits
# and the root's final complete-parent acceptance. This file cannot run yet.
FINAL_SINGLETON_GROUPS = {
    "source164": [PAIR164 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_audit.py", "_audit.json")],
    "source280": [PAIR280 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_closure.md", "_audit.py", "_audit.json", "_run.log", "_manifest.json")],
    "source12": [PAIR12 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_readiness.md", "_execution.md",
        "_numeric_audit.py", "_numeric_audit.json", "_run.log", "_time.txt", "_numeric_audit_run.log", "_numeric_audit_time.txt")],
}
OPTIONAL_SINGLETON_GROUPS = {
    19: [PAIR19 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_execution.md", "_numeric_audit.py", "_numeric_audit.json",
        "_run.log", "_time.txt", "_numeric_audit_run.log", "_numeric_audit_time.txt")],
    146: [PAIR146 + suffix for suffix in (".py", ".json", ".md", "_audit.md", "_numeric_audit.py", "_numeric_audit.json")]
        + ["spectral_number_field_pair_support_146_followon_audit.md"],
    217: [COUNT217 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_closure.md", "_audit.py", "_audit.json", "_run.log", "_audit_run.log", "_manifest.json")],
    334: [BORDER334 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_execution.md", "_numeric_audit.py", "_numeric_audit.json",
        "_run.log", "_time.txt", "_numeric_audit_run.log", "_numeric_audit_time.txt")] + list(SIXTY_CONDITIONAL_PROOF),
}
FINAL_SINGLETON_GROUPS.update({f"source{sid}": OPTIONAL_SINGLETON_GROUPS[sid] for sid in ROOT_ACCEPTED_OPTIONAL_SOURCE_ID})
OPTIONAL_PROOF_TEXT = {
    19: r"""## Source 19 的重复类型残量容量

[完整证明](spectral_quadratic_field_no_integer_preflight_source19.md)、[独立理论审查](spectral_quadratic_field_no_integer_preflight_source19_theory_audit.md) 与[独立数值审计](spectral_quadratic_field_no_integer_preflight_source19_numeric_audit.json) 覆盖全部三个 B22 域叶及此前支撑拒绝。field class `[1]` 的 type `[8]` 与 field class `[2]` 的 type `[27]` 已经排除；唯一存留叶的身份是继承分支 0、原支撑 case 1、旧 rank-two joint class 0、field class `[0]`，完整允许类型为 `[1,4,10,49,82,107]`。

六个普通计数行加一个二次域有符号范数行的乘子 `(-236,0,0,-38,-2,-27,5)/146`，在全部六列上给出 `[0,0,1,0,0,-3]`，在目标上给出 `−12`。故

\[
n_{10}-3n_{107}=-12,\qquad n_{107}\ge4.
\]

type 107 的 `P9`、`P13` 对角为零，`P11` 对角为 `1/8`。该类型实际坐标上的同一个共轭相容切换使加权二次投影块恒为三。因此正半定残量 `R=14P9+16P11+18P13` 的对角为二，非对角至多负二。若该类型有 `k` 个坐标，则

\[
0\le\mathbf1^{\mathsf T}R\mathbf1\le2k-2k(k-1)=2k(2-k),
\]

迫使 `k≤2`，与至少四个矛盾。该计数下界只用非负性，不需要整数性或唯一计数解。独审重建完整六列七行、全部继承身份、计数乘子与 type 107 投影；较早的两个域叶、支撑拒绝及原投影拒绝结论均由固定已审来源继承。""",
    146: r"""## Source 146 的十四点秩矛盾

[最终闭合证明](spectral_number_field_pair_support_146_closure.md)、两份独立理论审查与[独立标量审计](spectral_number_field_pair_support_146_closure_numeric_audit.json) 覆盖全部三个旧帧叶。norm class 7 已由旧帧证明排除，norm class 0 已由旧整数计数证明排除；本次关闭 norm class 3、number-field class 0 的最后一个叶，其身份为继承分支 1、原支撑 case 2、旧奇秩一 joint class 1。

该叶的完整允许域为 `[0,2,3,10,12,16,25,29,44,101,110,132]`。继承 B24 的 `u=w=0` 范围后，新的配对 Cauchy 条件与十二列跨因子正交泛函排除任意同号 type-110 配对，强制 `(t,u,v,w)=(2,0,2,0)`，从而唯一确定计数 `[24,10,0,4,0,10,6,2,1,0,2,0]`。旧 B24 六份局部记录及其当时未排除整父的标志全部保持不变。

取十个 type 16、两个 type 29、两个 type 110，共十四点。切换 type 110 后，三次核余项为 `C′−J=(8/7)bbᵀ+(1/2)aaᵀ`，其中 `a` 指示 type 110，`b` 等于 type 29 指示向量加 `a/4`。因此

\[
R=4I-2A=18P'_{13}+16P'_{11}+12P'_7+\frac87bb^{\mathsf T}+\frac12aa^{\mathsf T}\succeq0.
\]

受限投影秩分别至多 6、3、1，加上两个秩一项，得到 `rank R≤12`。每个奇异连通分量的正 Perron 核强制该分量只有 type 16，三点三角形又被三个独立符号的奇数和排除，所以每个奇异分量至少四点。十个 type-16 点至多产生两个奇异分量，因此 `rank R=12`。

十二列 Gram 因子满列秩迫使 `aᵀR⁺b=0`。但 `a` 非零且位于正定分量上，有限分量的逆矩阵逐项非负，而 `b≥a/4≥0`，所以 `aᵀR⁺b≥aᵀR⁺a/4>0`，矛盾。独立数值审计核对所用新标量、计数、分解与秩常数；Perron 核和逆矩阵的结构推理由独立理论审查覆盖，没有构造未知图或伪逆。""",
    217: r"""## Source 217 的整数计数矛盾

[最终闭合证明](spectral_quadratic_field_pair_support_217_preflight_closure.md) 与[独立数值审计](spectral_quadratic_field_pair_support_217_preflight_audit.json) 覆盖其三个继承分支的全部 179 个联合叶，以及更早的三个支撑拒绝分支。178 叶已经排除，唯一存留叶为继承分支 0、原支撑 case 1、旧奇秩一 joint class 0、joint leaf 4、field class `[4]`。

完整允许类型 `[8,9,20,49,194,211,226,273]` 的八行八列计数系统秩为六，仿射维数二。原来七个普通计数行的整数乘子 `(-13,0,0,1,3,1,3)` 对全部八列的值为 `[0,0,0,0,0,0,16,0]`，对目标的值为 12。因此

\[
16n_{226}=12,\qquad n_{226}=\frac34,
\]

与出现次数必须为整数矛盾。此结论适用于完整计数空间；它没有把旧有理见证的六个正坐标当作全部允许域。source 217 在 R1 二次域范数帧阶段的有理可行结论仍作为历史阶段结果保留，本次整数性证明给出后续全局排除。独审核对原始多项式、完整八列与八行、全部继承身份及整数乘子，不重放旧不可行证书。""",
    334: r"""## Source 334 的六十阶补边矛盾

[补边证明](spectral_quadratic_field_no_integer_preflight_source334.md)、[独立理论审查](spectral_quadratic_field_no_integer_preflight_source334_theory_audit.md) 与[独立标量审计](spectral_quadratic_field_no_integer_preflight_source334_numeric_audit.json) 覆盖其唯一完整 B22 叶：继承分支 0、原支撑 case 1、旧 rank-two joint class 1、field class `[0]`。全部类型为 `[0,2,3,16]`，没有其他继承叶、支撑拒绝或全零遗漏。

完整六行四列计数系统秩为四，唯一解为 `(n₀,n₂,n₃,n₁₆)=(17,40,2,0)`。在同一个共轭相容的 Seidel 切换后，简单二次因子 `q(x)=x²−21x+94` 的特征向量写作 `a+θb`；三个实际出现的类型都满足 `aⱼ+10bⱼ=1`。type 16 的该值为三，但其计数已经证明为零。因此实际全一向量为 `1=a+10b`，位于二次谱空间，且

\[
\mathbf1^{\mathsf T}\mathbf1=59,\qquad
\mathbf1^{\mathsf T}S\mathbf1=414,\qquad
\mathbf1^{\mathsf T}(xI-S)^{-1}\mathbf1=\frac{59x-825}{x^2-21x+94}.
\]

用该全一向量给实际 59 阶 Seidel 矩阵补边。Schur 补与恒等式 `xq(x)−59x+825=(x+5)(x−11)(x−15)` 强制补边矩阵具有特征多项式

\[
\chi_{\widehat S}(x)=(x+5)^{42}(x-11)^{15}(x-15)^3.
\]

这一精确六十阶谱已经由 [regularization](regularization.md)、[四圈证明](regularization-cycle.md) 及两份独立 [投影审查](regularization-audit.md)、[支撑审查](regularization-support-audit.md) 排除。该条件证明只使用指定六十阶谱及 Seidel 几何，最终得到五坐标上不可能的完美匹配，不依赖任何五十九阶候选过滤，所以本次补边论证没有循环依赖。四份证明均以固定 SHA-256 进入本次证据组；标量审计核对计数、域平方、全一泛函、两个矩、预解式及三次因子恒等式。""",
}


class FrozenInput(Input):
    def __init__(self, snapshot=None):
        super().__init__(snapshot)
        self.parsed = {}

    def read(self, name):
        if name != UPPER_BOUND_NAVIGATION:
            return super().read(name)
        if name not in self.cache:
            raw = (WORK / name).read_bytes()
            assert sha(raw) == UPPER_BOUND_NAVIGATION_SHA
            if self.snapshot is not None:
                assert self.snapshot["input_sha256"][name] == UPPER_BOUND_NAVIGATION_SHA
            self.cache[name] = raw
            self.checked_sha256[name] = UPPER_BOUND_NAVIGATION_SHA
        return self.cache[name]

    def json(self, name):
        if name not in self.parsed:
            self.parsed[name] = json.loads(self.read(name))
        return self.parsed[name]


def flags(value, names):
    for name in names:
        assert value[name] is True, name


def by_id(rows):
    result = {row["source_id"]: row for row in rows}
    assert len(result) == len(rows)
    return result


def load_baseline(inputs):
    inputs.check_map(BASE_FILES)
    inputs.check(SOURCE, SOURCE_SHA)
    snapshot = inputs.json(BASE_INPUT)
    if inputs.snapshot is None:
        for name, entry in snapshot["embedded_utf8_file"].items():
            raw = entry["content"].encode()
            assert sha(raw) == entry["sha256"] and name not in inputs.cache
            inputs.cache[name] = raw
            inputs.checked_sha256[name] = entry["sha256"]
    base, audit, source = [inputs.json(name) for name in (BASE, BASE_AUDIT, SOURCE)]
    flags(audit, ["audit_complete", "freeze_recommended", "all_1718_coefficient_keys_and_complete_candidate_rows_verified",
                  "all_completed_parent_and_branch_identity_coverage_verified", "all_new_parent_exclusions_have_complete_independent_audit_coverage",
                  "historical_and_current_r1_classification_statuses_distinguished", "pending_parent_status_and_no_exclusion_verified"])
    old_files = dict(audit["previous_sixty_file_sha256"])
    assert len(old_files) == 60 and not set(old_files) & set(BASE_FILES)
    old_files.update(BASE_FILES)
    assert len(old_files) == 66
    assert audit["artifact_sha256"] == {name: digest for name, digest in BASE_FILES.items() if name not in (BASE_AUDIT, BASE_PREFIX + "_audit.py")}
    assert audit["audit_script_sha256"] == BASE_FILES[BASE_PREFIX + "_audit.py"]
    inputs.check_map(old_files)
    assert base["input_sha256"] == snapshot["input_sha256"] == audit["input_sha256"]
    assert len(snapshot["input_sha256"]) == base["checked_input_file_count"] == audit["checked_input_file_count"] == 2214
    assert len(snapshot["embedded_utf8_file"]) == 2
    for name, entry in snapshot["embedded_utf8_file"].items():
        assert sha(entry["content"].encode()) == entry["sha256"] == snapshot["input_sha256"][name]
        inputs.check(name, entry["sha256"])
    inputs.check_map(snapshot["input_sha256"])
    assert set(snapshot["external_file"]) == set(snapshot["input_sha256"]) - set(snapshot["embedded_utf8_file"])
    flags(base, ["summary_complete", "source_enumeration_complete", "admissible_deletion_complete"])
    assert base["source_sha256"] == audit["source_sha256"] == SOURCE_SHA
    assert source["complete"] is True and source["polynomial_count"] == base["source_count"] == audit["source_count"] == 1718
    coefficients = {i: row["coefficient"] for i, row in enumerate(source["polynomial"], 1)}
    keys = {i: key(value) for i, value in coefficients.items()}
    unique(list(keys.values()))
    all_id = set(keys)
    rows = indexed(base["candidate"], keys)
    assert set(rows) == all_id
    for sid, row in rows.items():
        assert row["F_coefficient_descending"] == coefficients[sid]
    excluded, remaining = unique(base["excluded_source_id"]), unique(base["remaining_source_id"])
    assert len(excluded) == base["unconditional_excluded_count"] == audit["unconditional_excluded_count"] == 1688
    assert len(remaining) == base["remaining_count"] == audit["remaining_count"] == 30
    assert excluded.isdisjoint(remaining) and excluded | remaining == all_id
    methods = {name: unique(ids) for name, ids in base["method_source_id"].items()}
    assert set.union(*methods.values()) == excluded and sum(map(len, methods.values())) == len(excluded)
    for sid, row in rows.items():
        assert row["remain"] == (sid in remaining)
        assert set(row["exclusion_method"]) == {name for name, ids in methods.items() if sid in ids}
    simple = {sid for sid, row in rows.items() if row["simple_integer_classification"] == "has-simple-integer-root"}
    no_simple = {sid for sid, row in rows.items() if row["simple_integer_classification"] == "no-simple-integer-root"}
    high_only = unique(base["profile_high_degree_only_source_id"])
    assert len(simple) == 289 and len(no_simple) == 353 and not simple & no_simple
    assert remaining <= simple | no_simple
    assert len(remaining & simple) == base["remaining_simple_integer_count"] == 21
    assert len(remaining & no_simple) == base["remaining_no_simple_integer_count"] == 9
    assert len(high_only) == 258 and not high_only & remaining
    assert base["remaining_high_degree_only_count"] == 0 and base["remaining_no_simple_integer_with_simple_quadratic_count"] == 9
    assert base["ordinary_pending_count"] == 0 and base["deletion_complete"] is False
    assert set(base["new_evidence_pending_source_id"]) == BASE_R1_PENDING
    r1 = base["r1_quadratic_cumulative_coverage"]
    assert r1 == audit["r1_quadratic_cumulative_coverage"]
    assert r1["completed_parent_count"] == 20 and r1["pending_parent_count"] == 8 and r1["selected_parent_count"] == 28
    assert r1["assessment_complete"] is False and r1["independent_audit_complete"] is False
    assert set(r1["pending_source_id"]) == BASE_R1_PENDING
    return {"base": base, "audit": audit, "snapshot": snapshot, "old_file_sha256": old_files,
            "rows": rows, "coefficient": coefficients, "keys": keys, "all_id": all_id,
            "excluded": excluded, "remaining": remaining, "methods": methods,
            "simple": simple, "no_simple": no_simple, "high_only": high_only, "r1": r1}


def ordinary_identity(inputs, baseline, source_id, name, digest):
    row = baseline["rows"][source_id]
    assert name == row["ordinary_record_file"] and digest == row["ordinary_record_sha256"]
    assert Path(name).stem == baseline["keys"][source_id]
    inputs.check(name, digest)
    ordinary = inputs.json(name)
    assert ordinary["complete"] is True and ordinary["F_coefficient"] == baseline["coefficient"][source_id]
    return ordinary


def family(source_file, audit_file, selected, completed, excluded, metadata, coverage):
    selected, completed, excluded = map(set, (selected, completed, excluded))
    assert excluded <= completed <= selected
    pending, retained = selected - completed, completed - excluded
    return {"selected": selected, "completed": completed, "pending": pending,
            "excluded": excluded, "retained": retained, "metadata": metadata,
            "parent_source_file": {sid: source_file for sid in completed},
            "coverage": {"source_file": source_file, "audit_file": audit_file,
                         "selected_source_id": sorted(selected), "completed_source_id": sorted(completed),
                         "pending_source_id": sorted(pending), "excluded_source_id": sorted(excluded),
                         "retained_source_id": sorted(retained), "assessment_complete": not pending,
                         "independent_audit_complete": not pending, "completed_scope_assessment_complete": True,
                         "completed_scope_independent_audit_complete": True, **coverage}}


def check_tail(inputs, baseline):
    profile, frame, audit = [inputs.json(TAIL + suffix) for suffix in ("_profile.json", "_frame.json", "_audit.json")]
    for data, suffix in ((profile, "_profile.py"), (frame, "_frame.py")):
        flags(data, ["complete", "assessment_complete"])
        assert data["failure"] is None and data["selected_source_id"] == data["completed_source_id"] == TAIL_ORDER
        assert data["pending_source_id"] == [] and data["completed_parent_count"] == 4
        assert data["uses_parent_union_as_feasibility_domain"] is False and data["combines_alternative_branches"] is False
        inputs.check(TAIL + suffix, data["producer_sha256"])
        inputs.check_map(data["input_sha256"])
    flags(audit, ["audit_complete", "profile_audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified",
                  "all_selected_parents_audited", "full_ordinary_rows_and_signed_norm_rows_checked",
                  "full_two_by_two_frame_reconstruction_checked", "all_cartesian_signatures_and_all_zero_omissions_checked"])
    assert audit["audit"] == "pass" and audit["failure"] is None
    assert audit["selected_source_id"] == audit["completed_source_id"] == TAIL_ORDER and audit["pending_source_id"] == []
    assert audit["profile_file"] == TAIL + "_profile.json" and audit["frame_file"] == TAIL + "_frame.json"
    assert audit["artifact_sha256"] == {TAIL + "_profile.json": audit["profile_sha256"], TAIL + "_frame.json": audit["source_sha256"]}
    inputs.check_map(audit["artifact_sha256"])
    inputs.check(TAIL + "_audit.py", audit["auditor_sha256"])
    for key_name, values in (("verified_profile_input_sha256", profile["input_sha256"]), ("verified_frame_input_sha256", frame["input_sha256"])):
        assert audit[key_name] == values
        inputs.check_map(values)
    inputs.check(audit["scope_file"], audit["scope_sha256"])
    for name, count in (("frozen_b23_artifact_sha256", 20), ("frozen_b24_artifact_sha256", 18)):
        assert len(audit[name]) == count
        inputs.check_map(audit[name])
    full_domain = unique(audit["full_r1_quadratic_domain_source_id"])
    previous = unique(baseline["r1"]["completed_source_id"])
    assert full_domain == set(baseline["r1"]["selected_source_id"]) and len(full_domain) == 28
    assert len(previous) == 20 and previous.isdisjoint(TAIL_ORDER)
    assert audit["preceding_completed_source_id"] == sorted(previous)
    assert audit["preceding_excluded_source_id"] == baseline["r1"]["norm_frame_excluded_source_id"]
    assert audit["collection_completed_source_id"] == sorted(previous | set(TAIL_ORDER))
    assert audit["collection_pending_source_id"] == sorted(R1_PENDING)
    assert R1_PENDING | set(TAIL_ORDER) == BASE_R1_PENDING
    assert profile["collection_completed_source_id"] == audit["collection_completed_source_id"] == frame["classification_collection_completed_source_id"]
    assert profile["collection_pending_source_id"] == audit["collection_pending_source_id"] == frame["classification_collection_pending_source_id"]
    assert audit["collection_classification_complete"] is False and profile["collection_classification_complete"] is False
    assert audit["excluded_source_id"] == frame["excluded_source_id"] == [282]
    assert audit["retained_source_id"] == frame["retained_source_id"] == [80, 263, 23]
    pr, fr, ar = [by_id(data["candidate"]) for data in (profile, frame, audit)]
    assert set(pr) == set(fr) == set(ar) == set(TAIL_ORDER)
    leaves = []
    identity_fields = ["inherited_branch_index", "support_case_index", "family", "source_file", "source_sha256", "projection_joint_class_index"]
    for sid in TAIL_ORDER:
        p, f, checked = pr[sid], fr[sid], ar[sid]
        flags(p, ["complete"])
        flags(f, ["complete"])
        assert checked["profile_audit"] == checked["frame_audit"] == "pass"
        assert checked["excluded"] == f["excluded"] == (sid == 282)
        assert checked["retained_union_deletion_index"] == f["retained_union_deletion_index"]
        ordinary_identity(inputs, baseline, sid, p["ordinary_record_file"], p["ordinary_record_sha256"])
        assert p["ordinary_record_file"] == f["ordinary_record_file"] and p["ordinary_record_sha256"] == f["ordinary_record_sha256"]
        assert p["support_rejected_branch"] == checked["inherited_support_rejected_branch"]
        assert len(p["branch"]) == len(f["branch"]) == checked["inherited_branch_count"]
        local = []
        for pb, fb in zip(p["branch"], f["branch"]):
            identity = fb["inherited_projection_identity"]
            assert identity == {name: pb[name] for name in identity_fields}
            inputs.check(identity["source_file"], identity["source_sha256"])
            assert fb["before_field_allowed_deletion_index"] == pb["allowed_deletion_index"]
            assert fb["omitted_all_zero_joint_class"] == pb["omitted_joint_class"]
            assert len(fb["leaf"]) == len(pb["joint_class"])
            for index, (pl, fl) in enumerate(zip(pb["joint_class"], fb["leaf"])):
                assert fl["joint_leaf_index"] == index
                assert pl["field_class_index_by_factor"] == fl["field_class_index_by_factor"]
                assert pl["allowed_deletion_index"] == fl["allowed_deletion_index"]
                assert fl["configuration"]["status"] in ("infeasible", "rationally feasible")
                local.append({"inherited_projection_identity": identity, "joint_leaf_index": index,
                              "field_class_index_by_factor": fl["field_class_index_by_factor"],
                              "allowed_deletion_index": fl["allowed_deletion_index"],
                              "configuration_status": fl["configuration"]["status"]})
        assert local == checked["verified_leaf_identity"] and len(local) == checked["verified_joint_leaf_count"]
        leaves.extend({"source_id": sid, **row} for row in local)
    statistic_fields = ["completed_parent_count", "completed_joint_leaf_count", "completed_allowed_column_count", "completed_norm_frame_row_count",
                        "rational_witness_count", "farkas_certificate_count", "retained_union_type_count", "retained_leaf_weighted_type_count",
                        "completed_all_zero_omission_count"]
    assert all(audit[name] == frame[name] for name in statistic_fields)
    assert [audit[name] for name in statistic_fields] == [4, 1121, 1355, 1293, 5, 1116, 42, 47, 5636]
    assert audit["fractional_rational_witness_count"] == 2 and audit["rational_witness_full_two_by_two_frame_identity_count"] == 5
    assert len(leaves) == 1121 and sum(len(row["allowed_deletion_index"]) for row in leaves) == 1355
    assert audit["profile_statistic"] == {name: profile[name] for name in audit["profile_statistic"]}
    metadata = {sid: {"retained_union_deletion_index": fr[sid]["retained_union_deletion_index"]} for sid in TAIL_ORDER}
    return family(TAIL + "_frame.json", TAIL + "_audit.json", BASE_R1_PENDING, TAIL_ORDER, {282}, metadata,
                  {"completion_kind": "independently audited saved numerical certificates", "scope_file": audit["scope_file"],
                   "full_r1_domain_source_id": sorted(full_domain), "previous_completed_source_id": sorted(previous),
                   "cumulative_completed_source_id": audit["collection_completed_source_id"],
                   "cumulative_pending_source_id": audit["collection_pending_source_id"], "verified_leaf_identity": leaves,
                   "statistic": {name: audit[name] for name in statistic_fields}, "profile_statistic": audit["profile_statistic"],
                   "integer_rational_witness_count": 3, "fractional_rational_witness_count": 2})


def check164(inputs, baseline):
    data = inputs.json(PAIR164 + ".json")
    audit = inputs.json(PAIR164 + "_audit.json")
    flags(data, ["assessment_complete", "complete_inherited_surviving_leaf_coverage_verified",
                 "inherited_projection_source_and_support_case_binding_verified", "excluded"])
    flags(audit, ["audit_complete", "source164_excluded", "complete_inherited_surviving_leaf_coverage_verified",
                  "all_eleven_producer_input_sha256_verified", "producer_program_and_output_sha256_verified",
                  "all_producer_count_projector_capacity_and_pair_claims_verified"])
    assert data["source_id"] == audit["source_id"] == 164
    assert data["new_excluded_parent_source_id"] == audit["new_excluded_parent_source_id"] == [164]
    assert data["independent_numerical_audit_complete"] is False
    inputs.check(PAIR164 + ".py", data["producer_sha256"])
    inputs.check(PAIR164 + "_audit.py", audit["auditor_sha256"])
    inputs.check_map(data["input_sha256"])
    inputs.check_map(audit["verified_input_sha256"])
    for name in ("norm_joint_class_index", "number_field_class_index", "inherited_projection_identity",
                 "incoming_feasible_frame_leaf_identity", "allowed_deletion_index"):
        assert data[name] == audit[name]
    assert data["norm_joint_class_index"] == data["number_field_class_index"] == 0
    assert data["incoming_feasible_frame_leaf_identity"] == [[164, 0, 0]]
    identity = data["inherited_projection_identity"]
    assert identity == {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one",
        "source_file": "spectral_rank_one_odd.json", "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
        "projection_joint_class_index": 0}
    allowed = [0, 1, 11, 19, 20, 28, 29, 45, 74, 144, 181, 233, 267]
    assert data["allowed_deletion_index"] == allowed
    count, checked = data["count"], audit["count"]
    assert count["full_ordinary_plus_frame_column_by_allowed_index"] == checked["full_original_column_in_allowed_order"]
    assert count["full_ordinary_plus_frame_target"] == checked["full_original_target"]
    assert len(checked["full_original_column_in_allowed_order"]) == 13 and len(checked["full_original_target"]) == 13
    assert all(len(column) == 13 for column in checked["full_original_column_in_allowed_order"])
    assert count["equality_coefficient_rank"] == checked["original_coefficient_rank"] == 8
    assert count["equality_affine_dimension"] == checked["original_affine_dimension"] == 5
    assert count["free_count_deletion_index"] == checked["free_count_deletion_index"] == [74, 144, 181, 233, 267]
    assert len(count["two_original_row_identity"]) == len(checked["two_verified_original_row_identity"]) == 2
    for original, verified in zip(count["two_original_row_identity"], checked["two_verified_original_row_identity"]):
        assert original["leading_deletion_index"] == verified["leading_deletion_index"]
        assert original["original_row_multiplier"] == verified["original_row_multiplier"]
        assert list(map(str, original["coefficient_in_allowed_order"])) == verified["full_column_evaluation"]
        assert str(original["target"]) == verified["target_evaluation"]
    flags(count, ["both_original_row_multiplier_identities_verified"])
    flags(checked, ["both_saved_thirteen_original_row_multipliers_verified"])
    for name, value in (("type0_count_lower_bound_from_nonnegativity", 10), ("type267_forced_count_by_zero_pair", 0),
                        ("type233_count_lower_bound_after_type267_zero", 4), ("type233_count_upper_bound_from_same_type_capacity", 2)):
        assert count[name] == checked[name] == value
    assert data["kernel_type_pair_count_evaluated"] == audit["kernel_type_pair_count_evaluated"] == 2
    assert data["prescribed_kernel_type_pair"] == audit["prescribed_kernel_type_pair"] == [[267, 0], [233, 233]]
    zero, zero_audit = data["zero_pair"], audit["zero_pair"]
    assert zero["deletion_index"] == zero_audit["deletion_index"] == [267, 0]
    assert zero["weighted_cubic_entry"] == zero_audit["weighted_cubic_entry_from_newton_trace"] == "0"
    assert zero["type267_E7_E11_E13_diagonal"] == zero_audit["type267_E7_E11_E13_diagonal"] == ["0"] * 3
    flags(zero, ["type267_entire_residual_row_zero", "type267_rational_projector_entire_row_zero",
                 "contradiction_to_off_diagonal_in_minus_one_plus_one", "type267_count_forced_zero"])
    flags(zero_audit, ["zero_projector_row_forces_seidel_entry_zero_if_type267_present"])
    assert zero_audit["type267_forced_count"] == 0
    pair, pair_audit = data["same_type_pair"], audit["same_type_pair"]
    assert pair["deletion_index"] == pair_audit["deletion_index"] == [233, 233]
    assert pair["weighted_cubic_entry"] == pair_audit["weighted_cubic_entry_from_newton_trace"] == "2"
    for name, expected in (("equal_lambda7_sign_known_spectral_entry", "10/3"), ("residual_diagonal", "5/3"),
                           ("cauchy_forced_seidel_entry_lower_bound", "5/3"), ("each_sign_class_capacity", 1), ("total_type_capacity", 2)):
        assert pair[name] == pair_audit[name] == expected
    assert pair["independent_lambda7_sign_classes"] == pair_audit["sign_class_count"] == 2
    assert pair["forced_count_lower_bound_after_zero_pair"] == pair_audit["count_lower_bound_after_zero_pair"] == 4
    flags(pair_audit, ["same_type_cubic_entry_constant_after_common_switch", "both_principal_minor_values_negative", "count_lower_bound_exceeds_capacity"])
    incoming_number_field_leaf(inputs, baseline, 164, 0, 0, identity, allowed)
    return family(PAIR164 + ".json", PAIR164 + "_audit.json", {164}, {164}, {164},
                  {164: {"retained_union_deletion_index": []}},
                  {"completion_kind": "independently audited complete-leaf count and two-pair capacity certificate",
                   "verified_leaf_identity": [{"source_id": 164, "norm_joint_class_index": 0, "number_field_class_index": 0,
                        "inherited_projection_identity": identity, "allowed_deletion_index": allowed}],
                   "complete_count_row_count": 13, "complete_count_column_count": 13, "row_rank": 8, "affine_dimension": 5,
                   "count_certificate": checked["two_verified_original_row_identity"], "zero_pair_certificate": zero_audit,
                   "same_type_capacity_certificate": pair_audit,
                   "historical_producer_independent_numerical_audit_complete": False, "whole_parent_excluded": True})


def incoming_number_field_leaf(inputs, baseline, sid, norm_index, field_index, projection_identity, allowed):
    source = inputs.json("spectral_number_field_projection_frame_extension.json")
    audit = inputs.json("spectral_number_field_projection_frame_extension_audit.json")
    flags(source, ["assessment_complete"])
    flags(audit, ["audit_complete", "audited_assessment_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"])
    incoming, checked = [by_id(value["candidate"])[sid] for value in (source, audit)]
    flags(incoming, ["complete"])
    flags(checked, ["audit_complete", "complete_feasible_class_coverage_verified"])
    assert incoming["excluded"] is False and checked["excluded"] is False
    assert len(incoming["branch"]) == len(checked["branch"]) == 1
    branch, verified = incoming["branch"][0], checked["branch"][0]
    for item in (branch, verified):
        assert item["norm_joint_class_index"] == norm_index and item["number_field_class_index"] == field_index
        assert item["inherited_projection_identity"] == projection_identity and item["allowed_deletion_index"] == allowed
        assert item["configuration"]["status"] == "rationally feasible"
    flags(verified, ["full_projection_source_and_support_case_binding_verified", "square_root_source_and_square_identity_verified",
                     "trace_form_and_inverse_verified", "all_frame_outer_products_and_target_verified"])
    ordinary_identity(inputs, baseline, sid, incoming["ordinary_record_file"], incoming["ordinary_record_sha256"])
    return incoming


def check280(inputs, baseline):
    data = inputs.json(PAIR280 + ".json")
    audit = inputs.json(PAIR280 + "_audit.json")
    flags(data, ["assessment_complete", "producer_certificate_complete", "complete_sole_leaf_coverage_verified"])
    flags(audit, ["audit_complete", "source_280_excluded_by_verified_certificate", "complete_sole_leaf_verified"])
    assert data["source_id"] == audit["source_id"] == 280
    assert data["independent_audit_complete"] is False and data["source_exclusion_pending_independent_audit"] is True
    inputs.check(PAIR280 + ".py", data["producer_sha256"])
    inputs.check(PAIR280 + "_audit.py", audit["auditor_sha256"])
    inputs.check_map(data["verified_input_sha256"])
    inputs.check_map(audit["verified_input_sha256"])
    identity = data["leaf_identity"]
    assert identity["norm_joint_class_index"] == 7 and identity["number_field_class_index"] == 0
    assert identity["inherited_projection_identity"] == {"inherited_branch_index": 2, "support_case_index": 6,
        "family": "rank_one", "source_file": "spectral_rank_one_odd.json",
        "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e", "projection_joint_class_index": 5}
    allowed = [0, 13, 21, 24, 36, 249, 393, 711, 742, 874, 933]
    assert data["allowed_deletion_index"] == audit["allowed_deletion_index"] == allowed
    assert len(data["full_count_matrix"]) == 13 and all(len(row) == 11 for row in data["full_count_matrix"])
    assert len(data["full_count_target"]) == 13 and audit["count_matrix_dimension"] == [13, 11]
    assert data["row_rank"] == data["augmented_rank"] == 7 and data["affine_dimension"] == 4
    assert data["unordered_pair_count"] == audit["kernel_pair_verified_count"] == 66
    assert data["fixed_local_case_count"] == audit["local_three_sign_condition_verified_count"] == 528
    certificate = audit["closure_certificate"]
    frame = data["frame_multiplier_certificate"]
    assert certificate["frame_multiplier"] == frame["multiplier"] == ["0", "-2", "-42", "-11", "-356", "-2625"]
    assert certificate["column_products_in_allowed_order"] == frame["column_evaluation_in_allowed_order"] == ["0"] * 8 + ["128", "0", "0"]
    assert certificate["target_product"] == frame["target_evaluation"] == "256"
    assert certificate["forced_count_type"] == frame["forced_type"] == 742
    assert certificate["forced_count"] == 2 and frame["forced_count"] == "2"
    assert certificate["necessary_capacity"] == data["type742_within_type_capacity"] == 1
    assert certificate["residual_diagonal"] == "1"
    assert certificate["residual_off_diagonal_by_Seidel_sign"] == {"-1": "-5", "1": "-3"}
    assert certificate["residual_two_by_two_determinant_by_Seidel_sign"] == {"-1": "-24", "1": "-8"}
    incoming_number_field_leaf(inputs, baseline, 280, 7, 0, identity["inherited_projection_identity"], allowed)
    return family(PAIR280 + ".json", PAIR280 + "_audit.json", {280}, {280}, {280},
                  {280: {"retained_union_deletion_index": []}},
                  {"completion_kind": "independently audited complete-leaf count and pair-capacity certificate",
                   "verified_leaf_identity": [{"source_id": 280, **identity, "allowed_deletion_index": allowed}],
                   "closure_certificate": certificate, "complete_count_row_count": 13, "complete_count_column_count": 11,
                   "row_rank": 7, "affine_dimension": 4, "historical_producer_independent_audit_complete": False,
                   "historical_producer_source_exclusion_pending_independent_audit": True, "whole_parent_excluded": True})


def check12(inputs, baseline):
    data = inputs.json(PAIR12 + ".json")
    audit = inputs.json(PAIR12 + "_numeric_audit.json")
    flags(data, ["assessment_complete", "parent_excluded", "complete_incoming_coverage_verified"])
    flags(audit, ["audit_complete", "parent_excluded", "complete_incoming_coverage_verified"])
    assert data["source_id"] == audit["source_id"] == 12 and audit["audit"] == "pass"
    assert data["failure"] is None and audit["failure"] is None
    assert data["independent_audit_complete"] is False
    assert audit["source_file"] == PAIR12 + ".json"
    inputs.check(audit["source_file"], audit["source_sha256"])
    assert data["producer_sha256"] == audit["producer_sha256"]
    inputs.check(PAIR12 + ".py", data["producer_sha256"])
    inputs.check(PAIR12 + "_numeric_audit.py", audit["checker_sha256"])
    inputs.check_map(data["input_sha256"])
    inputs.check_map(audit["input_sha256"])
    assert audit["verified_producer_input_sha256"] == data["input_sha256"]
    inputs.check_map(audit["artifact_sha256"])
    assert audit["artifact_sha256"] == {PAIR12 + ".py": data["producer_sha256"], PAIR12 + ".json": audit["source_sha256"]}
    assert audit["verified_leaf_count"] == 2 and audit["verified_retained_leaf_count"] == 1
    assert audit["verified_leaf_identity"] == data["inherited_leaf_identity"]
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_two",
                  "source_file": "spectral_low_rank_projection_screen_record/source-12.json",
                  "source_sha256": "e5e42232fde1fa6b70e18279c7d63e3b209da690ae55cbd6babf23d857b2b28f",
                  "projection_joint_class_index": 5}
    expected = [{"inherited_projection_identity": projection, "joint_leaf_index": 0,
                 "field_class_index_by_factor": [0], "allowed_deletion_index": [0, 4, 6, 10, 47], "configuration_status": "rationally feasible"},
                {"inherited_projection_identity": projection, "joint_leaf_index": 1,
                 "field_class_index_by_factor": [1], "allowed_deletion_index": [25], "configuration_status": "infeasible"}]
    assert data["inherited_projection_identity"] == projection and data["inherited_leaf_identity"] == expected
    assert data["earlier_rejected_leaf_inherited_without_replay"] == [1]
    allowed = [0, 4, 6, 10, 47]
    assert data["allowed_deletion_index"] == allowed
    assert data["unique_count_by_allowed_index"] == audit["unique_count_by_allowed_index"] == ["3", "36", "9", "6", "5"]
    assert len(data["full_column_by_allowed_index"]) == 5 and all(len(column) == 7 for column in data["full_column_by_allowed_index"])
    assert len(data["full_target"]) == 7 and audit["full_count_matrix_shape"] == [7, 5]
    assert data["coefficient_rank"] == data["augmented_rank"] == audit["full_count_matrix_rank"] == 5
    assert data["affine_dimension"] == 0
    assert audit["verified_field_square_identity_count"] == audit["verified_projector_diagonal_type_count"] == 5
    assert audit["verified_weighted_quadratic_unordered_pair_count"] == len(data["unordered_type_kernel"]) == 15
    capacity = data["capacity_certificate"]
    assert capacity == {"all_ones_quadratic_form_upper_at_forced_count": "-60/7", "common_field_switch_only": True,
                        "deletion_index": 47, "forced_count": "5", "maximum_integer_count": 3,
                        "rational_projector_sign_parametrization_used": False, "residual_diagonal": "20/7",
                        "residual_off_diagonal_upper": "-8/7", "residual_projector_coefficient": {"11": 16, "13": 18, "9": 14},
                        "weighted_quadratic_block_value": "15/7", "zero_projector_eigenvalue": [9, 13]}
    assert audit["capacity_upper_bound"] == capacity["all_ones_quadratic_form_upper_at_forced_count"]
    original = inputs.json("spectral_quadratic_field_frame.json")
    old_audit = inputs.json("spectral_quadratic_field_audit.json")
    flags(original, ["assessment_complete"])
    flags(old_audit, ["audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"])
    old, checked = [by_id(value["candidate"])[12] for value in (original, old_audit)]
    flags(old, ["complete"])
    assert old["excluded"] is False and checked["frame_audit"] == checked["profile_audit"] == "pass"
    assert checked["inherited_support_rejected_branch"] == [] and checked["verified_leaf_identity"] == expected
    assert len(old["branch"]) == 1
    branch = old["branch"][0]
    assert branch["inherited_projection_identity"] == projection and branch["omitted_all_zero_joint_class"] == []
    assert branch["before_field_allowed_deletion_index"] == [0, 4, 6, 10, 25, 47] and len(branch["leaf"]) == 2
    for stored, identity in zip(branch["leaf"], expected):
        for name in ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index"):
            assert stored[name] == identity[name]
        assert stored["configuration"]["status"] == identity["configuration_status"]
    assert data["ordinary_record_file"] == old["ordinary_record_file"]
    ordinary_identity(inputs, baseline, 12, old["ordinary_record_file"], old["ordinary_record_sha256"])
    return family(PAIR12 + ".json", PAIR12 + "_numeric_audit.json", {12}, {12}, {12},
                  {12: {"retained_union_deletion_index": []}},
                  {"completion_kind": "independently audited complete-leaf quadratic projector capacity certificate",
                   "verified_leaf_identity": expected, "retained_leaf_closed_by_new_certificate": expected[0],
                   "earlier_rejected_leaf_inherited_without_replay": [1], "complete_count_row_count": 7,
                   "complete_count_column_count": 5, "row_rank": 5, "affine_dimension": 0,
                   "unique_count": audit["unique_count_by_allowed_index"], "capacity_certificate": capacity,
                   "historical_producer_independent_audit_complete": False, "whole_parent_excluded": True})


def check19(inputs, baseline):
    data = inputs.json(PAIR19 + ".json")
    audit = inputs.json(PAIR19 + "_numeric_audit.json")
    flags(data, ["assessment_complete", "parent_excluded", "complete_incoming_coverage_verified"])
    flags(audit, ["audit_complete", "parent_excluded"])
    assert data["source_id"] == audit["source_id"] == 19 and audit["audit"] == "pass"
    assert data["failure"] is None and audit["failure"] is None
    assert data["independent_audit_complete"] is False
    assert data["producer_sha256"] == audit["producer_sha256"]
    inputs.check(PAIR19 + ".py", data["producer_sha256"])
    inputs.check(PAIR19 + ".json", audit["source_sha256"])
    inputs.check(PAIR19 + "_numeric_audit.py", audit["auditor_sha256"])
    assert audit["artifact_sha256"] == {PAIR19 + ".json": audit["source_sha256"]}
    assert data["input_sha256"] == audit["verified_input_sha256"] and len(data["input_sha256"]) == 14
    inputs.check_map(data["input_sha256"])
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_two",
                  "source_file": "spectral_low_rank_projection_screen_record/source-19.json",
                  "source_sha256": "4fddebe7eaaeda10598789cb7c84c758fcecfceb2e436f52d4d91111a0a56599",
                  "projection_joint_class_index": 0}
    allowed = [1, 4, 10, 49, 82, 107]
    expected = [{"inherited_projection_identity": projection, "joint_leaf_index": index,
                 "field_class_index_by_factor": [index], "allowed_deletion_index": domain,
                 "configuration_status": "rationally feasible" if index == 0 else "infeasible"}
                for index, domain in enumerate((allowed, [8], [27]))]
    rejected = [{"support_case_index": 2, "family": "rank_two", "source_file": projection["source_file"], "projection_joint_class_index": 1}]
    assert data["inherited_projection_identity"] == projection
    assert data["inherited_leaf_identity"] == audit["verified_leaf_identity"] == expected
    assert data["inherited_support_rejected_branch"] == audit["verified_inherited_support_rejected_branch"] == rejected
    assert data["earlier_rejected_field_leaf_inherited_without_replay"] == [1, 2]
    assert data["allowed_deletion_index"] == allowed
    original = inputs.json("spectral_quadratic_field_frame.json")
    old_audit = inputs.json("spectral_quadratic_field_audit.json")
    flags(original, ["assessment_complete"])
    flags(old_audit, ["audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"])
    old, checked = [by_id(value["candidate"])[19] for value in (original, old_audit)]
    profile = by_id(inputs.json("spectral_quadratic_field_profile.json")["candidate"])[19]
    flags(old, ["complete"])
    assert old["excluded"] is False and checked["frame_audit"] == checked["profile_audit"] == "pass"
    assert checked["inherited_support_rejected_branch"] == profile["support_rejected_branch"] == rejected
    assert checked["verified_leaf_identity"] == expected and checked["verified_joint_leaf_count"] == 3
    assert len(old["branch"]) == len(profile["branch"]) == checked["inherited_branch_count"] == 1
    branch = old["branch"][0]
    assert branch["inherited_projection_identity"] == projection
    assert branch["before_field_allowed_deletion_index"] == [1, 4, 8, 10, 27, 49, 82, 107]
    assert branch["omitted_all_zero_joint_class"] == profile["branch"][0]["omitted_joint_class"] == []
    assert len(branch["leaf"]) == 3
    for leaf, identity in zip(branch["leaf"], expected):
        for name in ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index"):
            assert leaf[name] == identity[name]
        assert leaf["configuration"]["status"] == identity["configuration_status"]
    assert data["ordinary_record_file"] == old["ordinary_record_file"]
    ordinary_identity(inputs, baseline, 19, old["ordinary_record_file"], old["ordinary_record_sha256"])
    old_projection = inputs.json(projection["source_file"])
    assert old_projection["complete"] is True and old_projection["source_id"] == 19
    inputs.check_map(old_projection["input_sha256"])
    old_joint = [{"projection_joint_class_index": index, "allowed_deletion_index": row["allowed_deletion_index"],
                  "configuration_status": row["configuration"]["status"]} for index, row in enumerate(old_projection["candidate"]["joint_class"])]
    assert old_joint == data["inherited_old_projection_joint_identity"] == audit["verified_old_projection_joint_identity"]
    assert len(old_joint) == 4 and [row["configuration_status"] for row in old_joint] == ["rationally feasible", "rationally feasible", "infeasible", "infeasible"]
    rebuilt = audit["reconstructed_certificate"]
    leaf = branch["leaf"][0]
    assert data["full_column_by_allowed_index"] == rebuilt["full_column_by_allowed_index"] == [list(map(str, column)) for column in leaf["full_column_by_allowed_index"]]
    assert data["full_target"] == rebuilt["full_target"] == leaf["full_target"]
    assert len(data["full_column_by_allowed_index"]) == 6 and len(data["full_target"]) == 7
    assert all(len(column) == 7 for column in data["full_column_by_allowed_index"])
    assert data["beta_ascending"] == rebuilt["beta_ascending_by_original_index"] == leaf["factor_frame"][0]["beta_ascending"]
    assert data["count_multiplier"] == rebuilt["normalized_count_multiplier"] == ["-118/73", "0", "0", "-19/73", "-1/73", "-27/146", "5/146"]
    assert data["count_multiplier_column_evaluation"] == rebuilt["count_column_evaluation"] == ["0", "0", "1", "0", "0", "-3"]
    assert data["count_multiplier_target_evaluation"] == rebuilt["count_target_evaluation"] == "-12"
    assert data["type107_count_lower_bound"] == rebuilt["count_lower_bound_type107"] == "4"
    assert data["type107_rational_projector_diagonal"] == {"9": "0", "11": "1/8", "13": "0"}
    assert rebuilt["type107_integer_projector_diagonal_at_9_11_13"] == ["0", "1/8", "0"]
    assert data["type107_weighted_quadratic_block_value"] == rebuilt["type107_weighted_quadratic_trace"] == "3"
    capacity = data["capacity_certificate"]
    assert capacity == audit["verified_capacity_certificate"] == {
        "deletion_index": 107, "count_lower_bound": "4", "count_upper_bound_from_psd": "2", "zero_projector_eigenvalue": [9, 13],
        "residual_projector_coefficient": {"9": 14, "11": 16, "13": 18}, "residual_diagonal": "2", "residual_off_diagonal_upper": "-2",
        "all_ones_upper_polynomial_ascending_in_type_count": ["0", "4", "-2"], "all_ones_upper_at_count_lower_bound": "-16",
        "common_conjugate_switch_on_type107": True, "actual_type107_reference_exists_from_lower_bound": True,
        "rational_projector_sign_parametrization_used": False}
    assert data["full_affine_space_computed"] is False and data["count_integrality_used"] is False
    return family(PAIR19 + ".json", PAIR19 + "_numeric_audit.json", {19}, {19}, {19},
                  {19: {"retained_union_deletion_index": []}},
                  {"completion_kind": "independently audited complete-leaf nonnegative-count and quadratic residual capacity certificate",
                   "verified_leaf_identity": expected, "inherited_support_rejected_branch": rejected,
                   "inherited_old_projection_joint_identity": old_joint,
                   "earlier_rejected_field_leaf_inherited_without_replay": [1, 2], "complete_count_row_count": 7,
                   "complete_count_column_count": 6, "count_multiplier": data["count_multiplier"],
                   "count_multiplier_column_evaluation": data["count_multiplier_column_evaluation"],
                   "count_multiplier_target_evaluation": "-12", "capacity_certificate": capacity,
                   "full_affine_space_computed": False, "count_integrality_used": False,
                   "historical_producer_independent_audit_complete": False, "whole_parent_excluded": True})


def check146(inputs, baseline):
    data = inputs.json(PAIR146 + ".json")
    audit = inputs.json(PAIR146 + "_numeric_audit.json")
    flags(data, ["closure_complete", "source146_norm3_excluded", "source146_whole_parent_excluded",
                 "inherited_source146_norm3_coverage_verified", "inherited_source146_norm0_exclusion_verified",
                 "old_B24_whole_parent_flags_preserved_false", "all13_saved_count_equalities_verified_at_new_count"])
    flags(audit, ["audit_complete", "independent_scalar_arithmetic_pass", "source146_norm3_excluded", "source146_whole_parent_excluded",
                  "all_new_scalar_certificates_verified", "inherited_full_count_and_212_case_audit_verified_without_replay",
                  "full12_new_cross_factor_functional_verified", "same_sign110_pair_contradiction_verified", "new_unique_count_vector_verified",
                  "new_vector_satisfies_all13_inherited_count_equations", "selected_cubic_rank_two_decomposition_verified",
                  "rank_nullity_and_positive_support_scalar_constants_verified", "whole_parent_claim_is_later_than_frozen_B24",
                  "all_B24_six_sha256_preserved"])
    assert data["failure"] is None and audit["failure"] is None
    assert data["source_id"] == audit["source_id"] == 146
    assert data["norm_joint_class_index"] == audit["norm_joint_class_index"] == 3
    assert data["number_field_class_index"] == audit["number_field_class_index"] == 0
    assert data["independent_numeric_audit_complete"] is False and data["canonical_exclusion_updated"] is False
    assert data["producer_sha256"] == audit["expected_producer_sha256"]
    inputs.check(PAIR146 + ".py", data["producer_sha256"])
    inputs.check(PAIR146 + ".json", audit["expected_output_sha256"])
    inputs.check(PAIR146 + "_numeric_audit.py", audit["auditor_sha256"])
    inputs.check_map(data["input_sha256"])
    inputs.check_map(audit["verified_input_sha256"])
    assert len(data["input_sha256"]) == audit["producer_input_sha256_count"] == 180
    assert len(audit["verified_input_sha256"]) == 182
    expected_theory = {"spectral_number_field_pair_support_146_followon_audit.md": "6ab3b4f95560ad7a8f1c7666cd6634029ea3117c94b9a791a608667640006838",
                       PAIR146 + "_audit.md": "e6efd5a5c9ef4be683869e6819c8bd525205d2831b9702c29a89c9d77dbd0232"}
    assert audit["theory_input_sha256"] == expected_theory
    inputs.check_map(expected_theory)
    projection = {"inherited_branch_index": 1, "support_case_index": 2, "family": "rank_one",
                  "source_file": "spectral_rank_one_odd.json", "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
                  "projection_joint_class_index": 1}
    coverage = audit["inherited_coverage"]
    assert data["inherited_projection_identity"] == coverage["inherited_projection_identity"] == projection
    assert coverage["source_id"] == 146
    flags(coverage, ["norm0_exclusion_inherited", "norm7_infeasibility_inherited", "norm3_complete_original_leaf_inherited", "u_zero_and_w_zero_inherited"])
    assert coverage["historical_preflight_whole_parent_exclusion_flag"] is False
    allowed = [0, 2, 3, 10, 12, 16, 25, 29, 44, 101, 110, 132]
    assert data["allowed_deletion_index"] == allowed
    original = inputs.json("spectral_number_field_projection_frame_extension.json")
    original_audit = inputs.json("spectral_number_field_projection_frame_extension_audit.json")
    old, checked = [by_id(value["candidate"])[146] for value in (original, original_audit)]
    flags(old, ["complete"])
    flags(checked, ["audit_complete", "complete_feasible_class_coverage_verified"])
    assert old["excluded"] is False and checked["excluded"] is False
    old_status = [[row["norm_joint_class_index"], row["number_field_class_index"], row["configuration"]["status"]] for row in old["branch"]]
    checked_status = [[row["norm_joint_class_index"], row["number_field_class_index"], row["configuration"]["status"]] for row in checked["branch"]]
    assert old_status == checked_status == coverage["complete_parent_branch_status"] == [[0, 0, "rationally feasible"], [3, 0, "rationally feasible"], [7, 0, "infeasible"]]
    assert data["inherited_frame_leaf_status"] == [[0, 0, "closed by older count integrality"], [3, 0, "closed here"], [7, 0, "older frame infeasibility"]]
    norm3 = old["branch"][1]
    assert norm3["inherited_projection_identity"] == projection and norm3["allowed_deletion_index"] == allowed
    partial = inputs.json("spectral_number_field_pair_support_146_preflight.json")
    partial_audit = inputs.json("spectral_number_field_pair_support_146_preflight_numeric_audit.json")
    flags(partial, ["preflight_complete"])
    flags(partial_audit, ["audit_complete", "independent_arithmetic_pass", "complete_source146_norm3_leaf_coverage_verified",
                          "norm0_exclusion_inherited_without_replaying_arithmetic", "w0_retained"])
    assert partial["source146_excluded"] is False and partial_audit["source146_whole_parent_excluded"] is False
    cross_audit = inputs.json("spectral_number_field_cross_factor_audit.json")
    flags(cross_audit, ["audit_complete"])
    norm0 = cross_audit["source146_norm0_integrality"]
    assert norm0["source_id"] == 146 and norm0["norm_joint_class_index"] == norm0["number_field_class_index"] == 0
    flags(norm0, ["leaf_excluded", "integer_count_impossible"])
    assert norm0["source_excluded"] is False
    assert norm0["inherited_projection_identity"] == old["branch"][0]["inherited_projection_identity"]
    assert norm0["allowed_deletion_index"] == old["branch"][0]["allowed_deletion_index"]
    ordinary_identity(inputs, baseline, 146, old["ordinary_record_file"], old["ordinary_record_sha256"])
    fresh = audit["fresh_scalar_certificate"]
    assert data["forced_t_u_v_w"] == fresh["forced_parameter_t_u_v_w"] == [2, 0, 2, 0]
    assert data["forced_count_in_allowed_order"] == fresh["forced_count_in_allowed_order"] == [24, 10, 0, 4, 0, 10, 6, 2, 1, 0, 2, 0]
    for left, right in (("selected_type_order", "selected_type_order"), ("selected_weighted_cubic_kernel", "selected_weighted_cubic_kernel"),
                        ("selected_16P11_diagonal", "scaled_E11_diagonal"), ("selected_18P13_diagonal", "scaled_E13_diagonal"),
                        ("selected_12P7_diagonal", "scaled_E7_diagonal")):
        assert data[left] == fresh[right]
    pair = data["same_sign_110_pair_certificate"]
    for left, right in (("18P13_same_sign_110_pair_entry", "same_sign_110_inner_product"),
                        ("110_pair_sum_squared_norm", "same_sign_110_pair_sum_squared_norm"),
                        ("16_to_110_pair_sum_inner_product", "pair_sum_to_opposite16_inner_product"),
                        ("negative_pair_sum_Cauchy_margin", "pair_sum_Cauchy_margin"),
                        ("cross_factor_functional_ascending", "full12_functional_ascending"),
                        ("n16_minus_n25_affine_constant_t_u_v_w", "count_difference_constant_t_u_v_w"),
                        ("capacity_excess_affine_constant_t_u_v_w", "signed_sum_capacity_excess_constant_t_u_v_w")):
        assert pair[left] == fresh[right]
    assert pair["full12_signed_beta_column_evaluation"] == list(map(str, fresh["full12_functional_evaluation"]))
    assert pair["capacity_excess_after_u_w_zero"] == 2 and fresh["pair_sum_Cauchy_margin"] == "-16/21"
    rank = data["restricted_projector_certificate"]
    for left, right in (("selected_type_count", "selected_count"), ("switch_by_type", "type_switch"),
                        ("switched_cubic_kernel_minus_J", "switched_weighted_kernel_minus_J"),
                        ("a_indicator110_by_type", "type_a"), ("t_indicator29_by_type", "type_t"),
                        ("b_equals_t_plus_a_over4_by_type", "type_b"), ("remainder_rank_one_coefficient", "rank_two_coefficient"),
                        ("subset_size", "selected_order"), ("Gram_column_budget", "rank_upper"), ("minimum_nullity", "nullity_lower"),
                        ("minimum_singular_component_size", "minimum_singular_component_order"),
                        ("maximum_singular_component_count", "maximum_singular_component_count"), ("forced_rank", "forced_rank")):
        assert rank[left] == fresh[right]
    assert rank["selected_type_count"] == [10, 2, 2]
    assert rank["subset_size"] == 14 and rank["Gram_column_budget"] == rank["forced_rank"] == 12
    assert rank["minimum_nullity"] == rank["maximum_singular_component_count"] == 2
    assert rank["minimum_singular_component_size"] == 4 and rank["singular_component_support_type"] == [16]
    flags(rank, ["remainder_decomposition_verified", "triangle_sign_sum_is_odd", "forced_full_column_rank", "b_componentwise_at_least_a_over4"])
    assert rank["a_squared_norm"] == fresh["a_nonzero_occurrence_count"] == 2
    assert rank["pseudoinverse_cross_required_by_full_column_rank"] == "0"
    assert rank["pseudoinverse_cross_lower_bound"] == "(1/4) a^T R^+ a > 0"
    assert rank["graph_or_unknown_M_matrix_constructed"] is False
    assert audit["Gram_factor_or_pseudoinverse_constructed"] is False
    return family(PAIR146 + ".json", PAIR146 + "_numeric_audit.json", {146}, {146}, {146},
                  {146: {"retained_union_deletion_index": []}},
                  {"completion_kind": "independently audited scalar certificate and complete fourteen-vertex graph proof",
                   "verified_leaf_identity": [{"source_id": 146, "norm_joint_class_index": 3, "number_field_class_index": 0,
                        "inherited_projection_identity": projection, "allowed_deletion_index": allowed}],
                   "all_inherited_frame_leaf_status": data["inherited_frame_leaf_status"], "inherited_coverage": coverage,
                   "theory_input_sha256": expected_theory, "forced_count_in_allowed_order": fresh["forced_count_in_allowed_order"],
                   "same_sign_pair_certificate": pair, "restricted_projector_certificate": rank,
                   "historical_B24_whole_parent_exclusion": False, "historical_producer_independent_numeric_audit_complete": False,
                   "unknown_graph_or_pseudoinverse_constructed": False,
                   "whole_parent_excluded": True})


def check217(inputs, baseline):
    data = inputs.json(COUNT217 + ".json")
    audit = inputs.json(COUNT217 + "_audit.json")
    flags(data, ["assessment_complete", "producer_certificate_complete", "complete_inherited_source_scope_verified", "complete_sole_retained_leaf_verified"])
    flags(audit, ["audit_complete", "assessment_complete", "parent_excluded", "complete_surviving_domain_verified",
                  "independent_full_ordinary_certificate_reconstruction", "independent_raw_F_characteristic_reconstruction"])
    assert data["source_id"] == audit["source_id"] == 217 and audit["status"] == "pass"
    assert data["independent_audit_complete"] is False and data["source_exclusion_pending_independent_audit"] is True
    inputs.check(COUNT217 + ".py", data["producer_sha256"])
    inputs.check(COUNT217 + ".json", audit["producer_json_sha256"])
    inputs.check(COUNT217 + "_audit.py", audit["audit_program_sha256"])
    inputs.check_map(data["verified_input_sha256"])
    inputs.check_map(audit["input_sha256"])
    allowed = [8, 9, 20, 49, 194, 211, 226, 273]
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one",
                  "source_file": "spectral_rank_one_odd.json", "source_sha256": "669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e",
                  "projection_joint_class_index": 0}
    identity = {"inherited_projection_identity": projection, "joint_leaf_index": 4,
                "field_class_index_by_factor": [4], "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}
    assert data["retained_leaf_identity"] == audit["verified_leaf_identity"] == identity
    assert data["allowed_deletion_index"] == allowed
    assert data["old_joint_leaf_count"] == len(data["old_joint_leaf_identity_and_status"]) == len(audit["verified_all_prior_leaf_identity"]) == 179
    assert data["old_infeasible_joint_leaf_count"] == audit["inherited_audited_infeasible_leaf_count"] == 178
    assert data["old_joint_leaf_identity_and_status"] == audit["verified_all_prior_leaf_identity"]
    assert audit["verified_inherited_branch_leaf_count"] == [72, 59, 48]
    assert data["old_support_rejected_branch"] == audit["inherited_audited_support_rejected_branch"]
    assert len(data["old_support_rejected_branch"]) == 3
    old = by_id(inputs.json("spectral_quadratic_field_remaining_frame.json")["candidate"])[217]
    checked = by_id(inputs.json("spectral_quadratic_field_remaining_audit.json")["candidate"])[217]
    profile = by_id(inputs.json("spectral_quadratic_field_remaining_profile.json")["candidate"])[217]
    flags(old, ["complete"])
    assert old["excluded"] is False and checked["profile_audit"] == checked["frame_audit"] == "pass"
    assert checked["verified_leaf_identity"] == data["old_joint_leaf_identity_and_status"]
    assert checked["inherited_support_rejected_branch"] == profile["support_rejected_branch"] == data["old_support_rejected_branch"]
    assert [len(branch["leaf"]) for branch in old["branch"]] == [72, 59, 48]
    rebuilt_identity = []
    for branch in old["branch"]:
        for leaf in branch["leaf"]:
            rebuilt_identity.append({"inherited_projection_identity": branch["inherited_projection_identity"],
                "joint_leaf_index": leaf["joint_leaf_index"], "field_class_index_by_factor": leaf["field_class_index_by_factor"],
                "allowed_deletion_index": leaf["allowed_deletion_index"], "configuration_status": leaf["configuration"]["status"]})
    assert rebuilt_identity == data["old_joint_leaf_identity_and_status"]
    assert [row for row in rebuilt_identity if row["configuration_status"] == "rationally feasible"] == [identity]
    ordinary_identity(inputs, baseline, 217, old["ordinary_record_file"], old["ordinary_record_sha256"])
    assert len(data["full_count_matrix"]) == len(data["full_count_target"]) == 8
    assert all(len(row) == 8 for row in data["full_count_matrix"])
    assert list(map(list, zip(*data["full_count_matrix"]))) == audit["full_column_by_allowed_index"]
    assert data["full_count_target"] == audit["full_target"]
    assert data["row_rank"] == data["augmented_rank"] == audit["full_count_rank"] == 6 and data["affine_dimension"] == 2
    certificate = data["ordinary_count_certificate"]
    assert certificate["ordinary_row_multiplier"] == list(map(str, audit["ordinary_multiplier"])) == ["-13", "0", "0", "1", "3", "1", "3"]
    assert certificate["full_eight_row_multiplier"] == certificate["ordinary_row_multiplier"] + ["0"]
    assert certificate["column_evaluation_in_allowed_order"] == audit["ordinary_multiplier_column_product"] == ["0"] * 6 + ["16", "0"]
    assert certificate["target_evaluation"] == audit["ordinary_multiplier_target"] == "12"
    assert certificate["forced_type"] == audit["forced_count"]["deletion_index"] == 226
    assert certificate["forced_count_numerator"] == audit["forced_count"]["numerator"] == 3
    assert certificate["forced_count_denominator"] == audit["forced_count"]["denominator"] == 4
    assert certificate["forced_count"] == "3/4" and certificate["violates_integer_count_requirement"] is True
    return family(COUNT217 + ".json", COUNT217 + "_audit.json", {217}, {217}, {217},
                  {217: {"retained_union_deletion_index": []}},
                  {"completion_kind": "independently audited complete-domain ordinary-count integrality certificate",
                   "verified_leaf_identity": data["old_joint_leaf_identity_and_status"], "sole_retained_leaf_identity": identity,
                   "inherited_support_rejected_branch": data["old_support_rejected_branch"],
                   "inherited_leaf_count": 179, "inherited_infeasible_leaf_count": 178,
                   "complete_count_row_count": 8, "complete_count_column_count": 8, "row_rank": 6, "affine_dimension": 2,
                   "ordinary_count_certificate": certificate, "historical_producer_independent_audit_complete": False,
                   "historical_producer_source_exclusion_pending_independent_audit": True, "whole_parent_excluded": True})


def check334(inputs, baseline):
    data = inputs.json(BORDER334 + ".json")
    audit = inputs.json(BORDER334 + "_numeric_audit.json")
    flags(data, ["assessment_complete", "parent_excluded", "complete_incoming_coverage_verified",
                 "common_field_switch_only", "border_characteristic_factor_identity_verified",
                 "matches_independently_excluded_sixty_spectrum"])
    flags(audit, ["audit_complete", "parent_excluded", "complete_incoming_coverage_verified", "standard_library_only"])
    assert data["source_id"] == audit["source_id"] == 334 and audit["audit"] == "pass"
    assert data["failure"] is None and audit["failure"] is None
    assert data["independent_audit_complete"] is False
    assert audit["source_file"] == BORDER334 + ".json"
    assert data["producer_sha256"] == audit["producer_sha256"]
    inputs.check(BORDER334 + ".py", data["producer_sha256"])
    inputs.check(BORDER334 + ".json", audit["source_sha256"])
    inputs.check(BORDER334 + "_numeric_audit.py", audit["checker_sha256"])
    assert audit["artifact_sha256"] == {BORDER334 + ".py": data["producer_sha256"], BORDER334 + ".json": audit["source_sha256"]}
    assert data["input_sha256"] == audit["verified_producer_input_sha256"] and len(data["input_sha256"]) == 18
    assert len(audit["input_sha256"]) == 21
    inputs.check_map(data["input_sha256"])
    inputs.check_map(audit["input_sha256"])
    assert data["upper_bound_proof_sha256"] == audit["conditional_target_spectrum_proof_sha256"] == SIXTY_CONDITIONAL_PROOF
    inputs.check_map(SIXTY_CONDITIONAL_PROOF)
    assert audit["upper_bound_navigation_sha256"] == UPPER_BOUND_NAVIGATION_SHA
    inputs.check(UPPER_BOUND_NAVIGATION, UPPER_BOUND_NAVIGATION_SHA)
    assert audit["target_spectrum_proof_depends_on_source334_or_59_classification"] is False
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_two",
                  "source_file": "spectral_low_rank_projection_screen_record/source-334.json",
                  "source_sha256": "7719d2808d14b86fa7b83d5e1f396b23d9a2dd28d10833aca0247025b72199e8",
                  "projection_joint_class_index": 1}
    allowed = [0, 2, 3, 16]
    identity = {"inherited_projection_identity": projection, "joint_leaf_index": 0,
                "field_class_index_by_factor": [0], "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}
    assert data["inherited_projection_identity"] == projection
    assert data["inherited_leaf_identity"] == audit["verified_leaf_identity"] == [identity]
    assert data["allowed_deletion_index"] == allowed
    original = inputs.json("spectral_quadratic_field_frame.json")
    old_audit = inputs.json("spectral_quadratic_field_audit.json")
    flags(original, ["assessment_complete"])
    flags(old_audit, ["audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"])
    old, checked = [by_id(value["candidate"])[334] for value in (original, old_audit)]
    profile = by_id(inputs.json("spectral_quadratic_field_profile.json")["candidate"])[334]
    flags(old, ["complete"])
    assert old["excluded"] is False and checked["frame_audit"] == checked["profile_audit"] == "pass"
    assert checked["inherited_support_rejected_branch"] == profile["support_rejected_branch"] == []
    assert checked["verified_leaf_identity"] == [identity] and checked["verified_joint_leaf_count"] == 1
    assert len(old["branch"]) == len(profile["branch"]) == checked["inherited_branch_count"] == 1
    branch = old["branch"][0]
    assert branch["inherited_projection_identity"] == projection and branch["before_field_allowed_deletion_index"] == allowed
    assert branch["omitted_all_zero_joint_class"] == profile["branch"][0]["omitted_joint_class"] == []
    assert len(branch["leaf"]) == 1
    leaf = branch["leaf"][0]
    for name in ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index"):
        assert leaf[name] == identity[name]
    assert leaf["configuration"]["status"] == identity["configuration_status"]
    assert data["ordinary_record_file"] == old["ordinary_record_file"]
    ordinary_identity(inputs, baseline, 334, old["ordinary_record_file"], old["ordinary_record_sha256"])
    assert data["full_column_by_allowed_index"] == [list(map(str, column)) for column in leaf["full_column_by_allowed_index"]]
    assert data["full_target"] == leaf["full_target"] and len(data["full_target"]) == 6
    assert len(data["full_column_by_allowed_index"]) == 4 and audit["full_count_matrix_shape"] == [6, 4]
    assert data["coefficient_rank"] == data["augmented_rank"] == audit["full_count_matrix_rank"] == 4 and data["affine_dimension"] == 0
    assert data["unique_count_by_allowed_index"] == audit["unique_count_by_allowed_index"] == ["17", "40", "2", "0"]
    assert data["active_deletion_index"] == audit["verified_active_type"] == [0, 2, 3]
    assert data["absent_deletion_index"] == audit["verified_absent_type"] == [16]
    assert audit["verified_field_square_identity_count"] == 4
    assert data["beta_ascending"] == leaf["factor_frame"][0]["beta_ascending"]
    assert data["all_ones_coefficient_vector"] == ["1", "10"]
    assert data["all_ones_functional_by_allowed_type"] == {"0": "1", "2": "1", "3": "1", "16": "3"}
    assert data["quadratic_action_matrix_in_coefficient_basis"] == [["0", "1"], ["-94", "21"]]
    assert data["S_all_ones_coefficient_vector"] == ["10", "116"]
    assert data["S_row_sum_by_active_type"] == {"0": "10", "2": "6", "3": "2"}
    assert data["all_ones_squared_norm"] == audit["ones_norm_squared"] == "59"
    assert data["all_ones_S_moment"] == audit["ones_S_ones"] == "414"
    assert data["resolvent_numerator_ascending"] == audit["scalar_resolvent_numerator_ascending"] == ["-825", "59"]
    assert data["resolvent_denominator_ascending"] == ["94", "-21", "1"]
    assert data["border_numerator_ascending"] == audit["border_numerator_ascending"] == ["825", "35", "-21", "1"]
    assert data["border_cubic_factor_descending"] == [[1, 5], [1, -11], [1, -15]]
    assert data["bordered_characteristic_factor"] == [{"multiplicity": 42, "polynomial_descending": [1, 5]},
        {"multiplicity": 15, "polynomial_descending": [1, -11]}, {"multiplicity": 3, "polynomial_descending": [1, -15]}]
    assert data["bordered_Seidel_order"] == 60 and data["bordered_Gram_rank"] == 18 and data["bordered_Gram_zero_multiplicity"] == 42
    assert audit["bordered_Gram_definition"] == "S_hat + 5I"
    return family(BORDER334 + ".json", BORDER334 + "_numeric_audit.json", {334}, {334}, {334},
                  {334: {"retained_union_deletion_index": []}},
                  {"completion_kind": "independently audited complete-leaf all-ones border to an analytically excluded sixty-spectrum",
                   "verified_leaf_identity": [identity], "inherited_support_rejected_branch": [],
                   "complete_count_row_count": 6, "complete_count_column_count": 4, "row_rank": 4, "affine_dimension": 0,
                   "unique_count": audit["unique_count_by_allowed_index"], "active_deletion_index": [0, 2, 3], "absent_deletion_index": [16],
                   "all_ones_coefficient_vector": data["all_ones_coefficient_vector"],
                   "scalar_resolvent_numerator_ascending": audit["scalar_resolvent_numerator_ascending"],
                   "bordered_characteristic_factor": data["bordered_characteristic_factor"],
                   "conditional_target_spectrum_proof_sha256": SIXTY_CONDITIONAL_PROOF,
                   "target_spectrum_proof_depends_on_59_classification": False,
                   "historical_producer_independent_audit_complete": False, "whole_parent_excluded": True})


def check_complete_groups(inputs, final_evidence):
    assert set(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID) <= {19, 146, 217, 334}
    assert ROOT_ACCEPTED_OPTIONAL_SOURCE_ID == sorted(set(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID))
    assert set(FINAL_SINGLETON_GROUPS) == {"source164", "source280", "source12"} | {f"source{sid}" for sid in ROOT_ACCEPTED_OPTIONAL_SOURCE_ID}
    assert all(len(digest) == 64 and set(digest) <= set("0123456789abcdef") for digest in final_evidence.values())
    inputs.check(TAIL + "_input.json", TAIL_MANIFEST_SHA)
    manifest = inputs.json(TAIL + "_input.json")
    flags(manifest, ["manifest_complete", "independent_audit_complete", "frozen_b24_eighteen_unchanged_verified",
                     "frozen_b23_twenty_unchanged_verified", "frozen_b22_six_unchanged_verified",
                     "all_new_scope_profile_frame_audit_input_hashes_verified"])
    assert manifest["selected_source_id"] == TAIL_ORDER
    for name, count in (("frozen_new_artifact_sha256", 17), ("all_input_sha256", 59),
                        ("frozen_b24_artifact_sha256", 18), ("frozen_b23_artifact_sha256", 20), ("frozen_b22_summary_artifact_sha256", 6)):
        assert len(manifest[name]) == count
        inputs.check_map(manifest[name])
    groups = {"tail_r1": sorted(set(manifest["frozen_new_artifact_sha256"]) | {TAIL + "_input.json"}), **FINAL_SINGLETON_GROUPS}
    required = set().union(*(set(names) for names in groups.values()))
    assert sum(len(names) for names in groups.values()) == len(required) and set(final_evidence) == required
    assert final_evidence[TAIL + "_input.json"] == TAIL_MANIFEST_SHA
    assert all(final_evidence[name] == digest for name, digest in manifest["frozen_new_artifact_sha256"].items())
    inputs.check(PAIR280 + "_manifest.json", PAIR280_MANIFEST_SHA)
    pair280 = inputs.json(PAIR280 + "_manifest.json")
    flags(pair280, ["source_excluded", "root_review_accepted", "historical_preflight_completion_flags_preserved"])
    assert pair280["source_id"] == 280 and pair280["count_matrix_dimension"] == [13, 11]
    assert pair280["completion_artifact"] == PAIR280 + "_audit.json"
    flags(inputs.json(pair280["completion_artifact"]), list(pair280["required_completion_field"]))
    pair280_files = {row["file"]: row["sha256"] for row in pair280["file"]}
    assert len(pair280_files) == len(pair280["file"]) == 8
    assert set(pair280_files) | {PAIR280 + "_manifest.json"} == set(groups["source280"])
    inputs.check_map(pair280_files)
    for row in pair280["file"]:
        assert len(inputs.read(row["file"])) == row["byte_count"]
        assert final_evidence[row["file"]] == row["sha256"]
    assert final_evidence[PAIR280 + "_manifest.json"] == PAIR280_MANIFEST_SHA
    if 217 in ROOT_ACCEPTED_OPTIONAL_SOURCE_ID:
        inputs.check(COUNT217 + "_manifest.json", COUNT217_MANIFEST_SHA)
        count217 = inputs.json(COUNT217 + "_manifest.json")
        flags(count217, ["source_excluded", "root_review_accepted", "historical_preflight_completion_flags_preserved"])
        assert count217["source_id"] == 217 and count217["count_matrix_dimension"] == [8, 8]
        assert count217["incoming_joint_leaf_count"] == 179 and count217["incoming_infeasible_joint_leaf_count"] == 178
        assert count217["incoming_support_rejected_branch_count"] == 3
        assert count217["completion_artifact"] == COUNT217 + "_audit.json"
        completed = inputs.json(count217["completion_artifact"])
        assert all(completed[name] == value for name, value in count217["required_completion_field"].items())
        count217_files = {row["file"]: row["sha256"] for row in count217["file"]}
        assert len(count217_files) == len(count217["file"]) == 9
        assert set(count217_files) | {COUNT217 + "_manifest.json"} == set(groups["source217"])
        inputs.check_map(count217_files)
        for row in count217["file"]:
            assert len(inputs.read(row["file"])) == row["byte_count"]
            assert final_evidence[row["file"]] == row["sha256"]
        assert final_evidence[COUNT217 + "_manifest.json"] == COUNT217_MANIFEST_SHA
    inputs.check_map(final_evidence)
    return groups


def combine(baseline, families):
    raw = {name: value["excluded"] for name, value in families.items()}
    assert list(families) == METHOD and list(raw.values()) == EXPECTED_CUT
    raw_union = set.union(*raw.values())
    assert raw_union == {12, 164, 280, 282} | set(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID)
    new_count = 4 + len(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID)
    assert raw_union <= baseline["remaining"] and sum(map(len, raw.values())) == len(raw_union) == new_count
    selected = set.union(*(value["selected"] for value in families.values()))
    completed = set.union(*(value["completed"] for value in families.values()))
    pending = set.union(*(value["pending"] for value in families.values()))
    assert selected <= baseline["remaining"] and len(selected) == 11 + len(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID)
    assert len(completed) == 7 + len(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID)
    assert not pending & completed and pending | completed == selected and pending == R1_PENDING
    assigned = baseline["excluded"] | raw_union
    remaining = baseline["remaining"] - raw_union
    assert len(assigned) == 1688 + new_count and len(remaining) == 30 - new_count
    assert {164, 280, 282} <= baseline["simple"] and {12} <= baseline["no_simple"]
    optional_simple = set(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID) & baseline["simple"]
    optional_no_simple = set(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID) & baseline["no_simple"]
    assert optional_simple | optional_no_simple == set(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID)
    assert len(remaining & baseline["simple"]) == 18 - len(optional_simple)
    assert len(remaining & baseline["no_simple"]) == 8 - len(optional_no_simple)
    assert not remaining & baseline["high_only"]
    methods = {name: set(ids) for name, ids in baseline["methods"].items()}
    assert not set(METHOD) & set(methods)
    methods.update(raw)
    assert set.union(*methods.values()) == assigned and sum(map(len, methods.values())) == len(assigned)
    r1 = families[METHOD[0]]["coverage"]
    r1_completed, r1_domain = [set(r1[name]) for name in ("cumulative_completed_source_id", "full_r1_domain_source_id")]
    r1_norm_excluded = set(baseline["r1"]["norm_frame_excluded_source_id"]) | raw[METHOD[0]]
    assert len(r1_completed) == 24 and len(r1_domain) == 28 and len(r1_norm_excluded) == 16
    assert r1_domain - r1_completed == R1_PENDING
    candidate = []
    for sid in sorted(baseline["all_id"]):
        row = dict(baseline["rows"][sid])
        row["previous_summary_file"] = BASE
        row["previous_summary_status"] = row["status"]
        row["previous_new_parent_exclusion_evidence"] = row.get("new_parent_exclusion_evidence", [])
        row["previous_r1_quadratic_latest_classification_status"] = row["r1_quadratic_latest_classification_status"]
        row["previous_r1_quadratic_latest_classification_complete"] = row["r1_quadratic_latest_classification_complete"]
        row["exclusion_method"] = [name for name, ids in methods.items() if sid in ids]
        row["new_parent_exclusion_evidence"] = [name for name in METHOD if sid in raw[name]]
        row["new_evidence_repeats_baseline_exclusion"] = False
        row["status"] = "excluded" if sid in assigned else "ordinary-feasible"
        row["remain"] = sid in remaining
        for name, value in families.items():
            row[name + "_status"] = ("excluded" if sid in value["excluded"] else "retained" if sid in value["completed"]
                                     else "pending-unexamined" if sid in value["pending"] else "outside-selected-scope")
            row[name + "_parent_complete"] = sid in value["completed"]
            row[name + "_parent_independently_audited"] = sid in value["completed"]
            row[name + "_pending"] = sid in value["pending"]
            if sid in value["completed"]:
                row[name + "_source_file"] = value["parent_source_file"][sid]
                row[name + "_retained_union_deletion_index"] = value["metadata"][sid]["retained_union_deletion_index"]
        row["r1_quadratic_latest_classification_status"] = ("audited-infeasible" if sid in r1_norm_excluded
            else "audited-rationally-feasible" if sid in r1_completed else "pending-unexamined" if sid in R1_PENDING else "outside-full-domain")
        row["r1_quadratic_latest_classification_complete"] = sid in r1_completed
        candidate.append(row)
    cumulative = {"selected_source_id": sorted(r1_domain), "selected_parent_count": 28,
                  "completed_source_id": sorted(r1_completed), "completed_parent_count": 24,
                  "pending_source_id": sorted(R1_PENDING), "pending_parent_count": 4,
                  "assessment_complete": False, "independent_audit_complete": False,
                  "norm_frame_excluded_source_id": sorted(r1_norm_excluded),
                  "norm_frame_retained_source_id": sorted(r1_completed - r1_norm_excluded),
                  "completed_still_globally_remaining_source_id": sorted(r1_completed & remaining),
                  "norm_frame_retained_but_globally_excluded_source_id": sorted((r1_completed - r1_norm_excluded) - remaining),
                  "scope_rule": "Norm-frame retention is a stage result; downstream complete proofs may exclude a parent that passed this rational classification"}
    return {"format_version": 1, "frozen_batch": "B25", "summary_complete": True,
            "source_file": SOURCE, "source_sha256": SOURCE_SHA, "source_count": 1718, "source_enumeration_complete": True,
            "baseline_summary_file": BASE, "baseline_summary_sha256": BASE_FILES[BASE],
            "baseline_audit_file": BASE_AUDIT, "baseline_audit_sha256": BASE_FILES[BASE_AUDIT],
            "previous_sixty_six_summary_files_unchanged": True, "baseline_excluded_count": 1688, "baseline_remaining_count": 30,
            "new_method_priority_order": METHOD, "new_excluded_source_id": sorted(raw_union), "new_excluded_count": new_count,
            "raw_new_evidence_source_id": {name: sorted(ids) for name, ids in raw.items()},
            "new_method_source_id": {name: sorted(ids) for name, ids in raw.items()},
            "new_evidence_raw_exclusion_count": new_count, "new_evidence_union_count": new_count, "new_evidence_duplicate_count": 0,
            "new_evidence_overlap_source_id": {}, "new_evidence_already_excluded_source_id": [], "new_evidence_already_excluded_count": 0,
            "selected_evidence_already_excluded_source_id": [], "selected_evidence_already_excluded_count": 0,
            "new_evidence_selected_source_id": sorted(selected), "new_evidence_selected_parent_count": len(selected),
            "new_evidence_completed_source_id": sorted(completed), "new_evidence_completed_parent_count": len(completed),
            "new_evidence_pending_source_id": sorted(pending), "new_evidence_pending_parent_count": 4,
            "all_selected_new_evidence_parents_examined": False,
            "deduplication_rule": "All root-accepted complete parent exclusions are mutually disjoint final-B24 survivors; four unexamined R1 parents contribute no exclusion",
            "exclusion_method_count": {name: len(ids) for name, ids in methods.items()},
            "method_source_id": {name: sorted(ids) for name, ids in methods.items()},
            "unconditional_excluded_count": len(assigned), "remaining_count": len(remaining), "remaining_ordinary_feasible_count": len(remaining),
            "ordinary_pending_count": 0, "ordinary_completed_count": 1214, "ordinary_excluded_count": 572,
            "ordinary_rationally_feasible_count": 642, "deletion_complete": False, "admissible_deletion_complete": True,
            "simple_integer_classification_domain_count": 642, "simple_integer_spectrum_count": 289, "no_simple_integer_spectrum_count": 353,
            "remaining_simple_integer_count": len(remaining & baseline["simple"]), "remaining_no_simple_integer_count": len(remaining & baseline["no_simple"]),
            "profile_high_degree_only_source_id": sorted(baseline["high_only"]), "remaining_high_degree_only_count": 0,
            "remaining_high_degree_only_source_id": [], "remaining_no_simple_integer_with_simple_quadratic_count": len(remaining & baseline["no_simple"]),
            "r1_quadratic_cumulative_coverage": cumulative,
            "inherited_simple_integer_classification_recomputed": False, "conditional_geometric_cases_counted_as_new_spectra": False,
            "lp_or_old_mathematical_verification_rerun": False, "matrix_existence_status": "unsolved",
            "status_count": dict(sorted(Counter(row["status"] for row in candidate).items())),
            "excluded_source_id": sorted(assigned), "remaining_source_id": sorted(remaining), "candidate": candidate}


def assess(inputs, final_evidence):
    baseline = load_baseline(inputs)
    groups = check_complete_groups(inputs, final_evidence)
    families = {METHOD[0]: check_tail(inputs, baseline), METHOD[1]: check164(inputs, baseline),
                METHOD[2]: check280(inputs, baseline), METHOD[3]: check12(inputs, baseline)}
    optional_check = {19: check19, 146: check146, 217: check217, 334: check334}
    for sid in ROOT_ACCEPTED_OPTIONAL_SOURCE_ID:
        families[OPTIONAL_METHOD[sid]] = optional_check[sid](inputs, baseline)
    result = combine(baseline, families)
    result.update({"scope": "B25 complete-parent union of the four-parent R1 tail, source12,164,280 pair-capacity closures and only the explicitly accepted optional final proofs; four R1 parents remain unexamined",
                   "root_accepted_optional_source_id": ROOT_ACCEPTED_OPTIONAL_SOURCE_ID,
                   "fixed_new_evidence_file_sha256": dict(sorted(final_evidence.items())), "complete_evidence_group_file": groups,
                   "family_coverage": {name: value["coverage"] for name, value in families.items()},
                   "whole_parent_completion_gate": "Every counted parent has complete inherited alternative coverage and a frozen independent numerical audit plus accepted theory proof",
                   "partial_family_completion_rule": "The remaining R1 selection has 8 parents and 4 are newly examined; cumulative classification is 24 of 28 and 4 stay explicitly pending",
                   "excluded_from_union_scope": ["source146 partial leaf restrictions and local geometry", "conditional K2 and K3 geometry",
                       "conditional MM graph exclusions as standalone global spectrum exclusions", "later evidence not accepted into this fixed B25 union"],
                   "limitation": "Remaining rational counts and projected frames do not construct Seidel matrices; complete frozen metadata union does not mean the exploration is complete."})
    return result, baseline["snapshot"]


def markdown(result):
    methods = "\n".join(f"| `{name}` | {count} |" for name, count in result["exclusion_method_count"].items())
    groups = "\n".join(f"| `{name}` | {len(files)} |" for name, files in result["complete_evidence_group_file"].items())
    optional = "\n\n".join(OPTIONAL_PROOF_TEXT[sid] for sid in ROOT_ACCEPTED_OPTIONAL_SOURCE_ID)
    new_ids = ", ".join(map(str, result["new_excluded_source_id"]))
    remaining = ", ".join(map(str, result["remaining_source_id"]))
    r1 = result["r1_quadratic_cumulative_coverage"]
    stage_retained = ", ".join(map(str, r1["norm_frame_retained_source_id"]))
    downstream = ", ".join(map(str, r1["norm_frame_retained_but_globally_excluded_source_id"]))
    return f"""# 配对约束与完整局部证据的冻结谱排除联合

## 结果

本记录固定 **B25** 的完整 1718 谱源，继承最终 B24 的 1688 项排除。新增完整父谱排除 **`[{new_ids}]`**，共 **{result['new_excluded_count']}** 项，均属于 B24 的三十个存留谱，互不重叠。因此累计排除 **{result['unconditional_excluded_count']}** 谱，剩余 **{result['remaining_count']} = {result['remaining_simple_integer_count']} 含简单整数根 + {result['remaining_no_simple_integer_count']} 无简单整数根** 谱。

| 排除方法 | 唯一归属谱数 |
| --- | ---: |
{methods}

完整逐谱系数键、历史证据、当前状态及待办范围见 [{PREFIX}.json]({PREFIX}.json)。六十六份历史 summary 文件保持原字节；普通有理谱域的 289/353 简单整数根分类沿已审来源继承。

当前存留 source 为：

`[{remaining}]`

## 二次域 tail 的完整局部范围

[二次域 tail](spectral_quadratic_field_tail_profile.md) 从 B24 尚未检查的八父中完成 `[80,263,282,23]`。生产与独审核对这四父的全部继承分支、支撑拒绝和联合叶，本阶段排除 source 282，保留 source 80、263、23。

| 冻结证据 | 数量 |
| --- | ---: |
| 完成父谱 | 4 |
| 简单二次因子 | 5 |
| 继承保留分支 | 13 |
| 既有支撑拒绝分支 | 1 |
| 平方类 | 1103 |
| Cartesian 签名 | 6757 |
| 非空联合叶 | 1121 |
| 全零遗漏签名 | 5636 |
| 按叶列使用数 | 1355 |
| 范数帧新增行 | 1293 |
| Farkas 证书 | 1116 |
| 有理见证 | 5 |

独审核对 62909 份保存的平方类决定，其中正证书 439、负证书 62470，并覆盖两个零因子类型。source 282 的两个简单二次因子产生 5808 个 Cartesian 签名，全部进入签名与全零遗漏的覆盖核对。每份证书使用其自身继承分支与联合叶允许域；逐父允许类型并集不代替联合叶域。

五份有理见证分属三个保留父谱，其中三份计数全为整数、两份含非整数计数；五份均通过完整二乘二帧恒等式检查。保留类型逐父并集数为 42，按保留叶带重为 47。整数计数也只满足该阶段必要条件，尚未构造共同符号或 Seidel 矩阵。

累积 R1 二次域全域为 **28 父，已审 24 父，未查 4 父**。未查项 **`[296,586,778,1042]`** 保持 `pending-unexamined`；全域 `assessment_complete=false`、`independent_audit_complete=false`，完成范围的标志为 true。

二次域阶段累计排除 16 父，阶段保留 **`[{stage_retained}]`**。其中 **`[{downstream}]`** 已由后续完整证据全局排除。JSON 明确区分阶段保留与全局存留，保存此前的 `r1_quadratic_latest_classification_status`，再写出本批截至时点的对应状态。

## Source 164 的两对容量矛盾

[完整证明](spectral_number_field_pair_support_164_preflight.md) 与[独立数值审计](spectral_number_field_pair_support_164_preflight_audit.json) 覆盖其唯一继承存留叶：norm class 0、number-field class 0、继承分支 0、原支撑 case 1、`spectral_rank_one_odd.json` 的 joint class 0。全部十三个允许类型和十三个原始计数行均保留，系数秩 8、仿射维数 5。

两份原始行乘子证书给出

\\[
\\begin{{aligned}}
n_0-2n_{{74}}-4n_{{144}}-2n_{{181}}-2n_{{233}}-2n_{{267}}&=10,\\\\
n_{{29}}+n_{{74}}-n_{{233}}-2n_{{267}}&=-4.
\\end{{aligned}}
\\]

非负性先迫使 `n0≥10`。type 267 的 `P7`、`P11`、`P13` 对角均为零，相应整个投影行列为零，而与必有的 type 0 配对的加权三次核值为零，迫使 Seidel 非对角元为零。因此 `n267=0`，第二个恒等式继而给出 `n233≥4`。

共同三次域切换后，每个实际坐标的 7 特征向量符号仍独立。两个 type 233 坐标若有相同的该符号，其已知谱贡献为 `10/3`，余下正半定投影的对角为 `5/3`，故 Cauchy 条件要求 Seidel 元至少 `5/3>1`。每个符号类至多一个坐标，两个符号类合计容量至多二，与至少四个矛盾。独审仅计算规定的两对 `(267,0)`、`(233,233)`，并核对全部计数与投影前提。

## Source 280 的强制重复类型

[最终闭合证明](spectral_number_field_pair_support_280_preflight_closure.md) 与[独立数值审计](spectral_number_field_pair_support_280_preflight_audit.json) 覆盖其唯一继承存留叶：norm class 7、number-field class 0、继承分支 2、原支撑 case 6、旧奇秩一 joint class 5。完整计数矩阵为 13 行、11 列，秩 7、仿射维数 4。

六个冻结帧行的乘子 `(0,-2,-42,-11,-356,-2625)` 给出 `128 n742=256`，故 type 742 必须出现两次。其加权三次核对角为 4，余下正半定投影在这两个坐标上的对角为 1；两个可能的 Seidel 符号分别给出非对角元 `-5`、`-3`，二阶行列式分别为 `-24`、`-8`，均矛盾。因此同类型容量至多一。

独审核对全部十一类的投影对角、六十六个无序核对与 528 个局部三符号情形。每个实际坐标在 9、15 特征方向的符号均保持独立。生产 JSON 的当时独审待定字段原样保留，最终排除依据随后冻结的完整独审与理论审查。

## Source 12 的二次投影容量

[完整证明](spectral_quadratic_field_no_integer_preflight.md) 与[独立数值审计](spectral_quadratic_field_no_integer_preflight_numeric_audit.json) 覆盖 B22 中的两个继承叶。它们共享继承分支 0、原支撑 case 1 和 rank-two joint class 5；field class `[1]` 的 type `[25]` 叶已排除，field class `[0]` 的唯一存留叶允许 `[0,4,6,10,47]`。

完整七行五列计数系统的秩为五，唯一确定 `[3,36,9,6,5]`。因此 type 47 必须出现五次。在统一的二次域切换后，同类型加权二次投影项恒为 `15/7`；type 47 的 `P9`、`P13` 对角为零。余下正半定投影在五个该类型坐标上的对角为 `20/7`，非对角元至多 `-8/7`，全一向量给出

\\[
\\mathbf1^{{\\mathsf T}}R\\mathbf1
\\le 5\\cdot\\frac{{20}}{{7}}+5\\cdot4\\cdot\\left(-\\frac{{8}}{{7}}\\right)
=-\\frac{{60}}{{7}}<0,
\\]

矛盾；同类型整数容量至多三。独审完整核对两个继承叶身份、全部五类、七个计数行、十五个无序二次核对及投影迹。旧不可行叶直接继承其已审状态，没有重放其数学程序。

{optional}

## 输入与冻结

本批绑定以下完整证据组，共 **{len(result['fixed_new_evidence_file_sha256'])}** 份文件；存在组内 manifest 时，其自身字节也进入固定哈希清单。

| 证据组 | 文件数 |
| --- | ---: |
{groups}

输入快照继承最终 B24 的 2214 项固定输入和两份嵌入普通生产字节，绑定六十六份历史 summary、新增完整证据及必要来源依赖。共检查 **{result['checked_input_file_count']}** 项输入。完整清单见 [{PREFIX}_input.json]({PREFIX}_input.json)。所有外部字节都按固定哈希读取，后续同名生产状态不能替换本快照的嵌入历史字节。

谱编号为固定 1718 多项式列表的一基位置；谱键为原始降幂系数紧凑 JSON 字节的 SHA-256。本批生成与独立汇总审计各运行一次，设有包括导入和输出的进程 CPU 上限。汇总只核对保存的元数据、身份、覆盖、哈希和集合，不执行平方类分类、LP、符号枚举或旧数学审核。

## 语义与边界

普通删除保持 `admissible_deletion_complete=true`、`deletion_complete=false`：1214 个同余适用谱完成普通删除，504 个同余排除谱没有删除 deck。普通删除待办为零；R1 二次域分类另有四父未查。

本批新证据选择 **{result['new_evidence_selected_parent_count']}** 父，完成 **{result['new_evidence_completed_parent_count']}** 父，待查四父。完成范围中排除 {result['new_excluded_count']} 父，本次二次域阶段保留三父。新排除的原始计数与去重计数均为 {result['new_excluded_count']}，全部历史方法的唯一归属不变。

部分叶限制、未闭合的局部几何、条件 K2/K3 结论及未获本批最终准入的后来证据不构成额外父谱排除。MM 理论文档只在完整证明明确依赖时作为前提来源，不单独形成新谱计数。**矩阵存在性仍未解决。** 有理计数和投影帧保留不能替代整数重数、共同符号和 Seidel 矩阵实现；`summary_complete` 仅表示这些冻结证据的联合与范围核对完成。
"""


def expire(signum, frame):
    raise TimeoutError("Bounded B25 metadata union exceeded 3 CPU seconds")


def main():
    assert FINAL_READINESS_ACCEPTED, "Static preparation only: no B25 summary execution GO has been received"
    assert set(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID) <= set(OPTIONAL_PROOF_TEXT)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-input", action="store_true")
    parser.add_argument("--evidence-sha256-file", type=Path)
    args = parser.parse_args()
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, 3 - time.process_time()))
    snapshot_path = WORK / (PREFIX + "_input.json")
    json_path, markdown_path = [WORK / (PREFIX + suffix) for suffix in (".json", ".md")]
    if args.freeze_input:
        assert not any(path.exists() for path in (snapshot_path, json_path, markdown_path)), "Refusing to overwrite frozen B25 artifacts"
        assert args.evidence_sha256_file is not None
        final_evidence = json.loads(args.evidence_sha256_file.read_bytes())
        inputs = FrozenInput()
    else:
        assert args.evidence_sha256_file is None
        inputs = FrozenInput(json.loads(snapshot_path.read_bytes()))
        final_evidence = inputs.snapshot["final_evidence_sha256"]
    result, previous_snapshot = assess(inputs, final_evidence)
    snapshot = {"format_version": 1, "frozen_batch": "B25", "scope": result["scope"],
                "baseline_summary_sha256": BASE_FILES[BASE], "baseline_audit_sha256": BASE_FILES[BASE_AUDIT],
                "final_evidence_sha256": dict(sorted(final_evidence.items())),
                "new_method_priority_order": result["new_method_priority_order"],
                "root_accepted_optional_source_id": ROOT_ACCEPTED_OPTIONAL_SOURCE_ID,
                "complete_evidence_group_file": result["complete_evidence_group_file"],
                "embedded_utf8_file": previous_snapshot["embedded_utf8_file"],
                "input_sha256": dict(sorted(inputs.checked_sha256.items())),
                "external_file": sorted(set(inputs.checked_sha256) - set(previous_snapshot["embedded_utf8_file"])),
                "replay_rule": "Frozen ordinary embedded bytes take precedence; external bytes retain their original hashes; default replay checks frozen outputs without writing"}
    snapshot_body = json.dumps(snapshot, indent=2) + "\n"
    if not args.freeze_input:
        assert snapshot == inputs.snapshot
    result.update({"input_snapshot_file": snapshot_path.name, "input_snapshot_sha256": sha(snapshot_body.encode()),
                   "summary_script_sha256": sha(Path(__file__).read_bytes()),
                   "input_sha256": dict(sorted(inputs.checked_sha256.items())), "checked_input_file_count": len(inputs.checked_sha256)})
    json_body, markdown_body = json.dumps(result, indent=2) + "\n", markdown(result)
    if args.freeze_input:
        snapshot_path.write_text(snapshot_body)
        json_path.write_text(json_body)
        markdown_path.write_text(markdown_body)
    else:
        assert json_path.read_text() == json_body and markdown_path.read_text() == markdown_body
    cpu = time.process_time()
    assert cpu < 3
    print(json.dumps({"summary_complete": True, "new_excluded_source_id": result["new_excluded_source_id"],
                      "new_excluded_count": result["new_excluded_count"], "unconditional_excluded_count": result["unconditional_excluded_count"],
                      "remaining_count": result["remaining_count"], "remaining_simple_integer_count": result["remaining_simple_integer_count"],
                      "remaining_no_simple_integer_count": result["remaining_no_simple_integer_count"],
                      "r1_quadratic_completed_parent_count": 24, "r1_quadratic_pending_parent_count": 4,
                      "checked_input_file_count": result["checked_input_file_count"],
                      "cpu_seconds_including_import_before_output": cpu}, indent=2), flush=True)
    assert time.process_time() < 3
    signal.setitimer(signal.ITIMER_PROF, 0)


if __name__ == "__main__":
    main()
