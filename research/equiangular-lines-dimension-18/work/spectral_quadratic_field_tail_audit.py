"""Independent bounded B25 combined profile and signed-norm certificate audit; standard library only.

No producer, helper, old auditor, square-root search, factorization, or solver
is imported or executed. The profile audit reconstructs its own polynomial
identities and checks saved integer square-root intervals by multiplication.
"""

import resource
import signal
import time

CPU_LIMIT = 5.0
WORK_LIMIT = 4.2
if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CPU, (5, 5))

import hashlib
import json
from fractions import Fraction
from itertools import product
from math import comb, gcd
from pathlib import Path


WORK = Path(__file__).resolve().parent
SELECTED = [80, 263, 282, 23]
PROFILE_NAME = "spectral_quadratic_field_tail_profile.json"
PROFILE_SHA256 = "c5a196d02319da6c2e9576309e21a54192300c41c36d7789b76a8c94330fa949"
PROFILE_PRODUCER_SHA256 = "092da97f455591b1c6b8e9e46388ec52ab2f3b2994226e3e4365c5bf5c8fb088"
SCOPE_NAME = "spectral_quadratic_field_tail_scope.json"
SCOPE_SHA256 = "822bf3379bd143565cd5f6a148f6580d9473b387a73b88a186fb8d05377e63f9"
SCOPE_PRODUCER_SHA256 = "c06962368292306f28af9ff455857dce3c6e88f6685f280f1428c6f0ce30c9e6"
HELPER_SHA256 = "1d7bc916c8f0a4e2f9ed8a6a0a017e969abe2c02ef9fd144adce9379974a462b"
FRAME_NAME = "spectral_quadratic_field_tail_frame.json"
FRAME_SHA256 = "dff060bbba4c485afddcce068c680e92086a032353f71dccf5d8383fb845f564"
FRAME_PRODUCER_SHA256 = "f2fc1c08af7d685e20193a128fb95d65ca8e6722bf3ac94a363526529edd25d7"
SOLVER_SOURCE_SHA256 = "b8575a3cdfb3ca2dd29057fe928b4c78cfd12265f7c648f57d42c8214dae03c4"
EXTENSION_HELPER_SHA256 = "f2245c3cfd8801864eebe4537e806db4f0f22851345ad914d30732c28a462388"
B23_COMPLETED_SOURCE_ID = [29, 45, 56, 64, 98, 99, 102, 106, 116, 128, 129, 189, 231, 281, 1024]
B23_EXCLUDED_SOURCE_ID = [29, 45, 56, 64, 98, 99, 106, 116, 128, 189, 231, 281, 1024]
B24_COMPLETED_SOURCE_ID = [75, 712, 79, 217, 673]
B24_EXCLUDED_SOURCE_ID = [712, 673]
PRECEDING_COLLECTION_SOURCE_ID = [29, 45, 56, 64, 75, 79, 98, 99, 102, 106, 116, 128, 129, 189, 217, 231, 281, 673, 712, 1024]
PRECEDING_EXCLUDED_SOURCE_ID = [29, 45, 56, 64, 98, 99, 106, 116, 128, 189, 231, 281, 673, 712, 1024]
EXPECTED_PENDING = [296, 586, 778, 1042]
FIXED_INPUT = {'spectral_exclusion_summary_quadratic.json': '5f65bb6830f745428aeb7c10f32fc86efbff472b805c7a91a784b5e524c9cb52',
 'spectral_exclusion_summary_quadratic_audit.json': 'e1120f35383e57e7f33b92cfe499882ea820ba2f1d39be2ed8b426227316af2b',
 'spectral_resultant_squareclass_profile.json': '23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff',
 'spectral_resultant_squareclass_profile_audit.json': '6849ac7fd8edaa4ef09ebc785a50592ce1e0fbf09714ca74f8cd53961c8711d9',
 'spectral_projection_support.json': 'a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64',
 'spectral_projection_support_audit.json': '030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b',
 'spectral_quadratic_field.py': '1d7bc916c8f0a4e2f9ed8a6a0a017e969abe2c02ef9fd144adce9379974a462b',
 'spectral_quadratic_field_extension.py': 'f2245c3cfd8801864eebe4537e806db4f0f22851345ad914d30732c28a462388',
 'spectral_quadratic_field_extension_audit.json': 'c077025c268a466e7c3a3a049b8bceb14b0b1e63cb0c1490f28caaee7b113747',
 'spectral_quadratic_field_extension_audit.py': 'f082b0b6add1bf69ab42b102ed97c94e053ae8a8ea3b3e096900d7e89b1eea26',
 'spectral_quadratic_field_extension_frame.json': '75a2a64284b1c0cf9ae843a49cadda540d37d9374cd75bfd22ab6a122a589c27',
 'spectral_quadratic_field_extension_frame.py': '082623572b51352355cf6e8cc9b07baded96291f69283a9085dd0b7f8348d998',
 'spectral_quadratic_field_extension_next_audit.json': '3d34e0b29bf5dfbed0ad1fb6546440d475766734adb3acff6a4fc3efab8fdb44',
 'spectral_quadratic_field_extension_next_audit.py': 'dc4d50f92334388abb8c02031570b1cd79a0b9cd266bc9654acb707ff4f43dc6',
 'spectral_quadratic_field_extension_next_frame.json': '6b8ad644197a935c78652779877dddf50396b88a8711a952a60bba8533aed11f',
 'spectral_quadratic_field_extension_next_frame.py': '955d6d76392c86b21b80a13026330a53db6ab6b3d81405856f2daf7ef92e6b80',
 'spectral_quadratic_field_extension_next_profile.json': '4bc05b652e60f2310f80d0627a8dc167a689cabf86298dff925ba56ef74810f6',
 'spectral_quadratic_field_extension_next_profile.py': '0c662156aee43ca2d9c4082cc4419cf3dce53b8d76c7c8680e4430f22f58aa72',
 'spectral_quadratic_field_extension_profile.json': '1afc7ca358bcd83ae3dc73374e45a2d21b17003079f6eedb7a376f504c91ee9f',
 'spectral_quadratic_field_extension_profile.md': '48ebc8cf53320f0f5bccfb94d5ec17077a3aaab46508db2a6743a68c0e8b6783',
 'spectral_quadratic_field_extension_profile.py': '81eb8daaeb9faf8e1c1de14659b23976ff5dd1e34a73270e1262132e34ca8d73',
 'spectral_quadratic_field_extension_tail_audit.json': '2cb140ac225b4c053e31750eb0cbc367a5f03dff7fcf03aeebf06bddbe612380',
 'spectral_quadratic_field_extension_tail_audit.py': 'ea498db777ebb484266dc8b5c76a0318825a91594b122b24834bcc345e795ad0',
 'spectral_quadratic_field_extension_tail_frame.json': '308dc41a92a939a7f52d06856de14e290322e6721235964fd1df24a4f447482f',
 'spectral_quadratic_field_extension_tail_frame.py': '008b8472865b4c4df85c117a70c4d54f4c13ab251d1f5355a47d4da87fcfc09f',
 'spectral_quadratic_field_extension_tail_profile.json': '0b6159ecfe0696bb5b66e5d91fa853aec23e9089d8bd661253c8bbd0fd1038ff',
 'spectral_quadratic_field_extension_tail_profile.py': '424a0be3f8138e88f9699cf7e3d79e7a3dea35a04a9072c1fb18f9f7f1f0710a',
 'spectral_exclusion_summary_quadratic.py': 'cec5c12b02af19442e3f154b3697d2f3021db6b84a78fcba48ee64081a286c6e',
 'spectral_exclusion_summary_quadratic_input.json': '78bfbce1a3f84db585de979452d9a304195098f92fbac35fd5d4c5d8a7cb8507',
 'spectral_exclusion_summary_quadratic.md': '3b85366e2d087deddd7b7247f7ce0708e4e661c69143910014d3bca5eb3b9ed1',
 'spectral_exclusion_summary_quadratic_audit.py': 'ec3f92cb4cf8b2c95d0a3960d1348898f48b93872e263514c149a8518b61fb15',
 'spectral_quadratic_field_remaining_input.json': '1a7f1f36c36d52290f884010d0ffb66d9f0b85c8524f4e0c7fe68fa6609c64d2',
 'spectral_quadratic_field_remaining_scope.py': 'a27ee525f18b7079ee3ebf5c4054ebc4bdcca65b814a931d5bb30d52654186bf',
 'spectral_quadratic_field_remaining_scope.json': '286ffe46188bfe8f0a27a7792f6b9f5fb341fc1c0759822c55916589fdc6b24b',
 'spectral_quadratic_field_remaining_scope_run.log': '9d3903439489160adc78ebc7f3c1b96bf9c4960c1719a0eb712693fd790536d5',
 'spectral_quadratic_field_remaining_scope_time.txt': '6d7002123ff1d4907b7e6d27d0f01fc25a7faf632bb86cc576b3fcb57494420b',
 'spectral_quadratic_field_remaining_profile.py': '6b014eea512aedaa4501389186075e6ff14837a3ab60d33fd4abc1557fff2ba0',
 'spectral_quadratic_field_remaining_profile.json': '4ea8a2ea02deb12f8318ff17571a84e9fcb93616dd6386a66bd35805265e95a8',
 'spectral_quadratic_field_remaining_profile_run.log': '47a221d1007380285c3fdf13ddf447d14c3e7ae8a823b6e4b7f66fc2f70abb24',
 'spectral_quadratic_field_remaining_profile_time.txt': 'a39b8fa7dc91fd0461bbde011815e529c67895dc0b946eddf96ad03953fcc5d6',
 'spectral_quadratic_field_remaining_frame.py': 'ab578aebbe839fc07f4d80e6ed451e97fb6efaeb8f0aa9376ee606476b49fe0f',
 'spectral_quadratic_field_remaining_frame.json': 'c3f45fc7b2686c22abe4adb4ab3674fc8bca15706337127192eee3b3e4b406da',
 'spectral_quadratic_field_remaining_frame_run.log': '8678d63aca962038d7f1a66296258018a6b95358dbccb849c62d99610da16cb6',
 'spectral_quadratic_field_remaining_frame_time.txt': 'd7ee5f1ba6a69f449a4249dba3ce07068cb9dd17f68b89bc7354b537fc948a72',
 'spectral_quadratic_field_remaining_audit.py': '438cec8c5e438154ba677b5cdaa9db89387d2d6aad6efbdd557e0834fadc393e',
 'spectral_quadratic_field_remaining_audit.json': 'e7e32ec0b928366ba5371d7d0e63b6ebeb901d0d12932c71e266a825e4602917',
 'spectral_quadratic_field_remaining_audit_run.log': '56f052e357aeddffb812022481a2889f8a9766d95345bdc3f052302922613802',
 'spectral_quadratic_field_remaining_audit_time.txt': '0d0afd3c709ba5e89fb0acc22cf404173a581e090b1c250394e69f76f44cedc3',
 'spectral_quadratic_field_remaining_profile.md': '208d73581fcd0bce0dbf208744399f1315d3312cdbe602b7efb55ad76f5203e9',
 'spectral_deletion_resume_record/b14ffe92efaa6c27ff7df2c67fc38c10c0d545c6781100a665345ffa87e86d95.json': '51669dacf88166b31a99332361569e3bc556fff327ceeb017b78044daa2e2ae4',
 'spectral_rank_one_odd.json': '669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e',
 'spectral_deletion_resume_record/09461edfc7966761280bf1db0b498b1874c001f6e2cbe20a2daea6fd36e390a0.json': 'a0566e311e7fa7731af3abc13b1d6e2295503449e35ac7da089ead5cb799194d',
 'spectral_deletion_resume_record/f21d87e4b826ea6fea82ec326f7a6a0abc05ef8989efdf6ef101c3589ca21d66.json': '233f11d8c892bce7ab4195c132af219f655b9613bec3875b00fccc6cf92db593',
 'spectral_deletion_resume_record/be3897f328c8da064e923b3ac7528ffef960a57ac62660eba4a9448b61ca5b65.json': 'dd0398e31932159ad3e27126bbf207b26c09004a950d44dfcadf70db29bdacd7'}
