"""Independent bounded combined audit of the last four R1 quadratic parents.

Only standard-library arithmetic and saved integer-square interval certificates
are used. No producer, mathematical helper, codec, old auditor, square-root
search, factorization or solver is imported. Each complete classification parent
is decoded and audited with its frame before the next parent is decoded.
"""

import resource
import signal
import time

CPU_LIMIT = 12
WORK_LIMIT = 10.0
if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT, CPU_LIMIT))

import hashlib
import json
import zlib
from fractions import Fraction
from itertools import product
from math import comb, gcd
from pathlib import Path

WORK = Path(__file__).resolve().parent
SELECTED = [296, 586, 778, 1042]
PROFILE_NAME = "spectral_quadratic_field_last_profile.json"
PROFILE_SHA256 = "9146a093da675ec4309812c171c1fd58d3a2828ef4be26f50539bc2b3331133b"
PROFILE_PRODUCER_SHA256 = "1f44e49d664706645f6fa142183d4fcf2c9296de9774dae8960c33c6dc06b48e"
SCOPE_NAME = "spectral_quadratic_field_last_scope.json"
SCOPE_SHA256 = "e0edb0f916bfbb0ceb927b9c7680039bc76b2c0f31eaccc32eea0f116e6025ab"
SCOPE_PRODUCER_SHA256 = "922b7af4629c08f21e9e715345faaf23ce39a4f125b19d1389b6ad17eaf61df5"
FRAME_NAME = "spectral_quadratic_field_last_frame.json"
FRAME_SHA256 = "96d93ac8cd3f81095270807144fd2aa2c107ed454d9831b4a9c422659e115cae"
FRAME_PRODUCER_SHA256 = "e5d3ec5f14d8360095686bc66030f36749f57909edf6269b9b0fbd574d6be2c4"
FRAME_SCOPE_NAME = "spectral_quadratic_field_last_frame_scope.json"
FRAME_SCOPE_SHA256 = "aa5b5b763b1be4293e0245334a2f5423630f065b79a1872efb0c7ae6a5603c70"
FRAME_SCOPE_PRODUCER_SHA256 = "4f141e163aa7c13b91994c33998a8dffc123f1245fec09e6f559244e76ff2006"
CODEC_SHA256 = "e571ecc4f2bdf58ee0fceed100e722d78d127c5322320753688cf196831a5374"
CODEC_TEST_SHA256 = "c587f3c1ac02ead4456d840d169e191d46a92b9126240769ede7caf1827acb8f"
HELPER_SHA256 = "1d7bc916c8f0a4e2f9ed8a6a0a017e969abe2c02ef9fd144adce9379974a462b"
SOLVER_SOURCE_SHA256 = "b8575a3cdfb3ca2dd29057fe928b4c78cfd12265f7c648f57d42c8214dae03c4"
EXTENSION_HELPER_SHA256 = "f2245c3cfd8801864eebe4537e806db4f0f22851345ad914d30732c28a462388"
FIXED_INPUT = {'spectral_quadratic_field_tail_input.json': '797c86d8ca41e104d577e740875c8da57090c73541565217943fff4e90223bcb',
 'spectral_quadratic_field_tail_scope.py': 'c06962368292306f28af9ff455857dce3c6e88f6685f280f1428c6f0ce30c9e6',
 'spectral_quadratic_field_tail_scope.json': '822bf3379bd143565cd5f6a148f6580d9473b387a73b88a186fb8d05377e63f9',
 'spectral_quadratic_field_tail_scope_run.log': '7a1b43caf6db55ef51d997ff7136ae7b3bfc807bf53f668ac1e726e92f1812ab',
 'spectral_quadratic_field_tail_scope_time.txt': '79625c8abb3206e59e3a894fb0681e6de3dac68feff3f4298677f91375d090c7',
 'spectral_quadratic_field_tail_profile.py': '092da97f455591b1c6b8e9e46388ec52ab2f3b2994226e3e4365c5bf5c8fb088',
 'spectral_quadratic_field_tail_profile.json': 'c5a196d02319da6c2e9576309e21a54192300c41c36d7789b76a8c94330fa949',
 'spectral_quadratic_field_tail_profile_run.log': '7505288a7933038d16295c3e8af760d2ce242b79cdf2dedf9b81180aa9a8b357',
 'spectral_quadratic_field_tail_profile_time.txt': '69494b96c30b9ed80257933cc93084b82ca319143aa832129c4219462caeda74',
 'spectral_quadratic_field_tail_frame.py': 'f2fc1c08af7d685e20193a128fb95d65ca8e6722bf3ac94a363526529edd25d7',
 'spectral_quadratic_field_tail_frame.json': 'dff060bbba4c485afddcce068c680e92086a032353f71dccf5d8383fb845f564',
 'spectral_quadratic_field_tail_frame_run.log': 'e2f6f7f73b1c2862ca49f23949faf820811025a0eea071140ed5b9b960766375',
 'spectral_quadratic_field_tail_frame_time.txt': '8394c20d785cecb1479197d65ad335472a31937296cf35fc48664b22cf15150b',
 'spectral_quadratic_field_tail_audit.py': 'aa76d4bcc4475231250e4bd8049cb47e7f67231fff14d774e85629cbe3ef7b6d',
 'spectral_quadratic_field_tail_audit.json': '359f53a87e060a49d745f321d8b7edda756d6928b0640b0c52e5aee3ce2ca229',
 'spectral_quadratic_field_tail_audit_run.log': '70242ab78f621890839a8277d2c6dbc6af45f7ca7eda9c7066f01fcbecc8a89e',
 'spectral_quadratic_field_tail_audit_time.txt': 'e6bbcfe7e5f3e99334d4f17f4849cffd3ee9f711f91fa386dc00c21c0fca92f9',
 'spectral_quadratic_field_tail_profile.md': 'e88cf402d8d48a427dfbdb4ffe0b626d00662a3c9dfa65c1e5917605d67362f3',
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
 'spectral_exclusion_summary_quadratic.json': '5f65bb6830f745428aeb7c10f32fc86efbff472b805c7a91a784b5e524c9cb52',
 'spectral_exclusion_summary_quadratic_audit.json': 'e1120f35383e57e7f33b92cfe499882ea820ba2f1d39be2ed8b426227316af2b',
 'spectral_exclusion_summary_quadratic.py': 'cec5c12b02af19442e3f154b3697d2f3021db6b84a78fcba48ee64081a286c6e',
 'spectral_exclusion_summary_quadratic_input.json': '78bfbce1a3f84db585de979452d9a304195098f92fbac35fd5d4c5d8a7cb8507',
 'spectral_exclusion_summary_quadratic.md': '3b85366e2d087deddd7b7247f7ce0708e4e661c69143910014d3bca5eb3b9ed1',
 'spectral_exclusion_summary_quadratic_audit.py': 'ec3f92cb4cf8b2c95d0a3960d1348898f48b93872e263514c149a8518b61fb15',
 'spectral_deletion_resume_record/09461edfc7966761280bf1db0b498b1874c001f6e2cbe20a2daea6fd36e390a0.json': 'a0566e311e7fa7731af3abc13b1d6e2295503449e35ac7da089ead5cb799194d',
 'spectral_deletion_resume_record/b14ffe92efaa6c27ff7df2c67fc38c10c0d545c6781100a665345ffa87e86d95.json': '51669dacf88166b31a99332361569e3bc556fff327ceeb017b78044daa2e2ae4',
 'spectral_deletion_resume_record/be3897f328c8da064e923b3ac7528ffef960a57ac62660eba4a9448b61ca5b65.json': 'dd0398e31932159ad3e27126bbf207b26c09004a950d44dfcadf70db29bdacd7',
 'spectral_deletion_resume_record/f21d87e4b826ea6fea82ec326f7a6a0abc05ef8989efdf6ef101c3589ca21d66.json': '233f11d8c892bce7ab4195c132af219f655b9613bec3875b00fccc6cf92db593',
 'spectral_projection_support.json': 'a691767e018b9bc7111f5538b73b8b0cd883ccd01ae84853b6780a1e813d3b64',
 'spectral_projection_support_audit.json': '030c5697a5e6ed76a736e41150059b24fbcb2845e995229f58526b47509fcf7b',
 'spectral_quadratic_field.py': '1d7bc916c8f0a4e2f9ed8a6a0a017e969abe2c02ef9fd144adce9379974a462b',
 'spectral_rank_one_odd.json': '669c347a4946c677924161a9bf42fb6721148b7660ee5e56d9731e6886e9330e',
 'spectral_resultant_squareclass_profile.json': '23c7f2e6e20dc08bc0f379e725eec74b364dfef287b6798252252979626d76ff',
 'spectral_resultant_squareclass_profile_audit.json': '6849ac7fd8edaa4ef09ebc785a50592ce1e0fbf09714ca74f8cd53961c8711d9',
 'upper_spectrum.py': 'b8575a3cdfb3ca2dd29057fe928b4c78cfd12265f7c648f57d42c8214dae03c4',
 'spectral_deletion_resume_record/e7af516bb6593513054335f7f4bbc5e6399dc30855f2a416f20d9d1604fe2fd9.json': 'f208a75e6e052ad9cb6aca697a9fb6be1e05142f66572405125427d12b38292c',
 'spectral_deletion_resume_record/0e7543fee31f73283dcabbcb2f242ad0b1ee15daa8d184bd85f8749b37e99e75.json': '0a8dc703da9f5c6618f338cea90e15fcab330cdc3ed8a149203c4f39d4192dd5',
 'spectral_rank_one_extension.json': '76234afc24ca2964319626a9c9321ebf59a5d2fce1a7a16776b8a75f187ea62f',
 'spectral_deletion_resume_record/70bc45d80851d05a25e648434c3ad7dbb9a3306dbde06d1b7710cd8189367acd.json': 'e41579d9e9b9792f59ae2e12952eaba1e8d0a29f2ddae0392ef2193f8c7fdf4a',
 'spectral_rank_one_tail_checkpoint/source-778.json': '85f29b3c5943894b14eac2b2e34bcfaeb16762bd87a74870c17178f770044a84',
 'spectral_deletion_resume_record/129e815f4849c1a1ef24b3285ad957ea56bfe5dc993455d912c9522c9afee78d.json': 'b1882b180524eca9237f59f3f723d86541eb6efd65f80f21bca29259d8b3a1f6'}
