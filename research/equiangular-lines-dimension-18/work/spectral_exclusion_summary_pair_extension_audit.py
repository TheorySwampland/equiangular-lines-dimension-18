"""Independent B25 frozen-input, complete-parent and union metadata audit.

Preparation only until the final evidence set, main artifacts and CPU budget
are explicitly accepted. No producer or previous audit is imported or run.
"""

import time
import hashlib
import json
from pathlib import Path
import signal


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_pair_extension"
BASE = "spectral_exclusion_summary_pair_capacity"
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
BASE_FILES = {
    BASE + ".py": "6c2115132c021f95753dcdc635d20097ca757497db178877637ac43e96374f66",
    BASE + ".json": "d3228d820264c8370eb5a00bf134b0c448b658e61b4dec25e4490ea9f64578c2",
    BASE + "_input.json": "a3c46a8fbf35a0c5474ad0f89adfb836a5cf28c4e84a758a88331bd39dc5ec6a",
    BASE + ".md": "588fd672be1df064089fd8844e7ed98005acca9026e796a283d21927559c1516",
    BASE + "_audit.py": "db96f4ad07dedd8b730fcf04c0418d5a8d76271c73fb714fdf0bcb8bed9160f1",
    BASE + "_audit.json": "5834b663ad4302a7bfe57529ea15622131f62334d3c1fb18c1161b0c11475fb8",
}
TAIL = "spectral_quadratic_field_tail"
PAIR164 = "spectral_number_field_pair_support_164_preflight"
PAIR280 = "spectral_number_field_pair_support_280_preflight"
PAIR12 = "spectral_quadratic_field_no_integer_preflight"
PAIR19 = "spectral_quadratic_field_no_integer_preflight_source19"
PAIR146 = "spectral_number_field_pair_support_146_closure"
PAIR217 = "spectral_quadratic_field_pair_support_217_preflight"
BORDER334 = "spectral_quadratic_field_no_integer_preflight_source334"
UPPER_BOUND_NAVIGATION = "../output/upper-bound.md"
UPPER_BOUND_NAVIGATION_SHA = "277f611f4195cbc7621257657c830ae647c453489d52123e427b655d079d5881"
CORE_METHOD = ["quadratic_field_norm_frame_tail", "number_field_pair_capacity_source164",
               "number_field_pair_capacity_source280", "quadratic_field_pair_capacity_no_integer"]
OPTIONAL_METHOD = {19: "quadratic_field_residual_capacity_source19", 146: "number_field_projected_graph_rank_source146", 217: "quadratic_field_count_integrality_source217",
                   334: "quadratic_field_border_to_sixty_source334"}
TAIL_ORDER = [80, 263, 282, 23]
TAIL_SELECTED = {23, 80, 263, 282, 296, 586, 778, 1042}
TAIL_PENDING = {296, 586, 778, 1042}
TAIL_MANIFEST_SHA = "797c86d8ca41e104d577e740875c8da57090c73541565217943fff4e90223bcb"
PAIR280_MANIFEST_SHA = "2a878a7f349f4e356e1ae257e390e0a21e0fd45ba3638bf95a630cbd02f54fd4"
PAIR217_MANIFEST_SHA = "f6a55f3c5006ec76ff5f2181af64eeac737b9b828126e28dbbb690d862ec86d3"
IDENTITY = ["inherited_branch_index", "support_case_index", "family", "source_file",
            "source_sha256", "projection_joint_class_index"]
ARTIFACT = {
    "spectral_exclusion_summary_pair_extension.py": "ba57281cce1d3b1136cbddbc1beaa7130ba549fe54c2771a55de2261e8cec8d5",
    "spectral_exclusion_summary_pair_extension.json": "8b32879e1c83581c497c2ece7700f28bd7973a589611f07ae786a0b7579d623e",
    "spectral_exclusion_summary_pair_extension_input.json": "7b39c00fffb81eb3c3d55a982d85e0ab5b1ce55cb51c0f021be52a980147652a",
    "spectral_exclusion_summary_pair_extension.md": "4cf8abbf276924b79a768d9b69d0f2a2a095672fa9c472f981d79e7c6c958fa1"
}
FINAL_EVIDENCE = {
    "regularization-audit.md": "5b86e0aa762b7db80df9c81a4d126a586f56df0af5554af37e41a972eda4e1d1",
    "regularization-cycle.md": "d652fcbc51619c54b768617e1574c9a2d7ec366d62e367715914be1d7140ab5c",
    "regularization-support-audit.md": "134e3a416b13da0d4e838d35c703499ca551a57e0a39a99ab6e11d6f12336653",
    "regularization.md": "a1121e44f4a3065e67db375af2ee920f5f4cc7c9ae67672b8bbe72b08814486c",
    "spectral_number_field_pair_support_146_closure.json": "e2714f206fe02673f6527c99f24d1263b51e533b83ef396bddac02428895c2e3",
    "spectral_number_field_pair_support_146_closure.md": "d5cf38d6968e38417ea65fca703f5d88e4c6252bc4b85c8b147d8d4ed6d62dec",
    "spectral_number_field_pair_support_146_closure.py": "45442427c13cadec7d40c3a5d7d7459fa5e7decef27a4c62cfb1d90c65c96602",
    "spectral_number_field_pair_support_146_closure_audit.md": "e6efd5a5c9ef4be683869e6819c8bd525205d2831b9702c29a89c9d77dbd0232",
    "spectral_number_field_pair_support_146_closure_numeric_audit.json": "5594b549ca03620892cef59a7f7054b96a4fd1556707d66e89d4f5cba13345a5",
    "spectral_number_field_pair_support_146_closure_numeric_audit.py": "af72107c6bc34457bdd414be54ed4dcf6aefdaf268c666f0690b6ecf5fcc695a",
    "spectral_number_field_pair_support_146_followon_audit.md": "6ab3b4f95560ad7a8f1c7666cd6634029ea3117c94b9a791a608667640006838",
    "spectral_number_field_pair_support_164_preflight.json": "2d8e308eb06b67eec97b448f186161bbd683105144392364bae6891650c38a35",
    "spectral_number_field_pair_support_164_preflight.md": "6e62a9d42c2355c8dedc1cdc15ea476910932ad91451a96862743beeae94769f",
    "spectral_number_field_pair_support_164_preflight.py": "dd455a2ce252cca9f05fc8e8ab951614c721763a7efaba1c3ef4c607966c000d",
    "spectral_number_field_pair_support_164_preflight_audit.json": "aa1fbf1b665c7f9b6875d2a1671ec3ed77069b44bb7695268d3ece6e9cf88249",
    "spectral_number_field_pair_support_164_preflight_audit.py": "7a56d16f9d68841432ff47a2ae5b00029a356c2e4ca1a83ea7c5d89568e1ad29",
    "spectral_number_field_pair_support_164_preflight_theory_audit.md": "a589312f780599266a6c43753e8f74c24a61562b826c71331b20944cc92c99c5",
    "spectral_number_field_pair_support_280_preflight.json": "4d2b0cc5e8aa38bfa0b49cd8d26b748f286330c8a556fc581a5a89818f0f17d9",
    "spectral_number_field_pair_support_280_preflight.md": "a8b91d7884fff2c6b7d07f899459b171b0235a80e7d1a33a830ab3b3e9cc344e",
    "spectral_number_field_pair_support_280_preflight.py": "93252b7b9b1b621d84a8241a2dcbbb7719a2b09c2495db224237480edc06b140",
    "spectral_number_field_pair_support_280_preflight_audit.json": "195ef497f8fa7a5c07158b3f9bc683bd8bd3b1ccd9e0c1d80d79d93c27d61675",
    "spectral_number_field_pair_support_280_preflight_audit.py": "43c8478b2679e8aadbcb3f9d92f1a75499c98ab8b7859ba647309446d8e26e53",
    "spectral_number_field_pair_support_280_preflight_closure.md": "8fec131dabbfdd3cf1eee66e8fb1658d14675aef3c313dd4c56dd270c01785d9",
    "spectral_number_field_pair_support_280_preflight_manifest.json": "2a878a7f349f4e356e1ae257e390e0a21e0fd45ba3638bf95a630cbd02f54fd4",
    "spectral_number_field_pair_support_280_preflight_run.log": "46f2f19d6dee1446b358232c761a0d2738e511e95644b84bd1791e40880caf14",
    "spectral_number_field_pair_support_280_preflight_theory_audit.md": "4859bcff7658efa08681f63f0b080f08d4bb3d7880a55c57c7b77c8fcf9ceacc",
    "spectral_quadratic_field_no_integer_preflight.json": "246dee291de1d5ccf1c2cde8ab6a2480d54119501d90b97f41236c6cf0287658",
    "spectral_quadratic_field_no_integer_preflight.md": "5616f861d72cfa116c0391fec063139995bb8c5be0d9dd864dc76467575c4eb4",
    "spectral_quadratic_field_no_integer_preflight.py": "4409d7868de42c38e34d37324bae97bf34e99487cd4faa71d6c742ec3324d847",
    "spectral_quadratic_field_no_integer_preflight_execution.md": "5c78f1c9d2a6a01a3314413a84b6cea5b49aea09cb10e7f34e66c99ac7e746c0",
    "spectral_quadratic_field_no_integer_preflight_numeric_audit.json": "b3fa55c2dee636675a8ccd286dc15d33bcd492582fce7e7ed165f06930d778a2",
    "spectral_quadratic_field_no_integer_preflight_numeric_audit.py": "f07df2029e2c22556ff2edd872e8afa1344c7af2cce9b270adbbf126fb7a85db",
    "spectral_quadratic_field_no_integer_preflight_numeric_audit_run.log": "9f7d9729e4ca86c0ca158035980980ca911ba63a290ab1925343eaf736db52cc",
    "spectral_quadratic_field_no_integer_preflight_numeric_audit_time.txt": "d58ff4323e4453b40ede6acdc1ceac6f433d577c4954513efb7ad9e5b1c23a14",
    "spectral_quadratic_field_no_integer_preflight_readiness.md": "86c5b9f5eebd18a95055a95884e61ad60f66a8f7ba5375be26d7e4caf1463af8",
    "spectral_quadratic_field_no_integer_preflight_run.log": "1b1203451ed84fccaa415774a37c269ff5b1fae76ed159352969aa226f3398ce",
    "spectral_quadratic_field_no_integer_preflight_source19.json": "05bb3943809b18ad282c235c6e2e373e335cd2ad8daa14fb7c69943ad9709feb",
    "spectral_quadratic_field_no_integer_preflight_source19.md": "9db4fba173a8fdc2f769ecbba9641ccbd5d7dc391dca96484196de0076f7b1b0",
    "spectral_quadratic_field_no_integer_preflight_source19.py": "46d417a6e7e224b5a985feaee2514df7090c858ce97adc9a469483f410fb4ba3",
    "spectral_quadratic_field_no_integer_preflight_source19_execution.md": "b9c8608f6c74b09874b36e3c044dbbde7fcea68397fd347dc0addfbc2a23c587",
    "spectral_quadratic_field_no_integer_preflight_source19_numeric_audit.json": "380fce403d9517f0962eb82e45f3664f913143b393b2675c760c04acfef2151e",
    "spectral_quadratic_field_no_integer_preflight_source19_numeric_audit.py": "65d73f927a5fe1bbebd0ae5dd10294fe1360877b84038bc0dfd591d49cb613f8",
    "spectral_quadratic_field_no_integer_preflight_source19_numeric_audit_run.log": "2ba46268c33141ebcf8898430e50a0537e8d7bc73a296d9f58502aafe62a57f6",
    "spectral_quadratic_field_no_integer_preflight_source19_numeric_audit_time.txt": "e4c9b11772a493934282ba0ae426cda1569f330360c1fb34302557129cac724b",
    "spectral_quadratic_field_no_integer_preflight_source19_run.log": "a90f3270b2861c3a9c20936b4d1df5c5501c4d32cbf5012693387f2f8ddf8c0f",
    "spectral_quadratic_field_no_integer_preflight_source19_theory_audit.md": "32896520520abefde3fb45328027c85062ad1babfb373a8653bcd1ec3d752139",
    "spectral_quadratic_field_no_integer_preflight_source19_time.txt": "20a7cbacd364af2c5880e483affd5ff9e0ee00fedd94dd75dab3c36bd395c7c2",
    "spectral_quadratic_field_no_integer_preflight_source334.json": "f707bb002d1f8aa3f6ca3fc977999d78804a4d0ce449e7b60a24e336716e755b",
    "spectral_quadratic_field_no_integer_preflight_source334.md": "a2117ff0e946a9568ab456fb09f6bc90ad25b68d24b443db3c82803fe5ea24b9",
    "spectral_quadratic_field_no_integer_preflight_source334.py": "f15d120892f51d85af8cbacb60bac19b9e889bbf8c438a59bee61a9566b7663c",
    "spectral_quadratic_field_no_integer_preflight_source334_execution.md": "a5b679338dc5645980ef321c50a0b6df6e9719b32f7721f5146cef47d0c99917",
    "spectral_quadratic_field_no_integer_preflight_source334_numeric_audit.json": "b721222f9b6980d80af4e79e1cc3deb270b43827121d47b81e48b9ca32a02da3",
    "spectral_quadratic_field_no_integer_preflight_source334_numeric_audit.py": "e0c13dbf80dc587a8308eba67f04c2c6f27e5fad79b384595f7406d1d81896ae",
    "spectral_quadratic_field_no_integer_preflight_source334_numeric_audit_run.log": "d65eda53a0c23579b9ec68e09fe45dcd6764107a1c432da8fe0656b1f0357afa",
    "spectral_quadratic_field_no_integer_preflight_source334_numeric_audit_time.txt": "24fc7d90b1ebd8b5e312d98fbc6f863539a07c12d0fb88c93f334385725903d1",
    "spectral_quadratic_field_no_integer_preflight_source334_run.log": "402b124050c2c1d8dd56de973b02410cc0a72c3adbf57eac889e965213fbb042",
    "spectral_quadratic_field_no_integer_preflight_source334_theory_audit.md": "a7e5e11324bf67c4eb786140ad71df5f6ff034cda76812e6e1e6b45e16226986",
    "spectral_quadratic_field_no_integer_preflight_source334_time.txt": "9c3a44d9edfd1211572db674991e7d19306253479e08934f72884f9b6e6ce687",
    "spectral_quadratic_field_no_integer_preflight_theory_audit.md": "203dc2a3a2b12097f97f09585cb919fc822301cac4ae63b45ed872ee9f1462ae",
    "spectral_quadratic_field_no_integer_preflight_time.txt": "7ccbca6ec4f93884e5bb923e1a84c86293589b6276fb007c2d3ac4b596254e68",
    "spectral_quadratic_field_pair_support_217_preflight.json": "dffa5388ce24091078bf3b0ca9b4ab5cd57ed207d4cf8d93725d3266c5c2827e",
    "spectral_quadratic_field_pair_support_217_preflight.md": "c6130fe19848f42052a679e68cfbef8c9f8bddf326a67998617bed5f182014e7",
    "spectral_quadratic_field_pair_support_217_preflight.py": "efc6bf1b3870c5555a394a9efbffb7568a3697c7dbaa4fe4236bb0e86cd7d2cc",
    "spectral_quadratic_field_pair_support_217_preflight_audit.json": "b72095d546dfa53631b017a8ca9eead72da7a609fb1f932a2a8e8af1850f31d4",
    "spectral_quadratic_field_pair_support_217_preflight_audit.py": "acb4e126423c7babbc041e6f44e5c0173e41e5972ec13a79e0323b2bc6b70f3b",
    "spectral_quadratic_field_pair_support_217_preflight_audit_run.log": "c22b93457877e64e0d4e304f4d34c067cc813a1c43ec7dd1f96c74140aadb063",
    "spectral_quadratic_field_pair_support_217_preflight_closure.md": "6885b3780d3b8434ccf024810c7b0f9388883b995a8f1ab12ac06cf2ef20013a",
    "spectral_quadratic_field_pair_support_217_preflight_manifest.json": "f6a55f3c5006ec76ff5f2181af64eeac737b9b828126e28dbbb690d862ec86d3",
    "spectral_quadratic_field_pair_support_217_preflight_run.log": "de7c6ffd2a5f7a0e76eb83a5f67880aaea44dc1b866f5641183cab5178d9a429",
    "spectral_quadratic_field_pair_support_217_preflight_theory_audit.md": "dd676124d1af9285e115ea5c33be30760e8742f6ecc2086cd1c87e30ce0b3333",
    "spectral_quadratic_field_tail_audit.json": "359f53a87e060a49d745f321d8b7edda756d6928b0640b0c52e5aee3ce2ca229",
    "spectral_quadratic_field_tail_audit.py": "aa76d4bcc4475231250e4bd8049cb47e7f67231fff14d774e85629cbe3ef7b6d",
    "spectral_quadratic_field_tail_audit_run.log": "70242ab78f621890839a8277d2c6dbc6af45f7ca7eda9c7066f01fcbecc8a89e",
    "spectral_quadratic_field_tail_audit_time.txt": "e6bbcfe7e5f3e99334d4f17f4849cffd3ee9f711f91fa386dc00c21c0fca92f9",
    "spectral_quadratic_field_tail_frame.json": "dff060bbba4c485afddcce068c680e92086a032353f71dccf5d8383fb845f564",
    "spectral_quadratic_field_tail_frame.py": "f2fc1c08af7d685e20193a128fb95d65ca8e6722bf3ac94a363526529edd25d7",
    "spectral_quadratic_field_tail_frame_run.log": "e2f6f7f73b1c2862ca49f23949faf820811025a0eea071140ed5b9b960766375",
    "spectral_quadratic_field_tail_frame_time.txt": "8394c20d785cecb1479197d65ad335472a31937296cf35fc48664b22cf15150b",
    "spectral_quadratic_field_tail_input.json": "797c86d8ca41e104d577e740875c8da57090c73541565217943fff4e90223bcb",
    "spectral_quadratic_field_tail_profile.json": "c5a196d02319da6c2e9576309e21a54192300c41c36d7789b76a8c94330fa949",
    "spectral_quadratic_field_tail_profile.md": "e88cf402d8d48a427dfbdb4ffe0b626d00662a3c9dfa65c1e5917605d67362f3",
    "spectral_quadratic_field_tail_profile.py": "092da97f455591b1c6b8e9e46388ec52ab2f3b2994226e3e4365c5bf5c8fb088",
    "spectral_quadratic_field_tail_profile_run.log": "7505288a7933038d16295c3e8af760d2ce242b79cdf2dedf9b81180aa9a8b357",
    "spectral_quadratic_field_tail_profile_time.txt": "69494b96c30b9ed80257933cc93084b82ca319143aa832129c4219462caeda74",
    "spectral_quadratic_field_tail_scope.json": "822bf3379bd143565cd5f6a148f6580d9473b387a73b88a186fb8d05377e63f9",
    "spectral_quadratic_field_tail_scope.py": "c06962368292306f28af9ff455857dce3c6e88f6685f280f1428c6f0ce30c9e6",
    "spectral_quadratic_field_tail_scope_run.log": "7a1b43caf6db55ef51d997ff7136ae7b3bfc807bf53f668ac1e726e92f1812ab",
    "spectral_quadratic_field_tail_scope_time.txt": "79625c8abb3206e59e3a894fb0681e6de3dac68feff3f4298677f91375d090c7"
}
ROOT_ACCEPTED_CUT = {12, 19, 146, 164, 217, 280, 282, 334}
ROOT_ACCEPTED_OPTIONAL_SOURCE_ID = {19, 146, 217, 334}
OPTIONAL_EVIDENCE_GROUPS = {
    "source19": [PAIR19 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_execution.md", "_numeric_audit.py", "_numeric_audit.json",
                                               "_run.log", "_time.txt", "_numeric_audit_run.log", "_numeric_audit_time.txt")],
    "source146": [PAIR146 + suffix for suffix in (".py", ".json", ".md", "_audit.md", "_numeric_audit.py", "_numeric_audit.json")]
                 + ["spectral_number_field_pair_support_146_followon_audit.md"],
    "source217": [PAIR217 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_closure.md", "_audit.py", "_audit.json",
                                                   "_run.log", "_audit_run.log", "_manifest.json")],
    "source334": [BORDER334 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_execution.md", "_numeric_audit.py", "_numeric_audit.json",
                                                  "_run.log", "_time.txt", "_numeric_audit_run.log", "_numeric_audit_time.txt")]
                 + ["regularization.md", "regularization-cycle.md", "regularization-audit.md", "regularization-support-audit.md"],
}
FINAL_READINESS_ACCEPTED = True
CPU_LIMIT = 1.5
EXPECTED_INPUT_COUNT = 2315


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
        assert not Path(name).is_absolute()
        if ".." in Path(name).parts:
            assert name == UPPER_BOUND_NAVIGATION and 334 in ROOT_ACCEPTED_OPTIONAL_SOURCE_ID
            assert self.expected[name] == UPPER_BOUND_NAVIGATION_SHA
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
        assert set(self.expected) == self.required, sorted(set(self.expected) ^ self.required)
        for name in self.expected:
            self.read(name)
        assert self.checked == self.expected