FROZEN_B23 = {'spectral_quadratic_field_extension.py': 'f2245c3cfd8801864eebe4537e806db4f0f22851345ad914d30732c28a462388',
 'spectral_quadratic_field_extension_audit.json': 'c077025c268a466e7c3a3a049b8bceb14b0b1e63cb0c1490f28caaee7b113747',
 'spectral_quadratic_field_extension_audit.py': 'f082b0b6add1bf69ab42b102ed97c94e053ae8a8ea3b3e096900d7e89b1eea26',
 'spectral_quadratic_field_extension_frame.json': '75a2a64284b1c0cf9ae843a49cadda540d37d9374cd75bfd22ab6a122a589c27',
 'spectral_quadratic_field_extension_frame.py': '082623572b51352355cf6e8cc9b07baded96291f69283a9085dd0b7f8348d998',
 'spectral_quadratic_field_extension_next_audit.json': '3d34e0b29bf5dfbed0ad1fb6546440d475766734adb3acff6a4fc3efab8fdb44',
 'spectral_quadratic_field_extension_next_audit.py': 'dc4d50f92334388abb8c02031570b1cd79a0b9cd266bc9654acb707ff4f43dc6',
 'spectral_quadratic_field_extension_next_frame.json': '6b8ad644197a935c78652779877dddf50396b88a8711a952a60bba8533aed11f',
 'spectral_quadratic_field_extension_next_frame.py': '955d6d76392c86b21b80a13026330a53db6ab6b3d81405856f2daf7ef92e6b80',
 'spectral_quadratic_field_extension_next_profile.json': '4bc05b652e60f2310f80d0627a8dc167a689cabf86298dff925ba56ef74810f6',
 'spectral_quadratic_field_extension_next_profile.py': '0c662156aee43ca2d9c4082cc4419cf3dce53b8d76c7c8680e4430f22f58aa72',
 'spectral_quadratic_field_extension_profile.json': '1afc7ca358bcd83ae3dc73374e45a2d21b17003079f6eedb7a376f504c91ee9f',
 'spectral_quadratic_field_extension_profile.md': '48ebc8cf53320f0f5bccfb94d5ec17077a3aaab46508db2a6743a68c0e8b6783',
 'spectral_quadratic_field_extension_profile.py': '81eb8daaeb9faf8e1c1de14659b23976ff5dd1e34a73270e1262132e34ca8d73',
 'spectral_quadratic_field_extension_tail_audit.json': '2cb140ac225b4c053e31750eb0cbc367a5f03dff7fcf03aeebf06bddbe612380',
 'spectral_quadratic_field_extension_tail_audit.py': 'ea498db777ebb484266dc8b5c76a0318825a91594b122b24834bcc345e795ad0',
 'spectral_quadratic_field_extension_tail_frame.json': '308dc41a92a939a7f52d06856de14e290322e6721235964fd1df24a4f447482f',
 'spectral_quadratic_field_extension_tail_frame.py': '008b8472865b4c4df85c117a70c4d54f4c13ab251d1f5355a47d4da87fcfc09f',
 'spectral_quadratic_field_extension_tail_profile.json': '0b6159ecfe0696bb5b66e5d91fa853aec23e9089d8bd661253c8bbd0fd1038ff',
 'spectral_quadratic_field_extension_tail_profile.py': '424a0be3f8138e88f9699cf7e3d79e7a3dea35a04a9072c1fb18f9f7f1f0710a'}
FROZEN_B24 = {'spectral_quadratic_field_remaining_input.json': '1a7f1f36c36d52290f884010d0ffb66d9f0b85c8524f4e0c7fe68fa6609c64d2',
 'spectral_quadratic_field_remaining_scope.py': 'a27ee525f18b7079ee3ebf5c4054ebc4bdcca65b814a931d5bb30d52654186bf',
 'spectral_quadratic_field_remaining_scope.json': '286ffe46188bfe8f0a27a7792f6b9f5fb341fc1c0759822c55916589fdc6b24b',
 'spectral_quadratic_field_remaining_scope_run.log': '9d3903439489160adc78ebc7f3c1b96bf9c4960c1719a0eb712693fd790536d5',
 'spectral_quadratic_field_remaining_scope_time.txt': '6d7002123ff1d4907b7e6d27d0f01fc25a7faf632bb86cc576b3fcb57494420b',
 'spectral_quadratic_field_remaining_profile.py': '6b014eea512aedaa4501389186075e6ff14837a3ab60d33fd4abc1557fff2ba0',
 'spectral_quadratic_field_remaining_profile.json': '4ea8a2ea02deb12f8318ff17571a84e9fcb93616dd6386a66bd35805265e95a8',
 'spectral_quadratic_field_remaining_profile_run.log': '47a221d1007380285c3fdf13ddf447d14c3e7ae8a823b6e4b7f66fc2f70abb24',
 'spectral_quadratic_field_remaining_profile_time.txt': 'a39b8fa7dc91fd0461bbde011815e529c67895dc0b946eddf96ad03953fcc5d6',
 'spectral_quadratic_field_remaining_frame.py': 'ab578aebbe839fc07f4d80e6ed451e97fb6efaeb8f0aa9376ee606476b49fe0f',
 'spectral_quadratic_field_remaining_frame.json': 'c3f45fc7b2686c22abe4adb4ab3674fc8bca15706337127192eee3b3e4b406da',
 'spectral_quadratic_field_remaining_frame_run.log': '8678d63aca962038d7f1a66296258018a6b95358dbccb849c62d99610da16cb6',
 'spectral_quadratic_field_remaining_frame_time.txt': 'd7ee5f1ba6a69f449a4249dba3ce07068cb9dd17f68b89bc7354b537fc948a72',
 'spectral_quadratic_field_remaining_audit.py': '438cec8c5e438154ba677b5cdaa9db89387d2d6aad6efbdd557e0834fadc393e',
 'spectral_quadratic_field_remaining_audit.json': 'e7e32ec0b928366ba5371d7d0e63b6ebeb901d0d12932c71e266a825e4602917',
 'spectral_quadratic_field_remaining_audit_run.log': '56f052e357aeddffb812022481a2889f8a9766d95345bdc3f052302922613802',
 'spectral_quadratic_field_remaining_audit_time.txt': '0d0afd3c709ba5e89fb0acc22cf404173a581e090b1c250394e69f76f44cedc3',
 'spectral_quadratic_field_remaining_profile.md': '208d73581fcd0bce0dbf208744399f1315d3312cdbe602b7efb55ad76f5203e9'}
RAW = {}
PARSED = {}
PROFILE_INPUT_HASH = {}
RESULT = {
    "scope": "Independent B25 combined audit of only sources 80,263,282,23: all 62909 saved square decisions, all 6757 Cartesian signatures including 5808 for source 282, and all 1121 signed-norm leaves; B22 six-file, B23 twenty-artifact and B24 eighteen-artifact evidence is hash-bound without mathematical replay",
    "audit_complete": False,
    "profile_audit_complete": False,
    "frame_audit_complete": False,
    "complete_frozen_incoming_scope_verified": False,
    "all_selected_parents_audited": False,
    "selected_source_id": list(SELECTED),
    "completed_source_id": [],
    "pending_source_id": list(SELECTED),
    "active_source_id": None,
    "active_support_case_index": None,
    "failure": None,
    "budget_whole_process_cpu_seconds": CPU_LIMIT,
    "working_cpu_deadline_seconds_including_import": WORK_LIMIT,
    "new_square_decisions_run": False,
    "preceding_mathematical_certificates_reverified": False,
    "saved_square_certificate_verification_only": True,
    "integer_or_polynomial_factorization_run": False,
    "linear_programs_run": False,
    "producer_or_helper_or_old_auditor_imported": False,
    "candidate": [],
    "inherited_assumption": "Factor irreducibility, multiplicity, interlacing and preceding exclusions remain bound to the frozen B22 six-file summary, B23 twenty-artifact and B24 eighteen-artifact collections, factor-profile and support audits",
}


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def rational(value):
    require(type(value) in (int, str), "Rational datum must be an integer or a string")
    return Fraction(value)


def pair(value):
    require(type(value) is list and len(value) == 2, "Field vector must have exactly two coefficients")
    return (rational(value[0]), rational(value[1]))


def encoded(value):
    return [str(a) for a in value]


def read_bytes(name, expected=None, profile_input=True):
    path = (WORK / name).resolve()
    require(path.is_relative_to(WORK), "Input path escaped the work directory")
    if name not in RAW:
        RAW[name] = path.read_bytes()
    digest = hashlib.sha256(RAW[name]).hexdigest()
    if expected is not None:
        require(digest == expected, "Input SHA-256 mismatch: " + name)
    if profile_input:
        PROFILE_INPUT_HASH[name] = digest
    return RAW[name], digest


def read_json(name, expected=None, profile_input=True):
    data, digest = read_bytes(name, expected, profile_input)
    if name not in PARSED:
        PARSED[name] = json.loads(data)
    return PARSED[name]