FROZEN_B22 = {'spectral_exclusion_summary_quadratic.json': '5f65bb6830f745428aeb7c10f32fc86efbff472b805c7a91a784b5e524c9cb52',
 'spectral_exclusion_summary_quadratic_audit.json': 'e1120f35383e57e7f33b92cfe499882ea820ba2f1d39be2ed8b426227316af2b',
 'spectral_exclusion_summary_quadratic.py': 'cec5c12b02af19442e3f154b3697d2f3021db6b84a78fcba48ee64081a286c6e',
 'spectral_exclusion_summary_quadratic_input.json': '78bfbce1a3f84db585de979452d9a304195098f92fbac35fd5d4c5d8a7cb8507',
 'spectral_exclusion_summary_quadratic.md': '3b85366e2d087deddd7b7247f7ce0708e4e661c69143910014d3bca5eb3b9ed1',
 'spectral_exclusion_summary_quadratic_audit.py': 'ec3f92cb4cf8b2c95d0a3960d1348898f48b93872e263514c149a8518b61fb15'}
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
FROZEN_B25 = {'spectral_quadratic_field_tail_input.json': '797c86d8ca41e104d577e740875c8da57090c73541565217943fff4e90223bcb',
 'spectral_quadratic_field_tail_scope.py': 'c06962368292306f28af9ff455857dce3c6e88f6685f280f1428c6f0ce30c9e6',
 'spectral_quadratic_field_tail_scope.json': '822bf3379bd143565cd5f6a148f6580d9473b387a73b88a186fb8d05377e63f9',
 'spectral_quadratic_field_tail_scope_run.log': '7a1b43caf6db55ef51d997ff7136ae7b3bfc807bf53f668ac1e726e92f1812ab',
 'spectral_quadratic_field_tail_scope_time.txt': '79625c8abb3206e59e3a894fb0681e6de3dac68feff3f4298677f91375d090c7',
 'spectral_quadratic_field_tail_profile.py': '092da97f455591b1c6b8e9e46388ec52ab2f3b2994226e3e4365c5bf5c8fb088',
 'spectral_quadratic_field_tail_profile.json': 'c5a196d02319da6c2e9576309e21a54192300c41c36d7789b76a8c94330fa949',
 'spectral_quadratic_field_tail_profile_run.log': '7505288a7933038d16295c3e8af760d2ce242b79cdf2dedf9b81180aa9a8b357',
 'spectral_quadratic_field_tail_profile_time.txt': '69494b96c30b9ed80257933cc93084b82ca319143aa832129c4219462caeda74',
 'spectral_quadratic_field_tail_frame.py': 'f2fc1c08af7d685e20193a128fb95d65ca8e6722bf3ac94a363526529edd25d7',
 'spectral_quadratic_field_tail_frame.json': 'dff060bbba4c485afddcce068c680e92086a032353f71dccf5d8383fb845f564',
 'spectral_quadratic_field_tail_frame_run.log': 'e2f6f7f73b1c2862ca49f23949faf820811025a0eea071140ed5b9b960766375',
 'spectral_quadratic_field_tail_frame_time.txt': '8394c20d785cecb1479197d65ad335472a31937296cf35fc48664b22cf15150b',
 'spectral_quadratic_field_tail_audit.py': 'aa76d4bcc4475231250e4bd8049cb47e7f67231fff14d774e85629cbe3ef7b6d',
 'spectral_quadratic_field_tail_audit.json': '359f53a87e060a49d745f321d8b7edda756d6928b0640b0c52e5aee3ce2ca229',
 'spectral_quadratic_field_tail_audit_run.log': '70242ab78f621890839a8277d2c6dbc6af45f7ca7eda9c7066f01fcbecc8a89e',
 'spectral_quadratic_field_tail_audit_time.txt': 'e6bbcfe7e5f3e99334d4f17f4849cffd3ee9f711f91fa386dc00c21c0fca92f9',
 'spectral_quadratic_field_tail_profile.md': 'e88cf402d8d48a427dfbdb4ffe0b626d00662a3c9dfa65c1e5917605d67362f3'}