def bind_record(inputs, name, script_key=None, script_name=None):
    data = inputs.get(name)
    for field in ("input_sha256", "verified_input_sha256", "artifact_sha256"):
        if field in data:
            inputs.bind_map(data[field])
    if script_key:
        inputs.bind(script_name, data[script_key])
    return data


def baseline(inputs, result, snapshot):
    inputs.bind_map(BASE_FILES)
    inputs.bind(SOURCE, SOURCE_SHA)
    base, old_input, old_audit = [inputs.get(BASE + suffix)
                                for suffix in (".json", "_input.json", "_audit.json")]
    flags(base, ("summary_complete", "source_enumeration_complete", "admissible_deletion_complete"))
    flags(old_audit, ("audit_complete", "freeze_recommended", "all_1718_coefficient_keys_and_complete_candidate_rows_verified",
                     "all_completed_parent_and_branch_identity_coverage_verified", "all_new_parent_exclusions_have_complete_independent_audit_coverage",
                     "historical_and_current_r1_classification_statuses_distinguished", "pending_parent_status_and_no_exclusion_verified"))
    assert base["source_sha256"] == old_audit["source_sha256"] == result["source_sha256"] == SOURCE_SHA
    assert base["input_sha256"] == old_input["input_sha256"] == old_audit["input_sha256"]
    assert len(old_input["input_sha256"]) == base["checked_input_file_count"] == old_audit["checked_input_file_count"] == 2214
    assert snapshot["embedded_utf8_file"] == old_input["embedded_utf8_file"]
    assert len(snapshot["embedded_utf8_file"]) == 2
    inputs.bind_map(old_input["input_sha256"])
    previous = dict(old_audit["previous_sixty_file_sha256"])
    assert len(previous) == 60 and not set(previous) & set(BASE_FILES)
    previous.update(BASE_FILES)
    assert len(previous) == 66 and not set(previous) & set(snapshot["embedded_utf8_file"])
    assert old_audit["artifact_sha256"] == {name: digest for name, digest in BASE_FILES.items()
                                         if name not in (BASE + "_audit.py", BASE + "_audit.json")}
    assert old_audit["audit_script_sha256"] == BASE_FILES[BASE + "_audit.py"]
    inputs.bind_map(previous)
    assert result["previous_sixty_six_summary_files_unchanged"] is True
    assert result["source_file"] == SOURCE and result["source_count"] == 1718
    assert result["baseline_summary_file"] == BASE + ".json"
    assert result["baseline_summary_sha256"] == snapshot["baseline_summary_sha256"] == BASE_FILES[BASE + ".json"]
    assert result["baseline_audit_file"] == BASE + "_audit.json"
    assert snapshot["baseline_audit_sha256"] == result["baseline_audit_sha256"] == BASE_FILES[BASE + "_audit.json"]
    source = inputs.get(SOURCE)
    assert source["complete"] is True
    assert source["polynomial_count"] == len(source["polynomial"]) == 1718
    coefficients = {i: row["coefficient"] for i, row in enumerate(source["polynomial"], 1)}
    keys = {i: sha(json.dumps(value, separators=(",", ":")).encode()) for i, value in coefficients.items()}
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
    assert len(excluded) == base["unconditional_excluded_count"] == old_audit["unconditional_excluded_count"] == 1688
    assert len(remaining) == base["remaining_count"] == old_audit["remaining_count"] == 30
    assert result["baseline_excluded_count"] == 1688 and result["baseline_remaining_count"] == 30
    methods = {name: unique(ids) for name, ids in base["method_source_id"].items()}
    assert set().union(*methods.values()) == excluded and sum(map(len, methods.values())) == 1688
    for i, row in old_rows.items():
        assert row["remain"] == (i in remaining)
        assert row["exclusion_method"] == [name for name, ids in methods.items() if i in ids]
    r1 = base["r1_quadratic_cumulative_coverage"]
    assert r1 == old_audit["r1_quadratic_cumulative_coverage"]
    assert r1["selected_parent_count"] == 28 and r1["completed_parent_count"] == 20 and r1["pending_parent_count"] == 8
    assert set(r1["pending_source_id"]) == TAIL_SELECTED
    assert r1["assessment_complete"] is r1["independent_audit_complete"] is False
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