def by_source(rows):
    require(type(rows) is list, "Candidate collection must be a list")
    answer = {}
    for row in rows:
        sid = row["source_id"]
        require(type(sid) is int and sid not in answer, "Duplicate or malformed source identity")
        answer[sid] = row
    return answer


def convolve(left, right):
    result = [0] * (len(left) + len(right) - 1)
    for j, coefficient in enumerate(left):
        for k, other in enumerate(right):
            result[j + k] += coefficient * other
    return result


def polynomial_product(factors):
    result = [1]
    for factor in factors:
        result = convolve(result, factor)
    return result


def field_reduce(ascending, t, p):
    work = [Fraction(c) for c in ascending]
    work.extend([Fraction(0)] * max(0, 2 - len(work)))
    for j in range(len(work) - 1, 1, -1):
        work[j - 1] += t * work[j]
        work[j - 2] -= p * work[j]
    return (work[0], work[1])


def field_product(left, right, t, p):
    a, b = left
    c, d = right
    return (a * c - p * b * d, a * d + b * c + t * b * d)


def field_quotient(numerator, denominator, t, p):
    a, b = numerator
    c, d = denominator
    determinant = c * (c + t * d) + p * d * d
    require(determinant != 0, "Zero field denominator")
    return (((c + t * d) * a + p * d * b) / determinant,
            (c * b - d * a) / determinant)


def field_trace(value, t):
    return 2 * value[0] + t * value[1]


def field_norm(value, t, p):
    a, b = value
    return a * a + t * a * b + p * b * b


def rebuild_polynomial_data(metadata):
    factors = metadata["factor"]
    require(type(factors) is list and factors, "Missing factor metadata")
    polynomials = [[5, 1]]
    multiplicities = [41]
    seen = set()
    for factor in factors:
        descending = factor["polynomial_descending"]
        require(type(descending) is list and all(type(c) is int for c in descending), "Factor coefficient type")
        require(descending[0] == 1 and len(descending) == factor["degree"] + 1, "Monic factor degree")
        require(type(factor["multiplicity"]) is int and factor["multiplicity"] > 0, "Factor multiplicity")
        require(factor["simple"] is (factor["multiplicity"] == 1), "Simple-factor flag disagrees with multiplicity")
        key = tuple(descending)
        require(key not in seen and key != (1, 5), "Repeated metadata factor")
        seen.add(key)
        polynomials.append(descending[::-1])
        multiplicities.append(factor["multiplicity"])
    m = polynomial_product(polynomials)
    degree = len(m) - 1
    require(m[::-1] == metadata["minimal_polynomial_descending"], "Entire minimal polynomial")
    require(degree == metadata["distinct_eigenvalue_count"], "Minimal polynomial degree")
    require(sum(k * (len(f) - 1) for f, k in zip(polynomials, multiplicities)) == 59, "Characteristic multiplicity sum")
    ordinary_x_target = [0] * degree
    for j, (factor, multiplicity) in enumerate(zip(polynomials, multiplicities)):
        derivative = [k * factor[k] for k in range(1, len(factor))]
        cofactor = polynomial_product(polynomials[:j] + polynomials[j + 1:])
        for k, coefficient in enumerate(convolve(derivative, cofactor)):
            ordinary_x_target[k] += multiplicity * coefficient
    target_ascending = [Fraction(0)] * degree
    for power, coefficient in enumerate(ordinary_x_target):
        for k in range(power + 1):
            target_ascending[k] += Fraction(coefficient * comb(power, k) * 11 ** (power - k) * 2 ** k,
                                             2 ** (degree - 1))
    derivative = [j * m[j] for j in range(1, len(m))]
    return m, ordinary_x_target, target_ascending[::-1], derivative


def rebuild_deletion(descending):
    degree = len(descending) - 1
    ascending = [0] * (degree + 1)
    for j, coefficient in enumerate(descending):
        power = degree - j
        for k in range(power + 1):
            ascending[k] += coefficient * 2 ** j * comb(power, k) * (-11) ** (power - k)
    return ascending


def verify_rational_square(certificate, expected):
    require(rational(certificate["value"]) == expected, "Rational-square argument mismatch")
    n, d = expected.numerator, expected.denominator
    lower_n = certificate["numerator_floor_sqrt"]
    lower_d = certificate["denominator_floor_sqrt"]
    require(type(lower_d) is int and lower_d >= 1, "Denominator interval witness type")
    require(lower_d * lower_d <= d < (lower_d + 1) * (lower_d + 1), "Denominator square-root interval")
    if n < 0:
        require(lower_n is None, "Negative rational numerator must have no square-root witness")
        square = False
    else:
        require(type(lower_n) is int and lower_n >= 0, "Numerator interval witness type")
        require(lower_n * lower_n <= n < (lower_n + 1) * (lower_n + 1), "Numerator square-root interval")
        square = lower_n * lower_n == n and lower_d * lower_d == d
    require(certificate["is_square"] is square, "Rational-square verdict disagrees with interval witness")
    if square:
        root = rational(certificate["nonnegative_root"])
        require(root >= 0 and root * root == expected, "Rational-square positive root")
        require(root == Fraction(lower_n, lower_d), "Rational-square root and floor witnesses disagree")
        return root
    require(certificate["nonnegative_root"] is None, "Nonsquare rational unexpectedly has a root")
    return None


def verify_field_decision(certificate, expected, t, p):
    require(pair(certificate["ratio_ascending"]) == expected, "Field comparison ratio")
    discriminant = t * t - 4 * p
    require(discriminant > 0 and certificate["discriminant"] == discriminant, "Field discriminant")
    u, v = expected
    A, B = u + Fraction(t, 2) * v, v / 2
    require((rational(certificate["A"]), rational(certificate["B"])) == (A, B), "Radical-basis conversion")
    constructed = None
    if B == 0:
        require(certificate["case"] == "rational", "Rational field-certificate branch")
        tests = certificate["rational_case_test"]
        require(type(tests) is list and len(tests) == 2, "Both rational-element cases are required")
        first = verify_rational_square(tests[0], A)
        second = verify_rational_square(tests[1], A / discriminant)
        if first is not None:
            constructed = (first, Fraction(0))
        elif second is not None:
            constructed = (-t * second, 2 * second)
    else:
        require(certificate["case"] == "nonrational", "Nonrational field-certificate branch")
        norm = A * A - discriminant * B * B
        require(norm != 0, "Nonzero element in the supplied quadratic field has zero norm")
        eta = verify_rational_square(certificate["norm_square_test"], norm)
        tests = certificate["half_sum_test"]
        require(type(tests) is list, "Signed norm-root tests must be a list")
        if eta is None:
            require(not tests, "Norm obstruction must not claim signed norm-root tests")
        else:
            require(eta > 0 and len(tests) in (1, 2), "Positive norm root and signed test coverage")
            for position, signed in enumerate((eta, -eta)):
                require(position < len(tests), "Missing second signed norm-root failure")
                branch = tests[position]
                require(rational(branch["signed_norm_root"]) == signed, "Signed norm-root order")
                alpha = verify_rational_square(branch["test"], (A + signed) / 2)
                if alpha is not None:
                    require(alpha != 0, "Zero half-sum is impossible when B is nonzero")
                    gamma = B / (2 * alpha)
                    constructed = (alpha - t * gamma, 2 * gamma)
                    require(len(tests) == position + 1, "Comparison transcript must stop at its first positive sign")
                    break
            if constructed is None:
                require(len(tests) == 2, "Negative verdict needs both signed norm-root failures")
    square = constructed is not None
    require(certificate["is_square_in_field"] is square, "Field-square verdict disagrees with exhaustive certificate")
    if square:
        root = pair(certificate["root_ascending"])
        require(root == constructed, "Saved root does not match the certified deterministic construction")
        require(field_product(root, root, t, p) == expected, "Direct field-square identity")
        return root
    require(certificate["root_ascending"] is None, "Negative field verdict unexpectedly has a root")
    return None


def audit_factor_partition(saved, position, factor, allowed, deletion_polynomials, m, derivative, x_target):
    t, p = factor["t"], factor["p"]
    require(saved["factor_position"] == position, "Factor position")
    require(saved["factor_polynomial_descending"] == factor["polynomial_descending"], "Factor polynomial identity")
    derivative_value = field_reduce(derivative, t, p)
    require(derivative_value != (0, 0), "Minimal derivative vanishes at a selected simple factor")
    require(field_reduce(m, t, p) == (0, 0), "Selected quadratic does not divide the minimal polynomial")
    require(field_reduce(x_target, t, p) == derivative_value, "Full ordinary target residue is not the simple-factor derivative")
    require(pair(saved["minimal_derivative_mod_factor_ascending"]) == derivative_value, "Stored derivative residue")
    values = {i: field_reduce(deletion_polynomials[i], t, p) for i in allowed}
    require(saved["h_mod_factor_ascending"] == {str(i): encoded(values[i]) for i in allowed}, "Deletion residue reconstruction")
    zero = [i for i in allowed if values[i] == (0, 0)]
    positive = [i for i in allowed if values[i] != (0, 0)]
    require(positive, "Inherited branch has no nonzero type for a simple factor")
    require(saved["zero_deletion_index"] == zero and saved["positive_deletion_index"] == positive, "Zero and nonzero type partition")
    weights = {i: field_quotient(values[i], derivative_value, t, p) for i in allowed}
    require(saved["projection_weight_ascending"] == {str(i): encoded(weights[i]) for i in allowed}, "All saved projection weights")
    require(saved["projection_weights_positive_at_both_embeddings_verified"] is True, "Total positivity declaration")
    for i in allowed:
        weight = weights[i]
        require((weight == (0, 0)) == (i in zero), "Zero projection-weight equivalence")
        if i not in zero:
            require(field_trace(weight, t) > 0 and field_norm(weight, t, p) > 0, "Projection weight is not positive at both real embeddings")
    expected_groups = []
    comparisons = saved["comparison"]
    cursor = 0
    for i in positive:
        destination = None
        for class_index, group in enumerate(expected_groups):
            reference = group["representative_deletion_index"]
            require(cursor < len(comparisons), "Missing greedy field comparison")
            comparison = comparisons[cursor]
            require(comparison["deletion_index"] == i, "Greedy comparison type order")
            require(comparison["representative_deletion_index"] == reference, "Greedy comparison reference order")
            require(comparison["compared_class_index"] == class_index, "Greedy comparison class order")
            quotient = field_quotient(values[i], values[reference], t, p)
            root = verify_field_decision(comparison, quotient, t, p)
            current = cursor
            cursor += 1
            if root is not None:
                require(field_product(values[reference], field_product(root, root, t, p), t, p) == values[i], "Reference-bound positive identity")
                destination = class_index
                group["beta_ascending"][str(i)] = encoded(root)
                group["positive_comparison_index"][str(i)] = current
                break
        if destination is None:
            destination = len(expected_groups)
            expected_groups.append({
                "class_index": destination,
                "representative_deletion_index": i,
                "positive_deletion_index": [],
                "beta_ascending": {str(i): ["1", "0"]},
                "positive_comparison_index": {},
            })
        expected_groups[destination]["positive_deletion_index"].append(i)
    require(cursor == len(comparisons), "Unused or duplicate greedy comparison")
    for group in expected_groups:
        reference = group["representative_deletion_index"]
        group["allowed_deletion_index"] = sorted(zero + group["positive_deletion_index"])
        group["reference_trace_weight_ascending"] = encoded(field_quotient(values[reference], derivative_value, t, p))
        for i in zero:
            group["beta_ascending"][str(i)] = ["0", "0"]
    require(saved["class"] == expected_groups, "Certified greedy field partition or root binding mismatch")
    return {"factor": factor, "values": values, "derivative": derivative_value,
            "zero": zero, "positive": positive, "groups": expected_groups}


