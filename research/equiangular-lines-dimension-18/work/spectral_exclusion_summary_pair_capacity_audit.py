"""Independent B24 metadata audit of frozen evidence and the parent union.

This file reads certificates already independently audited. It does not import
any producer or earlier auditor, rerun mathematics, or construct field classes.
"""

import time
import hashlib
import json
from pathlib import Path
import signal


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_pair_capacity"
BASE = "spectral_exclusion_summary_quadratic_extension"
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
BASE_SHA = "acb4e5f085de734c0117f0ca129e878bef2d3715cb31bc8c481ae65e0c1853f3"
BASE_INPUT_SHA = "3fff3e7d46d12dac85db45bdc403742232c97d3c0f5887e13cedc068c2e2cc07"
BASE_AUDIT_SHA = "555d0a2f5f15f54430a66f2a54bd87876eba29375b0497abaf70764503688406"
ARTIFACT = {
    PREFIX + ".py": "6c2115132c021f95753dcdc635d20097ca757497db178877637ac43e96374f66",
    PREFIX + ".json": "d3228d820264c8370eb5a00bf134b0c448b658e61b4dec25e4490ea9f64578c2",
    PREFIX + "_input.json": "a3c46a8fbf35a0c5474ad0f89adfb836a5cf28c4e84a758a88331bd39dc5ec6a",
    PREFIX + ".md": "588fd672be1df064089fd8844e7ed98005acca9026e796a283d21927559c1516",
}
EDITORIAL_ORIGINAL_ARTIFACT = {
    PREFIX + ".py": "728eacade944b68aa7590d4918bd7736696973680720122e2d0208ee9e764510",
    PREFIX + ".json": "48e3cb65047b0cca9aec03a6b899ab31a8eca5287a11f373619211d41f01297e",
    PREFIX + "_input.json": "a3c46a8fbf35a0c5474ad0f89adfb836a5cf28c4e84a758a88331bd39dc5ec6a",
    PREFIX + ".md": "47bbed245797e3fd0660f630cd3154de23516d6971b6221b31a1369231639a64",
}
EDITORIAL_OLD_SENTENCE = "type 33 的零残量行与强制核值 `G33,550=2`、`G33,1331=0` 排除 type 550、1331，因此左侧至多 `8+1=9`，与 10 矛盾。"
EDITORIAL_NEW_SENTENCE = "`P13` 在 type 33 上的对角为零，而 `P11` 在 type 550、1331 上的对角为零；正半定性使各自相应行列为零。因此 33–550、33–1331 两对的两个剩余投影项均为零，分别强制 Seidel 非对角元为 `G33,550=2`、`G33,1331=0`，均不属于 `{-1,1}`，故排除 type 550、1331。计数恒等式左侧于是至多 `8+1=9`，与 10 矛盾。"
FINAL_EVIDENCE = {
    "spectral_number_field_last_high_preflight.md": "43e1dcc08daa8468cc5767946003ba8d8ecf6efafa989a4860eed6dcf933174e",
    "spectral_number_field_last_high_source256.md": "f1e8e4d6c1a33c9e59d6025c39246bd52fe8970e211ef19f84700fa8b169be43",
    "spectral_number_field_last_high_source256_audit.json": "fbf875ce73b9145bbb5a98178c02bb2a0ff0721a29b1236f5c096c9a84a34962",
    "spectral_number_field_last_high_source256_audit.py": "9ca237762855ebacc68df21adf7f9dc3a7b760873952a41d559862b58de01165",
    "spectral_number_field_last_high_source256_execution.md": "2583a30d0aac861751b94a056aa0709058334b94b3c657f54bc22a8f27205168",
    "spectral_number_field_last_high_source256_manifest.json": "6daf865dd4e99551f43cd262a7cc8a4c1cd0b4c2f6b29d5747ec3f7149f05897",
    "spectral_number_field_last_high_source256_preflight.json": "b6b3860c650512d121ae49c360fb6ebc6fd3a2174d1c56464bb113ddef26f898",
    "spectral_number_field_last_high_source256_preflight.py": "ac98d9cc1542f19d5250ff70016c8a0698dc7ef4f84d87c99eaa8005ef1c9f48",
    "spectral_number_field_last_high_source256_preflight_run.log": "0a97007b5c01bb3c9cb2b759bc2f379f75d11d51ac3a628da10050fc64c1412a",
    "spectral_number_field_last_high_source256_preflight_time.txt": "ad7340f55d9601a6c16b6b077b0471cfb5a7bbbcdff0714dde33ca26a32dda16",
    "spectral_number_field_last_high_source256_theory_audit.md": "3bf9538c6f7fad69efc83ec343e3d566a4cadba710381496b3e19b3c505dd4cf",
    "spectral_number_field_pair_support_extension.json": "bc4905c365b8f64dbaf06099267bc2916e752ed68abae9e4c483fd5c8e4d267c",
    "spectral_number_field_pair_support_extension.md": "b031bca244440cbb7918152261677644eb5ae0dfaa7735b3b1fe621e2e4a391e",
    "spectral_number_field_pair_support_extension.py": "34ba242982ca8f54a961250b0f78e9f89b321a222275f979df2bfbcaacecb3d2",
    "spectral_number_field_pair_support_extension_audit.json": "4b82c865e502cc744ae3b432667a2ac3ff4ab3dfd93e4562b0d50669964f78a8",
    "spectral_number_field_pair_support_extension_audit.py": "a43efeaca1b2a2885fc09f5b6e8f7bc718d3195426bb487a431a3e9b84bd2dcc",
    "spectral_number_field_pair_support_extension_theory_audit.md": "5a6b6d47f5b34c3beb6bd7a813891694c31d1a7ec5e001b4d9edb5c5aea8eaa7",
    "spectral_quadratic_field_pair_preflight.json": "c5112601cd3b8f7d3f717d5d84cb0925f4f809027aaed883f9423bb32ae76fe0",
    "spectral_quadratic_field_pair_preflight.md": "0c2c2ec5a751be2433685ccd68175885bede7c51a6a853762ce3789edc9ad808",
    "spectral_quadratic_field_pair_preflight.py": "d05f3ec2959a21b304d7a1f4d23f15add24f6bb625be8b7920e5dae9841e0de0",
    "spectral_quadratic_field_pair_preflight_numeric_audit.json": "ec9de2b970583e071f1370a2fe5e5cea574b6641c6473dc13158d6951efc7693",
    "spectral_quadratic_field_pair_preflight_numeric_audit.py": "349377fc5917820a3e9f371d5b1278d49f4c6631d02aef37305dd8c23d3c6439",
    "spectral_quadratic_field_pair_preflight_theory_audit.md": "1df068e67039d664262e705fff8f9bbe6369f61b7652370f308e333d0aef78df",
    "spectral_quadratic_field_remaining_audit.json": "e7e32ec0b928366ba5371d7d0e63b6ebeb901d0d12932c71e266a825e4602917",
    "spectral_quadratic_field_remaining_audit.py": "438cec8c5e438154ba677b5cdaa9db89387d2d6aad6efbdd557e0834fadc393e",
    "spectral_quadratic_field_remaining_audit_run.log": "56f052e357aeddffb812022481a2889f8a9766d95345bdc3f052302922613802",
    "spectral_quadratic_field_remaining_audit_time.txt": "0d0afd3c709ba5e89fb0acc22cf404173a581e090b1c250394e69f76f44cedc3",
    "spectral_quadratic_field_remaining_frame.json": "c3f45fc7b2686c22abe4adb4ab3674fc8bca15706337127192eee3b3e4b406da",
    "spectral_quadratic_field_remaining_frame.py": "ab578aebbe839fc07f4d80e6ed451e97fb6efaeb8f0aa9376ee606476b49fe0f",
    "spectral_quadratic_field_remaining_frame_run.log": "8678d63aca962038d7f1a66296258018a6b95358dbccb849c62d99610da16cb6",
    "spectral_quadratic_field_remaining_frame_time.txt": "d7ee5f1ba6a69f449a4249dba3ce07068cb9dd17f68b89bc7354b537fc948a72",
    "spectral_quadratic_field_remaining_input.json": "1a7f1f36c36d52290f884010d0ffb66d9f0b85c8524f4e0c7fe68fa6609c64d2",
    "spectral_quadratic_field_remaining_profile.json": "4ea8a2ea02deb12f8318ff17571a84e9fcb93616dd6386a66bd35805265e95a8",
    "spectral_quadratic_field_remaining_profile.md": "208d73581fcd0bce0dbf208744399f1315d3312cdbe602b7efb55ad76f5203e9",
    "spectral_quadratic_field_remaining_profile.py": "6b014eea512aedaa4501389186075e6ff14837a3ab60d33fd4abc1557fff2ba0",
    "spectral_quadratic_field_remaining_profile_run.log": "47a221d1007380285c3fdf13ddf447d14c3e7ae8a823b6e4b7f66fc2f70abb24",
    "spectral_quadratic_field_remaining_profile_time.txt": "a39b8fa7dc91fd0461bbde011815e529c67895dc0b946eddf96ad03953fcc5d6",
    "spectral_quadratic_field_remaining_scope.json": "286ffe46188bfe8f0a27a7792f6b9f5fb341fc1c0759822c55916589fdc6b24b",
    "spectral_quadratic_field_remaining_scope.py": "a27ee525f18b7079ee3ebf5c4054ebc4bdcca65b814a931d5bb30d52654186bf",
    "spectral_quadratic_field_remaining_scope_run.log": "9d3903439489160adc78ebc7f3c1b96bf9c4960c1719a0eb712693fd790536d5",
    "spectral_quadratic_field_remaining_scope_time.txt": "6d7002123ff1d4907b7e6d27d0f01fc25a7faf632bb86cc576b3fcb57494420b",
    "spectral_source676_closure.md": "c78706e4ac892bfa0c0542f6d12b5b80bf5066bc53a13b91a88b07fca60b410e",
    "spectral_source676_closure_audit.md": "ec4d00d074c867fd84981a4530c1febc76d26caad0b0e60b925cec2023ee496d",
    "spectral_source676_fiber.md": "89976cdefbc231d006b12524f4f47b2016929c75a274d35ed15a32749e601c18",
    "spectral_source676_fiber_indep_audit.md": "abc43c47e2eebeffaaded50ce6e1fadeb0f3360fb5d156c0bb56005ba791af87",
    "spectral_source676_pair_lattice.md": "f68104bd0236f7b5e7192f3f15b855dea82cb2ac422c0ccd201427f19abd8358",
    "spectral_source676_pair_lattice_audit.md": "058bd899fa10282ab510f70ea4358956e1ca49ed6a7ea8d88400f0eff76bb94d",
    "spectral_source676_preflight.md": "e50fde4ca68442e7ac9cb4366d826bd3031a591a2be74bde803b1db0b8e27005",
    "spectral_source676_preflight_audit.md": "b7d89ad640a6d06ee1faa9757e64010f1bd2f1d8bc75097dd570e0f2bf4ff5ff",
}
FINAL_READINESS_ACCEPTED = True
CPU_LIMIT = 1.5
METHOD = ["quadratic_field_norm_frame_remaining", "quadratic_field_pair_capacity",
          "number_field_pair_capacity_extension", "number_field_last_high_capacity",
          "source676_lattice_rank"]