PRECEDING_COLLECTION_SOURCE_ID = [23,
 29,
 45,
 56,
 64,
 75,
 79,
 80,
 98,
 99,
 102,
 106,
 116,
 128,
 129,
 189,
 217,
 231,
 263,
 281,
 282,
 673,
 712,
 1024]
PRECEDING_EXCLUDED_SOURCE_ID = [29, 45, 56, 64, 98, 99, 106, 116, 128, 189, 231, 281, 282, 673, 712, 1024]
EXPECTED_PROFILE_STATISTIC = {'completed_parent_count': 4,
 'completed_quadratic_factor_count': 6,
 'inherited_branch_count': 9,
 'support_rejected_branch_count': 4,
 'inherited_union_type_count': 1724,
 'inherited_branch_weighted_type_count': 2420,
 'factor_and_branch_weighted_type_count': 3534,
 'field_class_count': 1760,
 'joint_leaf_count_before_lp': 2008,
 'omitted_all_zero_joint_leaf_count': 20219,
 'joint_leaf_weighted_type_count_before_lp': 2554,
 'square_comparison_count': 205446,
 'positive_square_certificate_count': 1745,
 'negative_square_certificate_count': 203701,
 'zero_factor_type_count': 29,
 'completed_cartesian_signature_count': 22227,
 'completed_cartesian_allowed_index_entry_count': 4249}
EXPECTED_FRAME_STATISTIC = {'completed_parent_count': 4,
 'completed_joint_leaf_count': 2008,
 'completed_allowed_column_count': 2554,
 'completed_norm_frame_row_count': 2918,
 'rational_witness_count': 1,
 'farkas_certificate_count': 2007,
 'strict_same_sign_norm_certificate_count': 1837,
 'linear_programs_run_count': 171,
 'retained_union_type_count': 16,
 'retained_leaf_weighted_type_count': 16}