def audit_profile(profile):
    require(profile["complete"] is True and profile["assessment_complete"] is True and profile["failure"] is None, "Producer profile is incomplete")
    require(profile["active_source_id"] is None and profile["pending_source_id"] == [], "Producer has pending work")
    require(profile["selected_source_id"] == SELECTED and profile["completed_source_id"] == SELECTED, "Four-parent source coverage")
    require(profile["independent_audit_complete"] is False, "Producer incorrectly claims independent audit")
    for key in ("integer_or_polynomial_factorization_run", "linear_programs_run", "parent_exclusions_decided",
                "uses_parent_union_as_feasibility_domain", "combines_alternative_branches", "class_or_leaf_count_truncation_used", "incomplete_parent_discarded", "partial_checkpoint_written"):
        require(profile[key] is False, "Unexpected producer scope flag: " + key)
    require(profile["new_square_decisions_run"] is True, "Expected certificate-producing classification")
    require(profile["counts_cover_completed_parents_only"] is False, "Complete classification cannot be a partial checkpoint")
    require(profile["budget_whole_process_cpu_seconds"] == 12 and profile["working_cpu_deadline_seconds_including_import"] == 9.0, "Classification whole-process budget")
    require(0 <= profile["elapsed_cpu_seconds_including_import_before_output"] < 12, "Classification elapsed CPU record")
    scope = read_json(SCOPE_NAME, SCOPE_SHA256)
    read_bytes("spectral_quadratic_field_tail_scope.py", SCOPE_PRODUCER_SHA256)
    require(scope["scope_complete"] is True and scope["producer_sha256"] == SCOPE_PRODUCER_SHA256, "Frozen static scope")
    require(profile["scope_file"] == SCOPE_NAME and profile["scope_sha256"] == SCOPE_SHA256, "Classification static-scope binding")
    require(scope["selected_source_id"] == SELECTED and scope["input_sha256"] == FIXED_INPUT, "Exact static scope and hash manifest")
    require(scope["frozen_b23_artifact_sha256"] == FROZEN_B23 and len(FROZEN_B23) == 20, "Exact twenty-artifact B23 freeze")
    require(scope["frozen_b24_artifact_sha256"] == FROZEN_B24 and len(FROZEN_B24) == 18, "Exact eighteen-artifact B24 freeze")
    require(scope["selected_disjoint_from_preceding_completed_and_excluded_verified"] is True and scope["selected_disjoint_from_source_120_verified"] is True, "Static disjointness declaration")
    for name, digest in FIXED_INPUT.items():
        read_bytes(name, digest)
    b22_names = {name for name in FIXED_INPUT if name.startswith("spectral_exclusion_summary_quadratic")}
    require(len(b22_names) == 6, "Exact B22 six-file freeze")
    baseline = read_json("spectral_exclusion_summary_quadratic.json")
    baseline_audit = read_json("spectral_exclusion_summary_quadratic_audit.json")
    factor_profile = read_json("spectral_resultant_squareclass_profile.json")
    factor_audit = read_json("spectral_resultant_squareclass_profile_audit.json")
    support = read_json("spectral_projection_support.json")
    support_audit = read_json("spectral_projection_support_audit.json")
    require(baseline["summary_complete"] is True and baseline["frozen_batch"] == "B22", "Final B22 baseline status")
    require(baseline["remaining_count"] == len(baseline["remaining_source_id"]) == len(set(baseline["remaining_source_id"])) == 50, "Final B22 remainder")
    require(baseline_audit["audit_complete"] is True and baseline_audit["freeze_recommended"] is True, "B22 audit completion")
    require(baseline_audit["remaining_source_id"] == baseline["remaining_source_id"] and baseline_audit["input_sha256"] == baseline["input_sha256"], "B22 audited remainder and input chain")
    for name, digest in baseline_audit["artifact_sha256"].items():
        require(name in b22_names and FIXED_INPUT[name] == digest, "B22 audited artifact identity")
    require(baseline_audit["audit_script_sha256"] == FIXED_INPUT["spectral_exclusion_summary_quadratic_audit.py"], "B22 auditor identity")
    require(factor_profile["factor_profile_complete"] is True and factor_audit["audit_complete"] is True, "Factor-profile audit completion")
    require(factor_audit["artifact_sha256"]["spectral_resultant_squareclass_profile.json"] == FIXED_INPUT["spectral_resultant_squareclass_profile.json"], "Factor-profile audit binding")
    require(support["complete"] is True and support_audit["audit_complete"] is True and support_audit["failure"] is None, "Support audit completion")
    require(support_audit["source_sha256"] == FIXED_INPUT["spectral_projection_support.json"] and support_audit["verified_input_sha256"] == support["input_sha256"], "Support audit binding")
    require(support_audit["branch_source_coverage_and_ordinary_index_binding_checked"] is True, "Inherited support coverage")
    for name in ("spectral_resultant_squareclass_profile.json", "spectral_resultant_squareclass_profile_audit.json", "spectral_projection_support.json", "spectral_projection_support_audit.json"):
        require(baseline["input_sha256"][name] == FIXED_INPUT[name], "B22 inherited metadata and support binding")
    metadata = by_source(factor_profile["candidate"])
    supported = by_source(support["candidate"])
    supported_audit = by_source(support_audit["candidate"])
    baseline_rows = by_source(baseline["candidate"])
    derived = []
    for sid in baseline["remaining_source_id"]:
        simple_degrees = [f["degree"] for f in metadata[sid]["factor"] if f["multiplicity"] == 1]
        has_integer, has_quadratic, has_high = 1 in simple_degrees, 2 in simple_degrees, any(d >= 3 for d in simple_degrees)
        require(metadata[sid]["has_simple_integer_root"] is has_integer and metadata[sid]["has_simple_quadratic_factor"] is has_quadratic and metadata[sid]["has_simple_factor_of_degree_at_least_three"] is has_high, "Derived simple-factor profile flags")
        if has_quadratic and has_integer and not has_high:
            derived.append(sid)
    expected_domain = [23, 29, 45, 56, 64, 75, 79, 80, 98, 99, 102, 106, 116, 128, 129, 189, 217, 231, 263, 281, 282, 296, 586, 673, 712, 778, 1024, 1042]
    require(derived == expected_domain and profile["full_r1_quadratic_domain_source_id"] == derived, "Complete inherited R1 quadratic domain")
    require(len(set(SELECTED)) == 4 and set(SELECTED) <= set(derived), "Authorized four-parent domain")
    old_completed, old_excluded = set(), set()
    for stem in ("spectral_quadratic_field_extension", "spectral_quadratic_field_extension_next", "spectral_quadratic_field_extension_tail"):
        audit = read_json(stem + "_audit.json")
        require(audit["audit_complete"] is True and audit["profile_audit_complete"] is True and audit["frame_audit_complete"] is True and audit["failure"] is None and audit["audit"] == "pass", "Frozen B23 independent audit completion")
        require(audit["source_sha256"] == FROZEN_B23[stem + "_frame.json"] and audit["profile_sha256"] == FROZEN_B23[stem + "_profile.json"], "B23 profile/frame binding")
        require(audit["auditor_sha256"] == FROZEN_B23[stem + "_audit.py"], "B23 auditor binding")
        require(old_completed.isdisjoint(audit["completed_source_id"]) and not audit["pending_source_id"], "B23 disjoint complete slice")
        old_completed.update(audit["completed_source_id"])
        old_excluded.update(audit["excluded_source_id"])
    require(sorted(old_completed) == B23_COMPLETED_SOURCE_ID == scope["frozen_b23_completed_source_id"], "Fifteen frozen B23 parents")
    require(sorted(old_excluded) == B23_EXCLUDED_SOURCE_ID == scope["frozen_b23_excluded_source_id"], "Thirteen frozen B23 cuts")
    accepted = read_json("spectral_quadratic_field_remaining_input.json")
    require(accepted["manifest_complete"] is True and accepted["independent_audit_complete"] is True and accepted["frozen_batch"] == "B24", "Accepted B24 manifest")
    require(FROZEN_B24 == {"spectral_quadratic_field_remaining_input.json": FIXED_INPUT["spectral_quadratic_field_remaining_input.json"], **accepted["frozen_new_artifact_sha256"]}, "B24 manifest and all seventeen frozen artifacts")
    require(accepted["frozen_b23_artifact_sha256"] == FROZEN_B23, "B24 inherited B23 freeze")
    previous = read_json("spectral_quadratic_field_remaining_profile.json")
    previous_frame = read_json("spectral_quadratic_field_remaining_frame.json")
    previous_audit = read_json("spectral_quadratic_field_remaining_audit.json")
    require(previous["complete"] is True and previous["assessment_complete"] is True and previous["failure"] is None and not previous["pending_source_id"], "Frozen B24 classification completion")
    require(previous_frame["complete"] is True and previous_frame["assessment_complete"] is True and previous_frame["failure"] is None and not previous_frame["pending_source_id"], "Frozen B24 frame completion")
    require(previous_audit["audit_complete"] is True and previous_audit["profile_audit_complete"] is True and previous_audit["frame_audit_complete"] is True and previous_audit["failure"] is None and previous_audit["audit"] == "pass", "Frozen B24 independent audit completion")
    require(previous["completed_source_id"] == previous_frame["completed_source_id"] == previous_audit["completed_source_id"] == B24_COMPLETED_SOURCE_ID, "Frozen B24 five-parent coverage")
    require(previous_audit["excluded_source_id"] == previous_frame["excluded_source_id"] == B24_EXCLUDED_SOURCE_ID, "Frozen B24 certified cuts")
    require(previous["producer_sha256"] == FROZEN_B24["spectral_quadratic_field_remaining_profile.py"] and previous_frame["producer_sha256"] == FROZEN_B24["spectral_quadratic_field_remaining_frame.py"] and previous_audit["auditor_sha256"] == FROZEN_B24["spectral_quadratic_field_remaining_audit.py"], "Frozen B24 producer and auditor identities")
    require(previous_audit["profile_sha256"] == FROZEN_B24["spectral_quadratic_field_remaining_profile.json"] and previous_audit["source_sha256"] == FROZEN_B24["spectral_quadratic_field_remaining_frame.json"], "Frozen B24 independently bound profile/frame")
    require(previous_audit["verified_profile_input_sha256"] == previous["input_sha256"] and previous_audit["verified_frame_input_sha256"] == previous_frame["input_sha256"], "Frozen B24 independently bound input chains")
    require(previous["preceding_completed_source_id"] == B23_COMPLETED_SOURCE_ID and old_completed.isdisjoint(B24_COMPLETED_SOURCE_ID), "B23 and B24 disjoint completed scopes")
    old_completed.update(B24_COMPLETED_SOURCE_ID)
    old_excluded.update(B24_EXCLUDED_SOURCE_ID)
    require(sorted(old_completed) == PRECEDING_COLLECTION_SOURCE_ID == scope["preceding_completed_source_id"] == previous["collection_completed_source_id"], "Twenty preceding completed parents")
    require(sorted(old_excluded) == PRECEDING_EXCLUDED_SOURCE_ID == scope["preceding_excluded_source_id"], "Fifteen preceding certified cuts")
    require(scope["frozen_b24_completed_source_id"] == B24_COMPLETED_SOURCE_ID and scope["frozen_b24_excluded_source_id"] == B24_EXCLUDED_SOURCE_ID, "Static B24 provenance")
    require(set(SELECTED).isdisjoint(old_completed | old_excluded | {120}), "Four fresh parents exclude all old parents, cuts and source 120")
    require(profile["preceding_completed_source_id"] == PRECEDING_COLLECTION_SOURCE_ID and profile["preceding_excluded_source_id"] == PRECEDING_EXCLUDED_SOURCE_ID and profile["preceding_profile_recomputed"] is False, "Frozen preceding collection inheritance")
    require(profile["frozen_b23_artifact_sha256"] == FROZEN_B23 and profile["frozen_b24_artifact_sha256"] == FROZEN_B24, "Classification complete preceding artifact manifests")
    require(profile["preceding_profile_file"] == "spectral_quadratic_field_remaining_profile.json" and profile["preceding_profile_sha256"] == FROZEN_B24["spectral_quadratic_field_remaining_profile.json"], "Classification preceding profile identity")
    require(previous["full_r1_quadratic_domain_source_id"] == derived, "Frozen preceding domain")
    require(set(SELECTED) <= set(previous["collection_pending_source_id"]), "Four sources were previously unclassified")
    collection = sorted(old_completed | set(SELECTED))
    pending = sorted(set(derived) - set(collection))
    require(len(collection) == 24 and pending == EXPECTED_PENDING, "Twenty-four completed and four pending classification parents")
    require(profile["collection_completed_source_id"] == collection and profile["collection_pending_source_id"] == pending and profile["collection_classification_complete"] is False, "Saved collection coverage")
    require(profile["out_of_pilot_domain_source_id"] == sorted(set(derived) - set(SELECTED)), "Untouched domain remainder")
    require(profile["producer_sha256"] == PROFILE_PRODUCER_SHA256, "Profile producer identity")
    read_bytes("spectral_quadratic_field_tail_profile.py", PROFILE_PRODUCER_SHA256, False)
    RESULT.update({"scope_file": SCOPE_NAME, "scope_sha256": SCOPE_SHA256, "frozen_b23_artifact_sha256": dict(FROZEN_B23),
                   "frozen_b24_artifact_sha256": dict(FROZEN_B24),
                   "preceding_completed_source_id": list(PRECEDING_COLLECTION_SOURCE_ID), "preceding_excluded_source_id": list(PRECEDING_EXCLUDED_SOURCE_ID),
                   "collection_completed_source_id": collection, "collection_pending_source_id": pending, "collection_classification_complete": False,
                   "full_r1_quadratic_domain_source_id": derived, "out_of_pilot_domain_source_id": sorted(set(derived) - set(SELECTED)),
                   "source_120_and_fifteen_preceding_cuts_disjoint_verified": True})
    saved_rows = profile["candidate"]
    require([r["source_id"] for r in saved_rows] == SELECTED, "Ordered candidate coverage")
    contexts = {}
    for row in saved_rows:
        sid = row["source_id"]
        RESULT["active_source_id"] = sid
        meta, sup = metadata[sid], supported[sid]
        require(row["complete"] is True and sup["complete"] is True, "Candidate completion")
        require(sup["parent_excluded"] is False and sup["ordinary_support_excluded"] is False, "Selected support parent already excluded")
        require(supported_audit[sid]["audit"] == "pass", "Selected support parent audit")
        ordinary_name, ordinary_digest = meta["ordinary_record_file"], meta["ordinary_record_sha256"]
        for owner in (row, sup, baseline_rows[sid]):
            require((owner["ordinary_record_file"], owner["ordinary_record_sha256"]) == (ordinary_name, ordinary_digest), "Ordinary record identity")
        require(baseline["input_sha256"][ordinary_name] == support["input_sha256"][ordinary_name] == ordinary_digest, "Ordinary record inherited hash chain")
        ordinary = read_json(ordinary_name, ordinary_digest)
        require(ordinary["complete"] is True, "Ordinary record completion")
        deck = ordinary["deck"]
        require(len(deck) == ordinary["deck_size"] == meta["deletion_deck_size"] == row["ordinary_deck_size"], "Complete ordinary deck size")
        m, x_target, target, derivative = rebuild_polynomial_data(meta)
        require(row["minimal_polynomial_descending"] == m[::-1], "Saved full minimal polynomial")
        require([rational(c) for c in ordinary["target"]] == target, "Rebuilt full ordinary target")
        require(row["rebuilt_full_target_descending"] == encoded(target), "Saved full ordinary target")
        degree = len(m) - 1
        require(ordinary["distinct_eigenvalue_count"] == degree, "Ordinary distinct-eigenvalue count")
        require(deck and degree >= 3, "Ordinary deck dimension")
        require(all(type(column) is list and len(column) == degree and all(type(c) is int for c in column) for column in deck), "Ordinary column length or coefficient type")
        require(all(column[:3] == deck[0][:3] for column in deck) and deck[0][0] == 1, "Universal ordinary rows")
        require(target[:3] == [59 * c for c in deck[0][:3]], "Universal ordinary target rows")
        require(row["first_three_ordinary_rows_universal_verified"] is True, "Universal-row flag")
        expected_factors = []
        for index, factor in enumerate(meta["factor"]):
            if factor["multiplicity"] == 1 and factor["degree"] == 2:
                t, p = -factor["polynomial_descending"][1], factor["polynomial_descending"][2]
                require(t * t - 4 * p > 0, "Selected quadratic is not real")
                expected_factors.append({"factor_index_in_metadata": index, **factor,
                                         "t": t, "p": p, "discriminant": t * t - 4 * p})
        require(row["quadratic_factor"] == expected_factors and expected_factors, "All selected quadratic factor identities")
        require(sup["case"][0]["family"] == "ordinary", "Support ordinary case position")
        require(sup["case"][0]["allowed_deletion_index"] == list(range(len(deck))), "Support ordinary full-deck domain")
        require(len(sup["case"]) - 1 == sup["projection_branch_count"], "Support projection case coverage")
        require(supported_audit[sid]["projection_branch_count"] == sup["projection_branch_count"], "Audited support branch count")
        rejected, branch_context, seen_identity = [], [], set()
        for case_index, case in enumerate(sup["case"][1:], 1):
            RESULT["active_support_case_index"] = case_index
            require(case["family"] == "rank_one", "Unexpected projection family")
            identity_key = (case["family"], case["source_file"], case["joint_class_index"])
            require(identity_key not in seen_identity, "Duplicated original R1 alternative")
            seen_identity.add(identity_key)
            identity = {"support_case_index": case_index, "family": case["family"],
                        "source_file": case["source_file"],
                        "projection_joint_class_index": case["joint_class_index"]}
            if case["excluded"]:
                rejected.append(identity)
                continue
            compact_index = len(branch_context)
            require(compact_index < len(row["branch"]), "Missing retained support branch")
            saved = row["branch"][compact_index]
            require(saved["inherited_branch_index"] == compact_index, "Compact inherited branch index")
            for key, value in identity.items():
                require(saved[key] == value, "Original support branch identity: " + key)
            source_name = case["source_file"]
            source_digest = support["input_sha256"][source_name]
            require(baseline["input_sha256"][source_name] == source_digest == saved["source_sha256"], "Projection source inherited hash chain")
            wrapper = read_json(source_name, source_digest)
            if type(wrapper["candidate"]) is list:
                old = by_source(wrapper["candidate"])[sid]
            else:
                require(wrapper["complete"] is True and wrapper["source_id"] == sid, "R1 wrapper identity")
                old = wrapper["candidate"]
            require(old["excluded"] is False and old["source_id"] == sid, "R1 candidate identity")
            require(old["minimal_polynomial_descending"] == m[::-1], "Inherited R1 full minimal polynomial")
            require((old["record_file"], old["record_sha256"]) == (ordinary_name, ordinary_digest), "R1 ordinary binding")
            previous = read_json(old["record_file"], old["record_sha256"])
            require(previous["complete"] is True and previous["target"] == ordinary["target"] and len(previous["deck"]) == len(deck), "Old R1 ordinary target and deck order binding")
            original_index = case["joint_class_index"]
            require(type(original_index) is int and 0 <= original_index < len(old["joint_class"]), "Original projection joint index")
            old_joint = old["joint_class"][original_index]
            allowed = case["allowed_deletion_index"]
            require(allowed and allowed == sorted(set(allowed)) and all(type(i) is int and 0 <= i < len(deck) for i in allowed), "Inherited allowed indices")
            require(saved["allowed_deletion_index"] == allowed == old_joint["allowed_deletion_index"], "Projection/support/pilot branch domain")
            require(old_joint["configuration"]["status"] == "rationally feasible", "Inherited projection feasibility status")
            require(saved["inherited_configuration"] == old_joint["configuration"], "Inherited configuration identity")
            require(saved["ordinary_path_sha_and_ordered_columns_verified"] is True, "Ordered ordinary column declaration")
            require(all(previous["deck"][i] == deck[i] for i in allowed), "Every inherited ordered ordinary column")
            require(len(saved["factor_partition"]) == len(expected_factors), "All quadratic factors in every R1 alternative")
            deletion_polynomials = {i: rebuild_deletion(deck[i]) for i in allowed}
            parts = [audit_factor_partition(saved["factor_partition"][position], position, factor,
                       allowed, deletion_polynomials, m, derivative, x_target)
                     for position, factor in enumerate(expected_factors)]
            retained_joint, omitted_joint = [], []
            for signature in product(*(range(len(part["groups"])) for part in parts)):
                subset = set(allowed)
                for part, choice in zip(parts, signature):
                    subset.intersection_update(part["groups"][choice]["allowed_deletion_index"])
                allowed_joint = sorted(subset)
                missing = [j for j, part in enumerate(parts) if not subset.intersection(part["positive"])]
                leaf = {"field_class_index_by_factor": list(signature), "allowed_deletion_index": allowed_joint}
                if missing:
                    leaf["all_zero_factor_position"] = missing
                    leaf["reason"] = "The full ordinary target reduces to nonzero m-prime modulo each selected simple factor"
                    omitted_joint.append(leaf)
                else:
                    retained_joint.append(leaf)
            require(saved["joint_class"] == retained_joint, "Complete ordered Cartesian intersections")
            require(saved["omitted_joint_class"] == omitted_joint, "Complete all-zero Cartesian omission certificate")
            branch_context.append({"saved": saved, "parts": parts})
        require(len(branch_context) == len(row["branch"]) and branch_context, "Retained branch coverage")
        require(row["support_rejected_branch"] == rejected, "Inherited rejected support branch coverage")
        require(len(branch_context) + len(rejected) == sup["projection_branch_count"], "Every original projection case is covered")
        union = sorted({i for branch in row["branch"] for i in branch["allowed_deletion_index"]})
        require(row["inherited_union_deletion_index"] == union, "Diagnostic parent union")
        contexts[sid] = {"row": row, "ordinary": ordinary, "metadata": meta, "m": m,
                         "target": target, "x_target": x_target, "derivative": derivative, "branches": branch_context}
        RESULT["candidate"].append({"source_id": sid, "profile_audit": "pass",
                                    "quadratic_factor_count": len(expected_factors),
                                    "inherited_branch_count": len(branch_context),
                                    "support_rejected_branch_count": len(rejected),
                                    "joint_leaf_count_before_lp": sum(len(branch["saved"]["joint_class"]) for branch in branch_context)})
    branches = [branch for row in saved_rows for branch in row["branch"]]
    parts = [part for branch in branches for part in branch["factor_partition"]]
    comparisons = [comparison for part in parts for comparison in part["comparison"]]
    statistics = {
        "completed_parent_count": len(saved_rows),
        "completed_quadratic_factor_count": sum(len(row["quadratic_factor"]) for row in saved_rows),
        "inherited_branch_count": len(branches),
        "support_rejected_branch_count": sum(len(row["support_rejected_branch"]) for row in saved_rows),
        "inherited_union_type_count": sum(len(row["inherited_union_deletion_index"]) for row in saved_rows),
        "inherited_branch_weighted_type_count": sum(len(branch["allowed_deletion_index"]) for branch in branches),
        "factor_and_branch_weighted_type_count": sum(len(part["zero_deletion_index"]) + len(part["positive_deletion_index"]) for part in parts),
        "field_class_count": sum(len(part["class"]) for part in parts),
        "joint_leaf_count_before_lp": sum(len(branch["joint_class"]) for branch in branches),
        "omitted_all_zero_joint_leaf_count": sum(len(branch["omitted_joint_class"]) for branch in branches),
        "joint_leaf_weighted_type_count_before_lp": sum(len(leaf["allowed_deletion_index"]) for branch in branches for leaf in branch["joint_class"]),
        "square_comparison_count": len(comparisons),
        "positive_square_certificate_count": sum(comparison["is_square_in_field"] for comparison in comparisons),
        "negative_square_certificate_count": sum(not comparison["is_square_in_field"] for comparison in comparisons),
        "zero_factor_type_count": sum(len(part["zero_deletion_index"]) for part in parts),
        "completed_cartesian_signature_count": sum(len(branch["joint_class"]) + len(branch["omitted_joint_class"]) for branch in branches),
        "completed_cartesian_allowed_index_entry_count": sum(len(leaf["allowed_deletion_index"]) for branch in branches for leaf in branch["joint_class"] + branch["omitted_joint_class"]),
    }
    require(statistics["completed_parent_count"] == 4 and statistics["completed_quadratic_factor_count"] == 5, "Authorized four-parent/five-factor coverage")
    require((statistics["inherited_branch_count"], statistics["inherited_union_type_count"], statistics["inherited_branch_weighted_type_count"]) == (13, 1093, 1354), "Authorized inherited alternative coverage")
    require((statistics["square_comparison_count"], statistics["positive_square_certificate_count"], statistics["negative_square_certificate_count"], statistics["field_class_count"], statistics["joint_leaf_count_before_lp"]) == (62909, 439, 62470, 1103, 1121), "Complete saved comparison and class coverage")
    require(statistics["zero_factor_type_count"] == 2 and statistics["joint_leaf_weighted_type_count_before_lp"] == 1355, "Expanded authorized scope includes every zero wildcard column use")
    require(statistics["support_rejected_branch_count"] == 1 and statistics["factor_and_branch_weighted_type_count"] == 1544 and statistics["omitted_all_zero_joint_leaf_count"] == 5636, "Expanded branch, factor and omitted-leaf coverage")
    last = contexts[282]["row"]["branch"]
    require(len(last) == 1 and [len(p["class"]) for p in last[0]["factor_partition"]] == [88, 66], "Source 282 complete factor class counts")
    require(len(last[0]["joint_class"]) == 172 and len(last[0]["omitted_joint_class"]) == 5636, "Source 282 all 5808 Cartesian signatures")
    require([part["zero_deletion_index"] for part in last[0]["factor_partition"]] == [[0, 4], []], "Source 282 exact factor-specific zero indices")
    require(statistics["completed_cartesian_signature_count"] == 6757 and statistics["completed_cartesian_allowed_index_entry_count"] == 1528, "Complete serialized Cartesian coverage")
    scope_rows = by_source(scope["candidate"])
    for row in saved_rows:
        before = scope_rows[row["source_id"]]
        require(len(row["quadratic_factor"]) == len(before["quadratic_factor"]), "Static scope complete factor coverage")
        for factor, inventory in zip(row["quadratic_factor"], before["quadratic_factor"]):
            require(all(factor[key] == value for key, value in inventory.items() if key != "factor_index_in_support"), "Static scope exact factor metadata identity")
            matching_support = [index for index, support_factor in enumerate(supported[row["source_id"]]["factor"])
                                if support_factor["factor_x_descending"] == factor["polynomial_descending"]]
            require(matching_support == [inventory["factor_index_in_support"]], "Support factor index matched by polynomial identity")
        require(row["inherited_union_deletion_index"] == before["inherited_union_deletion_index"], "Static scope type union")
        require(len(row["branch"]) == len(before["branch"]), "Static scope branch coverage")
        for branch, frozen_branch in zip(row["branch"], before["branch"]):
            for key in ("inherited_branch_index", "support_case_index", "family", "source_file", "source_sha256", "projection_joint_class_index", "allowed_deletion_index"):
                require(branch[key] == frozen_branch[key], "Static scope exact branch identity")
            require(sum(len(p["comparison"]) for p in branch["factor_partition"]) <= frozen_branch["all_pair_comparison_bound"], "Static all-pair comparison bound")
            require(len(branch["factor_partition"]) == len(frozen_branch["factor_support_inventory"]), "Static support inventory factor coverage")
            for position, (part, inventory) in enumerate(zip(branch["factor_partition"], frozen_branch["factor_support_inventory"])):
                require(inventory["factor_position"] == position and part["factor_polynomial_descending"] == inventory["factor_polynomial_descending"], "Static support inventory factor order")
                support_factor = supported[row["source_id"]]["factor"][inventory["factor_index_in_support"]]
                require(support_factor["factor_x_descending"] == part["factor_polynomial_descending"] and support_factor["multiplicity"] == 1, "Static support inventory polynomial and multiplicity")
                require(len(part["positive_deletion_index"]) == inventory["positive_type_count"] and len(part["zero_deletion_index"]) == inventory["zero_type_count"], "Reconstructed nonzero and zero type counts match static support")
            require(sum(len(p["comparison"]) for p in branch["factor_partition"]) <= frozen_branch["nonzero_comparison_bound"], "Static nonzero comparison bound")
            require(len(branch["joint_class"]) <= frozen_branch["live_joint_leaf_bound"] and len(branch["omitted_joint_class"]) <= frozen_branch["omitted_joint_leaf_bound"], "Static live and omitted signature bounds")
            require(len(branch["joint_class"]) + len(branch["omitted_joint_class"]) <= frozen_branch["cartesian_signature_bound"], "Static complete Cartesian signature bound")
            require(sum(len(leaf["allowed_deletion_index"]) for leaf in branch["joint_class"] + branch["omitted_joint_class"]) <= frozen_branch["joint_leaf_weighted_type_bound"], "Static full Cartesian allowed-index bound")
    require(profile["all_pair_comparison_bound"] == scope["all_pair_comparison_bound"] == 106495, "Full comparison bound")
    for key, expected in (("cartesian_signature_bound", 36884), ("live_joint_leaf_bound", 1352), ("cartesian_allowed_index_entry_bound", 1728)):
        require(profile[key] == scope[key] == expected, "Complete stored scope bound: " + key)
    for key, expected in statistics.items():
        require(profile[key] == expected, "Profile total mismatch: " + key)
    require(profile["input_sha256"] == PROFILE_INPUT_HASH, "Complete consumed-input hash coverage")
    RESULT["verified_profile_input_sha256"] = dict(PROFILE_INPUT_HASH)
    RESULT["profile_statistic"] = statistics
    RESULT["profile_audit_complete"] = True
    RESULT["active_source_id"] = None
    RESULT["active_support_case_index"] = None
    return contexts