def tail(inputs, base, old_rows, coefficients, keys):
    p, f = [bind_record(inputs, TAIL + "_" + label + ".json", "producer_sha256",
                        TAIL + "_" + label + ".py") for label in ("profile", "frame")]
    a = bind_record(inputs, TAIL + "_audit.json", "auditor_sha256", TAIL + "_audit.py")
    flags(a, ("audit_complete", "profile_audit_complete", "frame_audit_complete",
              "complete_frozen_incoming_scope_verified", "all_selected_parents_audited",
              "all_cartesian_signatures_and_all_zero_omissions_checked",
              "full_ordinary_rows_and_signed_norm_rows_checked", "full_two_by_two_frame_reconstruction_checked"))
    assert a["mode"] == "profile_and_frame" and a["audit"] == "pass"
    assert a["failure"] is a["active_source_id"] is a["active_support_case_index"] is None
    assert a["verified_profile_input_sha256"] == p["input_sha256"]
    assert a["verified_frame_input_sha256"] == f["input_sha256"]
    assert a["artifact_sha256"] == {TAIL + "_profile.json": a["profile_sha256"], TAIL + "_frame.json": a["source_sha256"]}
    for data in (p, f, a):
        assert data["selected_source_id"] == data["completed_source_id"] == TAIL_ORDER
        assert data["pending_source_id"] == []
    for data in (p, f):
        flags(data, ("complete", "assessment_complete"))
        assert data["independent_audit_complete"] is False
        assert data["failure"] is data["active_source_id"] is None
        assert data["uses_parent_union_as_feasibility_domain"] is data["combines_alternative_branches"] is False
    parents = [indexed(data["candidate"]) for data in (p, f, a)]
    assert all(set(rows) == set(TAIL_ORDER) for rows in parents)
    support = inputs.get("spectral_projection_support.json")
    assert support["complete"] is True
    supports = indexed(support["candidate"])
    total_leaves = total_omissions = total_branches = total_columns = total_norm_rows = total_feasible = 0
    reports = {}
    for i in TAIL_ORDER:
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
            label = {"support_case_index": index, "family": case["family"], "source_file": case["source_file"],
                     "projection_joint_class_index": case["joint_class_index"]}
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
                    total_feasible += 1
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
        assert fc["excluded"] is ac["excluded"] is excluded and excluded == (i == 282)
        total_leaves += len(leaf_reports)
        reports[i] = {"retained_union_deletion_index": sorted(retained), "verified_leaf_identity": leaf_reports}
    assert (total_branches, total_leaves, total_omissions, total_columns, total_norm_rows, total_feasible) == (13, 1121, 5636, 1355, 1293, 5)
    assert p["omitted_all_zero_joint_leaf_count"] == f["completed_all_zero_omission_count"] == a["completed_all_zero_omission_count"] == 5636
    assert f["excluded_source_id"] == a["excluded_source_id"] == [282]
    assert f["retained_source_id"] == a["retained_source_id"] == [80, 263, 23]
    for name, value in a["profile_statistic"].items():
        assert p[name] == value
    previous = set(base["r1_quadratic_cumulative_coverage"]["completed_source_id"])
    domain = set(base["r1_quadratic_cumulative_coverage"]["selected_source_id"])
    assert len(previous) == 20 and previous.isdisjoint(TAIL_ORDER) and len(domain) == 28
    assert domain - previous == TAIL_SELECTED
    assert a["full_r1_quadratic_domain_source_id"] == sorted(domain)
    assert a["preceding_completed_source_id"] == sorted(previous)
    assert a["preceding_excluded_source_id"] == base["r1_quadratic_cumulative_coverage"]["norm_frame_excluded_source_id"]
    assert a["collection_completed_source_id"] == p["collection_completed_source_id"] == f["classification_collection_completed_source_id"] == sorted(previous | set(TAIL_ORDER))
    assert a["collection_pending_source_id"] == p["collection_pending_source_id"] == f["classification_collection_pending_source_id"] == sorted(TAIL_PENDING)
    assert a["collection_classification_complete"] is p["collection_classification_complete"] is False
    inputs.bind(a["scope_file"], a["scope_sha256"])
    for field, count in (("frozen_b23_artifact_sha256", 20), ("frozen_b24_artifact_sha256", 18)):
        assert len(a[field]) == count
        inputs.bind_map(a[field])
    return reports, p, f, a