HASH = {}
PARSED = {}
PROFILE_INPUT_HASH = {}
SHARD_INPUT_HASH = {}
RESULT = {
    "scope": "Independent audit of only sources 296,586,778,1042: all 205446 saved square certificates, 22227 Cartesian signatures, 20219 all-zero omissions, 29 factor-weighted zero types and all 2008 signed-norm leaves; B22 six, B23 twenty, B24 eighteen and B25 eighteen artifacts remain hash-bound without mathematical replay",
    "audit_complete": False, "profile_audit_complete": False, "frame_audit_complete": False,
    "complete_frozen_incoming_scope_verified": False, "all_selected_parents_audited": False,
    "selected_source_id": list(SELECTED), "completed_source_id": [], "pending_source_id": list(SELECTED),
    "active_source_id": None, "active_support_case_index": None, "failure": None,
    "budget_whole_process_cpu_seconds": CPU_LIMIT,
    "working_cpu_deadline_seconds_including_import": WORK_LIMIT,
    "new_square_decisions_run": False, "preceding_mathematical_certificates_reverified": False,
    "saved_square_certificate_verification_only": True,
    "integer_or_polynomial_factorization_run": False, "linear_programs_run": False,
    "producer_or_helper_or_old_auditor_imported": False, "codec_imported": False,
    "one_classified_parent_in_memory_at_a_time": True,
    "independent_stream_shard_byte_integrity_verified": False,
    "uses_parent_union_as_feasibility_domain": False, "combines_alternative_branches": False,
    "class_or_leaf_count_truncation_used": False, "candidate": [],
    "inherited_assumption": "Factor irreducibility, multiplicity, interlacing and preceding exclusions remain bound to the B22 six-file summary, B23 twenty-artifact, B24 eighteen-artifact and B25 eighteen-artifact collections and their metadata/support audits",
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
    """Hash without retaining raw bytes, including frozen large old profiles."""
    path = (WORK / name).resolve()
    require(path.is_relative_to(WORK), "Input path escaped the work directory")
    if name not in HASH:
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        HASH[name] = digest.hexdigest()
    digest = HASH[name]
    if expected is not None:
        require(digest == expected, "Input SHA-256 mismatch: " + name)
    if profile_input:
        PROFILE_INPUT_HASH[name] = digest
    return None, digest


def reject_constant(value):
    raise ValueError("Nonfinite JSON constant: " + value)


def read_json(name, expected=None, profile_input=True):
    read_bytes(name, expected, profile_input)
    if name not in PARSED:
        with (WORK / name).open(encoding="utf-8") as stream:
            PARSED[name] = json.load(stream, parse_constant=reject_constant)
    return PARSED[name]


def decode_parent(summary):
    """Independent bounded gzip decoding, with exact physical and logical hashes."""
    manifest = summary["storage"]
    require(type(manifest) is dict and set(manifest) == {
        "format", "version", "source_id", "prefix", "chunk_bytes", "part_count",
        "uncompressed_parent_byte_length", "uncompressed_parent_sha256", "part"}, "Parent storage schema")
    sid = summary["source_id"]
    require(type(sid) is int and sid in SELECTED and manifest["source_id"] == sid, "Storage source identity")
    require(type(manifest["version"]) is int and manifest["version"] == 1 and
            manifest["format"] == "json-utf8-gzip-stream-shard", "Storage format/version")
    prefix = "spectral_quadratic_field_last_source_" + str(sid)
    require(manifest["prefix"] == prefix and type(manifest["chunk_bytes"]) is int and
            manifest["chunk_bytes"] == 16777216, "Frozen source prefix and chunk capacity")
    parts = manifest["part"]
    total = manifest["uncompressed_parent_byte_length"]
    require(type(total) is int and total > 0 and type(parts) is list and parts, "Parent storage length")
    require(type(manifest["part_count"]) is int and manifest["part_count"] == len(parts) ==
            (total + 16777215) // 16777216, "Exact complete shard count")
    parent_bytes = bytearray()
    parent_hash = hashlib.sha256()
    for position, part in enumerate(parts):
        require(type(part) is dict and set(part) == {"part_index", "file", "compressed_byte_length",
            "compressed_sha256", "uncompressed_byte_length", "uncompressed_sha256"}, "Shard schema")
        require(type(part["part_index"]) is int and part["part_index"] == position, "Ordered shard index")
        name = prefix + "_part_" + format(position, "06d") + ".json.gz"
        require(part["file"] == name and Path(name).name == name, "Exact safe shard basename")
        path = (WORK / name).resolve()
        require(path.is_relative_to(WORK), "Shard path escaped work directory")
        compressed_size = part["compressed_byte_length"]
        expected_size = min(16777216, total - position * 16777216)
        require(type(compressed_size) is int and 0 < compressed_size < 20000000, "Strict physical shard limit")
        require(type(part["uncompressed_byte_length"]) is int and part["uncompressed_byte_length"] == expected_size,
                "Exact consecutive uncompressed shard length")
        require(path.stat().st_size == compressed_size, "Physical shard byte length")
        with path.open("rb") as stream:
            compressed = stream.read(compressed_size + 1)
        require(len(compressed) == compressed_size, "Shard changed while reading")
        digest = hashlib.sha256(compressed).hexdigest()
        require(digest == part["compressed_sha256"], "Compressed shard SHA-256")
        require(compressed[:3] == b"\x1f\x8b\x08" and compressed[4:8] == b"\x00" * 4, "Gzip format and zero timestamp")
        decoder = zlib.decompressobj(wbits=31)
        raw = decoder.decompress(compressed, expected_size + 1)
        require(len(raw) == expected_size, "Bounded decompressed shard length")
        require(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
                "One complete gzip member without trailing or excess data")
        require(hashlib.sha256(raw).hexdigest() == part["uncompressed_sha256"], "Raw shard SHA-256")
        require(name not in SHARD_INPUT_HASH, "Duplicate physical shard across parents")
        SHARD_INPUT_HASH[name] = digest
        parent_hash.update(raw)
        parent_bytes.extend(raw)
        del raw, compressed, decoder
    require(len(parent_bytes) == total and parent_hash.hexdigest() == manifest["uncompressed_parent_sha256"],
            "Complete ordered parent byte identity")
    row = json.loads(parent_bytes.decode("utf-8"), parse_constant=reject_constant)
    require(type(row) is dict and type(row["source_id"]) is int and row["source_id"] == sid,
            "Decoded source identity")
    return row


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


def prepare_profile(profile):
    require(profile["format"] == "quadratic-field-profile-with-parent-byte-shards" and profile["version"] == 1,
            "New profile storage format")
    require(profile["complete"] is True and profile["assessment_complete"] is True and profile["failure"] is None,
            "Classification completion")
    require(profile["active_source_id"] is None and profile["active_parent_storage"] is None and
            profile["pending_source_id"] == [], "Classification has active or pending work")
    require(profile["selected_source_id"] == SELECTED == profile["completed_source_id"], "Four-parent source coverage")
    require(profile["independent_audit_complete"] is False, "Producer incorrectly claims independent audit")
    for key in ("integer_or_polynomial_factorization_run", "linear_programs_run", "parent_exclusions_decided",
                "uses_parent_union_as_feasibility_domain", "combines_alternative_branches",
                "class_or_leaf_count_truncation_used", "incomplete_parent_discarded", "partial_checkpoint_written",
                "counts_cover_completed_parents_only", "preceding_profile_recomputed"):
        require(profile[key] is False, "Unexpected producer scope flag: " + key)
    require(profile["new_square_decisions_run"] is True and profile["parent_records_stored_losslessly"] is True and
            profile["one_new_parent_in_memory_at_a_time"] is True, "Complete saved classification declarations")
    require(profile["budget_whole_process_cpu_seconds"] == 40 and
            profile["working_cpu_deadline_seconds_including_import"] == 30.0, "Classification CPU budget")
    require(0 <= profile["elapsed_cpu_seconds_including_import_before_output"] < 40, "Classification CPU record")
    require(profile["producer_sha256"] == PROFILE_PRODUCER_SHA256, "Profile producer identity")
    read_bytes("spectral_quadratic_field_last_profile.py", PROFILE_PRODUCER_SHA256, False)
    scope = read_json(SCOPE_NAME, SCOPE_SHA256)
    read_bytes("spectral_quadratic_field_last_scope.py", SCOPE_PRODUCER_SHA256)
    require(scope["scope_complete"] is True and scope["producer_sha256"] == SCOPE_PRODUCER_SHA256 and
            scope["failure"] is None and not scope["pending_source_id"], "Complete frozen classification inventory")
    require(profile["scope_file"] == SCOPE_NAME and profile["scope_sha256"] == SCOPE_SHA256, "Classification scope binding")
    require(scope["selected_source_id"] == SELECTED and scope["input_sha256"] == FIXED_INPUT, "Exact frozen input scope")
    for name, digest in FIXED_INPUT.items():
        read_bytes(name, digest)
    require(profile["codec_file"] == "spectral_quadratic_field_last_codec.py" and profile["codec_sha256"] == CODEC_SHA256,
            "Frozen classification codec binding")
    require(profile["codec_roundtrip_file"] == "spectral_quadratic_field_last_codec_roundtrip.json" and
            profile["codec_roundtrip_sha256"] == CODEC_TEST_SHA256, "Codec metadata-test binding")
    read_bytes(profile["codec_file"], CODEC_SHA256)
    read_bytes(profile["codec_roundtrip_file"], CODEC_TEST_SHA256)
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

    for label, frozen, count in (("b22_summary", FROZEN_B22, 6), ("b23", FROZEN_B23, 20),
                                  ("b24", FROZEN_B24, 18), ("b25", FROZEN_B25, 18)):
        key = "frozen_" + label + "_artifact_sha256"
        require(len(frozen) == count and scope[key] == profile[key] == frozen, "Complete frozen collection: " + label)
        require(all(FIXED_INPUT[name] == digest for name, digest in frozen.items()), "Frozen input identity: " + label)
        RESULT[key] = dict(frozen)
    old_completed, old_excluded = set(), set()
    for stem in ("spectral_quadratic_field_extension", "spectral_quadratic_field_extension_next",
                 "spectral_quadratic_field_extension_tail", "spectral_quadratic_field_remaining", "spectral_quadratic_field_tail"):
        audit = read_json(stem + "_audit.json")
        require(all(audit[key] is True for key in ("audit_complete", "profile_audit_complete", "frame_audit_complete"))
                and audit["failure"] is None and audit["audit"] == "pass" and not audit["pending_source_id"],
                "Frozen inherited independent audit completion")
        require(audit["profile_sha256"] == FIXED_INPUT[stem + "_profile.json"] and
                audit["source_sha256"] == FIXED_INPUT[stem + "_frame.json"] and
                audit["auditor_sha256"] == FIXED_INPUT[stem + "_audit.py"], "Inherited audit artifact binding")
        require(old_completed.isdisjoint(audit["completed_source_id"]), "Disjoint inherited audited scopes")
        old_completed.update(audit["completed_source_id"])
        old_excluded.update(audit["excluded_source_id"])
    require(sorted(old_completed) == PRECEDING_COLLECTION_SOURCE_ID == scope["preceding_completed_source_id"] ==
            profile["preceding_completed_source_id"], "Exactly twenty-four preceding audited parents")
    require(sorted(old_excluded) == PRECEDING_EXCLUDED_SOURCE_ID, "Exactly sixteen preceding certified cuts")
    for stem, frozen, batch in (("spectral_quadratic_field_remaining", FROZEN_B24, "B24"),
                                 ("spectral_quadratic_field_tail", FROZEN_B25, "B25")):
        accepted = read_json(stem + "_input.json")
        require(accepted["manifest_complete"] is True and accepted["independent_audit_complete"] is True and
                accepted["frozen_batch"] == batch, "Accepted preceding manifest")
        require(frozen == {stem + "_input.json": FIXED_INPUT[stem + "_input.json"], **accepted["frozen_new_artifact_sha256"]},
                "Preceding manifest complete artifact freeze")
        require(accepted["frozen_b23_artifact_sha256"] == FROZEN_B23, "Inherited B23 manifest binding")
    require(set(SELECTED).isdisjoint(old_completed | old_excluded | {120}), "Four fresh parents and source 120 disjointness")
    previous_audit = read_json("spectral_quadratic_field_tail_audit.json")
    require(previous_audit["collection_completed_source_id"] == PRECEDING_COLLECTION_SOURCE_ID and
            previous_audit["collection_pending_source_id"] == SELECTED, "Previously unclassified exact four-parent scope")
    collection = sorted(old_completed | set(SELECTED))
    require(collection == derived and len(collection) == 28, "Complete twenty-eight-parent classification collection")
    require(profile["collection_completed_source_id"] == collection and profile["collection_pending_source_id"] == [] and
            profile["collection_classification_complete"] is True and profile["stored_parent_count"] == 4,
            "Saved final classification coverage")
    require(profile["metadata_bound"] == scope["aggregate"], "Frozen prospective classification bounds")
    require(profile["input_sha256"] == PROFILE_INPUT_HASH, "Exact classification consumed-input hash coverage")
    require([row["source_id"] for row in profile["candidate"]] == SELECTED, "Ordered parent summaries")
    RESULT.update({"scope_file": SCOPE_NAME, "scope_sha256": SCOPE_SHA256,
                   "preceding_completed_source_id": list(PRECEDING_COLLECTION_SOURCE_ID),
                   "preceding_excluded_source_id": list(PRECEDING_EXCLUDED_SOURCE_ID),
                   "collection_completed_source_id": collection, "collection_pending_source_id": [],
                   "collection_classification_complete": True, "full_r1_quadratic_domain_source_id": derived,
                   "source_120_and_sixteen_preceding_cuts_disjoint_verified": True,
                   "verified_profile_input_sha256": dict(PROFILE_INPUT_HASH)})
    return {"metadata": metadata, "supported": supported, "supported_audit": supported_audit,
            "baseline_rows": baseline_rows, "baseline": baseline, "support": support,
            "scope_rows": by_source(scope["candidate"])}


def audit_profile_parent(row, environment):
    metadata, supported = environment["metadata"], environment["supported"]
    supported_audit, baseline_rows = environment["supported_audit"], environment["baseline_rows"]
    baseline, support = environment["baseline"], environment["support"]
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
    context = {"row": row, "ordinary": ordinary, "metadata": meta, "m": m,
                     "target": target, "x_target": x_target, "derivative": derivative, "branches": branch_context}
    candidate = ({"source_id": sid, "profile_audit": "pass",
                                "quadratic_factor_count": len(expected_factors),
                                "inherited_branch_count": len(branch_context),
                                "support_rejected_branch_count": len(rejected),
                                "joint_leaf_count_before_lp": sum(len(branch["saved"]["joint_class"]) for branch in branch_context)})
    audit_static_parent(row, environment)
    return context, candidate


def profile_statistics(row):
    saved_rows = [row]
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
    return statistics


def audit_static_parent(row, environment):
    scope_rows, supported = environment["scope_rows"], environment["supported"]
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
            support_factor = supported[row["source_id"]]["factor"][before["quadratic_factor"][position]["factor_index_in_support"]]
            require(support_factor["factor_x_descending"] == part["factor_polynomial_descending"] and support_factor["multiplicity"] == 1, "Static support inventory polynomial and multiplicity")
            require(len(part["positive_deletion_index"]) == inventory["positive_type_count"] and len(part["zero_deletion_index"]) == inventory["zero_type_count"], "Reconstructed nonzero and zero type counts match static support")
        require(sum(len(p["comparison"]) for p in branch["factor_partition"]) <= frozen_branch["nonzero_comparison_bound"], "Static nonzero comparison bound")
        require(len(branch["joint_class"]) <= frozen_branch["live_joint_leaf_bound"] and len(branch["omitted_joint_class"]) <= frozen_branch["omitted_joint_leaf_bound"], "Static live and omitted signature bounds")
        require(len(branch["joint_class"]) + len(branch["omitted_joint_class"]) <= frozen_branch["cartesian_signature_bound"], "Static complete Cartesian signature bound")
        require(sum(len(leaf["allowed_deletion_index"]) for leaf in branch["joint_class"] + branch["omitted_joint_class"]) <= frozen_branch["cartesian_allowed_index_entry_bound"], "Static full Cartesian allowed-index bound")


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


def prepare_frame(frame, profile):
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
    require(frame["budget_whole_process_cpu_seconds"] == 8 and frame["working_cpu_deadline_seconds_including_import"] == 6.5, "Frame producer CPU budget")
    require(frame["full_cartesian_signature_and_all_zero_omission_verification"] is True, "Frame complete Cartesian declaration")
    require(0 <= frame["elapsed_cpu_seconds_including_import_before_output"] < 8, "Frame producer elapsed CPU record")
    require(frame["producer_sha256"] == FRAME_PRODUCER_SHA256, "Frame producer identity")
    read_bytes("spectral_quadratic_field_last_frame.py", FRAME_PRODUCER_SHA256, False)
    expected_input = dict(PROFILE_INPUT_HASH)
    expected_input.update({PROFILE_NAME: PROFILE_SHA256,
                           "spectral_quadratic_field_last_profile.py": PROFILE_PRODUCER_SHA256,
                           "spectral_quadratic_field.py": HELPER_SHA256,
                           "upper_spectrum.py": SOLVER_SOURCE_SHA256,
                           FRAME_SCOPE_NAME: FRAME_SCOPE_SHA256,
                           "spectral_quadratic_field_last_frame_scope.py": FRAME_SCOPE_PRODUCER_SHA256})
    for summary in profile["candidate"]:
        for part in summary["storage"]["part"]:
            require(part["file"] not in expected_input, "Unique shard in frame input manifest")
            expected_input[part["file"]] = part["compressed_sha256"]
    require(frame["input_sha256"] == expected_input, "Frame complete consumed-input manifest")
    for name, digest in expected_input.items():
        read_bytes(name, digest, False)
    RESULT["verified_frame_input_sha256"] = expected_input
    require([row["source_id"] for row in frame["candidate"]] == SELECTED, "Ordered frame candidate coverage")
    require(frame["stream_shard_byte_integrity_verified"] is True and frame["one_classified_parent_in_memory_at_a_time"] is True,
            "Frame shard and memory declarations")
    inventory = read_json(FRAME_SCOPE_NAME, FRAME_SCOPE_SHA256, False)
    require(inventory["scope_complete"] is True and inventory["failure"] is None and not inventory["pending_source_id"] and
            inventory["selected_source_id"] == SELECTED and inventory["producer_sha256"] == FRAME_SCOPE_PRODUCER_SHA256,
            "Completed frame inventory binding")
    require(all(inventory[key] is False for key in ("field_norms_evaluated", "mathematical_certificate_replay_run",
                                                    "new_square_decisions_run", "linear_programs_run")),
            "Frame inventory contains metadata only")
    for name, digest in inventory["input_sha256"].items():
        read_bytes(name, digest, False)
    require(inventory["input_sha256"][PROFILE_NAME] == PROFILE_SHA256, "Frame inventory profile binding")
    RESULT["frame_scope_file"], RESULT["frame_scope_sha256"] = FRAME_SCOPE_NAME, FRAME_SCOPE_SHA256
    RESULT["verified_frame_scope_input_sha256"] = dict(inventory["input_sha256"])
    return by_source(inventory["candidate"])


def audit_frame_parent(parent, context, candidate):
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
    sid = parent["source_id"]
    RESULT["active_source_id"] = sid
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
                require(sid == 1042 and identity["projection_joint_class_index"] == 0 and
                        leaf_index == 2 and signature == [2] and len(target) == 8 and len(allowed) == 16,
                        "Sole retained 1042 leaf and complete eight-by-sixteen system")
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
    candidate.update({"frame_audit": "pass", "excluded": parent_excluded,
                                         "verified_joint_leaf_count": parent_leaf_count,
                                         "retained_union_deletion_index": sorted(retained_union),
                                         "verified_leaf_identity": verified_leaf_identity,
                                         "verified_inherited_branch": verified_inherited_branch,
                                         "inherited_support_rejected_branch": profile_row["support_rejected_branch"]})
    statistics = {"completed_parent_count": 1,
                  "completed_joint_leaf_count": completed_leaves,
                  "completed_allowed_column_count": allowed_column_count,
                  "completed_norm_frame_row_count": norm_row_count,
                  "rational_witness_count": rational_witness_count,
                  "farkas_certificate_count": farkas_count,
                  "strict_same_sign_norm_certificate_count": shortcut_count,
                  "linear_programs_run_count": phase_one_count,
                  "retained_union_type_count": retained_union_type_count,
                  "retained_leaf_weighted_type_count": retained_leaf_type_count}
    statistics["completed_all_zero_omission_count"] = omitted_leaf_count
    statistics["fractional_rational_witness_count"] = fractional_witness_count
    statistics["rational_witness_full_two_by_two_frame_identity_count"] = full_matrix_witness_check_count
    return statistics


def process_parent(summary, frame_parent, environment, inventory):
    """All decoded classification and reconstruction references die on return."""
    sid = summary["source_id"]
    RESULT["active_source_id"] = sid
    row = decode_parent(summary)
    for key, value in summary.items():
        if key not in ("count", "branch_summary", "storage"):
            require(row[key] == value, "Decoded parent and compact summary identity: " + key)
    identities = [{key: branch[key] for key in ("inherited_branch_index", "support_case_index", "family",
                   "source_file", "source_sha256", "projection_joint_class_index", "allowed_deletion_index")}
                  for branch in row["branch"]]
    require(identities == summary["branch_summary"], "All stored branch summary identities")
    context, candidate = audit_profile_parent(row, environment)
    profile_count = profile_statistics(row)
    require(profile_count == summary["count"], "Every reconstructed parent statistic")
    require(inventory["source_storage"] == summary["storage"], "Frame inventory source bytes")
    require(inventory["ordinary_row_count"] == len(context["target"]) and
            inventory["norm_row_count_per_leaf"] == len(row["quadratic_factor"]) and
            inventory["full_row_count_per_leaf"] == len(context["target"]) + len(row["quadratic_factor"]),
            "Frame inventory full row dimensions")
    require(len(inventory["branch"]) == len(row["branch"]), "Complete frame inventory branch coverage")
    for branch, frozen in zip(row["branch"], inventory["branch"]):
        require(frozen["inherited_projection_identity"] == {k: branch[k] for k in identities[0] if k != "allowed_deletion_index"},
                "Frame inventory original branch identity")
        require(frozen["before_field_allowed_deletion_index"] == branch["allowed_deletion_index"], "Frame inventory branch domain")
        require(frozen["omitted_joint_leaf_count"] == len(branch["omitted_joint_class"]) and
                frozen["field_class_count_by_factor"] == [len(part["class"]) for part in branch["factor_partition"]] and
                frozen["zero_type_count_by_factor"] == [len(part["zero_deletion_index"]) for part in branch["factor_partition"]],
                "Frame inventory omitted, class and zero counts")
        require(frozen["leaf"] == [{"joint_leaf_index": j, **leaf, "allowed_column_count": len(leaf["allowed_deletion_index"])}
                                   for j, leaf in enumerate(branch["joint_class"])], "Every frame inventory leaf identity and width")
    frame_count = audit_frame_parent(frame_parent, context, candidate)
    candidate["profile_statistic"] = profile_count
    candidate["frame_statistic"] = frame_count
    candidate["verified_source_storage"] = summary["storage"]
    return candidate


def finish_audit(profile, frame):
    require([row["source_id"] for row in RESULT["candidate"]] == SELECTED, "Final complete parent coverage")
    statistics = {key: sum(row["profile_statistic"][key] for row in RESULT["candidate"])
                  for key in EXPECTED_PROFILE_STATISTIC}
    require(statistics == EXPECTED_PROFILE_STATISTIC, "All 205446 certificates and complete Cartesian/zero coverage")
    require(all(profile[key] == value for key, value in statistics.items()), "Complete producer profile statistics")
    frame_statistics = {key: sum(row["frame_statistic"][key] for row in RESULT["candidate"])
                        for key in RESULT["candidate"][0]["frame_statistic"]}
    require(all(frame_statistics[key] == value for key, value in EXPECTED_FRAME_STATISTIC.items()), "Complete frame statistics")
    require(all(frame[key] == value for key, value in EXPECTED_FRAME_STATISTIC.items()), "Complete producer frame statistics")
    require(frame_statistics["completed_all_zero_omission_count"] == frame["completed_all_zero_omission_count"] == 20219,
            "All-zero omission coverage")
    require(frame_statistics["fractional_rational_witness_count"] == 1 and
            frame_statistics["rational_witness_full_two_by_two_frame_identity_count"] == 1,
            "Sole fractional witness and full two-by-two frame identity")
    frame_inventory = PARSED[FRAME_SCOPE_NAME]
    require(frame_inventory["live_leaf_count"] == 2008 and frame_inventory["allowed_column_use_count"] == 2554 and
            frame_inventory["total_norm_row_count"] == 2918, "Complete prospective frame dimensions")
    leaves = [leaf for parent in frame["candidate"] for branch in parent["branch"] for leaf in branch["leaf"]]
    require(sum(len(column) for leaf in leaves for column in leaf["full_column_by_allowed_index"]) ==
            frame_inventory["full_matrix_entry_count"] == 23109, "Every complete matrix coefficient entry")
    require(sum(len(leaf["factor_frame"]) * len(leaf["allowed_deletion_index"]) for leaf in leaves) ==
            frame_inventory["norm_coefficient_entry_count"] == 3802, "Every signed norm coefficient entry")
    excluded = [row["source_id"] for row in RESULT["candidate"] if row["excluded"]]
    retained = [row["source_id"] for row in RESULT["candidate"] if not row["excluded"]]
    require(excluded == frame["excluded_source_id"] == [296, 586, 778] and
            retained == frame["retained_source_id"] == [1042], "Derived last-parent outcome")
    require(set(excluded).isdisjoint(PRECEDING_EXCLUDED_SOURCE_ID + [120]), "New cuts are disjoint from inherited cuts")
    require(PROFILE_INPUT_HASH == profile["input_sha256"], "Final complete consumed classification input manifest")
    expected_shards = {part["file"]: part["compressed_sha256"] for summary in profile["candidate"]
                       for part in summary["storage"]["part"]}
    require(SHARD_INPUT_HASH == expected_shards and len(SHARD_INPUT_HASH) == 7, "All seven independently decoded shard identities")
    RESULT.update({key: value for key, value in frame_statistics.items() if key != "linear_programs_run_count"})
    RESULT.update({"profile_statistic": statistics, "producer_linear_programs_run_count": frame_statistics["linear_programs_run_count"],
                   "excluded_source_id": excluded, "retained_source_id": retained,
                   "verified_shard_sha256": dict(SHARD_INPUT_HASH), "independent_stream_shard_byte_integrity_verified": True,
                   "all_cartesian_signatures_and_all_zero_omissions_checked": True,
                   "full_ordinary_rows_and_signed_norm_rows_checked": True,
                   "full_two_by_two_frame_reconstruction_checked": True,
                   "profile_audit_complete": True, "frame_audit_complete": True})


def main():
    output = WORK / "spectral_quadratic_field_last_audit.json"
    require(not output.exists(), "Audit output exists; exactly one new combined audit is authorized")
    RESULT["mode"] = "profile_and_frame"
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, WORK_LIMIT - time.process_time()))
    status = 1
    try:
        profile = read_json(PROFILE_NAME, PROFILE_SHA256, False)
        frame = read_json(FRAME_NAME, FRAME_SHA256, False)
        RESULT.update({"profile_file": PROFILE_NAME, "profile_sha256": PROFILE_SHA256,
                       "frame_file": FRAME_NAME, "source_sha256": FRAME_SHA256,
                       "artifact_sha256": {PROFILE_NAME: PROFILE_SHA256, FRAME_NAME: FRAME_SHA256}})
        environment = prepare_profile(profile)
        inventory = prepare_frame(frame, profile)
        permanent_parsed = set(PARSED)
        for summary, frame_parent in zip(profile["candidate"], frame["candidate"]):
            RESULT["candidate"].append(process_parent(summary, frame_parent, environment, inventory[summary["source_id"]]))
            RESULT["completed_source_id"] = [row["source_id"] for row in RESULT["candidate"]]
            RESULT["pending_source_id"] = [sid for sid in SELECTED if sid not in RESULT["completed_source_id"]]
            RESULT["active_source_id"] = RESULT["active_support_case_index"] = None
            for name in list(PARSED):
                if name not in permanent_parsed:
                    del PARSED[name]
        finish_audit(profile, frame)
        signal.setitimer(signal.ITIMER_PROF, 0)
        RESULT["complete_frozen_incoming_scope_verified"] = True
        RESULT["all_selected_parents_audited"] = True
        RESULT["audit_complete"] = True
        RESULT["audit"] = "pass"
        status = 0
    except BudgetExpired:
        status = 1
        RESULT["failure"] = "Whole-process working CPU budget expired; combined audit incomplete"
        RESULT["audit"] = "incomplete"
    except Exception as exc:
        status = 1
        RESULT["failure"] = type(exc).__name__ + ": " + str(exc)
        RESULT["audit"] = "fail"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        if RESULT["failure"] is not None:
            for key in ("audit_complete", "profile_audit_complete", "frame_audit_complete",
                        "all_selected_parents_audited", "complete_frozen_incoming_scope_verified"):
                RESULT[key] = False
        RESULT["completed_source_id"] = [row["source_id"] for row in RESULT["candidate"]]
        RESULT["pending_source_id"] = [sid for sid in SELECTED if sid not in RESULT["completed_source_id"]]
        if RESULT["active_source_id"] in RESULT["completed_source_id"]:
            RESULT["active_source_id"] = RESULT["active_support_case_index"] = None
        RESULT["auditor_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        RESULT["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
        with output.open("x", encoding="utf-8") as stream:
            json.dump(RESULT, stream, indent=2)
            stream.write("\n")
        print(json.dumps({key: value for key, value in RESULT.items() if key not in
                         ("candidate", "verified_profile_input_sha256", "verified_frame_input_sha256",
                          "verified_frame_scope_input_sha256")}, indent=2))
        print(json.dumps({"elapsed_cpu_seconds_including_import_and_artifact_output": time.process_time()}))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