def verify_configuration(configuration, allowed, columns, target):
    require(len(allowed) == len(columns), "Configuration column domain length")
    require(all(len(column) == len(target) for column in columns), "Full configuration row dimension")
    if configuration["status"] == "rationally feasible":
        witness = configuration["witness"]
        require(type(witness) is list and witness, "Missing rational witness")
        counts = {}
        for entry in witness:
            require(type(entry) is list and len(entry) == 2, "Rational witness entry shape")
            index, count_record = entry
            require(type(index) is int and index in allowed and index not in counts, "Witness original deletion index")
            count = rational(count_record)
            require(count > 0, "Listed witness counts must be positive")
            counts[index] = count
        require(sum(counts.values(), Fraction(0)) == 59, "Rational witness total count")
        lookup = dict(zip(allowed, columns))
        for j, expected in enumerate(target):
            value = sum((count * lookup[index][j] for index, count in counts.items()), Fraction(0))
            require(value == expected, "Rational witness full ordinary/frame equation")
        return {"feasible": True, "fractional": any(value.denominator != 1 for value in counts.values()),
                "counts": counts}
    require(configuration["status"] == "infeasible", "Unknown configuration status")
    certificate = configuration["certificate"]
    require(type(certificate) is list and len(certificate) == len(target), "Full Farkas certificate dimension")
    dual = [rational(coefficient) for coefficient in certificate]
    evaluations = [sum((coefficient * value for coefficient, value in zip(dual, column)), Fraction(0))
                   for column in columns]
    require(all(value >= 0 for value in evaluations), "Farkas certificate has a negative permitted-column value")
    margin = sum((coefficient * value for coefficient, value in zip(dual, target)), Fraction(0))
    require(margin < 0 and margin == rational(configuration["margin"]), "Farkas target margin")
    return {"feasible": False, "fractional": False, "counts": None}