def incoming_number_field_leaf(inputs, old_rows, coefficients, keys, i, norm_index, branch_index, case_index, joint_index, allowed):
    source, audit = [inputs.get("spectral_number_field_projection_frame_extension" + suffix)
                     for suffix in (".json", "_audit.json")]
    flags(source, ("assessment_complete",))
    flags(audit, ("audit_complete", "audited_assessment_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"))
    parent, checked = [indexed(value["candidate"])[i] for value in (source, audit)]
    flags(parent, ("complete",))
    flags(checked, ("audit_complete", "complete_feasible_class_coverage_verified"))
    assert parent["excluded"] is checked["excluded"] is False
    assert len(parent["branch"]) == len(checked["branch"]) == 1
    leaf, verified = parent["branch"][0], checked["branch"][0]
    identity = {"inherited_branch_index": branch_index, "support_case_index": case_index, "family": "rank_one",
                "source_file": "spectral_rank_one_odd.json", "source_sha256": inputs.expected["spectral_rank_one_odd.json"],
                "projection_joint_class_index": joint_index}
    for row in (leaf, verified):
        assert row["norm_joint_class_index"] == norm_index and row["number_field_class_index"] == 0
        assert row["inherited_projection_identity"] == identity and row["allowed_deletion_index"] == allowed
        assert row["configuration"]["status"] == "rationally feasible"
    assert parent["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == allowed
    flags(verified, ("full_projection_source_and_support_case_binding_verified", "square_root_source_and_square_identity_verified",
                     "trace_form_and_inverse_verified", "all_frame_outer_products_and_target_verified"))
    ordinary(inputs, old_rows, i, parent, coefficients, keys)
    return {"source_id": i, "norm_joint_class_index": norm_index, "number_field_class_index": 0,
            "inherited_projection_identity": identity, "allowed_deletion_index": allowed}


def source164(inputs, old_rows, coefficients, keys):
    p = bind_record(inputs, PAIR164 + ".json", "producer_sha256", PAIR164 + ".py")
    a = bind_record(inputs, PAIR164 + "_audit.json", "auditor_sha256", PAIR164 + "_audit.py")
    flags(p, ("assessment_complete", "complete_inherited_surviving_leaf_coverage_verified",
              "inherited_projection_source_and_support_case_binding_verified", "excluded"))
    flags(a, ("audit_complete", "source164_excluded", "complete_inherited_surviving_leaf_coverage_verified",
              "all_eleven_producer_input_sha256_verified", "producer_program_and_output_sha256_verified",
              "all_producer_count_projector_capacity_and_pair_claims_verified"))
    assert p["source_id"] == a["source_id"] == 164
    assert p["new_excluded_parent_source_id"] == a["new_excluded_parent_source_id"] == [164]
    assert p["independent_numerical_audit_complete"] is False
    assert len(p["input_sha256"]) == 11 and len(a["verified_input_sha256"]) == 13
    assert a["verified_input_sha256"] == {**p["input_sha256"], **{PAIR164 + suffix: inputs.expected[PAIR164 + suffix] for suffix in (".py", ".json")}}
    allowed = [0, 1, 11, 19, 20, 28, 29, 45, 74, 144, 181, 233, 267]
    identity = incoming_number_field_leaf(inputs, old_rows, coefficients, keys, 164, 0, 0, 1, 0, allowed)
    for key in ("norm_joint_class_index", "number_field_class_index", "inherited_projection_identity", "allowed_deletion_index"):
        assert p[key] == a[key] == identity[key]
    assert p["incoming_feasible_frame_leaf_identity"] == a["incoming_feasible_frame_leaf_identity"] == [[164, 0, 0]]
    count, checked = p["count"], a["count"]
    assert count["full_ordinary_plus_frame_column_by_allowed_index"] == checked["full_original_column_in_allowed_order"]
    assert count["full_ordinary_plus_frame_target"] == checked["full_original_target"]
    assert len(checked["full_original_column_in_allowed_order"]) == len(checked["full_original_target"]) == 13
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
    flags(count, ("both_original_row_multiplier_identities_verified",))
    flags(checked, ("both_saved_thirteen_original_row_multipliers_verified",))
    for name, value in (("type0_count_lower_bound_from_nonnegativity", 10), ("type267_forced_count_by_zero_pair", 0),
                        ("type233_count_lower_bound_after_type267_zero", 4), ("type233_count_upper_bound_from_same_type_capacity", 2)):
        assert count[name] == checked[name] == value
    assert p["kernel_type_pair_count_evaluated"] == a["kernel_type_pair_count_evaluated"] == 2
    assert p["prescribed_kernel_type_pair"] == a["prescribed_kernel_type_pair"] == [[267, 0], [233, 233]]
    zero, zero_audit = p["zero_pair"], a["zero_pair"]
    assert zero["deletion_index"] == zero_audit["deletion_index"] == [267, 0]
    assert zero["weighted_cubic_entry"] == zero_audit["weighted_cubic_entry_from_newton_trace"] == "0"
    assert zero["type267_E7_E11_E13_diagonal"] == zero_audit["type267_E7_E11_E13_diagonal"] == ["0", "0", "0"]
    flags(zero, ("type267_entire_residual_row_zero", "type267_rational_projector_entire_row_zero",
                 "contradiction_to_off_diagonal_in_minus_one_plus_one", "type267_count_forced_zero"))
    flags(zero_audit, ("zero_projector_row_forces_seidel_entry_zero_if_type267_present",))
    assert zero_audit["type267_forced_count"] == 0
    pair, pair_audit = p["same_type_pair"], a["same_type_pair"]
    assert pair["deletion_index"] == pair_audit["deletion_index"] == [233, 233]
    assert pair["weighted_cubic_entry"] == pair_audit["weighted_cubic_entry_from_newton_trace"] == "2"
    for name, value in (("equal_lambda7_sign_known_spectral_entry", "10/3"), ("residual_diagonal", "5/3"),
                        ("cauchy_forced_seidel_entry_lower_bound", "5/3"), ("each_sign_class_capacity", 1), ("total_type_capacity", 2)):
        assert pair[name] == pair_audit[name] == value
    assert pair["independent_lambda7_sign_classes"] == pair_audit["sign_class_count"] == 2
    assert pair["forced_count_lower_bound_after_zero_pair"] == pair_audit["count_lower_bound_after_zero_pair"] == 4
    flags(pair_audit, ("same_type_cubic_entry_constant_after_common_switch", "both_principal_minor_values_negative", "count_lower_bound_exceeds_capacity"))
    return p, a, identity


def source280(inputs, old_rows, coefficients, keys):
    p = bind_record(inputs, PAIR280 + ".json", "producer_sha256", PAIR280 + ".py")
    a = bind_record(inputs, PAIR280 + "_audit.json", "auditor_sha256", PAIR280 + "_audit.py")
    flags(p, ("assessment_complete", "producer_certificate_complete", "complete_sole_leaf_coverage_verified"))
    flags(a, ("audit_complete", "source_280_excluded_by_verified_certificate", "complete_sole_leaf_verified"))
    assert p["source_id"] == a["source_id"] == 280
    assert p["independent_audit_complete"] is False and p["source_exclusion_pending_independent_audit"] is True
    assert len(p["verified_input_sha256"]) == 7
    assert a["verified_input_sha256"] == {**p["verified_input_sha256"], PAIR280 + ".json": inputs.expected[PAIR280 + ".json"]}
    allowed = [0, 13, 21, 24, 36, 249, 393, 711, 742, 874, 933]
    identity = incoming_number_field_leaf(inputs, old_rows, coefficients, keys, 280, 7, 2, 6, 5, allowed)
    assert p["leaf_identity"] == {key: identity[key] for key in ("norm_joint_class_index", "number_field_class_index", "inherited_projection_identity")}
    assert p["allowed_deletion_index"] == a["allowed_deletion_index"] == allowed
    assert len(p["full_count_matrix"]) == len(p["full_count_target"]) == 13
    assert all(len(row) == 11 for row in p["full_count_matrix"])
    assert a["count_matrix_dimension"] == [13, 11]
    assert p["row_rank"] == p["augmented_rank"] == 7 and p["affine_dimension"] == 4
    assert p["unordered_pair_count"] == a["kernel_pair_verified_count"] == 66
    assert p["fixed_local_case_count"] == a["local_three_sign_condition_verified_count"] == 528
    certificate, frame = a["closure_certificate"], p["frame_multiplier_certificate"]
    assert certificate["frame_multiplier"] == frame["multiplier"] == ["0", "-2", "-42", "-11", "-356", "-2625"]
    assert certificate["column_products_in_allowed_order"] == frame["column_evaluation_in_allowed_order"] == ["0"] * 8 + ["128", "0", "0"]
    assert certificate["target_product"] == frame["target_evaluation"] == "256"
    assert certificate["forced_count_type"] == frame["forced_type"] == 742
    assert certificate["forced_count"] == 2 and frame["forced_count"] == "2"
    assert certificate["necessary_capacity"] == p["type742_within_type_capacity"] == 1
    assert certificate["residual_diagonal"] == "1"
    assert certificate["residual_off_diagonal_by_Seidel_sign"] == {"-1": "-5", "1": "-3"}
    assert certificate["residual_two_by_two_determinant_by_Seidel_sign"] == {"-1": "-24", "1": "-8"}
    return p, a, identity


def source12(inputs, old_rows, coefficients, keys):
    p = bind_record(inputs, PAIR12 + ".json", "producer_sha256", PAIR12 + ".py")
    a = bind_record(inputs, PAIR12 + "_numeric_audit.json", "checker_sha256", PAIR12 + "_numeric_audit.py")
    flags(p, ("assessment_complete", "parent_excluded", "complete_incoming_coverage_verified"))
    flags(a, ("audit_complete", "parent_excluded", "complete_incoming_coverage_verified"))
    assert p["source_id"] == a["source_id"] == 12 and a["audit"] == "pass"
    assert p["failure"] is a["failure"] is None and p["independent_audit_complete"] is False
    assert a["source_file"] == PAIR12 + ".json"
    inputs.bind(a["source_file"], a["source_sha256"])
    assert p["producer_sha256"] == a["producer_sha256"]
    assert a["verified_producer_input_sha256"] == p["input_sha256"]
    assert a["artifact_sha256"] == {PAIR12 + ".py": p["producer_sha256"], PAIR12 + ".json": a["source_sha256"]}
    assert len(p["input_sha256"]) == 14 and a["input_sha256"] == {**p["input_sha256"], **a["artifact_sha256"]}
    assert a["verified_leaf_count"] == 2 and a["verified_retained_leaf_count"] == 1
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_two",
                  "source_file": "spectral_low_rank_projection_screen_record/source-12.json",
                  "source_sha256": inputs.expected["spectral_low_rank_projection_screen_record/source-12.json"],
                  "projection_joint_class_index": 5}
    expected = [{"inherited_projection_identity": projection, "joint_leaf_index": 0,
                 "field_class_index_by_factor": [0], "allowed_deletion_index": [0, 4, 6, 10, 47], "configuration_status": "rationally feasible"},
                {"inherited_projection_identity": projection, "joint_leaf_index": 1,
                 "field_class_index_by_factor": [1], "allowed_deletion_index": [25], "configuration_status": "infeasible"}]
    assert p["inherited_projection_identity"] == projection
    assert p["inherited_leaf_identity"] == a["verified_leaf_identity"] == expected
    assert p["earlier_rejected_leaf_inherited_without_replay"] == [1]
    original, old_audit = [inputs.get("spectral_quadratic_field" + suffix) for suffix in ("_frame.json", "_audit.json")]
    flags(original, ("assessment_complete",))
    flags(old_audit, ("audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"))
    parent, checked = [indexed(value["candidate"])[12] for value in (original, old_audit)]
    flags(parent, ("complete",))
    assert parent["excluded"] is checked["excluded"] is False
    assert checked["frame_audit"] == checked["profile_audit"] == "pass"
    assert checked["inherited_support_rejected_branch"] == [] and checked["support_rejected_branch_count"] == 0
    assert checked["verified_leaf_identity"] == expected
    assert checked["verified_joint_leaf_count"] == checked["joint_leaf_count_before_lp"] == 2
    assert len(parent["branch"]) == len(checked["verified_inherited_branch"]) == checked["inherited_branch_count"] == 1
    branch, verified_branch = parent["branch"][0], checked["verified_inherited_branch"][0]
    assert branch["inherited_projection_identity"] == verified_branch["inherited_projection_identity"] == projection
    assert branch["omitted_all_zero_joint_class"] == verified_branch["omitted_all_zero_joint_class"] == []
    assert branch["before_field_allowed_deletion_index"] == verified_branch["before_field_allowed_deletion_index"] == [0, 4, 6, 10, 25, 47]
    assert len(branch["leaf"]) == verified_branch["verified_joint_leaf_count"] == 2
    assert branch["excluded"] is verified_branch["excluded"] is False
    for leaf, identity in zip(branch["leaf"], expected):
        assert {name: leaf[name] for name in ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index")} == {
            name: identity[name] for name in ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index")}
        assert leaf["configuration"]["status"] == identity["configuration_status"]
    allowed = [0, 4, 6, 10, 47]
    assert p["allowed_deletion_index"] == parent["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == allowed
    assert p["ordinary_record_file"] == parent["ordinary_record_file"]
    ordinary(inputs, old_rows, 12, parent, coefficients, keys)
    assert p["unique_count_by_allowed_index"] == a["unique_count_by_allowed_index"] == ["3", "36", "9", "6", "5"]
    assert len(p["full_column_by_allowed_index"]) == 5 and all(len(column) == 7 for column in p["full_column_by_allowed_index"])
    assert len(p["full_target"]) == 7 and a["full_count_matrix_shape"] == [7, 5]
    assert p["coefficient_rank"] == p["augmented_rank"] == a["full_count_matrix_rank"] == 5
    assert p["affine_dimension"] == 0
    assert a["verified_field_square_identity_count"] == a["verified_projector_diagonal_type_count"] == 5
    assert a["verified_weighted_quadratic_unordered_pair_count"] == len(p["unordered_type_kernel"]) == 15
    capacity = p["capacity_certificate"]
    assert capacity == {"all_ones_quadratic_form_upper_at_forced_count": "-60/7", "common_field_switch_only": True,
                        "deletion_index": 47, "forced_count": "5", "maximum_integer_count": 3,
                        "rational_projector_sign_parametrization_used": False, "residual_diagonal": "20/7",
                        "residual_off_diagonal_upper": "-8/7", "residual_projector_coefficient": {"11": 16, "13": 18, "9": 14},
                        "weighted_quadratic_block_value": "15/7", "zero_projector_eigenvalue": [9, 13]}
    assert a["capacity_upper_bound"] == capacity["all_ones_quadratic_form_upper_at_forced_count"]
    return p, a, expected


def source19(inputs, old_rows, coefficients, keys):
    p = bind_record(inputs, PAIR19 + ".json", "producer_sha256", PAIR19 + ".py")
    a = bind_record(inputs, PAIR19 + "_numeric_audit.json", "auditor_sha256", PAIR19 + "_numeric_audit.py")
    flags(p, ("assessment_complete", "parent_excluded", "complete_incoming_coverage_verified"))
    flags(a, ("audit_complete", "parent_excluded"))
    assert p["source_id"] == a["source_id"] == 19 and a["audit"] == "pass"
    assert p["failure"] is a["failure"] is None and p["independent_audit_complete"] is False
    assert p["producer_sha256"] == a["producer_sha256"]
    inputs.bind(PAIR19 + ".json", a["source_sha256"])
    assert a["artifact_sha256"] == {PAIR19 + ".json": a["source_sha256"]}
    assert a["verified_input_sha256"] == p["input_sha256"] and len(p["input_sha256"]) == 14
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_two",
                  "source_file": "spectral_low_rank_projection_screen_record/source-19.json",
                  "source_sha256": inputs.expected["spectral_low_rank_projection_screen_record/source-19.json"], "projection_joint_class_index": 0}
    allowed = [1, 4, 10, 49, 82, 107]
    identities = [{"inherited_projection_identity": projection, "joint_leaf_index": j, "field_class_index_by_factor": [j],
                   "allowed_deletion_index": types, "configuration_status": status}
                  for j, types, status in ((0, allowed, "rationally feasible"), (1, [8], "infeasible"), (2, [27], "infeasible"))]
    assert p["inherited_leaf_identity"] == a["verified_leaf_identity"] == identities
    assert p["inherited_projection_identity"] == projection and p["allowed_deletion_index"] == allowed
    rejected = [{"support_case_index": 2, "family": "rank_two", "source_file": projection["source_file"], "projection_joint_class_index": 1}]
    assert p["inherited_support_rejected_branch"] == a["verified_inherited_support_rejected_branch"] == rejected
    assert p["earlier_rejected_field_leaf_inherited_without_replay"] == [1, 2]
    original, previous_audit = [inputs.get("spectral_quadratic_field" + suffix) for suffix in ("_frame.json", "_audit.json")]
    flags(original, ("assessment_complete",))
    flags(previous_audit, ("audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"))
    parent, checked = [indexed(value["candidate"])[19] for value in (original, previous_audit)]
    flags(parent, ("complete",))
    assert parent["excluded"] is checked["excluded"] is False and checked["frame_audit"] == checked["profile_audit"] == "pass"
    assert checked["verified_leaf_identity"] == identities and checked["inherited_support_rejected_branch"] == rejected
    assert checked["support_rejected_branch_count"] == 1
    assert checked["verified_joint_leaf_count"] == checked["joint_leaf_count_before_lp"] == 3
    assert len(parent["branch"]) == len(checked["verified_inherited_branch"]) == checked["inherited_branch_count"] == 1
    branch, audited_branch = parent["branch"][0], checked["verified_inherited_branch"][0]
    assert branch["inherited_projection_identity"] == audited_branch["inherited_projection_identity"] == projection
    before = [1, 4, 8, 10, 27, 49, 82, 107]
    assert branch["before_field_allowed_deletion_index"] == audited_branch["before_field_allowed_deletion_index"] == before
    assert branch["omitted_all_zero_joint_class"] == audited_branch["omitted_all_zero_joint_class"] == []
    assert len(branch["leaf"]) == audited_branch["verified_joint_leaf_count"] == 3
    assert branch["excluded"] is audited_branch["excluded"] is False
    for leaf, identity in zip(branch["leaf"], identities):
        assert {"inherited_projection_identity": projection, **{name: leaf[name] for name in
                ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index")}, "configuration_status": leaf["configuration"]["status"]} == identity
    assert parent["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == allowed
    assert p["ordinary_record_file"] == parent["ordinary_record_file"]
    ordinary(inputs, old_rows, 19, parent, coefficients, keys)
    wrapper = inputs.get(projection["source_file"])
    flags(wrapper, ("complete",))
    inputs.bind_map(wrapper["input_sha256"])
    old_projection = wrapper["candidate"]
    flags(old_projection, ("complete",))
    assert wrapper["source_id"] == old_projection["source_id"] == 19 and old_projection["excluded"] is False
    old_joints = [{"projection_joint_class_index": j, "allowed_deletion_index": row["allowed_deletion_index"],
                   "configuration_status": row["configuration"]["status"]} for j, row in enumerate(old_projection["joint_class"])]
    assert old_joints == p["inherited_old_projection_joint_identity"] == a["verified_old_projection_joint_identity"]
    assert len(old_joints) == 4 and [row["configuration_status"] for row in old_joints] == ["rationally feasible"] * 2 + ["infeasible"] * 2
    assert old_projection["rationally_feasible_joint_class_index"] == [0, 1] and old_joints[0]["allowed_deletion_index"] == before
    support = indexed(inputs.get("spectral_projection_support.json")["candidate"])[19]
    flags(support, ("complete",))
    assert support["parent_excluded"] is False and len(support["case"]) == 3
    for j, row in enumerate(support["case"][1:]):
        assert row["family"] == "rank_two" and row["source_file"] == projection["source_file"] and row["joint_class_index"] == j
        assert row["allowed_deletion_index"] == old_joints[j]["allowed_deletion_index"] and row["excluded"] is (j == 1)
    saved = a["reconstructed_certificate"]
    leaf = branch["leaf"][0]
    assert p["minimal_polynomial_descending"] == saved["minimal_polynomial_descending"] == list(map(str, parent["minimal_polynomial_descending"]))
    assert p["rebuilt_full_ordinary_target"] == saved["ordinary_target_descending"] == parent["rebuilt_full_ordinary_target_descending"]
    assert saved["allowed_deletion_index"] == allowed
    assert p["full_column_by_allowed_index"] == saved["full_column_by_allowed_index"] == [list(map(str, column)) for column in leaf["full_column_by_allowed_index"]]
    assert p["full_target"] == saved["full_target"] == leaf["full_target"]
    assert len(p["full_column_by_allowed_index"]) == 6 and all(len(column) == 7 for column in p["full_column_by_allowed_index"])
    assert len(p["full_target"]) == 7
    assert p["h_ascending"] == {name: list(reversed(value)) for name, value in saved["h_descending_by_original_index"].items()}
    assert p["h_mod_q_ascending"] == saved["h_mod_quadratic_ascending_by_original_index"]
    assert p["beta_ascending"] == saved["beta_ascending_by_original_index"] == leaf["factor_frame"][0]["beta_ascending"]
    assert p["minimal_derivative_mod_q"] == saved["minimal_derivative_mod_quadratic_ascending"]
    assert p["reference_weight_ascending"] == saved["reference_weight_ascending"]
    assert p["signed_norm_by_allowed_index"] == saved["signed_norm_by_allowed_index"]
    assert p["count_multiplier"] == saved["normalized_count_multiplier"] == ["-118/73", "0", "0", "-19/73", "-1/73", "-27/146", "5/146"]
    assert p["count_multiplier_column_evaluation"] == saved["count_column_evaluation"] == ["0", "0", "1", "0", "0", "-3"]
    assert p["count_multiplier_target_evaluation"] == saved["count_target_evaluation"] == "-12"
    assert p["count_identity_type_coefficient"] == {"10": "1", "107": "-3"}
    assert p["type107_count_lower_bound"] == saved["count_lower_bound_type107"] == "4"
    assert [p["type107_h_at_rational_eigenvalue"][str(i)] for i in (9, 11, 13)] == saved["type107_h_at_9_11_13"] == ["0", "128", "0"]
    assert [p["minimal_derivative_at_rational_eigenvalue"][str(i)] for i in (9, 11, 13)] == saved["minimal_derivative_at_9_11_13"]
    assert [p["type107_rational_projector_diagonal"][str(i)] for i in (9, 11, 13)] == saved["type107_integer_projector_diagonal_at_9_11_13"] == ["0", "1/8", "0"]
    assert p["type107_quadratic_weight_ascending"] == saved["type107_quadratic_projector_diagonal_ascending"]
    assert p["type107_weighted_quadratic_block_value"] == saved["type107_weighted_quadratic_trace"] == "3"
    capacity = p["capacity_certificate"]
    assert capacity == a["verified_capacity_certificate"] == {
        "deletion_index": 107, "count_lower_bound": "4", "count_upper_bound_from_psd": "2", "zero_projector_eigenvalue": [9, 13],
        "residual_projector_coefficient": {"9": 14, "11": 16, "13": 18}, "residual_diagonal": "2", "residual_off_diagonal_upper": "-2",
        "all_ones_upper_polynomial_ascending_in_type_count": ["0", "4", "-2"], "all_ones_upper_at_count_lower_bound": "-16",
        "common_conjugate_switch_on_type107": True, "actual_type107_reference_exists_from_lower_bound": True,
        "rational_projector_sign_parametrization_used": False}
    assert saved["type107_residual_diagonal"] == "2" and saved["type107_residual_off_diagonal_value"] == ["-4", "-2"]
    assert saved["type107_residual_capacity"] == "2" and p["count_integrality_used"] is p["full_affine_space_computed"] is False
    coverage = family(PAIR19 + ".json", PAIR19 + "_numeric_audit.json", {19}, {19}, {19},
                      {"completion_kind": "independently audited complete-leaf nonnegative-count and quadratic residual capacity certificate",
                       "verified_leaf_identity": identities, "inherited_support_rejected_branch": rejected,
                       "inherited_old_projection_joint_identity": old_joints,
                       "earlier_rejected_field_leaf_inherited_without_replay": [1, 2], "complete_count_row_count": 7,
                       "complete_count_column_count": 6, "count_multiplier": p["count_multiplier"],
                       "count_multiplier_column_evaluation": p["count_multiplier_column_evaluation"],
                       "count_multiplier_target_evaluation": "-12", "capacity_certificate": capacity,
                       "full_affine_space_computed": False, "count_integrality_used": False,
                       "historical_producer_independent_audit_complete": False, "whole_parent_excluded": True})
    return coverage, {19: {"retained_union_deletion_index": []}}


def source146(inputs, old_rows, coefficients, keys):
    p = bind_record(inputs, PAIR146 + ".json", "producer_sha256", PAIR146 + ".py")
    a = bind_record(inputs, PAIR146 + "_numeric_audit.json", "auditor_sha256", PAIR146 + "_numeric_audit.py")
    flags(p, ("closure_complete", "source146_norm3_excluded", "source146_whole_parent_excluded",
              "inherited_source146_norm3_coverage_verified", "inherited_source146_norm0_exclusion_verified",
              "old_B24_whole_parent_flags_preserved_false", "all13_saved_count_equalities_verified_at_new_count"))
    flags(a, ("audit_complete", "independent_scalar_arithmetic_pass", "source146_norm3_excluded", "source146_whole_parent_excluded",
              "all_new_scalar_certificates_verified", "inherited_full_count_and_212_case_audit_verified_without_replay",
              "full12_new_cross_factor_functional_verified", "same_sign110_pair_contradiction_verified", "new_unique_count_vector_verified",
              "new_vector_satisfies_all13_inherited_count_equations", "selected_cubic_rank_two_decomposition_verified",
              "rank_nullity_and_positive_support_scalar_constants_verified", "whole_parent_claim_is_later_than_frozen_B24", "all_B24_six_sha256_preserved"))
    assert p["failure"] is a["failure"] is None and p["independent_numeric_audit_complete"] is False
    for data in (p, a):
        assert (data["source_id"], data["norm_joint_class_index"], data["number_field_class_index"]) == (146, 3, 0)
        for name in ("old_212_pair_cases_replayed", "old_count_rank_replayed", "unknown_graph_or_M_matrix_constructed", "linear_programs_run",
                     "sign_or_count_assignment_enumerated", "new_square_decision_or_factorization_run", "other_parent_arithmetic_run"):
            assert data[name] is False
    assert len(p["input_sha256"]) == a["producer_input_sha256_count"] == 180
    assert a["verified_input_sha256"] == {**p["input_sha256"], **{PAIR146 + suffix: inputs.expected[PAIR146 + suffix] for suffix in (".py", ".json")}}
    inputs.bind(PAIR146 + ".py", a["expected_producer_sha256"])
    inputs.bind(PAIR146 + ".json", a["expected_output_sha256"])
    assert a["theory_input_sha256"] == {
        "spectral_number_field_pair_support_146_followon_audit.md": "6ab3b4f95560ad7a8f1c7666cd6634029ea3117c94b9a791a608667640006838",
        PAIR146 + "_audit.md": "e6efd5a5c9ef4be683869e6819c8bd525205d2831b9702c29a89c9d77dbd0232"}
    inputs.bind_map(a["theory_input_sha256"])
    assert "Independent hand theory verdict: PASS" in inputs.read(PAIR146 + "_audit.md").decode("utf-8")
    previous_name = "spectral_number_field_pair_support_146_preflight"
    previous = bind_record(inputs, previous_name + ".json", "producer_sha256", previous_name + ".py")
    previous_audit = bind_record(inputs, previous_name + "_numeric_audit.json", "auditor_sha256", previous_name + "_numeric_audit.py")
    flags(previous, ("preflight_complete",))
    flags(previous_audit, ("audit_complete", "independent_arithmetic_pass", "w0_retained", "complete_source146_norm3_leaf_coverage_verified",
                          "full_four_parameter_count_space_reverified", "full_minimal_derivative_newton_trace_reconstruction_verified",
                          "normalized_rational_projector_diagonal_reverified", "all_78_potential_type_pairs_and_212_local_cases_verified",
                          "all_saved_capacity_and_count_bound_certificates_verified", "type101_absence_u_zero_verified", "later_w1_branch_excluded",
                          "norm0_exclusion_inherited_without_replaying_arithmetic"))
    assert previous["failure"] is previous_audit["failure"] is None
    assert previous["source146_excluded"] is previous_audit["source146_whole_parent_excluded"] is previous_audit["producer_source146_excluded"] is False
    assert previous_audit["expected_producer_sha256"] == previous["producer_sha256"]
    inputs.bind(previous_name + ".json", previous_audit["expected_output_sha256"])
    for mapping in (previous["input_sha256"], previous_audit["verified_input_sha256"]):
        assert all(p["input_sha256"][name] == digest for name, digest in mapping.items())
    original, checked_original = [inputs.get("spectral_number_field_projection_frame_extension" + suffix) for suffix in (".json", "_audit.json")]
    flags(original, ("assessment_complete",))
    flags(checked_original, ("audit_complete", "all_selected_parents_audited", "complete_frozen_incoming_scope_verified"))
    parent, checked = [indexed(value["candidate"])[146] for value in (original, checked_original)]
    flags(parent, ("complete",))
    flags(checked, ("audit_complete", "complete_feasible_class_coverage_verified"))
    assert parent["excluded"] is checked["excluded"] is False
    ordinary(inputs, old_rows, 146, parent, coefficients, keys)
    statuses = [[0, 0, "rationally feasible"], [3, 0, "rationally feasible"], [7, 0, "infeasible"]]
    allowed_by_branch = [[0, 3, 10, 11, 12, 44, 56, 58, 121], [0, 2, 3, 10, 12, 16, 25, 29, 44, 101, 110, 132], [0, 3, 10, 12, 40, 44, 78]]
    for data in (parent, checked):
        assert [[b["norm_joint_class_index"], b["number_field_class_index"], b["configuration"]["status"]] for b in data["branch"]] == statuses
    for branch, audited_branch, bidx, allowed in zip(parent["branch"], checked["branch"], (0, 1, 3), allowed_by_branch):
        identity = {"inherited_branch_index": bidx, "support_case_index": bidx + 1, "family": "rank_one",
                    "source_file": "spectral_rank_one_odd.json", "source_sha256": inputs.expected["spectral_rank_one_odd.json"], "projection_joint_class_index": bidx}
        assert branch["inherited_projection_identity"] == audited_branch["inherited_projection_identity"] == identity
        assert branch["allowed_deletion_index"] == audited_branch["allowed_deletion_index"] == allowed
    identity = parent["branch"][1]["inherited_projection_identity"]
    inherited, fresh, old = a["inherited_coverage"], a["fresh_scalar_certificate"], previous_audit["reconstruction"]
    assert p["inherited_projection_identity"] == previous["inherited_projection_identity"] == old["inherited_projection_identity"] == inherited["inherited_projection_identity"] == identity
    assert p["allowed_deletion_index"] == previous["allowed_deletion_index"] == old["allowed_deletion_index"] == allowed_by_branch[1]
    assert inherited == {"source_id": 146, "inherited_projection_identity": identity, "complete_parent_branch_status": statuses,
                         "norm0_exclusion_inherited": True, "norm7_infeasibility_inherited": True, "norm3_complete_original_leaf_inherited": True,
                         "u_zero_and_w_zero_inherited": True, "old_78_pair_212_case_arithmetic_replayed": False,
                         "old_full_count_rank_recomputed": False, "historical_preflight_whole_parent_exclusion_flag": False}
    assert p["inherited_frame_leaf_status"] == [[0, 0, "closed by older count integrality"], [3, 0, "closed here"], [7, 0, "older frame infeasibility"]]
    cross, cross_audit = [inputs.get("spectral_number_field_cross_factor" + suffix) for suffix in (".json", "_audit.json")]
    flags(cross, ("assessment_complete",))
    flags(cross_audit, ("audit_complete",))
    norm0 = cross_audit["source146_norm0_integrality"]
    for row in (cross["count_integrality_certificate"], norm0):
        assert row["source_id"] == 146 and row["norm_joint_class_index"] == row["number_field_class_index"] == 0
        assert row["leaf_excluded"] is True and row["source_excluded"] is False
        assert row["inherited_projection_identity"] == parent["branch"][0]["inherited_projection_identity"]
        assert row["allowed_deletion_index"] == allowed_by_branch[0]
    flags(norm0, ("integer_count_impossible",))
    assert norm0["forced_deletion_index"] == 121 and norm0["forced_count"] == "1/2"
    assert fresh["selected_type_order"] == p["selected_type_order"] == [16, 29, 110]
    assert fresh["selected_weighted_cubic_kernel"] == p["selected_weighted_cubic_kernel"] == [["1", "1", "-1"], ["1", "15/7", "-9/7"], ["-1", "-9/7", "11/7"]]
    for source_key, audit_key, value in (("selected_16P11_diagonal", "scaled_E11_diagonal", ["1", "1", "0"]),
                                       ("selected_18P13_diagonal", "scaled_E13_diagonal", ["8/3", "32/21", "44/21"]),
                                       ("selected_12P7_diagonal", "scaled_E7_diagonal", ["1/3", "1/3", "4/3"])):
        assert p[source_key] == fresh[audit_key] == value
    pair = p["same_sign_110_pair_certificate"]
    for source_key, audit_key, value in (("18P13_same_sign_110_pair_entry", "same_sign_110_inner_product", "-40/21"),
                                       ("110_pair_sum_squared_norm", "same_sign_110_pair_sum_squared_norm", "8/21"),
                                       ("16_to_110_pair_sum_inner_product", "pair_sum_to_opposite16_inner_product", "4/3"),
                                       ("negative_pair_sum_Cauchy_margin", "pair_sum_Cauchy_margin", "-16/21"),
                                       ("cross_factor_functional_ascending", "full12_functional_ascending", ["1/2", "4", "33"]),
                                       ("n16_minus_n25_affine_constant_t_u_v_w", "count_difference_constant_t_u_v_w", ["6", "0", "-1", "-1", "1"]),
                                       ("capacity_excess_affine_constant_t_u_v_w", "signed_sum_capacity_excess_constant_t_u_v_w", ["2", "0", "-1", "0", "1"])):
        assert pair[source_key] == fresh[audit_key] == value
    assert pair["full12_signed_beta_column_evaluation"] == list(map(str, fresh["full12_functional_evaluation"]))
    assert len(pair["full12_signed_beta_column_evaluation"]) == 12
    assert p["forced_t_u_v_w"] == fresh["forced_parameter_t_u_v_w"] == [2, 0, 2, 0]
    assert p["forced_count_in_allowed_order"] == fresh["forced_count_in_allowed_order"] == [24, 10, 0, 4, 0, 10, 6, 2, 1, 0, 2, 0]
    assert fresh["new_count_vector_full13_target_evaluation"] == list(map(str, old["full_count_target"]))
    rank = p["restricted_projector_certificate"]
    for source_key, audit_key, value in (("selected_type_count", "selected_count", [10, 2, 2]), ("switch_by_type", "type_switch", [1, 1, -1]),
                                       ("switched_cubic_kernel_minus_J", "switched_weighted_kernel_minus_J", [["0", "0", "0"], ["0", "8/7", "2/7"], ["0", "2/7", "4/7"]]),
                                       ("a_indicator110_by_type", "type_a", ["0", "0", "1"]), ("t_indicator29_by_type", "type_t", ["0", "1", "0"]),
                                       ("b_equals_t_plus_a_over4_by_type", "type_b", ["0", "1", "1/4"]),
                                       ("remainder_rank_one_coefficient", "rank_two_coefficient", ["8/7", "1/2"]),
                                       ("subset_size", "selected_order", 14), ("Gram_column_budget", "rank_upper", 12), ("minimum_nullity", "nullity_lower", 2),
                                       ("minimum_singular_component_size", "minimum_singular_component_order", 4),
                                       ("maximum_singular_component_count", "maximum_singular_component_count", 2), ("forced_rank", "forced_rank", 12),
                                       ("singular_component_support_type", "singular_component_allowed_type", [16]), ("a_squared_norm", "a_nonzero_occurrence_count", 2),
                                       ("b_componentwise_at_least_a_over4", "entrywise_b_ge_a_over4", True)):
        assert rank[source_key] == fresh[audit_key] == value
    flags(rank, ("remainder_decomposition_verified", "triangle_sign_sum_is_odd", "forced_full_column_rank"))
    assert rank["Gram_column_budget_by_term"] == {"18P13": 6, "16P11": 3, "12P7": 1, "cubic_remainder": 2}
    assert fresh["rank_budget_part"] == [6, 3, 1, 1, 1]
    assert rank["pseudoinverse_cross_required_by_full_column_rank"] == "0"
    assert rank["pseudoinverse_cross_lower_bound"] == "(1/4) a^T R^+ a > 0"
    assert rank["graph_or_unknown_M_matrix_constructed"] is False
    assert a["Gram_factor_or_pseudoinverse_constructed"] is False
    coverage = family(PAIR146 + ".json", PAIR146 + "_numeric_audit.json", {146}, {146}, {146},
                      {"completion_kind": "independently audited scalar certificate and complete fourteen-vertex graph proof",
                       "verified_leaf_identity": [{"source_id": 146, "norm_joint_class_index": 3, "number_field_class_index": 0,
                            "inherited_projection_identity": identity, "allowed_deletion_index": allowed_by_branch[1]}],
                       "all_inherited_frame_leaf_status": p["inherited_frame_leaf_status"], "inherited_coverage": inherited,
                       "theory_input_sha256": a["theory_input_sha256"], "forced_count_in_allowed_order": fresh["forced_count_in_allowed_order"],
                       "same_sign_pair_certificate": pair, "restricted_projector_certificate": rank,
                       "historical_B24_whole_parent_exclusion": False, "historical_producer_independent_numeric_audit_complete": False,
                       "unknown_graph_or_pseudoinverse_constructed": False, "whole_parent_excluded": True})
    return coverage, {146: {"retained_union_deletion_index": []}}


def source217(inputs, old_rows, coefficients, keys):
    p = bind_record(inputs, PAIR217 + ".json", "producer_sha256", PAIR217 + ".py")
    a = bind_record(inputs, PAIR217 + "_audit.json", "audit_program_sha256", PAIR217 + "_audit.py")
    flags(p, ("assessment_complete", "producer_certificate_complete", "complete_inherited_source_scope_verified", "complete_sole_retained_leaf_verified"))
    flags(a, ("audit_complete", "assessment_complete", "parent_excluded", "complete_surviving_domain_verified",
              "independent_full_ordinary_certificate_reconstruction", "independent_raw_F_characteristic_reconstruction"))
    assert p["source_id"] == a["source_id"] == 217 and a["status"] == "pass"
    assert p["independent_audit_complete"] is False and p["source_exclusion_pending_independent_audit"] is True
    assert len(p["verified_input_sha256"]) == 7 and len(a["input_sha256"]) == 5
    assert a["input_sha256"] == {name: digest for name, digest in p["verified_input_sha256"].items()
                                  if name not in ("spectral_rank_one_odd.json", "spectral_rank_one_odd_audit.json")}
    inputs.bind(PAIR217 + ".json", a["producer_json_sha256"])
    original, previous_audit = [inputs.get("spectral_quadratic_field_remaining" + suffix) for suffix in ("_frame.json", "_audit.json")]
    flags(previous_audit, ("audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"))
    parent, checked = [indexed(value["candidate"])[217] for value in (original, previous_audit)]
    flags(parent, ("complete",))
    assert parent["excluded"] is checked["excluded"] is False
    assert checked["frame_audit"] == checked["profile_audit"] == "pass"
    ordinary(inputs, old_rows, 217, parent, coefficients, keys)
    allowed = [8, 9, 20, 49, 194, 211, 226, 273]
    identity = {"inherited_projection_identity": {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one",
                "source_file": "spectral_rank_one_odd.json", "source_sha256": inputs.expected["spectral_rank_one_odd.json"],
                "projection_joint_class_index": 0}, "joint_leaf_index": 4, "field_class_index_by_factor": [4],
                "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}
    assert p["retained_leaf_identity"] == a["verified_leaf_identity"] == identity
    assert p["allowed_deletion_index"] == parent["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == allowed
    all_leaves = p["old_joint_leaf_identity_and_status"]
    assert all_leaves == a["verified_all_prior_leaf_identity"] == checked["verified_leaf_identity"]
    assert len(all_leaves) == p["old_joint_leaf_count"] == checked["verified_joint_leaf_count"] == checked["joint_leaf_count_before_lp"] == 179
    assert [row for row in all_leaves if row["configuration_status"] == "rationally feasible"] == [identity]
    assert sum(row["configuration_status"] == "infeasible" for row in all_leaves) == p["old_infeasible_joint_leaf_count"] == a["inherited_audited_infeasible_leaf_count"] == 178
    rejected = [{"support_case_index": case, "family": "rank_one", "source_file": "spectral_rank_one_odd.json",
                 "projection_joint_class_index": joint} for case, joint in ((2, 1), (4, 3), (6, 5))]
    assert p["old_support_rejected_branch"] == a["inherited_audited_support_rejected_branch"] == checked["inherited_support_rejected_branch"] == rejected
    assert checked["support_rejected_branch_count"] == len(rejected) == 3
    assert len(parent["branch"]) == len(checked["verified_inherited_branch"]) == checked["inherited_branch_count"] == 3
    assert a["verified_inherited_branch_leaf_count"] == [72, 59, 48]
    rebuilt = []
    for bidx, (branch, branch_audit) in enumerate(zip(parent["branch"], checked["verified_inherited_branch"])):
        projection = branch["inherited_projection_identity"]
        assert projection == branch_audit["inherited_projection_identity"] and projection["inherited_branch_index"] == bidx
        assert branch["before_field_allowed_deletion_index"] == branch_audit["before_field_allowed_deletion_index"]
        assert branch["omitted_all_zero_joint_class"] == branch_audit["omitted_all_zero_joint_class"]
        assert len(branch["leaf"]) == branch_audit["verified_joint_leaf_count"] == a["verified_inherited_branch_leaf_count"][bidx]
        for leaf in branch["leaf"]:
            rebuilt.append({"inherited_projection_identity": projection, **{name: leaf[name] for name in
                            ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index")},
                            "configuration_status": leaf["configuration"]["status"]})
        assert branch["excluded"] is branch_audit["excluded"] is (bidx != 0)
    assert rebuilt == all_leaves
    assert len(p["full_count_matrix"]) == len(p["full_count_target"]) == 8
    assert all(len(row) == 8 for row in p["full_count_matrix"])
    assert [list(row) for row in zip(*p["full_count_matrix"])] == a["full_column_by_allowed_index"]
    assert p["full_count_target"] == a["full_target"]
    assert p["row_rank"] == p["augmented_rank"] == a["full_count_rank"] == 6 and p["affine_dimension"] == 2
    assert p["affine_free_type_order"] == [211, 273]
    assert p["affine_constant_in_allowed_order"] == a["affine_constant"]
    assert p["affine_coefficient_in_allowed_order"] == [[str(x), str(y)] for x, y in zip(a["affine_direction_n211"], a["affine_direction_n273"])]
    certificate = p["ordinary_count_certificate"]
    assert certificate["ordinary_row_multiplier"] == list(map(str, a["ordinary_multiplier"])) == ["-13", "0", "0", "1", "3", "1", "3"]
    assert certificate["full_eight_row_multiplier"] == certificate["ordinary_row_multiplier"] + ["0"]
    assert certificate["column_evaluation_in_allowed_order"] == a["ordinary_multiplier_column_product"] == ["0"] * 6 + ["16", "0"]
    assert certificate["target_evaluation"] == a["ordinary_multiplier_target"] == "12"
    assert certificate["forced_type"] == 226 and certificate["forced_count"] == "3/4"
    assert certificate["forced_count_numerator"] == 3 and certificate["forced_count_denominator"] == 4
    assert a["forced_count"] == {"deletion_index": 226, "numerator": 3, "denominator": 4}
    flags(certificate, ("violates_integer_count_requirement",))
    coverage = family(PAIR217 + ".json", PAIR217 + "_audit.json", {217}, {217}, {217},
                      {"completion_kind": "independently audited complete-domain ordinary-count integrality certificate",
                       "verified_leaf_identity": all_leaves, "sole_retained_leaf_identity": identity,
                       "inherited_leaf_count": 179, "inherited_infeasible_leaf_count": 178, "inherited_support_rejected_branch": rejected,
                       "complete_count_row_count": 8, "complete_count_column_count": 8, "row_rank": 6, "affine_dimension": 2,
                       "ordinary_count_certificate": certificate, "historical_producer_independent_audit_complete": False,
                       "historical_producer_source_exclusion_pending_independent_audit": True, "whole_parent_excluded": True})
    return coverage, {217: {"retained_union_deletion_index": []}}


def source334(inputs, old_rows, coefficients, keys):
    p = bind_record(inputs, BORDER334 + ".json", "producer_sha256", BORDER334 + ".py")
    a = bind_record(inputs, BORDER334 + "_numeric_audit.json", "checker_sha256", BORDER334 + "_numeric_audit.py")
    flags(p, ("assessment_complete", "parent_excluded", "complete_incoming_coverage_verified", "common_field_switch_only",
              "border_characteristic_factor_identity_verified", "matches_independently_excluded_sixty_spectrum"))
    flags(a, ("audit_complete", "parent_excluded", "complete_incoming_coverage_verified", "standard_library_only"))
    assert p["source_id"] == a["source_id"] == 334 and a["audit"] == "pass"
    assert p["failure"] is a["failure"] is None and p["independent_audit_complete"] is False
    assert a["source_file"] == BORDER334 + ".json" and a["producer_sha256"] == p["producer_sha256"]
    inputs.bind(a["source_file"], a["source_sha256"])
    assert a["artifact_sha256"] == {BORDER334 + ".py": p["producer_sha256"], BORDER334 + ".json": a["source_sha256"]}
    assert a["verified_producer_input_sha256"] == p["input_sha256"] and len(p["input_sha256"]) == 18
    assert a["upper_bound_navigation_sha256"] == UPPER_BOUND_NAVIGATION_SHA
    assert a["input_sha256"] == {**p["input_sha256"], **a["artifact_sha256"], UPPER_BOUND_NAVIGATION: UPPER_BOUND_NAVIGATION_SHA}
    inputs.bind(UPPER_BOUND_NAVIGATION, UPPER_BOUND_NAVIGATION_SHA)
    assert p["upper_bound_proof_sha256"] == a["conditional_target_spectrum_proof_sha256"] == {
        "regularization.md": "a1121e44f4a3065e67db375af2ee920f5f4cc7c9ae67672b8bbe72b08814486c",
        "regularization-cycle.md": "d652fcbc51619c54b768617e1574c9a2d7ec366d62e367715914be1d7140ab5c",
        "regularization-audit.md": "5b86e0aa762b7db80df9c81a4d126a586f56df0af5554af37e41a972eda4e1d1",
        "regularization-support-audit.md": "134e3a416b13da0d4e838d35c703499ca551a57e0a39a99ab6e11d6f12336653"}
    inputs.bind_map(p["upper_bound_proof_sha256"])
    assert a["target_spectrum_proof_depends_on_source334_or_59_classification"] is False
    assert a["bordered_Gram_definition"] == "S_hat + 5I"
    assert "The independent pure-hand review passes." in inputs.read(BORDER334 + "_theory_audit.md").decode("utf-8")
    assert "审查结论：通过" in inputs.read("regularization-audit.md").decode("utf-8")
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_two",
                  "source_file": "spectral_low_rank_projection_screen_record/source-334.json",
                  "source_sha256": inputs.expected["spectral_low_rank_projection_screen_record/source-334.json"], "projection_joint_class_index": 1}
    allowed = [0, 2, 3, 16]
    identity = [{"inherited_projection_identity": projection, "joint_leaf_index": 0, "field_class_index_by_factor": [0],
                 "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}]
    assert p["inherited_leaf_identity"] == a["verified_leaf_identity"] == identity
    assert p["inherited_projection_identity"] == projection and p["allowed_deletion_index"] == allowed
    original, previous_audit = [inputs.get("spectral_quadratic_field" + suffix) for suffix in ("_frame.json", "_audit.json")]
    flags(original, ("assessment_complete",))
    flags(previous_audit, ("audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"))
    parent, checked = [indexed(value["candidate"])[334] for value in (original, previous_audit)]
    flags(parent, ("complete",))
    assert parent["excluded"] is checked["excluded"] is False
    assert checked["frame_audit"] == checked["profile_audit"] == "pass"
    assert checked["verified_leaf_identity"] == identity
    assert checked["inherited_support_rejected_branch"] == [] and checked["support_rejected_branch_count"] == 0
    assert checked["verified_joint_leaf_count"] == checked["joint_leaf_count_before_lp"] == 1
    assert len(parent["branch"]) == len(checked["verified_inherited_branch"]) == checked["inherited_branch_count"] == 1
    branch, audited_branch = parent["branch"][0], checked["verified_inherited_branch"][0]
    assert branch["inherited_projection_identity"] == audited_branch["inherited_projection_identity"] == projection
    assert branch["before_field_allowed_deletion_index"] == audited_branch["before_field_allowed_deletion_index"] == allowed
    assert branch["omitted_all_zero_joint_class"] == audited_branch["omitted_all_zero_joint_class"] == []
    assert len(branch["leaf"]) == audited_branch["verified_joint_leaf_count"] == 1
    assert branch["excluded"] is audited_branch["excluded"] is False
    leaf = branch["leaf"][0]
    assert {"inherited_projection_identity": projection, **{name: leaf[name] for name in
            ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index")}, "configuration_status": leaf["configuration"]["status"]} == identity[0]
    assert parent["inherited_union_deletion_index"] == parent["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == allowed
    assert p["ordinary_record_file"] == parent["ordinary_record_file"]
    ordinary(inputs, old_rows, 334, parent, coefficients, keys)
    assert p["rebuilt_full_ordinary_target"] == parent["rebuilt_full_ordinary_target_descending"]
    assert p["minimal_polynomial_descending"] == list(map(str, parent["minimal_polynomial_descending"]))
    assert len(p["full_column_by_allowed_index"]) == 4 and all(len(column) == 6 for column in p["full_column_by_allowed_index"])
    assert p["full_column_by_allowed_index"] == [list(map(str, column)) for column in leaf["full_column_by_allowed_index"]]
    assert p["full_target"] == leaf["full_target"]
    assert len(p["full_target"]) == 6 and a["full_count_matrix_shape"] == [6, 4]
    assert p["coefficient_rank"] == p["augmented_rank"] == a["full_count_matrix_rank"] == 4 and p["affine_dimension"] == 0
    assert p["unique_count_by_allowed_index"] == a["unique_count_by_allowed_index"] == ["17", "40", "2", "0"]
    assert a["verified_field_square_identity_count"] == 4
    assert p["active_deletion_index"] == a["verified_active_type"] == [0, 2, 3]
    assert p["absent_deletion_index"] == a["verified_absent_type"] == [16]
    assert p["beta_ascending"] == leaf["factor_frame"][0]["beta_ascending"]
    assert p["all_ones_coefficient_vector"] == ["1", "10"]
    assert p["all_ones_functional_by_allowed_type"] == {"0": "1", "2": "1", "3": "1", "16": "3"}
    assert p["quadratic_action_matrix_in_coefficient_basis"] == [["0", "1"], ["-94", "21"]]
    assert p["S_all_ones_coefficient_vector"] == ["10", "116"]
    assert p["S_row_sum_by_active_type"] == {"0": "10", "2": "6", "3": "2"}
    assert p["all_ones_squared_norm"] == a["ones_norm_squared"] == "59"
    assert p["all_ones_S_moment"] == a["ones_S_ones"] == "414"
    assert p["resolvent_numerator_ascending"] == a["scalar_resolvent_numerator_ascending"] == ["-825", "59"]
    assert p["resolvent_denominator_ascending"] == ["94", "-21", "1"]
    assert p["border_numerator_ascending"] == a["border_numerator_ascending"] == ["825", "35", "-21", "1"]
    assert p["border_cubic_factor_descending"] == [[1, 5], [1, -11], [1, -15]]
    assert p["bordered_characteristic_factor"] == [{"polynomial_descending": [1, 5], "multiplicity": 42},
                                                  {"polynomial_descending": [1, -11], "multiplicity": 15},
                                                  {"polynomial_descending": [1, -15], "multiplicity": 3}]
    assert p["bordered_Seidel_order"] == 60 and p["bordered_Gram_rank"] == 18 and p["bordered_Gram_zero_multiplicity"] == 42
    assert p["bordered_Gram_positive_eigenvalue"] == [{"eigenvalue": 16, "multiplicity": 15}, {"eigenvalue": 20, "multiplicity": 3}]
    coverage = family(BORDER334 + ".json", BORDER334 + "_numeric_audit.json", {334}, {334}, {334},
                      {"completion_kind": "independently audited complete-leaf all-ones border to an analytically excluded sixty-spectrum",
                       "verified_leaf_identity": identity, "inherited_support_rejected_branch": [],
                       "complete_count_row_count": 6, "complete_count_column_count": 4, "row_rank": 4, "affine_dimension": 0,
                       "unique_count": a["unique_count_by_allowed_index"], "active_deletion_index": [0, 2, 3], "absent_deletion_index": [16],
                       "all_ones_coefficient_vector": p["all_ones_coefficient_vector"],
                       "scalar_resolvent_numerator_ascending": a["scalar_resolvent_numerator_ascending"],
                       "bordered_characteristic_factor": p["bordered_characteristic_factor"],
                       "conditional_target_spectrum_proof_sha256": p["upper_bound_proof_sha256"],
                       "target_spectrum_proof_depends_on_59_classification": False,
                       "historical_producer_independent_audit_complete": False, "whole_parent_excluded": True})
    return coverage, {334: {"retained_union_deletion_index": []}}


def complete_groups(inputs, result):
    assert set(OPTIONAL_EVIDENCE_GROUPS) == {"source" + str(i) for i in ROOT_ACCEPTED_OPTIONAL_SOURCE_ID}
    evidence = result["fixed_new_evidence_file_sha256"]
    assert evidence == FINAL_EVIDENCE
    inputs.bind(TAIL + "_input.json", TAIL_MANIFEST_SHA)
    manifest = inputs.get(TAIL + "_input.json")
    flags(manifest, ("manifest_complete", "independent_audit_complete", "frozen_b24_eighteen_unchanged_verified",
                     "frozen_b23_twenty_unchanged_verified", "frozen_b22_six_unchanged_verified",
                     "all_new_scope_profile_frame_audit_input_hashes_verified"))
    assert manifest["selected_source_id"] == TAIL_ORDER
    for field, count in (("frozen_new_artifact_sha256", 17), ("all_input_sha256", 59),
                         ("frozen_b24_artifact_sha256", 18), ("frozen_b23_artifact_sha256", 20), ("frozen_b22_summary_artifact_sha256", 6)):
        assert len(manifest[field]) == count
        inputs.bind_map(manifest[field])
    groups = {"tail_r1": sorted(set(manifest["frozen_new_artifact_sha256"]) | {TAIL + "_input.json"}),
              "source164": [PAIR164 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_audit.py", "_audit.json")],
              "source280": [PAIR280 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_closure.md", "_audit.py", "_audit.json", "_run.log", "_manifest.json")],
              "source12": [PAIR12 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_readiness.md", "_execution.md",
                           "_numeric_audit.py", "_numeric_audit.json", "_run.log", "_time.txt", "_numeric_audit_run.log", "_numeric_audit_time.txt")],
              **OPTIONAL_EVIDENCE_GROUPS}
    required = set().union(*(set(names) for names in groups.values()))
    assert len(required) == sum(map(len, groups.values())) == 88 and set(evidence) == required
    assert result["complete_evidence_group_file"] == groups
    assert evidence[TAIL + "_input.json"] == TAIL_MANIFEST_SHA
    assert all(evidence[name] == digest for name, digest in manifest["frozen_new_artifact_sha256"].items())
    inputs.bind(PAIR280 + "_manifest.json", PAIR280_MANIFEST_SHA)
    pair280 = inputs.get(PAIR280 + "_manifest.json")
    flags(pair280, ("source_excluded", "root_review_accepted", "historical_preflight_completion_flags_preserved"))
    assert pair280["source_id"] == 280 and pair280["count_matrix_dimension"] == [13, 11]
    assert pair280["leaf_identity"] == {"norm_joint_class_index": 7, "number_field_class_index": 0,
                                        "inherited_branch_index": 2, "support_case_index": 6,
                                        "family": "rank_one", "projection_joint_class_index": 5}
    assert pair280["allowed_deletion_index"] == [0, 13, 21, 24, 36, 249, 393, 711, 742, 874, 933]
    assert pair280["completion_artifact"] == PAIR280 + "_audit.json"
    assert pair280["required_completion_field"] == {"audit_complete": True, "source_280_excluded_by_verified_certificate": True, "complete_sole_leaf_verified": True}
    flags(inputs.get(pair280["completion_artifact"]), pair280["required_completion_field"])
    pair280_files = {row["file"]: row["sha256"] for row in pair280["file"]}
    assert len(pair280_files) == len(pair280["file"]) == 8
    assert set(pair280_files) | {PAIR280 + "_manifest.json"} == set(groups["source280"])
    inputs.bind_map(pair280_files)
    for row in pair280["file"]:
        assert len(inputs.read(row["file"])) == row["byte_count"]
        assert evidence[row["file"]] == row["sha256"]
    assert evidence[PAIR280 + "_manifest.json"] == PAIR280_MANIFEST_SHA
    if 217 in ROOT_ACCEPTED_OPTIONAL_SOURCE_ID:
        inputs.bind(PAIR217 + "_manifest.json", PAIR217_MANIFEST_SHA)
        pair217 = inputs.get(PAIR217 + "_manifest.json")
        flags(pair217, ("source_excluded", "root_review_accepted", "historical_preflight_completion_flags_preserved"))
        assert pair217["source_id"] == 217 and pair217["count_matrix_dimension"] == [8, 8]
        assert pair217["incoming_joint_leaf_count"] == 179 and pair217["incoming_infeasible_joint_leaf_count"] == 178
        assert pair217["incoming_support_rejected_branch_count"] == 3
        assert pair217["retained_leaf_identity"] == {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_one",
                                                     "projection_joint_class_index": 0, "joint_leaf_index": 4, "field_class_index_by_factor": [4]}
        assert pair217["allowed_deletion_index"] == [8, 9, 20, 49, 194, 211, 226, 273]
        assert pair217["completion_artifact"] == PAIR217 + "_audit.json"
        assert pair217["required_completion_field"] == {"source_id": 217, "audit_complete": True, "assessment_complete": True,
                                                        "parent_excluded": True, "complete_surviving_domain_verified": True}
        complete217 = inputs.get(pair217["completion_artifact"])
        assert all(complete217[name] == value for name, value in pair217["required_completion_field"].items())
        pair217_files = {row["file"]: row["sha256"] for row in pair217["file"]}
        assert len(pair217_files) == len(pair217["file"]) == 9
        assert set(pair217_files) | {PAIR217 + "_manifest.json"} == set(groups["source217"])
        inputs.bind_map(pair217_files)
        for row in pair217["file"]:
            assert len(inputs.read(row["file"])) == row["byte_count"]
            assert evidence[row["file"]] == row["sha256"]
        assert evidence[PAIR217 + "_manifest.json"] == PAIR217_MANIFEST_SHA
    inputs.bind_map(evidence)
    return groups


def family(source, audit, selected, completed, excluded, extra):
    assert excluded <= completed <= selected
    pending = selected - completed
    return {"source_file": source, "audit_file": audit, "selected_source_id": sorted(selected),
            "completed_source_id": sorted(completed), "pending_source_id": sorted(pending),
            "excluded_source_id": sorted(excluded), "retained_source_id": sorted(completed - excluded),
            "assessment_complete": not pending, "independent_audit_complete": not pending,
            "completed_scope_assessment_complete": True, "completed_scope_independent_audit_complete": True, **extra}


def families(inputs, base, old_rows, coefficients, keys):
    report, tp, tf, ta = tail(inputs, base, old_rows, coefficients, keys)
    p164, a164, identity164 = source164(inputs, old_rows, coefficients, keys)
    p280, a280, identity280 = source280(inputs, old_rows, coefficients, keys)
    p12, a12, identity12 = source12(inputs, old_rows, coefficients, keys)
    previous = set(base["r1_quadratic_cumulative_coverage"]["completed_source_id"])
    domain = set(base["r1_quadratic_cumulative_coverage"]["selected_source_id"])
    statistics = ["completed_parent_count", "completed_joint_leaf_count", "completed_allowed_column_count", "completed_norm_frame_row_count",
                  "rational_witness_count", "farkas_certificate_count", "retained_union_type_count", "retained_leaf_weighted_type_count",
                  "completed_all_zero_omission_count"]
    assert [ta[name] for name in statistics] == [tf[name] for name in statistics] == [4, 1121, 1355, 1293, 5, 1116, 42, 47, 5636]
    assert ta["fractional_rational_witness_count"] == 2 and ta["rational_witness_full_two_by_two_frame_identity_count"] == 5
    all_leaves = [{"source_id": i, **row} for i in TAIL_ORDER for row in report[i]["verified_leaf_identity"]]
    expected = {
        CORE_METHOD[0]: family(TAIL + "_frame.json", TAIL + "_audit.json", TAIL_SELECTED, set(TAIL_ORDER), {282},
                              {"completion_kind": "independently audited saved numerical certificates", "scope_file": ta["scope_file"],
                               "full_r1_domain_source_id": sorted(domain), "previous_completed_source_id": sorted(previous),
                               "cumulative_completed_source_id": sorted(previous | set(TAIL_ORDER)), "cumulative_pending_source_id": sorted(TAIL_PENDING),
                               "verified_leaf_identity": all_leaves, "statistic": {name: ta[name] for name in statistics}, "profile_statistic": ta["profile_statistic"],
                               "integer_rational_witness_count": 3, "fractional_rational_witness_count": 2}),
        CORE_METHOD[1]: family(PAIR164 + ".json", PAIR164 + "_audit.json", {164}, {164}, {164},
                              {"completion_kind": "independently audited complete-leaf count and two-pair capacity certificate",
                               "verified_leaf_identity": [identity164], "complete_count_row_count": 13, "complete_count_column_count": 13,
                               "row_rank": 8, "affine_dimension": 5, "count_certificate": a164["count"]["two_verified_original_row_identity"],
                               "zero_pair_certificate": a164["zero_pair"], "same_type_capacity_certificate": a164["same_type_pair"],
                               "historical_producer_independent_numerical_audit_complete": False, "whole_parent_excluded": True}),
        CORE_METHOD[2]: family(PAIR280 + ".json", PAIR280 + "_audit.json", {280}, {280}, {280},
                              {"completion_kind": "independently audited complete-leaf count and pair-capacity certificate", "verified_leaf_identity": [identity280],
                               "closure_certificate": a280["closure_certificate"], "complete_count_row_count": 13, "complete_count_column_count": 11,
                               "row_rank": 7, "affine_dimension": 4, "historical_producer_independent_audit_complete": False,
                               "historical_producer_source_exclusion_pending_independent_audit": True, "whole_parent_excluded": True}),
        CORE_METHOD[3]: family(PAIR12 + ".json", PAIR12 + "_numeric_audit.json", {12}, {12}, {12},
                              {"completion_kind": "independently audited complete-leaf quadratic projector capacity certificate", "verified_leaf_identity": identity12,
                               "retained_leaf_closed_by_new_certificate": identity12[0], "earlier_rejected_leaf_inherited_without_replay": [1],
                               "complete_count_row_count": 7, "complete_count_column_count": 5, "row_rank": 5, "affine_dimension": 0,
                               "unique_count": a12["unique_count_by_allowed_index"], "capacity_certificate": p12["capacity_certificate"],
                               "historical_producer_independent_audit_complete": False, "whole_parent_excluded": True})}
    metadata = {CORE_METHOD[0]: report}
    metadata.update({name: {i: {"retained_union_deletion_index": []}} for name, i in zip(CORE_METHOD[1:], (164, 280, 12))})
    checkers = {19: source19, 146: source146, 217: source217, 334: source334}
    for i in sorted(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID):
        coverage, details = checkers[i](inputs, old_rows, coefficients, keys)
        expected[OPTIONAL_METHOD[i]] = coverage
        metadata[OPTIONAL_METHOD[i]] = details
    return expected, metadata, domain, previous | set(TAIL_ORDER)


def run():
    assert FINAL_READINESS_ACCEPTED and len(ARTIFACT) == 4
    assert ROOT_ACCEPTED_OPTIONAL_SOURCE_ID <= {19, 146, 217, 334}
    assert ROOT_ACCEPTED_CUT == {12, 164, 280, 282} | ROOT_ACCEPTED_OPTIONAL_SOURCE_ID
    raw_artifact = {name: (WORK / name).read_bytes() for name in ARTIFACT}
    assert {name: sha(body) for name, body in raw_artifact.items()} == ARTIFACT
    result, snapshot = [json.loads(raw_artifact[PREFIX + suffix]) for suffix in (".json", "_input.json")]
    inputs = Inputs(snapshot)
    assert result["summary_script_sha256"] == ARTIFACT[PREFIX + ".py"]
    assert result["input_snapshot_file"] == PREFIX + "_input.json"
    assert result["input_snapshot_sha256"] == ARTIFACT[PREFIX + "_input.json"]
    assert result["input_sha256"] == inputs.expected
    assert len(inputs.expected) == result["checked_input_file_count"] == EXPECTED_INPUT_COUNT
    assert snapshot["frozen_batch"] == result["frozen_batch"] == "B25"
    assert snapshot["scope"] == result["scope"]
    assert result["root_accepted_optional_source_id"] == snapshot["root_accepted_optional_source_id"] == sorted(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID)
    (base, old_input, previous, old_rows, rows, coefficients, keys, methods,
     old_excluded, before) = baseline(inputs, result, snapshot)
    groups = complete_groups(inputs, result)
    assert snapshot["final_evidence_sha256"] == FINAL_EVIDENCE and snapshot["complete_evidence_group_file"] == groups
    expected_families, metadata, r1_domain, r1_completed = families(inputs, base, old_rows, coefficients, keys)
    assert result["family_coverage"] == expected_families
    method_order = CORE_METHOD + [OPTIONAL_METHOD[i] for i in sorted(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID)]
    assert list(expected_families) == method_order
    new = dict(zip(CORE_METHOD, ({282}, {164}, {280}, {12})))
    new.update({OPTIONAL_METHOD[i]: {i} for i in sorted(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID)})
    selected = {name: unique(row["selected_source_id"]) for name, row in expected_families.items()}
    completed = {name: unique(row["completed_source_id"]) for name, row in expected_families.items()}
    pending = {name: unique(row["pending_source_id"]) for name, row in expected_families.items()}
    assert {name: unique(row["excluded_source_id"]) for name, row in expected_families.items()} == new
    additions = set().union(*new.values())
    selected_union, completed_union, pending_union = [set().union(*mapping.values()) for mapping in (selected, completed, pending)]
    assert additions == ROOT_ACCEPTED_CUT and additions <= before
    new_count = 4 + len(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID)
    assert len(additions) == sum(map(len, new.values())) == new_count
    assert selected_union <= before and len(selected_union) == sum(map(len, selected.values())) == 11 + len(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID)
    assert len(completed_union) == sum(map(len, completed.values())) == 7 + len(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID)
    assert pending_union == TAIL_PENDING and len(pending_union) == 4
    assert not pending_union & completed_union and pending_union | completed_union == selected_union
    assert not set(method_order) & set(methods)
    methods.update(new)
    excluded, remaining = old_excluded | additions, before - additions
    assert pending_union <= remaining
    assert len(excluded) == sum(map(len, methods.values())) == 1688 + new_count
    assert set().union(*methods.values()) == excluded and len(remaining) == 30 - new_count
    assert result["method_source_id"] == {name: sorted(ids) for name, ids in methods.items()}
    assert result["exclusion_method_count"] == {name: len(ids) for name, ids in methods.items()}
    assert result["new_method_priority_order"] == snapshot["new_method_priority_order"] == method_order
    assert result["raw_new_evidence_source_id"] == result["new_method_source_id"] == {name: sorted(ids) for name, ids in new.items()}
    assert result["new_excluded_source_id"] == sorted(additions)
    for name in ("new_excluded_count", "new_evidence_raw_exclusion_count", "new_evidence_union_count"):
        assert result[name] == new_count
    assert result["new_evidence_duplicate_count"] == 0 and result["new_evidence_overlap_source_id"] == {}
    for name in ("new_evidence_already_excluded", "selected_evidence_already_excluded"):
        assert result[name + "_source_id"] == [] and result[name + "_count"] == 0
    for label, values in (("selected", selected_union), ("completed", completed_union), ("pending", pending_union)):
        assert result["new_evidence_" + label + "_source_id"] == sorted(values)
        assert result["new_evidence_" + label + "_parent_count"] == len(values)
    assert result["all_selected_new_evidence_parents_examined"] is False
    assert result["excluded_source_id"] == sorted(excluded) and result["unconditional_excluded_count"] == len(excluded)
    assert result["remaining_source_id"] == sorted(remaining) and result["remaining_count"] == len(remaining)
    norm_excluded = set(base["r1_quadratic_cumulative_coverage"]["norm_frame_excluded_source_id"]) | {282}
    assert len(r1_domain) == 28 and len(r1_completed) == 24 and len(norm_excluded) == 16
    assert r1_domain - r1_completed == TAIL_PENDING
    assert r1_completed - norm_excluded == {23, 75, 79, 80, 102, 129, 217, 263}
    cumulative = {"selected_source_id": sorted(r1_domain), "selected_parent_count": 28,
                  "completed_source_id": sorted(r1_completed), "completed_parent_count": 24,
                  "pending_source_id": sorted(TAIL_PENDING), "pending_parent_count": 4,
                  "assessment_complete": False, "independent_audit_complete": False,
                  "norm_frame_excluded_source_id": sorted(norm_excluded),
                  "norm_frame_retained_source_id": sorted(r1_completed - norm_excluded),
                  "completed_still_globally_remaining_source_id": sorted(r1_completed & remaining),
                  "norm_frame_retained_but_globally_excluded_source_id": sorted((r1_completed - norm_excluded) - remaining),
                  "scope_rule": "Norm-frame retention is a stage result; downstream complete proofs may exclude a parent that passed this rational classification"}
    assert result["r1_quadratic_cumulative_coverage"] == cumulative
    reports = []
    for i in sorted(coefficients):
        prior = old_rows[i]
        expected = dict(prior)
        expected.update(previous_summary_file=BASE + ".json", previous_summary_status=prior["status"],
                        previous_new_parent_exclusion_evidence=prior.get("new_parent_exclusion_evidence", []),
                        previous_r1_quadratic_latest_classification_status=prior["r1_quadratic_latest_classification_status"],
                        previous_r1_quadratic_latest_classification_complete=prior["r1_quadratic_latest_classification_complete"],
                        exclusion_method=[name for name, ids in methods.items() if i in ids],
                        new_parent_exclusion_evidence=[name for name in method_order if i in new[name]],
                        new_evidence_repeats_baseline_exclusion=False,
                        status="excluded" if i in excluded else "ordinary-feasible", remain=i in remaining)
        for name in method_order:
            expected[name + "_status"] = ("excluded" if i in new[name] else "retained" if i in completed[name]
                                          else "pending-unexamined" if i in pending[name] else "outside-selected-scope")
            expected[name + "_parent_complete"] = expected[name + "_parent_independently_audited"] = i in completed[name]
            expected[name + "_pending"] = i in pending[name]
            if i in completed[name]:
                expected[name + "_source_file"] = expected_families[name]["source_file"]
                expected[name + "_retained_union_deletion_index"] = metadata[name][i]["retained_union_deletion_index"]
        expected["r1_quadratic_latest_classification_status"] = ("audited-infeasible" if i in norm_excluded else
            "audited-rationally-feasible" if i in r1_completed else "pending-unexamined" if i in TAIL_PENDING else "outside-full-domain")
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
    assert {164, 280, 282} <= simple and 12 in none
    assert {146, 217} <= simple and {19, 334} <= none
    expected_simple = 18 - len(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID & simple)
    expected_none = 8 - len(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID & none)
    assert len(remaining & simple) == result["remaining_simple_integer_count"] == expected_simple
    assert len(remaining & none) == result["remaining_no_simple_integer_count"] == expected_none
    assert not remaining & high and result["remaining_high_degree_only_count"] == 0
    assert result["remaining_high_degree_only_source_id"] == [] and result["profile_high_degree_only_source_id"] == sorted(high)
    assert len((remaining & none) - high) == result["remaining_no_simple_integer_with_simple_quadratic_count"] == expected_none
    for name in ("ordinary_pending_count", "ordinary_completed_count", "ordinary_excluded_count", "ordinary_rationally_feasible_count",
                 "deletion_complete", "admissible_deletion_complete", "simple_integer_classification_domain_count",
                 "simple_integer_spectrum_count", "no_simple_integer_spectrum_count"):
        assert result[name] == base[name]
    assert result["remaining_ordinary_feasible_count"] == len(remaining) and result["ordinary_pending_count"] == 0
    assert result["deletion_complete"] is False and result["admissible_deletion_complete"] is True
    assert result["status_count"] == {"excluded": len(excluded), "ordinary-feasible": len(remaining)}
    flags(result, ("summary_complete", "source_enumeration_complete"))
    for name in ("inherited_simple_integer_classification_recomputed", "conditional_geometric_cases_counted_as_new_spectra", "lp_or_old_mathematical_verification_rerun"):
        assert result[name] is False
    assert result["matrix_existence_status"] == "unsolved"
    assert result["excluded_from_union_scope"] == ["source146 partial leaf restrictions and local geometry", "conditional K2 and K3 geometry",
        "conditional MM graph exclusions as standalone global spectrum exclusions", "later evidence not accepted into this fixed B25 union"]
    inputs.finish()
    assert {name: sha((WORK / name).read_bytes()) for name in ARTIFACT} == ARTIFACT
    return {"audit_complete": True, "freeze_recommended": True, "frozen_batch": "B25",
            "scope": "B25 frozen evidence groups, all 1718 complete candidate rows, complete incoming parent coverage, disjoint accepted exclusions and four pending R1 classifications",
            "imports_producer_or_old_verifiers": False, "linear_programs_run": False,
            "old_mathematical_certificates_reverified": False, "polynomial_factorization_or_root_classification_run": False,
            "cartesian_field_classes_or_omissions_regenerated": False,
            "source_sha256": SOURCE_SHA, "source_count": 1718, "artifact_sha256": ARTIFACT,
            "previous_sixty_six_file_sha256": previous, "input_sha256": inputs.checked,
            "checked_input_file_count": len(inputs.checked), "inherited_b24_input_file_count": 2214,
            "fixed_new_evidence_file_sha256": FINAL_EVIDENCE, "complete_evidence_group_file": groups,
            "root_accepted_optional_source_id": sorted(ROOT_ACCEPTED_OPTIONAL_SOURCE_ID),
            "all_1718_coefficient_keys_and_complete_candidate_rows_verified": True,
            "all_completed_parent_and_branch_identity_coverage_verified": True,
            "all_new_parent_exclusions_have_complete_independent_audit_coverage": True,
            "historical_and_current_r1_classification_statuses_distinguished": True,
            "pending_parent_status_and_no_exclusion_verified": True,
            "family_coverage": expected_families, "r1_quadratic_cumulative_coverage": cumulative,
            "baseline_excluded_count": 1688, "baseline_remaining_count": 30,
            "new_evidence_raw_exclusion_count": new_count, "new_evidence_union_count": new_count, "new_evidence_duplicate_count": 0,
            "new_evidence_already_excluded_source_id": [], "new_evidence_already_excluded_count": 0,
            "selected_evidence_already_excluded_source_id": [], "selected_evidence_already_excluded_count": 0,
            "new_evidence_selected_source_id": sorted(selected_union), "new_evidence_selected_parent_count": len(selected_union),
            "new_evidence_completed_source_id": sorted(completed_union), "new_evidence_completed_parent_count": len(completed_union),
            "new_evidence_pending_source_id": sorted(pending_union), "new_evidence_pending_parent_count": 4,
            "all_selected_new_evidence_parents_examined": False,
            "new_excluded_count": new_count, "new_excluded_source_id": sorted(additions),
            "new_method_source_id": {name: sorted(ids) for name, ids in new.items()},
            "new_methods_disjoint_from_each_other_and_all_inherited_methods": True,
            "unconditional_excluded_count": len(excluded), "remaining_count": len(remaining), "remaining_source_id": sorted(remaining),
            "remaining_simple_integer_count": expected_simple, "remaining_no_simple_integer_count": expected_none,
            "remaining_high_degree_only_count": 0, "remaining_high_degree_only_source_id": [],
            "remaining_no_simple_integer_with_simple_quadratic_count": expected_none, "candidate": reports,
            "matrix_existence_status": "unsolved", "cpu_limit_seconds_including_import": CPU_LIMIT}


def expire(signum, frame):
    raise TimeoutError("Independent metadata audit exceeded the approved CPU limit")


def main():
    assert FINAL_READINESS_ACCEPTED and CPU_LIMIT is not None, "No execution authorization yet"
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
                      "audit_script_sha256": result["audit_script_sha256"], "audit_json_sha256": sha(body.encode()),
                      "checked_input_file_count": result["checked_input_file_count"],
                      "new_excluded_count": len(ROOT_ACCEPTED_CUT),
                      "unconditional_excluded_count": 1688 + len(ROOT_ACCEPTED_CUT),
                      "remaining_count": 30 - len(ROOT_ACCEPTED_CUT), "new_evidence_pending_parent_count": 4,
                      "elapsed_cpu_seconds_including_import": time.process_time()}), flush=True)
    assert time.process_time() < CPU_LIMIT
    signal.setitimer(signal.ITIMER_PROF, 0)


if __name__ == "__main__":
    main()