NEW = {METHOD[0]: {673, 712}, METHOD[1]: {129}, METHOD[2]: {235},
       METHOD[3]: {256}, METHOD[4]: {676}}
QUAD_ORDER = [75, 712, 79, 217, 673]
QUAD_PENDING = {23, 80, 263, 282, 296, 586, 778, 1042}
QUAD_SELECTED = set(QUAD_ORDER) | QUAD_PENDING
GROUP_MANIFEST = {
    "spectral_quadratic_field_remaining_input.json": "1a7f1f36c36d52290f884010d0ffb66d9f0b85c8524f4e0c7fe68fa6609c64d2",
    "spectral_number_field_last_high_source256_manifest.json": "6daf865dd4e99551f43cd262a7cc8a4c1cd0b4c2f6b29d5747ec3f7149f05897",
}
IDENTITY = ["inherited_branch_index", "support_case_index", "family", "source_file",
            "source_sha256", "projection_joint_class_index"]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(values):
    answer = set(values)
    assert len(answer) == len(values), "Duplicate identity"
    return answer


def indexed(rows):
    result = {row["source_id"]: row for row in rows}
    assert len(result) == len(rows)
    assert all(type(i) is int and 1 <= i <= 1718 for i in result)
    return result


def flags(row, names):
    for name in names:
        assert row[name] is True, name


class Inputs:
    def __init__(self, snapshot):
        self.expected = snapshot["input_sha256"]
        self.raw, self.document, self.checked = {}, {}, {}
        self.required = set()
        embedded = snapshot["embedded_utf8_file"]
        assert unique(snapshot["external_file"]) == set(self.expected) - set(embedded)
        for name, item in embedded.items():
            self.raw[name] = item["content"].encode("utf-8")
            assert sha(self.raw[name]) == item["sha256"] == self.expected[name]

    def read(self, name):
        assert name in self.expected
        assert not Path(name).is_absolute() and ".." not in Path(name).parts
        self.required.add(name)
        if name not in self.raw:
            self.raw[name] = (WORK / name).read_bytes()
        if name not in self.checked:
            self.checked[name] = sha(self.raw[name])
            assert self.checked[name] == self.expected[name], name
        return self.raw[name]

    def get(self, name):
        if name not in self.document:
            self.document[name] = json.loads(self.read(name))
        return self.document[name]

    def bind(self, name, digest):
        assert self.expected[name] == digest, name
        self.read(name)

    def bind_map(self, mapping):
        for name, digest in mapping.items():
            assert self.expected[name] == digest, name
            self.required.add(name)

    def finish(self):
        for name in self.expected:
            self.read(name)
        assert self.checked == self.expected


def baseline(inputs, result, snapshot):
    for name, digest in ((SOURCE, SOURCE_SHA), (BASE + ".json", BASE_SHA),
                         (BASE + "_input.json", BASE_INPUT_SHA),
                         (BASE + "_audit.json", BASE_AUDIT_SHA)):
        inputs.bind(name, digest)
    base, old_input, old_audit = [inputs.get(BASE + suffix)
                                for suffix in (".json", "_input.json", "_audit.json")]
    flags(base, ("summary_complete", "source_enumeration_complete"))
    flags(old_audit, ("audit_complete", "freeze_recommended"))
    assert base["source_sha256"] == old_audit["source_sha256"] == result["source_sha256"] == SOURCE_SHA
    assert base["input_sha256"] == old_input["input_sha256"] == old_audit["input_sha256"]
    assert len(old_input["input_sha256"]) == base["checked_input_file_count"] == 2151
    assert snapshot["embedded_utf8_file"] == old_input["embedded_utf8_file"]
    assert len(snapshot["embedded_utf8_file"]) == 2
    inputs.bind_map(old_input["input_sha256"])
    previous = dict(old_audit["previous_fifty_four_file_sha256"])
    assert len(previous) == 54 and len(old_audit["artifact_sha256"]) == 4
    previous.update(old_audit["artifact_sha256"])
    previous.update({BASE + "_audit.json": BASE_AUDIT_SHA,
                     BASE + "_audit.py": old_audit["audit_script_sha256"]})
    assert len(previous) == 60 and not set(previous) & set(snapshot["embedded_utf8_file"])
    inputs.bind_map(previous)
    assert result["previous_sixty_summary_files_unchanged"] is True
    assert result["source_file"] == SOURCE and result["source_count"] == 1718
    assert result["baseline_summary_file"] == BASE + ".json"
    assert result["baseline_summary_sha256"] == BASE_SHA
    assert result["baseline_audit_file"] == BASE + "_audit.json"
    assert snapshot["baseline_audit_sha256"] == result["baseline_audit_sha256"] == BASE_AUDIT_SHA
    source = inputs.get(SOURCE)
    assert source["complete"] is True
    assert source["polynomial_count"] == len(source["polynomial"]) == 1718
    coefficients = {i: row["coefficient"] for i, row in enumerate(source["polynomial"], 1)}
    keys = {i: sha(json.dumps(c, separators=(",", ":")).encode())
            for i, c in coefficients.items()}
    assert len(unique(list(keys.values()))) == 1718
    old_rows, rows = indexed(base["candidate"]), indexed(result["candidate"])
    assert set(old_rows) == set(rows) == set(coefficients)
    for i in coefficients:
        for row in (old_rows[i], rows[i]):
            assert row["F_coefficient_descending"] == coefficients[i]
            if "spectrum_key" in row:
                assert row["spectrum_key"] == keys[i]
    excluded, remaining = unique(base["excluded_source_id"]), unique(base["remaining_source_id"])
    assert not excluded & remaining and excluded | remaining == set(coefficients)
    assert len(excluded) == base["unconditional_excluded_count"] == old_audit["unconditional_excluded_count"] == 1682
    assert len(remaining) == base["remaining_count"] == old_audit["remaining_count"] == 36
    assert result["baseline_excluded_count"] == 1682 and result["baseline_remaining_count"] == 36
    methods = {name: unique(ids) for name, ids in base["method_source_id"].items()}
    assert set().union(*methods.values()) == excluded and sum(map(len, methods.values())) == 1682
    for i, row in old_rows.items():
        assert row["remain"] == (i in remaining)
        assert row["exclusion_method"] == [name for name, ids in methods.items() if i in ids]
    return base, old_input, previous, old_rows, rows, coefficients, keys, methods, excluded, remaining