def full_frame_target(group, factor):
    weight = pair(group["reference_trace_weight_ascending"])
    t, p = factor["t"], factor["p"]
    tau0 = field_trace(weight, t)
    tau1 = field_trace(field_product(weight, (Fraction(0), Fraction(1)), t, p), t)
    tau2 = t * tau1 - p * tau0
    determinant = tau0 * tau2 - tau1 * tau1
    require(tau0 > 0 and determinant > 0, "Trace-frame positive definiteness")
    require(determinant == factor["discriminant"] * field_norm(weight, t, p), "Trace-frame determinant identity")
    return (tau2 / determinant, -tau1 / determinant, tau0 / determinant)


def audit_frame(frame, contexts):
    require(frame["complete"] is True and frame["assessment_complete"] is True and frame["failure"] is None, "Frame producer is incomplete")
    require(frame["active_source_id"] is None and frame["active_leaf_identity"] is None, "Frame producer has active work")
    require(frame["pending_source_id"] == [] and frame["completed_source_id"] == SELECTED, "Completed frame source coverage")
    require(frame["selected_source_id"] == SELECTED, "Frame selected source coverage")
    require(frame["preceding_profile_recomputed"] is False, "Frame must not replay the preceding profile")
    require(frame["classification_collection_completed_source_id"] == RESULT["collection_completed_source_id"], "Frame inherited classification coverage")
    require(frame["classification_collection_pending_source_id"] == RESULT["collection_pending_source_id"], "Frame inherited classification remainder")
    require(frame["independent_audit_complete"] is False, "Frame producer incorrectly claims independent audit")
    for key in ("new_square_decisions_run", "integer_or_polynomial_factorization_run",
                "uses_parent_union_as_feasibility_domain", "combines_alternative_branches",
                "class_or_leaf_count_truncation_used", "incomplete_parent_discarded"):
        require(frame[key] is False, "Unexpected frame scope flag: " + key)
    require(frame["ordinary_rows_omitted_by_solver_only_after_redundancy_verification"] == [1, 2], "Solver omitted-row declaration")
    require(frame["full_certificate_verification_includes_omitted_rows"] is True, "Full certificate row declaration")
    require(frame["budget_whole_process_cpu_seconds"] == 5.0 and frame["working_cpu_deadline_seconds_including_import"] == 4.0, "Frame producer CPU budget")
    require(frame["full_cartesian_signature_and_all_zero_omission_verification"] is True, "Frame complete Cartesian declaration")
    require(0 <= frame["elapsed_cpu_seconds_including_import_before_output"] < 5.0, "Frame producer elapsed CPU record")
    require(frame["producer_sha256"] == FRAME_PRODUCER_SHA256, "Frame producer identity")
    read_bytes("spectral_quadratic_field_tail_frame.py", FRAME_PRODUCER_SHA256, False)
    expected_input = dict(PROFILE_INPUT_HASH)
    expected_input.update({PROFILE_NAME: PROFILE_SHA256,
                           "spectral_quadratic_field_tail_profile.py": PROFILE_PRODUCER_SHA256,
                           "spectral_quadratic_field.py": HELPER_SHA256,
                           "upper_spectrum.py": SOLVER_SOURCE_SHA256})
    require(frame["input_sha256"] == expected_input, "Frame complete consumed-input manifest")
    for name, digest in expected_input.items():
        read_bytes(name, digest, False)
    RESULT["verified_frame_input_sha256"] = expected_input
    require([row["source_id"] for row in frame["candidate"]] == SELECTED, "Ordered frame candidate coverage")
    completed_leaves = 0
    allowed_column_count = 0
    norm_row_count = 0
    rational_witness_count = 0
    fractional_witness_count = 0
    farkas_count = 0
    shortcut_count = 0
    phase_one_count = 0
    retained_leaf_type_count = 0
    full_matrix_witness_check_count = 0
    omitted_leaf_count = 0
    excluded_sources, retained_sources = [], []
    retained_union_type_count = 0
    for position, parent in enumerate(frame["candidate"]):
        sid = parent["source_id"]
        RESULT["active_source_id"] = sid
        context = contexts[sid]
        profile_row = context["row"]
        ordinary_target = context["target"]
        deck = context["ordinary"]["deck"]
        require(parent["complete"] is True, "Frame parent completion")
        for key in ("ordinary_record_file", "ordinary_record_sha256", "minimal_polynomial_descending",
                    "quadratic_factor", "inherited_union_deletion_index"):
            require(parent[key] == profile_row[key], "Frame parent bound identity: " + key)
        require(parent["rebuilt_full_ordinary_target_descending"] == encoded(ordinary_target), "Frame ordinary target reconstruction")
        require(parent["first_three_ordinary_rows_universal_verified"] is True, "Frame universal ordinary-row flag")
        target_obstruction = []
        for factor_position, factor in enumerate(profile_row["quadratic_factor"]):
            t, p = factor["t"], factor["p"]
            target_residue = field_reduce(context["x_target"], t, p)
            derivative_residue = field_reduce(context["derivative"], t, p)
            require(target_residue == derivative_residue and derivative_residue != (0, 0), "Independent all-zero omission target obstruction")
            target_obstruction.append({"factor_position": factor_position,
                                       "factor_polynomial_descending": factor["polynomial_descending"],
                                       "target_h_mod_factor_ascending": encoded(target_residue),
                                       "minimal_derivative_mod_factor_ascending": encoded(derivative_residue),
                                       "target_equals_nonzero_minimal_derivative_verified": True})
        require(parent["ordinary_target_mod_quadratic_factor_obstruction"] == target_obstruction, "Frame saved all-zero omission target identities")
        require(len(parent["branch"]) == len(context["branches"]) and parent["branch"], "Frame inherited branch coverage")
        parent_excluded = True
        retained_union = set()
        parent_leaf_count = 0
        verified_leaf_identity = []
        verified_inherited_branch = []
        for branch, branch_context in zip(parent["branch"], context["branches"]):
            inherited = branch_context["saved"]
            parts = branch_context["parts"]
            RESULT["active_support_case_index"] = inherited["support_case_index"]
            identity = {key: inherited[key] for key in ("inherited_branch_index", "support_case_index", "family",
                                                        "source_file", "source_sha256", "projection_joint_class_index")}
            require(branch["inherited_projection_identity"] == identity, "Frame full inherited projection identity")
            require(branch["before_field_allowed_deletion_index"] == inherited["allowed_deletion_index"], "Frame inherited allowed domain")
            require(branch["omitted_all_zero_joint_class"] == inherited["omitted_joint_class"], "Frame inherited all-zero omission coverage")
            for omitted in branch["omitted_all_zero_joint_class"]:
                for factor_position in omitted["all_zero_factor_position"]:
                    part = parts[factor_position]
                    require(all(part["values"][i] == (0, 0) for i in omitted["allowed_deletion_index"]), "Every omitted allowed type vanishes at the obstructing factor")
                    require(part["derivative"] != (0, 0), "Every omitted branch has a nonzero target residue")
                omitted_leaf_count += 1
            require(len(branch["leaf"]) == len(inherited["joint_class"]), "Frame Cartesian leaf coverage")
            require(branch["leaf"] or branch["omitted_all_zero_joint_class"], "Empty unaccounted inherited branch")
            branch_excluded = True
            for leaf_index, (leaf, frozen_leaf) in enumerate(zip(branch["leaf"], inherited["joint_class"])):
                require(leaf["joint_leaf_index"] == leaf_index, "Frame joint-leaf order")
                signature = frozen_leaf["field_class_index_by_factor"]
                allowed = frozen_leaf["allowed_deletion_index"]
                require(leaf["field_class_index_by_factor"] == signature, "Frame joint field-class identity")
                require(leaf["allowed_deletion_index"] == allowed and allowed, "Frame exact joint allowed domain")
                require(len(leaf["factor_frame"]) == len(parts) == len(signature), "Frame factor coverage")
                reconstructed_frames = []
                for factor_position, (part, class_index) in enumerate(zip(parts, signature)):
                    factor = part["factor"]
                    group = part["groups"][class_index]
                    reference = group["representative_deletion_index"]
                    require(reference in group["positive_deletion_index"], "Frame reference is not in its factor class")
                    require(set(allowed) <= set(group["allowed_deletion_index"]), "Joint domain is outside the certified factor class")
                    require(set(allowed).intersection(part["positive"]), "Joint leaf is all zero for a selected factor")
                    t, p = factor["t"], factor["p"]
                    roots, norms = {}, []
                    for index in allowed:
                        root = pair(group["beta_ascending"][str(index)])
                        require(field_product(part["values"][reference], field_product(root, root, t, p), t, p) == part["values"][index], "Joint leaf reference-bound root identity")
                        roots[str(index)] = encoded(root)
                        norms.append(field_norm(root, t, p))
                    scale = 1
                    for value in norms:
                        scale = scale // gcd(scale, value.denominator) * value.denominator
                    require(scale > 0, "Positive norm-row scale")
                    scaled = []
                    for value in norms:
                        integer = value * scale
                        require(integer.denominator == 1, "Norm row denominator clearing")
                        scaled.append(integer.numerator)
                    expected_frame = {"factor_position": factor_position,
                                      "factor_index_in_metadata": factor["factor_index_in_metadata"],
                                      "factor_polynomial_descending": factor["polynomial_descending"],
                                      "field_class_index": class_index,
                                      "representative_deletion_index": reference,
                                      "beta_ascending": roots,
                                      "norm_by_allowed_index": encoded(norms),
                                      "positive_row_scale": scale,
                                      "scaled_norm_by_allowed_index": scaled,
                                      "target": 0}
                    require(leaf["factor_frame"][factor_position] == expected_frame, "Rebuilt signed norm frame row")
                    full_frame_target(group, factor)
                    reconstructed_frames.append(expected_frame)
                columns = [list(deck[index]) + [factor_frame["scaled_norm_by_allowed_index"][j]
                                                for factor_frame in reconstructed_frames]
                           for j, index in enumerate(allowed)]
                target = ordinary_target + [Fraction(0)] * len(reconstructed_frames)
                require(leaf["full_column_by_allowed_index"] == columns, "Full ordinary plus norm columns")
                require(all(all(type(value) is int for value in column) for column in leaf["full_column_by_allowed_index"]), "Full column integer coefficient type")
                require(leaf["full_target"] == encoded(target), "Full ordinary plus norm target")
                method = leaf["certificate_method"]
                require(method in ("strict_same_sign_norm", "exact_phase_one"), "Unknown frame certificate method")
                if method == "strict_same_sign_norm":
                    shortcut_count += 1
                    matches = []
                    for j, factor_frame in enumerate(reconstructed_frames):
                        values = factor_frame["scaled_norm_by_allowed_index"]
                        sign = 1 if min(values) > 0 else -1 if max(values) < 0 else 0
                        if sign:
                            minimum = min(sign * value for value in values)
                            dual = [0] * len(target)
                            dual[0], dual[len(ordinary_target) + j] = -minimum, sign
                            matches.append((dual, -59 * minimum))
                    require(matches, "Same-sign shortcut has no strictly same-sign frame row")
                    require(leaf["configuration"]["status"] == "infeasible" and leaf["configuration"]["iteration"] == 0, "Same-sign shortcut configuration")
                    require((leaf["configuration"]["certificate"], leaf["configuration"]["margin"]) == matches[0], "Explicit same-sign Farkas certificate")
                else:
                    require(all(min(f["scaled_norm_by_allowed_index"]) <= 0 <= max(f["scaled_norm_by_allowed_index"]) for f in reconstructed_frames), "Saved LP path has an available strict same-sign shortcut")
                    phase_one_count += 1
                checked = verify_configuration(leaf["configuration"], allowed, columns, target)
                verified_leaf_identity.append({"inherited_projection_identity": dict(identity),
                                               "joint_leaf_index": leaf_index,
                                               "field_class_index_by_factor": list(signature),
                                               "allowed_deletion_index": list(allowed),
                                               "configuration_status": leaf["configuration"]["status"]})
                if checked["feasible"]:
                    rational_witness_count += 1
                    fractional_witness_count += int(checked["fractional"])
                    retained_leaf_type_count += len(allowed)
                    retained_union.update(allowed)
                    branch_excluded = False
                    counts = checked["counts"]
                    for part, class_index in zip(parts, signature):
                        group = part["groups"][class_index]
                        matrix = [Fraction(0), Fraction(0), Fraction(0)]
                        for index, count in counts.items():
                            a, b = pair(group["beta_ascending"][str(index)])
                            matrix[0] += count * a * a
                            matrix[1] += count * a * b
                            matrix[2] += count * b * b
                        require(tuple(matrix) == full_frame_target(group, part["factor"]), "Rational witness full two-by-two trace-frame identity")
                        full_matrix_witness_check_count += 1
                else:
                    farkas_count += 1
                completed_leaves += 1
                parent_leaf_count += 1
                allowed_column_count += len(allowed)
                norm_row_count += len(reconstructed_frames)
            require(branch["excluded"] is branch_excluded, "Branch exclusion does not cover exactly all its alternatives")
            verified_inherited_branch.append({"inherited_projection_identity": dict(identity),
                                              "before_field_allowed_deletion_index": list(inherited["allowed_deletion_index"]),
                                              "omitted_all_zero_joint_class": inherited["omitted_joint_class"],
                                              "verified_joint_leaf_count": len(branch["leaf"]),
                                              "excluded": branch_excluded})
            parent_excluded = parent_excluded and branch_excluded
        require(parent["excluded"] is parent_excluded, "Parent exclusion does not cover every inherited branch")
        require(parent["retained_union_deletion_index"] == sorted(retained_union), "Frame diagnostic retained union")
        retained_union_type_count += len(retained_union)
        (excluded_sources if parent_excluded else retained_sources).append(sid)
        RESULT["candidate"][position].update({"frame_audit": "pass", "excluded": parent_excluded,
                                             "verified_joint_leaf_count": parent_leaf_count,
                                             "retained_union_deletion_index": sorted(retained_union),
                                             "verified_leaf_identity": verified_leaf_identity,
                                             "verified_inherited_branch": verified_inherited_branch,
                                             "inherited_support_rejected_branch": profile_row["support_rejected_branch"]})
        RESULT["completed_source_id"].append(sid)
        RESULT["pending_source_id"] = [source for source in SELECTED if source not in RESULT["completed_source_id"]]
    statistics = {"completed_parent_count": len(frame["candidate"]),
                  "completed_joint_leaf_count": completed_leaves,
                  "completed_allowed_column_count": allowed_column_count,
                  "completed_norm_frame_row_count": norm_row_count,
                  "rational_witness_count": rational_witness_count,
                  "farkas_certificate_count": farkas_count,
                  "strict_same_sign_norm_certificate_count": shortcut_count,
                  "linear_programs_run_count": phase_one_count,
                  "retained_union_type_count": retained_union_type_count,
                  "retained_leaf_weighted_type_count": retained_leaf_type_count}
    require((statistics["completed_parent_count"], completed_leaves, allowed_column_count, norm_row_count) == (4, 1121, 1355, 1293), "Complete authorized frame coverage")
    require(omitted_leaf_count == frame["completed_all_zero_omission_count"] == 5636, "Every authorized all-zero omission independently checked")
    for key, expected in statistics.items():
        require(frame[key] == expected, "Frame total mismatch: " + key)
    require(frame["excluded_source_id"] == excluded_sources, "Derived excluded source list")
    require(frame["retained_source_id"] == retained_sources, "Derived retained source list")
    require(shortcut_count + phase_one_count == farkas_count + rational_witness_count == 1121, "Complete derived leaf decision counts")
    require((shortcut_count, phase_one_count, farkas_count, rational_witness_count) == (1065, 56, 1116, 5), "All independently checked saved certificate kinds")
    require(fractional_witness_count == 2 and full_matrix_witness_check_count == 5, "All fractional witnesses and full two-by-two frame identities")
    require(set(excluded_sources).isdisjoint(PRECEDING_EXCLUDED_SOURCE_ID + [120]), "New derived cuts disjoint from old cuts and source 120")
    RESULT.update({key: value for key, value in statistics.items() if key != "linear_programs_run_count"})
    RESULT["producer_linear_programs_run_count"] = phase_one_count
    RESULT["fractional_rational_witness_count"] = fractional_witness_count
    RESULT["rational_witness_full_two_by_two_frame_identity_count"] = full_matrix_witness_check_count
    RESULT["excluded_source_id"] = excluded_sources
    RESULT["retained_source_id"] = retained_sources
    RESULT["frame_audit_complete"] = True
    RESULT["completed_all_zero_omission_count"] = omitted_leaf_count
    RESULT["all_cartesian_signatures_and_all_zero_omissions_checked"] = True
    RESULT["full_ordinary_rows_and_signed_norm_rows_checked"] = True
    RESULT["full_two_by_two_frame_reconstruction_checked"] = True
    RESULT["active_source_id"] = None
    RESULT["active_support_case_index"] = None
    require(RESULT["completed_source_id"] == SELECTED and not RESULT["pending_source_id"], "Final independent audit source coverage")


def main():
    require(all(len(value) == 64 for value in (PROFILE_SHA256, PROFILE_PRODUCER_SHA256, FRAME_SHA256, FRAME_PRODUCER_SHA256)), "Tail audit is preparation only until explicit frame authorization and frozen hashes arrive")
    output = WORK / "spectral_quadratic_field_tail_audit.json"
    require(not output.exists(), "Audit output exists; exactly one new combined bounded audit is authorized")
    RESULT["mode"] = "profile_and_frame"
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, WORK_LIMIT - time.process_time()))
    status = 1
    try:
        profile = read_json(PROFILE_NAME, PROFILE_SHA256, False)
        RESULT["profile_file"] = PROFILE_NAME
        RESULT["profile_sha256"] = PROFILE_SHA256
        contexts = audit_profile(profile)
        frame = read_json(FRAME_NAME, FRAME_SHA256, False)
        RESULT["frame_file"] = FRAME_NAME
        RESULT["source_sha256"] = FRAME_SHA256
        RESULT["artifact_sha256"] = {PROFILE_NAME: PROFILE_SHA256, FRAME_NAME: FRAME_SHA256}
        audit_frame(frame, contexts)
        signal.setitimer(signal.ITIMER_PROF, 0)
        RESULT["complete_frozen_incoming_scope_verified"] = True
        RESULT["all_selected_parents_audited"] = True
        RESULT["audit_complete"] = True
        RESULT["audit"] = "pass"
        status = 0
    except BudgetExpired:
        RESULT["audit_complete"] = False
        RESULT["all_selected_parents_audited"] = False
        RESULT["complete_frozen_incoming_scope_verified"] = False
        RESULT["failure"] = "Whole-process working CPU budget expired; combined audit incomplete"
        RESULT["audit"] = "incomplete"
    except Exception as exc:
        RESULT["audit_complete"] = False
        RESULT["all_selected_parents_audited"] = False
        RESULT["complete_frozen_incoming_scope_verified"] = False
        RESULT["failure"] = type(exc).__name__ + ": " + str(exc)
        RESULT["audit"] = "fail"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        RESULT["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        RESULT["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
        with output.open("x") as stream:
            stream.write(json.dumps(RESULT, indent=2) + "\n")
        print(json.dumps({key: value for key, value in RESULT.items()
                          if key not in ("candidate", "verified_profile_input_sha256", "verified_frame_input_sha256")}, indent=2))
        print(json.dumps({"elapsed_cpu_seconds_including_import_and_artifact_output": time.process_time()}))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