def ordinary(inputs, old_rows, i, record, coefficients, keys):
    name, digest = record["ordinary_record_file"], record["ordinary_record_sha256"]
    assert name == old_rows[i]["ordinary_record_file"] and digest == old_rows[i]["ordinary_record_sha256"]
    assert Path(name).stem == keys[i]
    inputs.bind(name, digest)
    saved = inputs.get(name)
    assert saved["complete"] is True and saved["F_coefficient"] == coefficients[i]
    assert saved["configuration"]["status"] == "rationally feasible"
    assert saved["deck_size"] == len(saved["deck"])
    return saved


def bind_record(inputs, name, script_key=None, script_name=None):
    data = inputs.get(name)
    for field in ("input_sha256", "verified_input_sha256", "artifact_sha256"):
        if field in data:
            inputs.bind_map(data[field])
    if script_key:
        inputs.bind(script_name, data[script_key])
    return data


def remaining_quadratic(inputs, old_rows, coefficients, keys):
    prefix = "spectral_quadratic_field_remaining"
    p, f = [bind_record(inputs, prefix + "_" + label + ".json", "producer_sha256",
                        prefix + "_" + label + ".py") for label in ("profile", "frame")]
    a = bind_record(inputs, prefix + "_audit.json", "auditor_sha256", prefix + "_audit.py")
    flags(a, ("audit_complete", "profile_audit_complete", "frame_audit_complete",
              "complete_frozen_incoming_scope_verified", "all_selected_parents_audited",
              "all_cartesian_signatures_and_all_zero_omissions_checked",
              "full_ordinary_rows_and_signed_norm_rows_checked",
              "full_two_by_two_frame_reconstruction_checked"))
    assert a["mode"] == "profile_and_frame" and a["audit"] == "pass"
    assert a["failure"] is a["active_source_id"] is a["active_support_case_index"] is None
    assert a["verified_profile_input_sha256"] == p["input_sha256"]
    assert a["verified_frame_input_sha256"] == f["input_sha256"]
    assert a["artifact_sha256"] == {prefix + "_profile.json": a["profile_sha256"],
                                    prefix + "_frame.json": a["source_sha256"]}
    for data in (p, f, a):
        assert data["selected_source_id"] == data["completed_source_id"] == QUAD_ORDER
        assert data["pending_source_id"] == []
    for data in (p, f):
        assert data["assessment_complete"] is True and data["independent_audit_complete"] is False
        assert data["failure"] is data["active_source_id"] is None
        assert data["uses_parent_union_as_feasibility_domain"] is data["combines_alternative_branches"] is False
    parents = [indexed(data["candidate"]) for data in (p, f, a)]
    assert all(set(rows) == set(QUAD_ORDER) for rows in parents)
    support = inputs.get("spectral_projection_support.json")
    assert support["complete"] is True
    supports = indexed(support["candidate"])
    total_leaves = total_omissions = total_branches = total_columns = total_norm_rows = 0
    reports = {}
    for i in QUAD_ORDER:
        pc, fc, ac = [rows[i] for rows in parents]
        flags(pc, ("complete",))
        flags(fc, ("complete",))
        assert ac["profile_audit"] == ac["frame_audit"] == "pass"
        deck = ordinary(inputs, old_rows, i, pc, coefficients, keys)
        for key in ("ordinary_record_file", "ordinary_record_sha256", "minimal_polynomial_descending", "quadratic_factor"):
            assert pc[key] == fc[key]
        assert pc["rebuilt_full_target_descending"] == fc["rebuilt_full_ordinary_target_descending"]
        prior = supports[i]
        flags(prior, ("complete",))
        assert prior["parent_excluded"] is prior["ordinary_support_excluded"] is False
        assert prior["case"][0]["family"] == "ordinary"
        assert prior["case"][0]["allowed_deletion_index"] == list(range(deck["deck_size"]))
        live, rejected = [], []
        for index, case in enumerate(prior["case"][1:], 1):
            label = {"support_case_index": index, "family": case["family"],
                     "source_file": case["source_file"], "projection_joint_class_index": case["joint_class_index"]}
            assert label["family"] == "rank_one"
            (rejected if case["excluded"] else live).append(label if case["excluded"] else (label, case))
        assert pc["support_rejected_branch"] == ac["inherited_support_rejected_branch"] == rejected
        assert ac["support_rejected_branch_count"] == len(rejected)
        assert len(pc["branch"]) == len(fc["branch"]) == len(ac["verified_inherited_branch"]) == ac["inherited_branch_count"] == len(live)
        leaf_reports, retained, excluded_branches = [], set(), []
        for bidx, (pb, fb, ab, incoming) in enumerate(zip(pc["branch"], fc["branch"], ac["verified_inherited_branch"], live)):
            identity = {name: pb[name] for name in IDENTITY}
            assert identity["inherited_branch_index"] == bidx
            label, case = incoming
            assert all(identity[name] == value for name, value in label.items())
            inputs.bind(identity["source_file"], identity["source_sha256"])
            assert support["input_sha256"][identity["source_file"]] == identity["source_sha256"]
            assert identity == fb["inherited_projection_identity"] == ab["inherited_projection_identity"]
            assert pb["allowed_deletion_index"] == fb["before_field_allowed_deletion_index"] == ab["before_field_allowed_deletion_index"] == case["allowed_deletion_index"]
            assert unique(pb["allowed_deletion_index"]) <= set(range(deck["deck_size"]))
            assert pb["omitted_joint_class"] == fb["omitted_all_zero_joint_class"] == ab["omitted_all_zero_joint_class"]
            total_omissions += len(pb["omitted_joint_class"])
            assert len(pb["joint_class"]) == len(fb["leaf"]) == ab["verified_joint_leaf_count"]
            states = []
            for j, (label, leaf) in enumerate(zip(pb["joint_class"], fb["leaf"])):
                assert leaf["joint_leaf_index"] == j
                assert {key: leaf[key] for key in label} == label
                allowed = unique(label["allowed_deletion_index"])
                assert allowed <= set(pb["allowed_deletion_index"])
                status = leaf["configuration"]["status"]
                assert status in ("infeasible", "rationally feasible")
                states.append(status == "infeasible")
                if status == "rationally feasible":
                    retained.update(allowed)
                leaf_reports.append({"inherited_projection_identity": identity, "joint_leaf_index": j,
                                     **label, "configuration_status": status})
                total_columns += len(allowed)
                total_norm_rows += len(leaf["factor_frame"])
            branch_excluded = all(states)
            assert fb["excluded"] is ab["excluded"] is branch_excluded
            excluded_branches.append(branch_excluded)
            total_branches += 1
        assert leaf_reports == ac["verified_leaf_identity"]
        assert len(leaf_reports) == ac["verified_joint_leaf_count"] == ac["joint_leaf_count_before_lp"]
        assert fc["retained_union_deletion_index"] == ac["retained_union_deletion_index"] == sorted(retained)
        excluded = all(excluded_branches)
        assert fc["excluded"] is ac["excluded"] is excluded
        assert excluded == (i in NEW[METHOD[0]])
        total_leaves += len(leaf_reports)
        reports[i] = {"retained_union_deletion_index": sorted(retained), "verified_leaf_identity": leaf_reports,
                      "source_file": prefix + "_frame.json"}
    assert (total_branches, total_leaves, total_omissions, total_columns, total_norm_rows) == (11, 629, 684, 887, 710)
    assert p["omitted_all_zero_joint_leaf_count"] == f["completed_all_zero_omission_count"] == a["completed_all_zero_omission_count"] == 684
    assert f["excluded_source_id"] == a["excluded_source_id"] == [712, 673]
    assert f["retained_source_id"] == a["retained_source_id"] == [75, 79, 217]
    for name, value in a["profile_statistic"].items():
        assert p[name] == value
    return reports, p, f, a


def source129(inputs, old_rows, coefficients, keys):
    prefix = "spectral_quadratic_field_pair_preflight"
    p = bind_record(inputs, prefix + ".json", "producer_sha256", prefix + ".py")
    a = bind_record(inputs, prefix + "_numeric_audit.json", "auditor_sha256", prefix + "_numeric_audit.py")
    flags(p, ("assessment_complete", "complete_incoming_parent_coverage_bound",
              "retained_leaf_contradiction_verified", "parent_exclusion_follows_conditional_on_independent_audit"))
    flags(a, ("audit_complete", "audited_assessment_complete", "complete_incoming_parent_coverage_verified",
              "parent_excluded", "all_projector_trace_and_diagonal_identities_verified",
              "independent_coordinate_signs_preserved"))
    assert p["source_id"] == a["source_id"] == 129
    assert p["failure"] is a["failure"] is None and a["audit"] == "pass"
    assert p["independent_audit_complete"] is False
    assert a["excluded_source_id"] == [129]
    assert a["verified_input_sha256"] == p["input_sha256"]
    assert a["artifact_sha256"] == {prefix + suffix: inputs.expected[prefix + suffix] for suffix in (".py", ".json")}
    old = inputs.get("spectral_quadratic_field_extension_frame.json")
    old_audit = inputs.get("spectral_quadratic_field_extension_audit.json")
    flags(old, ("assessment_complete",))
    flags(old_audit, ("audit_complete", "all_selected_parents_audited"))
    parent, checked = [indexed(d["candidate"])[129] for d in (old, old_audit)]
    ordinary(inputs, old_rows, 129, parent, coefficients, keys)
    assert parent["complete"] is True and parent["excluded"] is False
    assert checked["profile_audit"] == checked["frame_audit"] == "pass"
    all_leaves = []
    for branch in parent["branch"]:
        for leaf in branch["leaf"]:
            all_leaves.append({"inherited_projection_identity": branch["inherited_projection_identity"],
                               **{key: leaf[key] for key in ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index")},
                               "configuration_status": leaf["configuration"]["status"]})
    assert all_leaves == checked["verified_leaf_identity"]
    feasible = [row for row in all_leaves if row["configuration_status"] == "rationally feasible"]
    assert feasible == [p["inherited_leaf_identity"]] == [a["inherited_leaf_identity"]]
    assert len(all_leaves) == a["inherited_total_leaf_count"] == 17
    assert sum(row["configuration_status"] == "infeasible" for row in all_leaves) == a["inherited_infeasible_leaf_count"] == 16
    identity = feasible[0]
    assert identity["joint_leaf_index"] == 1 and identity["field_class_index_by_factor"] == [1]
    assert identity["allowed_deletion_index"] == [2, 7, 41, 60]
    assert p["count_system"]["unique_count"] == a["unique_count"] == ["50", "5", "3", "1"]
    assert p["capacity_certificate"] == a["capacity_certificate"]
    assert a["capacity_certificate"]["type_index"] == 7 and a["capacity_certificate"]["forced_count"] == "5"
    assert a["capacity_certificate"]["integer_capacity"] == 3
    assert a["capacity_certificate"]["forced_count_exceeds_capacity"] is True
    assert a["capacity_certificate"]["all_ones_unscaled_quadratic_form_upper_bound"] == "-15/28"
    assert p["local_pair_count"] == a["local_pair_count"] == 9
    assert p["local_sign_case_count"] == a["local_sign_case_count"] == 28
    return p, a


def source235(inputs, old_rows, coefficients, keys):
    prefix = "spectral_number_field_pair_support_extension"
    p = bind_record(inputs, prefix + ".json", "producer_sha256", prefix + ".py")
    a = bind_record(inputs, prefix + "_audit.json", "auditor_sha256", prefix + "_audit.py")
    flags(p, ("assessment_complete", "excluded", "complete_inherited_surviving_leaf_coverage_verified",
              "inherited_frame_audit_covers_all_parent_alternatives", "inherited_projection_source_and_support_case_binding_verified"))
    flags(a, ("audit_complete", "source235_excluded", "complete_inherited_surviving_leaf_coverage_verified",
              "all_producer_input_sha256_verified", "all_source235_ordinary_frame_and_rank_one_input_bindings_verified",
              "all_producer_pair_count_and_common_switch_claims_verified"))
    assert p["source_id"] == a["source_id"] == 235
    assert p["independent_audit_complete"] is False
    assert p["new_excluded_parent_source_id"] == a["new_excluded_parent_source_id"] == [235]
    assert all(a["verified_input_sha256"][name] == digest for name, digest in p["input_sha256"].items())
    original, old_audit = [inputs.get("spectral_number_field_projection_frame_extension" + suffix)
                           for suffix in (".json", "_audit.json")]
    flags(original, ("assessment_complete",))
    flags(old_audit, ("audit_complete", "all_selected_parents_audited"))
    parent, checked = [indexed(d["candidate"])[235] for d in (original, old_audit)]
    ordinary(inputs, old_rows, 235, parent, coefficients, keys)
    flags(parent, ("complete",))
    flags(checked, ("audit_complete", "complete_feasible_class_coverage_verified"))
    assert parent["excluded"] is checked["excluded"] is False
    assert len(parent["branch"]) == len(checked["branch"]) == 1
    leaf, verified_leaf = parent["branch"][0], checked["branch"][0]
    allowed = [1, 9, 10, 33, 82, 169, 261, 338, 360, 434, 519]
    for key in ("inherited_projection_identity", "norm_joint_class_index", "number_field_class_index", "allowed_deletion_index"):
        assert p[key] == a[key] == leaf[key] == verified_leaf[key]
    assert p["norm_joint_class_index"] == 9 and p["number_field_class_index"] == 0
    assert p["incoming_feasible_frame_leaf_identity"] == a["incoming_feasible_frame_leaf_identity"] == [[235, 9, 0]]
    assert p["allowed_deletion_index"] == parent["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == allowed
    assert leaf["configuration"]["status"] == verified_leaf["configuration"]["status"] == "rationally feasible"
    projection = p["inherited_projection_identity"]
    assert projection == {"inherited_branch_index": 1, "support_case_index": 2, "family": "rank_one",
                          "source_file": "spectral_rank_one_odd.json",
                          "source_sha256": inputs.expected["spectral_rank_one_odd.json"], "projection_joint_class_index": 1}
    assert p["count"]["unique_nonnegative_count_in_allowed_order"] == a["count"]["unique_nonnegative_count_in_allowed_order"] == [10, 33, 12, 0, 0, 0, 0, 1, 0, 2, 1]
    assert p["count"]["full_ordinary_plus_frame_column_by_allowed_index"] == a["count"]["full_original_column_in_allowed_order"]
    assert p["count"]["full_ordinary_plus_frame_target"] == a["count"]["full_original_target"]
    assert p["pair"]["deletion_index"] == a["pair"]["deletion_index"] == [338, 1]
    assert p["pair"]["forced_seidel_off_diagonal_entry"] == a["pair"]["forced_seidel_off_diagonal_entry"] == "2"
    assert a["pair"]["contradiction_to_off_diagonal_in_minus_one_plus_one"] is True
    assert p["pair_count_evaluated"] == a["pair_count_evaluated"] == 1
    return p, a


def source256(inputs, old_rows, coefficients, keys):
    prefix = "spectral_number_field_last_high_source256"
    p = bind_record(inputs, prefix + "_preflight.json", "producer_sha256", prefix + "_preflight.py")
    a = bind_record(inputs, prefix + "_audit.json", "auditor_sha256", prefix + "_audit.py")
    flags(p, ("assessment_complete", "complete_old_leaf_coverage_verified"))
    flags(a, ("audit_complete", "source_256_excluded_by_verified_certificate", "complete_old_leaf_coverage_verified"))
    assert p["source_id"] == a["source_id"] == 256
    assert p["parent_excluded"] is p["independent_numerical_audit_complete"] is False
    assert all(a["verified_input_sha256"][name] == digest for name, digest in p["verified_input_sha256"].items())
    for suffix in ("_preflight.py", "_preflight.json"):
        assert a["verified_input_sha256"][prefix + suffix] == inputs.expected[prefix + suffix]
    original, old_audit = [inputs.get("spectral_number_field_projection_frame" + suffix)
                           for suffix in (".json", "_audit.json")]
    flags(original, ("assessment_complete",))
    flags(old_audit, ("audit_complete",))
    parent, checked = [indexed(d["candidate"])[256] for d in (original, old_audit)]
    ordinary(inputs, old_rows, 256, parent, coefficients, keys)
    flags(parent, ("complete",))
    flags(checked, ("audit_complete", "complete_feasible_class_coverage_verified"))
    assert parent["excluded"] is checked["excluded"] is False
    assert len(parent["branch"]) == len(checked["branch"]) == 1
    leaf, verified_leaf = parent["branch"][0], checked["branch"][0]
    allowed = p["allowed_deletion_index"]
    assert len(unique(allowed)) == 22
    assert allowed == a["allowed_deletion_index"] == leaf["allowed_deletion_index"] == verified_leaf["allowed_deletion_index"] == checked["retained_union_deletion_index"]
    for key in ("old_joint_class_index", "number_field_class_index", "representative_deletion_index"):
        assert leaf[key] == verified_leaf[key] == 0
    assert leaf["configuration"]["status"] == verified_leaf["configuration"]["status"] == "rationally feasible"
    assert p["row_rank"] == p["augmented_row_rank"] == p["affine_dimension"] == 11
    assert len(p["full_count_matrix"]) == len(p["full_count_target"]) == 17
    assert all(len(row) == 22 for row in p["full_count_matrix"])
    assert a["rank_certificate"]["row_rank"] == a["rank_certificate"]["augmented_row_rank"] == a["rank_certificate"]["affine_dimension"] == 11
    assert a["raw_projector_diagonal_verified_count"] == 22
    assert a["raw_weighted_kernel_verified_pair_count"] == 253
    assert p["all_pair_count"] == 253 and a["within_type_capacity_verified_count"] == 22
    assert a["exact_Cauchy_sign_certificate_verified_count"] == 506
    c = a["closure_certificate"]
    assert c["identity_coefficient_by_type"] == {"33": "1", "182": "-1", "522": "1", "550": "1", "1331": "1"}
    assert c["identity_target"] == "10"
    assert c["required_capacity"] == {"33": 8, "522": 1, "550": 1, "1331": 1}
    assert all(p["within_type_capacity"][name]["upper_bound"] == value for name, value in c["required_capacity"].items())
    assert c["required_zero_residual_kernel"] == {"33,550": "2", "33,1331": "0"}
    assert c["forced_present_type"] == 33 and c["forced_present_lower_bound"] == 7
    assert c["consequently_absent_type"] == [550, 1331]
    assert c["final_count_identity_left_side_upper_bound"] == 9 and c["final_count_identity_target"] == 10
    return p, a, leaf


def source676(inputs, old_rows, coefficients, keys):
    prefix = "spectral_source676"
    names = [prefix + suffix for suffix in ("_preflight.md", "_preflight_audit.md",
             "_fiber.md", "_fiber_indep_audit.md", "_pair_lattice.md", "_pair_lattice_audit.md",
             "_closure.md", "_closure_audit.md")]
    documents = {name: inputs.read(name).decode("utf-8") for name in names}
    closure, audit = [documents[prefix + suffix] for suffix in ("_closure.md", "_closure_audit.md")]
    assert "本记录完成以下单个候选谱的排除" in closure
    assert "结论：**PASS**" in audit and "source 676 的全部权重分支均不可能出现" in audit
    assert "最终链没有尚待搜索、枚举或数值核验的步骤" in audit
    assert "spectral_source676_closure.md" in audit
    factor_profile = inputs.get("spectral_resultant_squareclass_profile.json")
    flags(factor_profile, ("factor_profile_complete",))
    profile = indexed(factor_profile["candidate"])[676]
    deck = ordinary(inputs, old_rows, 676, profile, coefficients, keys)
    assert deck["deck_size"] == 23
    assert [(row["polynomial_descending"], row["multiplicity"]) for row in profile["factor"]] == [([1, -14], 1), ([1, -11], 13), ([1, -24, 131], 2)]
    rank_one = inputs.get("spectral_rank_one_general.json")
    flags(rank_one, ("assessment_complete",))
    row = indexed(rank_one["candidate"])[676]
    assert row["record_file"] == profile["ordinary_record_file"] and row["record_sha256"] == profile["ordinary_record_sha256"]
    assert row["minimal_polynomial_descending"] == profile["minimal_polynomial_descending"]
    assert row["simple_integer_eigenvalue"] == [14] and row["excluded"] is False
    assert len(row["joint_class"]) == 1 and row["rationally_feasible_joint_class_index"] == [0]
    leaf = row["joint_class"][0]
    assert leaf["squarefree_class_by_simple_eigenvalue"] == [3]
    assert leaf["allowed_deletion_index"] == [0, 3, 5, 10, 11, 14, 19, 20, 22]
    assert leaf["configuration"]["status"] == "rationally feasible"
    assert profile["ordinary_record_file"] in documents[prefix + "_preflight.md"]
    assert profile["ordinary_record_sha256"] in documents[prefix + "_preflight.md"]
    return names, profile, leaf


def complete_groups(inputs, result):
    evidence = result["fixed_new_evidence_file_sha256"]
    assert evidence == FINAL_EVIDENCE and len(evidence) == 49
    inputs.bind_map(evidence)
    inputs.bind_map(GROUP_MANIFEST)
    r1 = inputs.get("spectral_quadratic_field_remaining_input.json")
    high = inputs.get("spectral_number_field_last_high_source256_manifest.json")
    flags(r1, ("manifest_complete", "independent_audit_complete", "frozen_b23_twenty_unchanged_verified",
               "frozen_b22_six_unchanged_verified", "all_new_scope_profile_frame_audit_input_hashes_verified"))
    assert r1["selected_source_id"] == QUAD_ORDER
    assert len(r1["frozen_new_artifact_sha256"]) == 17
    assert len(r1["frozen_b22_summary_artifact_sha256"]) == 6 and len(r1["frozen_b23_artifact_sha256"]) == 20
    for field in ("frozen_new_artifact_sha256", "all_input_sha256", "frozen_b22_summary_artifact_sha256", "frozen_b23_artifact_sha256"):
        inputs.bind_map(r1[field])
    assert high["source_id"] == 256 and high["source_excluded"] is True and high["sole_retained_leaf_count"] == 1
    high_files = {row["file"]: row["sha256"] for row in high["file"]}
    assert len(high_files) == len(high["file"]) == 10
    inputs.bind_map(high_files)
    for row in high["file"]:
        assert len(inputs.read(row["file"])) == row["byte_count"]
    one = {"spectral_quadratic_field_pair_preflight" + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_numeric_audit.py", "_numeric_audit.json")}
    two = {"spectral_number_field_pair_support_extension" + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_audit.py", "_audit.json")}
    theory = ["spectral_source676_" + suffix + ".md" for suffix in ("preflight", "preflight_audit", "fiber", "fiber_indep_audit", "pair_lattice", "pair_lattice_audit", "closure", "closure_audit")]
    groups = {"remaining_r1": sorted(set(r1["frozen_new_artifact_sha256"]) | {"spectral_quadratic_field_remaining_input.json"}),
              "source129": sorted(one), "source235": sorted(two),
              "source256": sorted(set(high_files) | {"spectral_number_field_last_high_source256_manifest.json"}),
              "source676": theory}
    required = set().union(*(set(names) for names in groups.values()))
    assert len(required) == sum(len(names) for names in groups.values()) == 49
    assert set(evidence) == required and result["complete_evidence_group_file"] == groups
    for mapping in (GROUP_MANIFEST, r1["frozen_new_artifact_sha256"], high_files):
        assert all(evidence[name] == digest for name, digest in mapping.items())
    return groups


def family(source, audit, selected, completed, excluded, extra):
    assert excluded <= completed <= selected
    pending = selected - completed
    return {"source_file": source, "audit_file": audit,
            "selected_source_id": sorted(selected), "completed_source_id": sorted(completed),
            "pending_source_id": sorted(pending), "excluded_source_id": sorted(excluded),
            "retained_source_id": sorted(completed - excluded),
            "assessment_complete": not pending, "independent_audit_complete": not pending,
            "completed_scope_assessment_complete": True, "completed_scope_independent_audit_complete": True, **extra}


def families(inputs, base, old_rows, coefficients, keys):
    report, qp, qf, qa = remaining_quadratic(inputs, old_rows, coefficients, keys)
    p129, a129 = source129(inputs, old_rows, coefficients, keys)
    p235, a235 = source235(inputs, old_rows, coefficients, keys)
    p256, a256, leaf256 = source256(inputs, old_rows, coefficients, keys)
    theory_names, factor676, leaf676 = source676(inputs, old_rows, coefficients, keys)
    old_coverage = base["family_coverage"]["quadratic_field_norm_frame_extension"]
    domain = unique(old_coverage["selected_source_id"])
    previous = unique(old_coverage["completed_source_id"])
    assert len(domain) == 28 and len(previous) == 15
    assert previous.isdisjoint(QUAD_SELECTED) and domain == previous | QUAD_SELECTED
    assert old_coverage["pending_source_id"] == sorted(QUAD_SELECTED)
    assert qa["full_r1_quadratic_domain_source_id"] == sorted(domain)
    assert qa["preceding_completed_source_id"] == sorted(previous)
    assert qa["collection_completed_source_id"] == qp["collection_completed_source_id"] == sorted(previous | set(QUAD_ORDER))
    assert qa["collection_pending_source_id"] == qp["collection_pending_source_id"] == sorted(QUAD_PENDING)
    assert qa["collection_classification_complete"] is qp["collection_classification_complete"] is False
    inputs.bind(qa["scope_file"], qa["scope_sha256"])
    inputs.bind_map(qa["frozen_b23_artifact_sha256"])
    assert len(qa["frozen_b23_artifact_sha256"]) == 20
    statistics = ["completed_parent_count", "completed_joint_leaf_count", "completed_allowed_column_count", "completed_norm_frame_row_count",
                  "rational_witness_count", "farkas_certificate_count", "retained_union_type_count", "retained_leaf_weighted_type_count"]
    assert [qa[key] for key in statistics] == [qf[key] for key in statistics] == [5, 629, 887, 710, 3, 626, 31, 31]
    all_leaves = [{"source_id": i, **row} for i in QUAD_ORDER for row in report[i]["verified_leaf_identity"]]
    expected = {
        METHOD[0]: family("spectral_quadratic_field_remaining_frame.json", "spectral_quadratic_field_remaining_audit.json", QUAD_SELECTED, set(QUAD_ORDER), NEW[METHOD[0]],
                          {"completion_kind": "independently audited saved numerical certificates", "scope_file": qa["scope_file"],
                           "full_r1_domain_source_id": sorted(domain), "previous_completed_source_id": sorted(previous),
                           "cumulative_completed_source_id": sorted(previous | set(QUAD_ORDER)), "cumulative_pending_source_id": sorted(QUAD_PENDING),
                           "verified_leaf_identity": all_leaves, "statistic": {key: qa[key] for key in statistics}, "profile_statistic": qa["profile_statistic"]}),
        METHOD[1]: family("spectral_quadratic_field_pair_preflight.json", "spectral_quadratic_field_pair_preflight_numeric_audit.json", {129}, {129}, {129},
                          {"completion_kind": "independently audited numerical capacity certificate", "verified_leaf_identity": [a129["inherited_leaf_identity"]],
                           "capacity_certificate": a129["capacity_certificate"], "unique_count": a129["unique_count"], "whole_parent_excluded": True}),
        METHOD[2]: family("spectral_number_field_pair_support_extension.json", "spectral_number_field_pair_support_extension_audit.json", {235}, {235}, {235},
                          {"completion_kind": "independently audited numerical zero-row pair certificate", "verified_leaf_identity": a235["incoming_feasible_frame_leaf_identity"],
                           "inherited_projection_identity": a235["inherited_projection_identity"], "unique_nonnegative_count": a235["count"]["unique_nonnegative_count_in_allowed_order"],
                           "required_pair": [338, 1], "forced_seidel_entry": "2", "whole_parent_excluded": True}),
        METHOD[3]: family("spectral_number_field_last_high_source256_preflight.json", "spectral_number_field_last_high_source256_audit.json", {256}, {256}, {256},
                          {"completion_kind": "final proof with independently audited numerical count and capacity certificate",
                           "verified_leaf_identity": [{"source_id": 256, "old_joint_class_index": 0, "number_field_class_index": 0, "allowed_deletion_index": a256["allowed_deletion_index"]}],
                           "closure_certificate": a256["closure_certificate"], "historical_producer_parent_excluded": False, "historical_producer_audit_complete": False,
                           "complete_count_row_count": 17, "complete_count_column_count": 22, "row_rank": 11, "affine_dimension": 11, "whole_parent_excluded": True}),
        METHOD[4]: family("spectral_source676_closure.md", "spectral_source676_closure_audit.md", {676}, {676}, {676},
                          {"completion_kind": "independently audited pure-theory whole-parent proof", "numerical_audit_applicable": False, "new_numerical_program_executed": False,
                           "root_final_proof_and_independent_review_accepted": True, "proof_file_sha256": {name: FINAL_EVIDENCE[name] for name in theory_names},
                           "ordinary_record_file": factor676["ordinary_record_file"], "ordinary_record_sha256": factor676["ordinary_record_sha256"],
                           "characteristic_factor": [{"polynomial_descending": [1, 5], "multiplicity": 41}] + [{"polynomial_descending": row["polynomial_descending"], "multiplicity": row["multiplicity"]} for row in factor676["factor"]],
                           "all_weight_branches_excluded": True, "weight5_branch_excluded": True, "remaining_weight_count": [45, 14, 0],
                           "forced_deletion_type_index": [0, 3, 10, 14], "forced_deletion_type_count": [8, 36, 9, 6], "subconfiguration_size": 44,
                           "subconfiguration_rank_upper_bound": 16, "subconfiguration_rank_lower_bound": "275/17", "whole_parent_excluded": True})}
    metadata = {METHOD[0]: report}
    metadata.update({name: {i: {"retained_union_deletion_index": []} for i in NEW[name]} for name in METHOD[1:]})
    return expected, metadata, domain, previous | set(QUAD_ORDER)


def editorial_finalization(raw_artifact):
    reconstructed = {}
    old = EDITORIAL_OLD_SENTENCE.encode("utf-8")
    for suffix in (".py", ".md"):
        name = PREFIX + suffix
        sentence = EDITORIAL_NEW_SENTENCE
        if suffix == ".py":
            sentence = sentence.replace("{-1,1}", "{{-1,1}}")
        new = sentence.encode("utf-8")
        assert raw_artifact[name].count(new) == 1 and raw_artifact[name].count(old) == 0
        reconstructed[name] = sha(raw_artifact[name].replace(new, old, 1))
    name = PREFIX + ".json"
    new = ('"summary_script_sha256": "' + ARTIFACT[PREFIX + ".py"] + '"').encode()
    old = ('"summary_script_sha256": "' + EDITORIAL_ORIGINAL_ARTIFACT[PREFIX + ".py"] + '"').encode()
    assert raw_artifact[name].count(new) == 1 and raw_artifact[name].count(old) == 0
    reconstructed[name] = sha(raw_artifact[name].replace(new, old, 1))
    reconstructed[PREFIX + "_input.json"] = sha(raw_artifact[PREFIX + "_input.json"])
    assert reconstructed == EDITORIAL_ORIGINAL_ARTIFACT
    assert ARTIFACT[PREFIX + "_input.json"] == EDITORIAL_ORIGINAL_ARTIFACT[PREFIX + "_input.json"]
    return {"kind": "controlled post-generation editorial finalization; no producer rerun",
            "old_sentence": EDITORIAL_OLD_SENTENCE, "new_markdown_sentence": EDITORIAL_NEW_SENTENCE,
            "new_producer_sentence": EDITORIAL_NEW_SENTENCE.replace("{-1,1}", "{{-1,1}}"),
            "original_four_artifact_sha256": reconstructed, "final_four_artifact_sha256": ARTIFACT,
            "all_original_bytes_reconstructed_by_only_the_declared_reverse_changes": True,
            "input_snapshot_bytes_unchanged": True, "json_change_is_only_summary_script_sha256": True,
            "producer_execution_count": 1, "mathematical_data_or_parent_union_changed": False}


def run():
    assert FINAL_READINESS_ACCEPTED and len(ARTIFACT) == 4, "Awaiting explicit readiness GO and final frozen main artifacts"
    raw_artifact = {name: (WORK / name).read_bytes() for name in ARTIFACT}
    assert {name: sha(body) for name, body in raw_artifact.items()} == ARTIFACT
    editorial = editorial_finalization(raw_artifact)
    result, snapshot = [json.loads(raw_artifact[PREFIX + suffix]) for suffix in (".json", "_input.json")]
    inputs = Inputs(snapshot)
    assert result["summary_script_sha256"] == ARTIFACT[PREFIX + ".py"]
    assert result["input_snapshot_file"] == PREFIX + "_input.json"
    assert result["input_snapshot_sha256"] == ARTIFACT[PREFIX + "_input.json"]
    assert result["input_sha256"] == inputs.expected
    assert len(inputs.expected) == result["checked_input_file_count"] == 2214
    assert snapshot["frozen_batch"] == result["frozen_batch"] == "B24"
    assert snapshot["baseline_summary_sha256"] == BASE_SHA
    assert snapshot["scope"] == result["scope"]
    (base, old_input, previous, old_rows, rows, coefficients, keys, methods,
     old_excluded, before) = baseline(inputs, result, snapshot)
    groups = complete_groups(inputs, result)
    assert snapshot["final_evidence_sha256"] == FINAL_EVIDENCE
    assert snapshot["complete_evidence_group_file"] == groups
    expected_families, metadata, r1_domain, r1_completed = families(inputs, base, old_rows, coefficients, keys)
    assert result["family_coverage"] == expected_families
    selected = {name: unique(row["selected_source_id"]) for name, row in expected_families.items()}
    completed = {name: unique(row["completed_source_id"]) for name, row in expected_families.items()}
    pending = {name: unique(row["pending_source_id"]) for name, row in expected_families.items()}
    assert {name: unique(row["excluded_source_id"]) for name, row in expected_families.items()} == NEW
    additions = set().union(*NEW.values())
    selected_union, completed_union, pending_union = [set().union(*mapping.values()) for mapping in (selected, completed, pending)]
    assert additions == {129, 235, 256, 673, 676, 712} and additions <= before
    assert len(additions) == sum(map(len, NEW.values())) == 6
    assert selected_union <= before and len(selected_union) == sum(map(len, selected.values())) == 17
    assert len(completed_union) == sum(map(len, completed.values())) == 9
    assert pending_union == QUAD_PENDING and len(pending_union) == 8
    assert not pending_union & completed_union and pending_union | completed_union == selected_union
    assert not set(METHOD) & set(methods)
    methods.update(NEW)
    excluded, remaining = old_excluded | additions, before - additions
    assert pending_union <= remaining
    assert len(excluded) == sum(map(len, methods.values())) == 1688
    assert set().union(*methods.values()) == excluded and len(remaining) == 30
    assert result["method_source_id"] == {name: sorted(ids) for name, ids in methods.items()}
    assert result["exclusion_method_count"] == {name: len(ids) for name, ids in methods.items()}
    assert result["new_method_priority_order"] == snapshot["new_method_priority_order"] == METHOD
    assert result["raw_new_evidence_source_id"] == result["new_method_source_id"] == {name: sorted(ids) for name, ids in NEW.items()}
    assert result["new_excluded_source_id"] == sorted(additions)
    for name in ("new_excluded_count", "new_evidence_raw_exclusion_count", "new_evidence_union_count"):
        assert result[name] == 6
    assert result["new_evidence_duplicate_count"] == 0 and result["new_evidence_overlap_source_id"] == {}
    for name in ("new_evidence_already_excluded", "selected_evidence_already_excluded"):
        assert result[name + "_source_id"] == [] and result[name + "_count"] == 0
    for label, values, count in (("selected", selected_union, 17), ("completed", completed_union, 9), ("pending", pending_union, 8)):
        assert result["new_evidence_" + label + "_source_id"] == sorted(values)
        assert result["new_evidence_" + label + "_parent_count"] == count
    assert result["all_selected_new_evidence_parents_examined"] is False
    assert result["excluded_source_id"] == sorted(excluded) and result["unconditional_excluded_count"] == 1688
    assert result["remaining_source_id"] == sorted(remaining) and result["remaining_count"] == 30
    norm_excluded = set(base["method_source_id"]["quadratic_field_norm_frame_extension"]) | NEW[METHOD[0]]
    assert len(r1_domain) == 28 and len(r1_completed) == 20 and len(norm_excluded) == 15
    assert r1_domain - r1_completed == QUAD_PENDING
    assert r1_completed - norm_excluded == {75, 79, 102, 129, 217}
    cumulative = {"selected_source_id": sorted(r1_domain), "selected_parent_count": 28,
                  "completed_source_id": sorted(r1_completed), "completed_parent_count": 20,
                  "pending_source_id": sorted(QUAD_PENDING), "pending_parent_count": 8,
                  "assessment_complete": False, "independent_audit_complete": False,
                  "norm_frame_excluded_source_id": sorted(norm_excluded),
                  "norm_frame_retained_source_id": sorted(r1_completed - norm_excluded),
                  "completed_still_globally_remaining_source_id": sorted(r1_completed & remaining),
                  "scope_rule": "Classified norm-frame retention is a stage result; source129 is subsequently excluded by its independent pair-capacity proof"}
    assert result["r1_quadratic_cumulative_coverage"] == cumulative
    reports = []
    for i in sorted(coefficients):
        prior = old_rows[i]
        expected = dict(prior)
        expected.update(previous_summary_file=BASE + ".json", previous_summary_status=prior["status"],
                        previous_new_parent_exclusion_evidence=prior.get("new_parent_exclusion_evidence", []),
                        exclusion_method=[name for name, ids in methods.items() if i in ids],
                        new_parent_exclusion_evidence=[name for name in METHOD if i in NEW[name]],
                        new_evidence_repeats_baseline_exclusion=False,
                        status="excluded" if i in excluded else "ordinary-feasible", remain=i in remaining)
        for name in METHOD:
            expected[name + "_status"] = ("excluded" if i in NEW[name] else "retained" if i in completed[name]
                                          else "pending-unexamined" if i in pending[name] else "outside-selected-scope")
            expected[name + "_parent_complete"] = expected[name + "_parent_independently_audited"] = i in completed[name]
            expected[name + "_pending"] = i in pending[name]
            if i in completed[name]:
                expected[name + "_source_file"] = expected_families[name]["source_file"]
                expected[name + "_retained_union_deletion_index"] = metadata[name][i]["retained_union_deletion_index"]
        expected["r1_quadratic_latest_classification_status"] = ("audited-infeasible" if i in norm_excluded else
            "audited-rationally-feasible" if i in r1_completed else "pending-unexamined" if i in QUAD_PENDING else "outside-full-domain")
        expected["r1_quadratic_latest_classification_complete"] = i in r1_completed
        assert rows[i] == expected, i
        reports.append({"source_id": i, "spectrum_key": keys[i], "identity_and_complete_row_verified": True,
                        "remain": i in remaining, "pending_new_evidence": i in pending_union,
                        "new_parent_exclusion_evidence": expected["new_parent_exclusion_evidence"],
                        "r1_quadratic_latest_classification_status": expected["r1_quadratic_latest_classification_status"]})
    simple = {i for i, row in old_rows.items() if row["simple_integer_classification"] == "has-simple-integer-root"}
    none = {i for i, row in old_rows.items() if row["simple_integer_classification"] == "no-simple-integer-root"}
    high = unique(base["profile_high_degree_only_source_id"])
    assert len(simple) == 289 and len(none) == 353 and len(high) == 258 and not simple & none
    assert before <= simple | none
    assert additions & simple == {129, 235, 673, 676, 712} and additions & none == {256}
    assert len(remaining & simple) == result["remaining_simple_integer_count"] == 21
    assert len(remaining & none) == result["remaining_no_simple_integer_count"] == 9
    assert not remaining & high and result["remaining_high_degree_only_count"] == 0
    assert result["remaining_high_degree_only_source_id"] == [] and result["profile_high_degree_only_source_id"] == sorted(high)
    assert len((remaining & none) - high) == result["remaining_no_simple_integer_with_simple_quadratic_count"] == 9
    for name in ("ordinary_pending_count", "ordinary_completed_count", "ordinary_excluded_count", "ordinary_rationally_feasible_count",
                 "deletion_complete", "admissible_deletion_complete", "simple_integer_classification_domain_count",
                 "simple_integer_spectrum_count", "no_simple_integer_spectrum_count"):
        assert result[name] == base[name]
    assert result["remaining_ordinary_feasible_count"] == 30 and result["ordinary_pending_count"] == 0
    assert result["deletion_complete"] is False and result["admissible_deletion_complete"] is True
    assert result["status_count"] == {"excluded": 1688, "ordinary-feasible": 30}
    flags(result, ("summary_complete", "source_enumeration_complete"))
    for name in ("inherited_simple_integer_classification_recomputed", "conditional_geometric_cases_counted_as_new_spectra", "lp_or_old_mathematical_verification_rerun"):
        assert result[name] is False
    assert result["matrix_existence_status"] == "unsolved"
    assert result["excluded_from_union_scope"] == ["source146 partial leaf restrictions and partial sign or integrality closures", "conditional K2 and K3 geometry", "later B25 evidence"]
    assert set(inputs.expected) == inputs.required, sorted(set(inputs.expected) ^ inputs.required)
    inputs.finish()
    assert {name: sha((WORK / name).read_bytes()) for name in ARTIFACT} == ARTIFACT
    return {"audit_complete": True, "freeze_recommended": True,
            "scope": "B24 frozen evidence groups, all 1718 coefficient keys and complete candidate rows, complete incoming parent coverage, six disjoint exclusions, and eight pending R1 classifications",
            "imports_producer_or_old_verifiers": False, "linear_programs_run": False,
            "old_mathematical_certificates_reverified": False, "polynomial_factorization_or_root_classification_run": False,
            "cartesian_field_classes_or_omissions_regenerated": False,
            "source_sha256": SOURCE_SHA, "source_count": 1718, "artifact_sha256": ARTIFACT,
            "editorial_finalization": editorial,
            "previous_sixty_file_sha256": previous, "input_sha256": inputs.checked,
            "checked_input_file_count": len(inputs.checked), "inherited_b23_input_file_count": 2151,
            "fixed_new_evidence_file_sha256": FINAL_EVIDENCE, "complete_evidence_group_file": groups,
            "all_1718_coefficient_keys_and_complete_candidate_rows_verified": True,
            "all_completed_parent_and_branch_identity_coverage_verified": True,
            "all_new_parent_exclusions_have_complete_independent_audit_coverage": True,
            "source676_frozen_complete_proof_and_independent_pure_theory_review_verified": True,
            "historical_and_current_r1_classification_statuses_distinguished": True,
            "pending_parent_status_and_no_exclusion_verified": True,
            "family_coverage": expected_families, "r1_quadratic_cumulative_coverage": cumulative,
            "baseline_excluded_count": 1682, "baseline_remaining_count": 36,
            "new_evidence_raw_exclusion_count": 6, "new_evidence_union_count": 6, "new_evidence_duplicate_count": 0,
            "new_evidence_already_excluded_source_id": [], "new_evidence_already_excluded_count": 0,
            "selected_evidence_already_excluded_source_id": [], "selected_evidence_already_excluded_count": 0,
            "new_evidence_selected_source_id": sorted(selected_union), "new_evidence_selected_parent_count": 17,
            "new_evidence_completed_source_id": sorted(completed_union), "new_evidence_completed_parent_count": 9,
            "new_evidence_pending_source_id": sorted(pending_union), "new_evidence_pending_parent_count": 8,
            "all_selected_new_evidence_parents_examined": False,
            "new_excluded_count": 6, "new_excluded_source_id": sorted(additions),
            "new_method_source_id": {name: sorted(ids) for name, ids in NEW.items()},
            "new_methods_disjoint_from_each_other_and_all_inherited_methods": True,
            "unconditional_excluded_count": 1688, "remaining_count": 30, "remaining_source_id": sorted(remaining),
            "remaining_simple_integer_count": 21, "remaining_no_simple_integer_count": 9,
            "remaining_high_degree_only_count": 0, "remaining_high_degree_only_source_id": [],
            "remaining_no_simple_integer_with_simple_quadratic_count": 9, "candidate": reports,
            "matrix_existence_status": "unsolved", "cpu_limit_seconds_including_import": CPU_LIMIT}


def expire(signum, frame):
    raise TimeoutError("Bounded metadata audit exceeded 1.5 CPU seconds")


def main():
    assert FINAL_READINESS_ACCEPTED, "This preparation file has no execution authorization"
    destination = WORK / (PREFIX + "_audit.json")
    assert not destination.exists(), "Refusing to overwrite a frozen audit"
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, CPU_LIMIT - time.process_time()))
    result = run()
    result["audit_script_sha256"] = sha(Path(__file__).read_bytes())
    result["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
    assert result["elapsed_cpu_seconds_including_import_before_output"] < CPU_LIMIT
    body = json.dumps(result, indent=2) + "\n"
    destination.write_text(body)
    print(json.dumps({"audit_complete": True, "freeze_recommended": True,
                      "audit_script_sha256": result["audit_script_sha256"],
                      "audit_json_sha256": sha(body.encode()),
                      "checked_input_file_count": result["checked_input_file_count"],
                      "new_excluded_count": 6, "unconditional_excluded_count": 1688,
                      "remaining_count": 30, "new_evidence_pending_parent_count": 8,
                      "elapsed_cpu_seconds_including_import": time.process_time()}), flush=True)
    assert time.process_time() < CPU_LIMIT
    signal.setitimer(signal.ITIMER_PROF, 0)


if __name__ == "__main__":
    main()
