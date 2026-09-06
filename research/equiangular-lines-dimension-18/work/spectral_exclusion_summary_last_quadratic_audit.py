"""Independent B26 frozen-input, complete-parent and union metadata audit.

Static preparation only until all final evidence groups, main artifacts and
the CPU budget are accepted. No producer, old verifier, gzip decoder or
mathematical reconstruction is imported or executed.
"""

import time
import hashlib
import json
from pathlib import Path
import resource
import signal


WORK = Path(__file__).resolve().parent
PREFIX = "spectral_exclusion_summary_last_quadratic"
BASE = "spectral_exclusion_summary_pair_extension"
SOURCE = "spectral_general_enum.json"
SOURCE_SHA = "6dbe5caf043b16e2a71732d5bc16512c5dc18a5d4267b6e12238c482e248918e"
BASE_FILES = {
    BASE + ".py": "ba57281cce1d3b1136cbddbc1beaa7130ba549fe54c2771a55de2261e8cec8d5",
    BASE + ".json": "8b32879e1c83581c497c2ece7700f28bd7973a589611f07ae786a0b7579d623e",
    BASE + "_input.json": "7b39c00fffb81eb3c3d55a982d85e0ab5b1ce55cb51c0f021be52a980147652a",
    BASE + ".md": "4cf8abbf276924b79a768d9b69d0f2a2a095672fa9c472f981d79e7c6c958fa1",
    BASE + "_audit.py": "a664e82677e622c672dcece6bb9f0d8cb51e3558d44c5a18d6d23f8f58f692d2",
    BASE + "_audit.json": "61900ec6285034772f8c0664af3e37effa7c06acb024017b1bb0568db75be05a",
}
LAST = "spectral_quadratic_field_last"
PAIR4 = "spectral_integer_source4_preflight"
PAIR13 = "spectral_quadratic_field_no_integer_source13"
PAIR79 = "spectral_quadratic_field_pair_support_79_preflight"
PAIR968 = "spectral_quadratic_field_no_integer_source968_preflight"
METHOD = ["quadratic_field_norm_frame_last", "integer_zero_projector_rank_source4", "quadratic_field_four_regime_source13",
          "quadratic_field_eigenvector_congruence_source79", "quadratic_field_count_integrality_source968"]
LAST_ORDER = [296, 586, 778, 1042]
LAST_SELECTED = set(LAST_ORDER)
EXPECTED_CUT = [{296, 586, 778}, {4}, {13}, {79}, {968}]
UPPER_BOUND_NAVIGATION = "../output/upper-bound.md"
UPPER_BOUND_NAVIGATION_SHA = "277f611f4195cbc7621257657c830ae647c453489d52123e427b655d079d5881"
ARTIFACT = {
    "spectral_exclusion_summary_last_quadratic.py": "b40d657a7c249a7f93a69a56123994ac829fc6b8a792f1de2ff18913fd9b3bd0",
    "spectral_exclusion_summary_last_quadratic.json": "d5bd2dca05d671608ce7e7983419a16c25a232bc516a4be1e782d1fb788b50e3",
    "spectral_exclusion_summary_last_quadratic_input.json": "6619fbdc433e6d13975190f32905f39bbd795810177f84e137bd7f268a6ed8b6",
    "spectral_exclusion_summary_last_quadratic.md": "51016b2cb5f5fa06dd7b208de19fdf8bb6b6bc49d8d406105bf34084e40a53c6"
}
FINAL_EVIDENCE = {
    "spectral_integer_source4_preflight.json": "99035b4ec303674df6f795d5b007c1b0ef700a7187813fd8538ba051444d6802",
    "spectral_integer_source4_preflight.md": "fd0749d8d46465ee936f0c796c5bffd6d0a13e7fbcc538e923d04dffaa22a4b2",
    "spectral_integer_source4_preflight.py": "047213cdf16cc94b07bc22efd10d6e28fd38e11bb8567976698bd8632374fe11",
    "spectral_integer_source4_preflight_audit.json": "a6251351e57372925d3830b5a7bc4237d1b2b22f4b3ae0a39d2fa4ee19cfed6e",
    "spectral_integer_source4_preflight_audit.py": "28d67996d187cc0bdd698b423a45fa1f51ca8fe5707bf08eeb58a82c5e9cab42",
    "spectral_integer_source4_preflight_run.log": "1b7533cc3b340b963b1036ba5a70c2f6e3c29ed7f0f47e26f722b97d53e95dc4",
    "spectral_integer_source4_preflight_theory_audit.md": "2254c82997d686ed71dea47354e9f1dc1b1e02ea7f3ff9985eb1d4cbb87d6a6d",
    "spectral_quadratic_field_last_audit.json": "0a228e3115e38489cb8cfc0c078f0a1feafbe04d13e384f8829a3ff1721c4daf",
    "spectral_quadratic_field_last_audit.py": "fd89eaacf67a64b93b9bf1f1d68c3fb58c62a56135587a77bf32383001b61fe8",
    "spectral_quadratic_field_last_audit_run.log": "c6696537b0ec011c6343839ab901fc17d8b38f7b5ef209eaaee08ca46cbf67bb",
    "spectral_quadratic_field_last_audit_time.txt": "577866b363c461ad26c20842ff41e292957995c4ee9ff2dae3de097d92de60be",
    "spectral_quadratic_field_last_codec.py": "e571ecc4f2bdf58ee0fceed100e722d78d127c5322320753688cf196831a5374",
    "spectral_quadratic_field_last_codec_roundtrip.json": "c587f3c1ac02ead4456d840d169e191d46a92b9126240769ede7caf1827acb8f",
    "spectral_quadratic_field_last_codec_roundtrip.py": "a39b977c2804763b493c94c4f4f8f063a51bfec1bfa4514f781d83f579c5b2d9",
    "spectral_quadratic_field_last_codec_roundtrip_boundary_part_000000.json.gz": "6dd0f134aa998545007ac9d38356b1c07064c60e9d99a2a73f4b31b8f994276b",
    "spectral_quadratic_field_last_codec_roundtrip_boundary_part_000001.json.gz": "f905087d1ea754167a8482b65b5d6371f58c45835631cd65008da0ee360a14fc",
    "spectral_quadratic_field_last_codec_roundtrip_run.log": "c5cbbd1fdf38bcb318114eb70c515c0f6327ed8290c38931310bb2d1751ccac8",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000000.json.gz": "e5e7dff0d4a56ece31aa8ee34b03f5046869e6b463e5649b6cf09f50204fdb53",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000001.json.gz": "eec38693b9b31cdff70c9369e27c2fef8b50d31265083965dbbfabb79a0aec46",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000002.json.gz": "479440c4fe399efc690e030132873ee66fe08131cea62327390593264938f9a7",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000003.json.gz": "67df6e5a67bcb6e37795872aa20cd5274d589b9ad37004cced17a76eadfa7218",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000004.json.gz": "fad9d88d8865f9c99887c14080d41c71d4e4731d3714bb1333a1a53ee31fddfe",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000005.json.gz": "152ac30681fc363df2c22e500c48b58dc119bdf9b36223f4dccdb909dd400ff8",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000006.json.gz": "b54c8f4d9789351df1bddf09309f20da2d81c44c3c052d5cead1a9a23c3d5d61",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000007.json.gz": "d509dc58905de0d90e9050a69860500be9f5fb7ebeae7690e380912aad7d470b",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000008.json.gz": "aab0295c72a2794102228e2c395417f194df464257324bcd45f3ec5f0d9a908d",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000009.json.gz": "5de6cbd083f372c479b9c28b6ea054502bf46c1d1e7d93d3bc79ff07896f9d2c",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000010.json.gz": "be2dddcf25a9c8805eb1b540d3c8048f4bf6469e41b9d8b219a80711e3db6254",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000011.json.gz": "edaaf5abff9b37e81ff43ce84c8ed25e60ba0f9313c92b9003ddd0ff6776feae",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000012.json.gz": "1bdf354d9e8f01bb3247e014db53d781517c64865764a4edbab0c9e34eb409e2",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000013.json.gz": "9dbc269cc9307014ed435cab6bb46ab50beaed612e7fa60a6cfff43d160f252d",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000014.json.gz": "4df5d31de358ccf88d5fdbd876249e18b37f9e2a25d575346d2eb5ac9f0c010e",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000015.json.gz": "9540d8da525031a4c5b9a057ae3914586440f402f6c9b3774e5c36a5e3ed9f20",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000016.json.gz": "f8246e335bf4d77673b12b4d099dd8a0a48f18a2d65b16d325537f1051a76d69",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000017.json.gz": "60d63e867115ad2d7a8fe19bf1b011fa23ccdbce83a54e73d51458df8878aa65",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000018.json.gz": "b89913b77393857b81689fa14f90e65e202757ad5c75b2ed45fcf5ad8b092c18",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000019.json.gz": "73f5e6193024615658292c21fc713300f0a7e20331657cdb84071aed1b129272",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000020.json.gz": "d0427a97fefa0d5dca1b3df588e66e2f5375df6cca1902f836d8815794392538",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000021.json.gz": "108601de7a7292e72fcfabd5ee1270c24eacdc310c2da96547bf0dff0fcf6ec4",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000022.json.gz": "d0282e9f337367c03e65d8cf7f8f65beff12cc7449ab4bc6fdcd37543d02586e",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000023.json.gz": "3094d5336ef3f6e1ed4a218c149685cda9be0cfa55d56a61adf6e85e293b36a8",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000024.json.gz": "14e6a1b75033c0af360821c38ef795354fadd4602ff97cb18f75c8f1111f1f5d",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000025.json.gz": "613d68a6bc215c99e9952db2ab03ec9ca7d63983f0f9519c2a51e192e0f97b2d",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000026.json.gz": "ee5cd12e1d147adbc68713393f52b93a076db8221dd1b0ecbc1f45063e5e771f",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000027.json.gz": "e19d4249c7e3aa735527ef463bcfefd0a2e623409e4d55563e4d63dacded9dc2",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000028.json.gz": "e058968b689a3f5bc81e16bece23d540e7f51c897bf96eb8930d493e31ab4de9",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000029.json.gz": "d2e6cc51642f0c29c2b73c2ac6a7bdf50c2ca00e97131221cd220f423aa4235c",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000030.json.gz": "9a8e2022181dd747c78999992abe4cfbe3253bec11756cfa76340278eeb82d14",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000031.json.gz": "5ea550ba7adb7c8b615d83bb82cfdf16331ae6387617a809e7603339fdca772a",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000032.json.gz": "e1e12fa6d8069c2284b7b0b478cef407a129a02e390acded7b72b163f5b749f7",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000033.json.gz": "5d887f35fcb113ea395f291e84360d801a972e8e7f44f3e8d11e26e782c90ee6",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000034.json.gz": "979ba589ba4a36ccb076a58b20d5c3e2d441e354da96302a18798076976a9f21",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000035.json.gz": "7b0bb06120085581ec9c034107d8c6984be1f1bf990a471230373fe227d68284",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000036.json.gz": "599a7aa9f5c3523677586c7d3bcff79a5576c30e0e3036bbbac745c26b8f764d",
    "spectral_quadratic_field_last_codec_roundtrip_small_part_000037.json.gz": "4b1806a4927af60384216ef823cfde60691e0aaf6b126f1a42f851c4f9cab497",
    "spectral_quadratic_field_last_codec_roundtrip_time.txt": "cb6d4ee74e1b490541269cd4d904bcc6a3fcc75e1f5ac296ff48c7a79a2b51f4",
    "spectral_quadratic_field_last_frame.json": "96d93ac8cd3f81095270807144fd2aa2c107ed454d9831b4a9c422659e115cae",
    "spectral_quadratic_field_last_frame.py": "e5d3ec5f14d8360095686bc66030f36749f57909edf6269b9b0fbd574d6be2c4",
    "spectral_quadratic_field_last_frame_run.log": "50dee9be9b3a7ea720858a1d3263f734b61311cdf0034a945b527ae9580caf5b",
    "spectral_quadratic_field_last_frame_scope.json": "aa5b5b763b1be4293e0245334a2f5423630f065b79a1872efb0c7ae6a5603c70",
    "spectral_quadratic_field_last_frame_scope.py": "4f141e163aa7c13b91994c33998a8dffc123f1245fec09e6f559244e76ff2006",
    "spectral_quadratic_field_last_frame_scope_run.log": "fae34c89c4081eef917c4fe23528b396b1850d29fb49756c8e7e4738900263fa",
    "spectral_quadratic_field_last_frame_scope_time.txt": "8f28adb19c9505d81fbdbf664d0414e045f60a8a047b5a11a1a41364a4f7c4d0",
    "spectral_quadratic_field_last_frame_time.txt": "14127f3b41edc79430939c09cb01b60e00dbdfbbc42da8e5af5e813b37bb225c",
    "spectral_quadratic_field_last_input.json": "0ac1128d56211d955a88587310cdd44eebbc94cb0969304b942c5cc2f532f2dd",
    "spectral_quadratic_field_last_plan.md": "aeef78ed283d96b19510d4a9c8065ad4249357e74db2728c672252895782b18f",
    "spectral_quadratic_field_last_profile.json": "9146a093da675ec4309812c171c1fd58d3a2828ef4be26f50539bc2b3331133b",
    "spectral_quadratic_field_last_profile.md": "02d17456ddb73003bce8161e9e10aa57b5b048cc1bb6810c894d317fd3a7f14a",
    "spectral_quadratic_field_last_profile.py": "1f44e49d664706645f6fa142183d4fcf2c9296de9774dae8960c33c6dc06b48e",
    "spectral_quadratic_field_last_profile_run.log": "8fe2c1a5a9f80e9b72b84a10773e7dd201fd5b49f9e63b4f2f175fd4c361f38c",
    "spectral_quadratic_field_last_profile_time.txt": "ed98f0465f05f9fe4120970edd07dcadb1791db9769bd94a7caf2bbf30131b4d",
    "spectral_quadratic_field_last_scope.json": "e0edb0f916bfbb0ceb927b9c7680039bc76b2c0f31eaccc32eea0f116e6025ab",
    "spectral_quadratic_field_last_scope.py": "922b7af4629c08f21e9e715345faaf23ce39a4f125b19d1389b6ad17eaf61df5",
    "spectral_quadratic_field_last_scope_run.log": "3244a936a906e9789a5c0f1e418d0df4c327d169a26b93806b318bc7e4037d56",
    "spectral_quadratic_field_last_scope_time.txt": "85cf097a1dd8161881c6eb7d6493ef86d8a148508909f1d30121b8cd05ca5bc4",
    "spectral_quadratic_field_last_source_1042_part_000000.json.gz": "28c8e3252c48bfb7b4a0c0b7b353ebae8eb8b18e14dd111b17840c82b6ca29cf",
    "spectral_quadratic_field_last_source_1042_part_000001.json.gz": "ed54f8cd8c49d8792ac40416668018df5cdf7bec779f6dc03c1d3139d37e2623",
    "spectral_quadratic_field_last_source_1042_part_000002.json.gz": "a62c8aa2b63d01bb1238f95a9e110564c7b0eed124283d1efd6db28dd742dc80",
    "spectral_quadratic_field_last_source_296_part_000000.json.gz": "87b8d08a603a5f1fe9e651ba864551befdb717b759a2d65f6dea1898c2193d3a",
    "spectral_quadratic_field_last_source_586_part_000000.json.gz": "6ffe2d51b75ede045a7c95fba29c02e94af858036af2f5b858d2d03b92dec829",
    "spectral_quadratic_field_last_source_778_part_000000.json.gz": "4299b5e88498e854f23c2bba0197decb36187f6d337ae1936f4d4464faa9f681",
    "spectral_quadratic_field_last_source_778_part_000001.json.gz": "a4ddd7ffa8f7efeea9816852a54e7ebaca691a6aa1210ae60ae217c274a6ce38",
    "spectral_quadratic_field_no_integer_source13.json": "82f22da4d7cda62e732161aafa2d5c23f7958f8e93f7718c42b8095c43b00a24",
    "spectral_quadratic_field_no_integer_source13.md": "e452f3e2e7772e95bd085ef22fcfb93d287dc62dcc1974f6448cc22899c5e075",
    "spectral_quadratic_field_no_integer_source13.py": "7c5d7875b2e6e2d50cae16ec8b511558b87eed55fc679ee043952d26aaeea952",
    "spectral_quadratic_field_no_integer_source13_numeric_audit.json": "e31acde91e720d033557eabb17a2320cf6f5e103bb71a646189cfbc0a2290a07",
    "spectral_quadratic_field_no_integer_source13_numeric_audit.py": "2df6186223ae3f9f39649e8f3f25b95c9099d94b1b7d9f8e14e7795f50db0cf7",
    "spectral_quadratic_field_no_integer_source13_theory_audit.md": "a507f35961e02469a8858b8b6a17a0e7dfc39df8326efbaf1044137636864193",
    "spectral_quadratic_field_no_integer_source968_preflight.json": "afceda4c9dc16008d6fed5d1aa9e5f5719602506ed3b465d55c4c6959d789da0",
    "spectral_quadratic_field_no_integer_source968_preflight.md": "259d4a19f2d39cd38cf2ae9cfe82f202203a86b77772687670ed9a88988ba755",
    "spectral_quadratic_field_no_integer_source968_preflight.py": "967851e3b15b131612b68dfbb434f29947bc8357e3a66e6528441b7345ead4b9",
    "spectral_quadratic_field_no_integer_source968_preflight_audit.json": "70de374a9b9dc63943ce6617a9e6cf260fbb986ed5254d56dca7917a2188c5c0",
    "spectral_quadratic_field_no_integer_source968_preflight_audit.py": "56f57f29f2750c34097f5258831c0e598ea516850697cecd1f0ef89453de8063",
    "spectral_quadratic_field_no_integer_source968_preflight_audit_run.log": "83374f24918df3aed679947b461409758d7f774c9c763b8cd076dabd6d29832e",
    "spectral_quadratic_field_no_integer_source968_preflight_closure.md": "333e41b567f4abfee5ced6c88c4c3f932b53933710bebee122ab9ea2006eef01",
    "spectral_quadratic_field_no_integer_source968_preflight_manifest.json": "fdd5af0e4cfc95df482f0dca3e09013bfab543901883f83d388795d704d425af",
    "spectral_quadratic_field_no_integer_source968_preflight_run.log": "38745e1d7593ee06f3ec6b29c8aea68f0e5d922a966c17d40ec61d3a6c0fa2c6",
    "spectral_quadratic_field_no_integer_source968_preflight_theory_audit.md": "37a4b17e9281e260320dc66ec6215024def067e3072c565762a9e7349751874e",
    "spectral_quadratic_field_pair_support_79_preflight.json": "0070dafddd6c1e6ff7ecaf09938321489cf70ca3c672b70f5bbae19345a9ae60",
    "spectral_quadratic_field_pair_support_79_preflight.md": "57515d04825614866c9994d386743ea0f6a93a23e2f7b2a34d629cb61d8c321f",
    "spectral_quadratic_field_pair_support_79_preflight.py": "992917cbe35d77a2fe4033b1fe5ad9403f242be4fc041f1b46f69f52a61031c6",
    "spectral_quadratic_field_pair_support_79_preflight_audit.json": "9bd3e6f8d88b4e45bae04b4051776423bc52a7b26f9b7dd9895e804a456ac435",
    "spectral_quadratic_field_pair_support_79_preflight_audit.py": "d806afe18c78284212ae32cea2f9b6c58db84405659ee6c7e637dc0676017483",
    "spectral_quadratic_field_pair_support_79_preflight_theory_audit.md": "a25be4abb9eba7484ac6b21299852a5e2cd2a9034d5feb47906785ec74d0067c"
}
ROOT_ACCEPTED_CUT = {4, 13, 79, 296, 586, 778, 968}
FINAL_READINESS_ACCEPTED = True
CPU_LIMIT = 2
WORKING_CPU_LIMIT = 1.5
EXPECTED_INPUT_COUNT = 2429
LAST_MANIFEST_SHA = "0ac1128d56211d955a88587310cdd44eebbc94cb0969304b942c5cc2f532f2dd"
COUNT968_MANIFEST_SHA = "fdd5af0e4cfc95df482f0dca3e09013bfab543901883f83d388795d704d425af"
SINGLETON_GROUPS = {
    "source4": [PAIR4 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_audit.py", "_audit.json", "_run.log")],
    "source13": [PAIR13 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_numeric_audit.py", "_numeric_audit.json")],
    "source79": [PAIR79 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_audit.py", "_audit.json")],
    "source968": [PAIR968 + suffix for suffix in (".py", ".json", ".md", "_theory_audit.md", "_closure.md", "_audit.py", "_audit.json", "_run.log", "_audit_run.log", "_manifest.json")],
}
CONDITIONAL_MM_INPUT_SHA256 = {
    "local_graph_three_double_k2_mm_c4_d4.md": "9c2d2dcbe0a9ee2c82ed15f4b6c9f4cda687b804b3c88bbf1e0bf96454e69b8e",
    "local_graph_three_double_k2_mm_c4_d4_projection_audit.md": "59d841c8910276552a76360420d02dffc0a83fcd5615390a6497a879ad81483b",
    "local_graph_three_double_k2_mm_c4_d4_root_audit.md": "e3e6a3d04d45e9b91d2802a7f8ece5f569a8c71c86351ed037139c291f5e5f07",
    "local_graph_three_double_k2_mm_c4_d4_terminal_audit.md": "8ca51e9d00d9b14856bf1102b7d663a5390ba302223404db84bd3653de15ee1a",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(values):
    result = set(values)
    assert len(result) == len(values), "Duplicate identity"
    return result


def indexed(rows):
    result = {row["source_id"]: row for row in rows}
    assert len(result) == len(rows)
    assert all(type(i) is int and 1 <= i <= 1718 for i in result)
    return result


def flags(row, names):
    for name in names:
        assert row[name] is True, name


def family(source_file, audit_file, selected, cut, metadata, detail):
    selected, cut = set(selected), set(cut)
    assert cut <= selected
    return {"selected": selected, "completed": selected, "pending": set(), "excluded": cut,
            "retained": selected - cut, "metadata": metadata,
            "parent_source_file": {i: source_file for i in selected},
            "coverage": {"source_file": source_file, "audit_file": audit_file,
                         "selected_source_id": sorted(selected), "completed_source_id": sorted(selected),
                         "pending_source_id": [], "excluded_source_id": sorted(cut),
                         "retained_source_id": sorted(selected - cut), "assessment_complete": True,
                         "independent_audit_complete": True, "completed_scope_assessment_complete": True,
                         "completed_scope_independent_audit_complete": True, **detail}}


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
        assert name in self.expected and not Path(name).is_absolute()
        if ".." in Path(name).parts:
            assert name == UPPER_BOUND_NAVIGATION and self.expected[name] == UPPER_BOUND_NAVIGATION_SHA
        self.required.add(name)
        if name not in self.raw:
            self.raw[name] = (WORK / name).read_bytes()
        if name not in self.checked:
            self.checked[name] = sha(self.raw[name])
            assert self.checked[name] == self.expected[name], name
        return self.raw[name]

    def get(self, name):
        assert name.endswith(".json"), "Compressed shard bytes may only be hashed"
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
    base, old_input, old_audit = [inputs.get(BASE + suffix) for suffix in (".json", "_input.json", "_audit.json")]
    flags(base, ("summary_complete", "source_enumeration_complete", "admissible_deletion_complete"))
    flags(old_audit, ("audit_complete", "freeze_recommended", "all_1718_coefficient_keys_and_complete_candidate_rows_verified",
                     "all_completed_parent_and_branch_identity_coverage_verified", "all_new_parent_exclusions_have_complete_independent_audit_coverage",
                     "historical_and_current_r1_classification_statuses_distinguished", "pending_parent_status_and_no_exclusion_verified"))
    assert base["source_sha256"] == old_audit["source_sha256"] == result["source_sha256"] == SOURCE_SHA
    assert base["input_sha256"] == old_input["input_sha256"] == old_audit["input_sha256"]
    assert len(old_input["input_sha256"]) == base["checked_input_file_count"] == old_audit["checked_input_file_count"] == 2315
    assert snapshot["embedded_utf8_file"] == old_input["embedded_utf8_file"] and len(snapshot["embedded_utf8_file"]) == 2
    inputs.bind_map(old_input["input_sha256"])
    previous = dict(old_audit["previous_sixty_six_file_sha256"])
    assert len(previous) == 66 and not set(previous) & set(BASE_FILES)
    previous.update(BASE_FILES)
    assert len(previous) == 72 and not set(previous) & set(snapshot["embedded_utf8_file"])
    assert old_audit["artifact_sha256"] == {name: digest for name, digest in BASE_FILES.items()
                                         if name not in (BASE + "_audit.py", BASE + "_audit.json")}
    assert old_audit["audit_script_sha256"] == BASE_FILES[BASE + "_audit.py"]
    inputs.bind_map(previous)
    assert result["previous_seventy_two_summary_files_unchanged"] is True
    assert result["source_file"] == SOURCE and result["source_count"] == 1718
    assert result["baseline_summary_file"] == BASE + ".json" and result["baseline_audit_file"] == BASE + "_audit.json"
    assert result["baseline_summary_sha256"] == snapshot["baseline_summary_sha256"] == BASE_FILES[BASE + ".json"]
    assert result["baseline_audit_sha256"] == snapshot["baseline_audit_sha256"] == BASE_FILES[BASE + "_audit.json"]
    source = inputs.get(SOURCE)
    assert source["complete"] is True and source["polynomial_count"] == len(source["polynomial"]) == 1718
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
    assert len(excluded) == base["unconditional_excluded_count"] == old_audit["unconditional_excluded_count"] == 1696
    assert len(remaining) == base["remaining_count"] == old_audit["remaining_count"] == 22
    assert result["baseline_excluded_count"] == 1696 and result["baseline_remaining_count"] == 22
    methods = {name: unique(ids) for name, ids in base["method_source_id"].items()}
    assert set().union(*methods.values()) == excluded and sum(map(len, methods.values())) == 1696
    for i, row in old_rows.items():
        assert row["remain"] == (i in remaining) and row["exclusion_method"] == [name for name, ids in methods.items() if i in ids]
    r1 = base["r1_quadratic_cumulative_coverage"]
    assert r1 == old_audit["r1_quadratic_cumulative_coverage"]
    assert r1["selected_parent_count"] == 28 and r1["completed_parent_count"] == 24 and r1["pending_parent_count"] == 4
    assert set(r1["pending_source_id"]) == LAST_SELECTED and r1["assessment_complete"] is r1["independent_audit_complete"] is False
    assert len(r1["norm_frame_excluded_source_id"]) == 16 and len(r1["norm_frame_retained_source_id"]) == 8
    return base, old_input, previous, old_rows, rows, coefficients, keys, methods, excluded, remaining


def ordinary(inputs, old_rows, i, record, coefficients, keys):
    name, digest = record["ordinary_record_file"], record["ordinary_record_sha256"]
    assert name == old_rows[i]["ordinary_record_file"] and digest == old_rows[i]["ordinary_record_sha256"]
    assert Path(name).stem == keys[i]
    inputs.bind(name, digest)
    saved = inputs.get(name)
    assert saved["complete"] is True and saved["F_coefficient"] == coefficients[i]
    assert saved["configuration"]["status"] == "rationally feasible" and saved["deck_size"] == len(saved["deck"])
    return saved


def quadratic_incoming(inputs, old_rows, i, stem, coefficients, keys):
    original, previous_audit = [inputs.get(stem + suffix) for suffix in ("_frame.json", "_audit.json")]
    flags(previous_audit, ("audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified", "all_selected_parents_audited"))
    parent, checked = [indexed(value["candidate"])[i] for value in (original, previous_audit)]
    flags(parent, ("complete",))
    assert parent["excluded"] is checked["excluded"] is False and checked["frame_audit"] == checked["profile_audit"] == "pass"
    ordinary(inputs, old_rows, i, parent, coefficients, keys)
    identities, retained = [], set()
    assert len(parent["branch"]) == len(checked["verified_inherited_branch"]) == checked["inherited_branch_count"]
    for bidx, (branch, audited_branch) in enumerate(zip(parent["branch"], checked["verified_inherited_branch"])):
        projection = branch["inherited_projection_identity"]
        assert projection == audited_branch["inherited_projection_identity"] and projection["inherited_branch_index"] == bidx
        inputs.bind(projection["source_file"], projection["source_sha256"])
        assert branch["before_field_allowed_deletion_index"] == audited_branch["before_field_allowed_deletion_index"]
        assert branch["omitted_all_zero_joint_class"] == audited_branch["omitted_all_zero_joint_class"]
        assert len(branch["leaf"]) == audited_branch["verified_joint_leaf_count"]
        states = []
        for leaf in branch["leaf"]:
            state = leaf["configuration"]["status"]
            assert state in ("infeasible", "rationally feasible")
            identities.append({"inherited_projection_identity": projection, **{name: leaf[name] for name in
                              ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index")}, "configuration_status": state})
            states.append(state == "infeasible")
            if state == "rationally feasible":
                retained.update(leaf["allowed_deletion_index"])
        assert branch["excluded"] is audited_branch["excluded"] is all(states)
    assert identities == checked["verified_leaf_identity"]
    assert len(identities) == checked["verified_joint_leaf_count"] == checked["joint_leaf_count_before_lp"]
    assert parent["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == sorted(retained)
    assert len(checked["inherited_support_rejected_branch"]) == checked["support_rejected_branch_count"]
    return parent, checked, identities


def last_r1(inputs, base, old_rows, coefficients, keys):
    p = bind_record(inputs, LAST + "_profile.json", "producer_sha256", LAST + "_profile.py")
    f = bind_record(inputs, LAST + "_frame.json", "producer_sha256", LAST + "_frame.py")
    a = bind_record(inputs, LAST + "_audit.json", "auditor_sha256", LAST + "_audit.py")
    for data in (p, f):
        flags(data, ("complete", "assessment_complete"))
        assert data["failure"] is None and data["independent_audit_complete"] is False
        assert data["selected_source_id"] == data["completed_source_id"] == LAST_ORDER
        assert data["pending_source_id"] == [] and data["completed_parent_count"] == 4
        assert data["uses_parent_union_as_feasibility_domain"] is data["combines_alternative_branches"] is False
    flags(p, ("parent_records_stored_losslessly", "collection_classification_complete"))
    flags(f, ("stream_shard_byte_integrity_verified", "full_cartesian_signature_and_all_zero_omission_verification",
              "full_certificate_verification_includes_omitted_rows"))
    flags(a, ("audit_complete", "profile_audit_complete", "frame_audit_complete", "complete_frozen_incoming_scope_verified",
              "all_selected_parents_audited", "full_ordinary_rows_and_signed_norm_rows_checked", "full_two_by_two_frame_reconstruction_checked",
              "all_cartesian_signatures_and_all_zero_omissions_checked", "independent_stream_shard_byte_integrity_verified", "collection_classification_complete"))
    assert a["audit"] == "pass" and a["failure"] is None
    assert a["selected_source_id"] == a["completed_source_id"] == LAST_ORDER and a["pending_source_id"] == []
    assert a["profile_file"] == LAST + "_profile.json" and a["frame_file"] == LAST + "_frame.json"
    assert a["artifact_sha256"] == {LAST + "_profile.json": a["profile_sha256"], LAST + "_frame.json": a["source_sha256"]}
    assert len(p["input_sha256"]) == 83 and len(f["input_sha256"]) == 94
    assert a["verified_profile_input_sha256"] == p["input_sha256"] and a["verified_frame_input_sha256"] == f["input_sha256"]
    inputs.bind(a["scope_file"], a["scope_sha256"])
    assert a["frame_scope_file"] == LAST + "_frame_scope.json"
    inputs.bind(a["frame_scope_file"], a["frame_scope_sha256"])
    scope = bind_record(inputs, a["frame_scope_file"], "producer_sha256", LAST + "_frame_scope.py")
    flags(scope, ("scope_complete", "stream_shard_byte_integrity_verified"))
    assert scope["input_sha256"] == a["verified_frame_scope_input_sha256"] and len(scope["input_sha256"]) == 9
    assert scope["selected_source_id"] == scope["completed_source_id"] == LAST_ORDER and scope["pending_source_id"] == []
    assert scope["failure"] is scope["active_source_id"] is None
    for name in ("linear_programs_run", "mathematical_certificate_replay_run", "field_norms_evaluated", "new_square_decisions_run"):
        assert scope[name] is False
    for name, size in (("frozen_b22_summary_artifact_sha256", 6), ("frozen_b23_artifact_sha256", 20),
                       ("frozen_b24_artifact_sha256", 18), ("frozen_b25_artifact_sha256", 18)):
        assert p[name] == a[name] and len(p[name]) == size
        inputs.bind_map(p[name])
    old_class = base["r1_quadratic_cumulative_coverage"]
    domain, preceding = unique(old_class["selected_source_id"]), unique(old_class["completed_source_id"])
    assert len(domain) == 28 and len(preceding) == 24 and preceding.isdisjoint(LAST_SELECTED) and preceding | LAST_SELECTED == domain
    assert a["full_r1_quadratic_domain_source_id"] == p["full_r1_quadratic_domain_source_id"] == sorted(domain)
    assert a["preceding_completed_source_id"] == sorted(preceding)
    assert a["preceding_excluded_source_id"] == old_class["norm_frame_excluded_source_id"]
    assert a["collection_completed_source_id"] == p["collection_completed_source_id"] == f["classification_collection_completed_source_id"] == sorted(domain)
    assert a["collection_pending_source_id"] == p["collection_pending_source_id"] == f["classification_collection_pending_source_id"] == []
    assert a["excluded_source_id"] == f["excluded_source_id"] == [296, 586, 778]
    assert a["retained_source_id"] == f["retained_source_id"] == [1042]
    parents, frames, audited, scopes = [indexed(data["candidate"]) for data in (p, f, a, scope)]
    assert set(parents) == set(frames) == set(audited) == set(scopes) == LAST_SELECTED
    leaves, retained, shard_map, storage_map = [], [], {}, {}
    projection_keys = ("inherited_branch_index", "support_case_index", "family", "source_file", "source_sha256", "projection_joint_class_index")
    widths, totals, partcounts = [9, 10, 9, 8], [6355682, 16315238, 26339077, 38855631], [1, 1, 2, 3]
    for pos, sid in enumerate(LAST_ORDER):
        parent, frame, checked, inventory = parents[sid], frames[sid], audited[sid], scopes[sid]
        flags(parent, ("complete",))
        flags(frame, ("complete",))
        assert checked["profile_audit"] == checked["frame_audit"] == "pass"
        assert checked["excluded"] is frame["excluded"] is (sid != 1042)
        ordinary(inputs, old_rows, sid, parent, coefficients, keys)
        assert frame["ordinary_record_file"] == parent["ordinary_record_file"] and frame["ordinary_record_sha256"] == parent["ordinary_record_sha256"]
        assert parent["support_rejected_branch"] == checked["inherited_support_rejected_branch"]
        assert parent["count"] == checked["profile_statistic"]
        storage = parent["storage"]
        assert storage == checked["verified_source_storage"] == inventory["source_storage"]
        assert storage["source_id"] == sid and storage["prefix"] == f"{LAST}_source_{sid}"
        assert storage["format"] == "json-utf8-gzip-stream-shard" and storage["version"] == 1
        assert storage["chunk_bytes"] == 16777216 and storage["part_count"] == len(storage["part"]) == partcounts[pos]
        assert storage["uncompressed_parent_byte_length"] == totals[pos]
        for index, part in enumerate(storage["part"]):
            assert part["part_index"] == index and part["file"] == f"{LAST}_source_{sid}_part_{index:06d}.json.gz"
            assert part["uncompressed_byte_length"] == min(16777216, totals[pos] - index * 16777216)
            name = part["file"]
            assert name not in shard_map
            inputs.bind(name, part["compressed_sha256"])
            assert len(inputs.read(name)) == part["compressed_byte_length"]
            assert f["input_sha256"][name] == scope["input_sha256"][name] == part["compressed_sha256"]
            shard_map[name] = part["compressed_sha256"]
        storage_map[str(sid)] = storage
        assert len(parent["branch_summary"]) == len(frame["branch"]) == len(checked["verified_inherited_branch"]) == len(inventory["branch"]) == checked["inherited_branch_count"]
        local, retained_types, omission_count = [], set(), 0
        for pb, fb, ab, sb in zip(parent["branch_summary"], frame["branch"], checked["verified_inherited_branch"], inventory["branch"]):
            projection = fb["inherited_projection_identity"]
            assert projection == {key: pb[key] for key in projection_keys} == ab["inherited_projection_identity"] == sb["inherited_projection_identity"]
            inputs.bind(projection["source_file"], projection["source_sha256"])
            assert fb["before_field_allowed_deletion_index"] == pb["allowed_deletion_index"] == ab["before_field_allowed_deletion_index"] == sb["before_field_allowed_deletion_index"]
            assert fb["omitted_all_zero_joint_class"] == ab["omitted_all_zero_joint_class"]
            assert len(fb["omitted_all_zero_joint_class"]) == sb["omitted_joint_leaf_count"]
            omission_count += len(fb["omitted_all_zero_joint_class"])
            assert len(fb["leaf"]) == len(sb["leaf"]) == ab["verified_joint_leaf_count"]
            statuses = []
            for index, (leaf, scope_leaf) in enumerate(zip(fb["leaf"], sb["leaf"])):
                assert leaf["joint_leaf_index"] == index
                assert scope_leaf == {**{key: leaf[key] for key in ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index")},
                                      "allowed_column_count": len(leaf["allowed_deletion_index"])}
                state = leaf["configuration"]["status"]
                assert state in ("infeasible", "rationally feasible")
                assert len(leaf["full_target"]) == widths[pos]
                assert len(leaf["full_column_by_allowed_index"]) == len(leaf["allowed_deletion_index"])
                assert all(len(column) == widths[pos] for column in leaf["full_column_by_allowed_index"])
                entry = {"inherited_projection_identity": projection, **{key: leaf[key] for key in
                         ("joint_leaf_index", "field_class_index_by_factor", "allowed_deletion_index")}, "configuration_status": state}
                local.append(entry)
                statuses.append(state == "infeasible")
                if state == "rationally feasible":
                    assert sid == 1042 and projection["inherited_branch_index"] == 0 and projection["projection_joint_class_index"] == 0 and index == 2
                    assert leaf["field_class_index_by_factor"] == [2]
                    assert leaf["allowed_deletion_index"] == [6, 13, 21, 22, 77, 82, 124, 170, 195, 257, 330, 381, 385, 458, 545, 605]
                    assert leaf["full_target"] == ["59", "0", "-531", "109", "1113", "-318", "-396", "0"]
                    retained_types.update(leaf["allowed_deletion_index"])
                    retained.append({"source_id": sid, **entry, "configuration": leaf["configuration"]})
            assert fb["excluded"] is ab["excluded"] is all(statuses)
        assert local == checked["verified_leaf_identity"] and len(local) == checked["verified_joint_leaf_count"] == inventory["live_leaf_count"]
        assert frame["retained_union_deletion_index"] == checked["retained_union_deletion_index"] == sorted(retained_types)
        stat = checked["frame_statistic"]
        assert stat["completed_parent_count"] == 1 and stat["completed_joint_leaf_count"] == len(local)
        assert stat["completed_allowed_column_count"] == inventory["allowed_column_use_count"] == sum(len(row["allowed_deletion_index"]) for row in local)
        assert stat["completed_norm_frame_row_count"] == inventory["total_norm_row_count"]
        assert stat["completed_all_zero_omission_count"] == omission_count
        assert stat["rational_witness_count"] == sum(row["configuration_status"] == "rationally feasible" for row in local)
        assert stat["farkas_certificate_count"] == len(local) - stat["rational_witness_count"]
        leaves.extend({"source_id": sid, **row} for row in local)
    assert shard_map == a["verified_shard_sha256"] and len(shard_map) == 7
    statistic_keys = ("completed_parent_count", "completed_joint_leaf_count", "completed_allowed_column_count", "completed_norm_frame_row_count",
                      "rational_witness_count", "farkas_certificate_count", "retained_union_type_count", "retained_leaf_weighted_type_count",
                      "completed_all_zero_omission_count", "strict_same_sign_norm_certificate_count")
    assert [a[key] for key in statistic_keys] == [f[key] for key in statistic_keys] == [4, 2008, 2554, 2918, 1, 2007, 16, 16, 20219, 1837]
    assert len(leaves) == 2008 and len(retained) == 1
    assert a["fractional_rational_witness_count"] == a["rational_witness_full_two_by_two_frame_identity_count"] == 1
    assert a["producer_linear_programs_run_count"] == f["linear_programs_run_count"] == 171
    profile_keys = ("completed_parent_count", "completed_quadratic_factor_count", "inherited_branch_count", "support_rejected_branch_count",
                    "inherited_union_type_count", "inherited_branch_weighted_type_count", "factor_and_branch_weighted_type_count", "field_class_count",
                    "joint_leaf_count_before_lp", "omitted_all_zero_joint_leaf_count", "joint_leaf_weighted_type_count_before_lp", "square_comparison_count",
                    "positive_square_certificate_count", "negative_square_certificate_count", "zero_factor_type_count", "completed_cartesian_signature_count",
                    "completed_cartesian_allowed_index_entry_count")
    assert a["profile_statistic"] == {key: p[key] for key in profile_keys}
    assert [p[key] for key in profile_keys] == [4, 6, 9, 4, 1724, 2420, 3534, 1760, 2008, 20219, 2554, 205446, 1745, 203701, 29, 22227, 4249]
    metadata = {sid: {"retained_union_deletion_index": frames[sid]["retained_union_deletion_index"]} for sid in LAST_ORDER}
    return family(LAST + "_frame.json", LAST + "_audit.json", LAST_ORDER, {296, 586, 778}, metadata,
                  {"completion_kind": "independently audited saved numerical certificates with compressed profile byte bindings",
                   "scope_file": a["scope_file"], "frame_scope_file": a["frame_scope_file"], "full_r1_domain_source_id": sorted(domain),
                   "previous_completed_source_id": sorted(preceding), "cumulative_completed_source_id": sorted(domain), "cumulative_pending_source_id": [],
                   "cumulative_classification_complete": True, "verified_leaf_identity": leaves,
                   "verified_compressed_shard_sha256": shard_map, "verified_source_storage": storage_map,
                   "compressed_profile_decompressed_by_summary": False, "retained_primal_leaf": retained,
                   "statistic": {key: a[key] for key in statistic_keys}, "profile_statistic": a["profile_statistic"],
                   "integer_rational_witness_count": 0, "fractional_rational_witness_count": 1,
                   "historical_profile_and_frame_independent_audit_complete": False})


def source4(inputs, old_rows, coefficients, keys):
    p = bind_record(inputs, PAIR4 + ".json", "producer_sha256", PAIR4 + ".py")
    a = bind_record(inputs, PAIR4 + "_audit.json")
    flags(p, ("complete", "parent_excluded", "no_solver_kernel_or_sign_search"))
    flags(a, ("audit_complete", "parent_excluded", "independent_standard_library_verifier",
              "all_three_inherited_joint_classes_accounted_for", "support_case1_exactly_general_joint_class0",
              "raw_F_characteristic_and_minimal_polynomial_identity_verified", "prior_rejected_branch_status_and_identity_verified"))
    assert p["source_id"] == a["source_id"] == 4 and a["audit"] == "pass"
    assert p["audit_status"] == "pending-independent"
    assert p["input_sha256"] == a["input_sha256"] and len(p["input_sha256"]) == 9
    assert set(a["artifact_sha256"]) == {PAIR4 + suffix for suffix in (".py", ".json", "_audit.py")}
    assert a["artifact_sha256"][PAIR4 + ".py"] == p["producer_sha256"]
    identity = p["identity"]
    assert identity == a["identity"] and identity["spectrum_key"] == keys[4]
    ordinary(inputs, old_rows, 4, identity, coefficients, keys)
    assert identity["integer_spectrum_id"] == 28 and identity["general_joint_class_count"] == 3
    assert identity["general_retained_joint_class_index"] == [0, 1]
    assert identity["support_retained_case_index"] == [1] and identity["support_retained_joint_class_index"] == [0]
    allowed = [3, 4, 13, 20, 28, 43]
    assert identity["allowed_deletion_index"] == allowed
    g, ga, s, sa = [indexed(inputs.get(name)["candidate"])[4] for name in
                   ("spectral_rank_one_general.json", "spectral_rank_one_general_audit.json",
                    "spectral_projection_support.json", "spectral_projection_support_audit.json")]
    assert g["record_file"] == ga["record_file"] == identity["ordinary_record_file"]
    assert g["record_sha256"] == ga["record_sha256"] == identity["ordinary_record_sha256"]
    assert len(g["joint_class"]) == ga["joint_branch_count"] == 3
    assert g["excluded"] is False and g["rationally_feasible_joint_class_index"] == [0, 1]
    assert [j["allowed_deletion_index"] for j in g["joint_class"]] == [allowed, [0, 12, 22, 45], [5, 30]]
    assert [j["configuration"]["status"] for j in g["joint_class"]] == ["rationally feasible", "rationally feasible", "infeasible"]
    assert s["complete"] is True and sa["audit"] == "pass"
    assert len(s["case"]) == 3 and s["projection_branch_count"] == sa["projection_branch_count"] == 2
    assert s["case"][1]["allowed_deletion_index"] == allowed and s["case"][1]["excluded"] is False
    assert s["case"][2]["allowed_deletion_index"] == [0, 12, 22, 45] and s["case"][2]["excluded"] is True
    rejected = p["prior_rejected_branch"]
    assert rejected == a["prior_rejected_branch"]
    assert [j["joint_class_index"] for j in rejected] == [1, 2]
    assert [j["allowed_deletion_index"] for j in rejected] == [g["joint_class"][j]["allowed_deletion_index"] for j in (1, 2)]
    assert rejected[0]["forced_support"] == 18 and rejected[0]["square_trace_gap"] == 32
    assert rejected[1]["certificate"] == [2, 0, 0, 1, -3] and rejected[1]["margin"] == -897
    assert p["spectrum"]["F_coefficient_descending"] == coefficients[4]
    assert p["deletion"]["Q_target"] == a["deletion_target_reconstructed_from_x_variable_cofactors"] == [59, -59, -531, 77, 364]
    assert p["deletion"]["type"] == a["all_six_allowed_deletion_types_verified"]
    assert [j["deletion_index"] for j in p["deletion"]["type"]] == allowed
    obstruction = {"projector11_rank": 13, "projector11_denominator": 448,
                   "projector11_polynomial_descending": [1, -35, 313, 459, -10530], "positive_diagonal": "1/4",
                   "support_count": 52, "zero_count": 7, "remaining_gram_rank_bound": 5, "gram_trace": 35,
                   "gram_squared_trace": 217, "rank_bound": "175/31", "integer_gap": 140}
    assert p["obstruction"] == a["obstruction"] == obstruction
    return family(PAIR4 + ".json", PAIR4 + "_audit.json", {4}, {4}, {4: {"retained_union_deletion_index": []}},
                  {"completion_kind": "independently audited complete-branch zero-projector principal Gram rank contradiction",
                   "inherited_identity": identity, "prior_rejected_branch": rejected,
                   "complete_count_row_count": 5, "complete_count_column_count": 6, "rank_obstruction": obstruction,
                   "historical_producer_audit_status": "pending-independent", "whole_parent_excluded": True})


def source13(inputs, old_rows, coefficients, keys):
    p = bind_record(inputs, PAIR13 + ".json", "producer_sha256", PAIR13 + ".py")
    a = bind_record(inputs, PAIR13 + "_numeric_audit.json", "auditor_sha256", PAIR13 + "_numeric_audit.py")
    flags(p, ("assessment_complete", "parent_excluded"))
    flags(a, ("audit_complete", "parent_excluded", "complete_incoming_coverage_verified", "all_four_prescribed_regimes_excluded", "standard_library_only"))
    assert p["source_id"] == a["source_id"] == 13 and a["audit"] == "pass"
    assert p["failure"] is a["failure"] is None and p["independent_audit_complete"] is False
    inputs.bind(PAIR13 + "_theory_audit.md", a["theory_audit_sha256"])
    assert p["input_sha256"] == a["verified_producer_input_sha256"]
    assert len(p["input_sha256"]) == a["verified_producer_input_count"] == 39
    assert len(a["input_sha256"]) == a["input_count"] == 41
    assert set(a["artifact_sha256"]) == {PAIR13 + suffix for suffix in (".py", ".json")}
    assert a["input_sha256"] == {**p["input_sha256"], **a["artifact_sha256"]}
    c, binding = p["certificate"], p["certificate"]["binding"]
    assert len(c) == a["verified_producer_certificate_field_count"] == 43 and binding["complete_incoming_coverage_verified"] is True
    merged = {}
    for mapping in binding["input_maps"].values():
        for name, digest in mapping.items():
            assert name not in merged or merged[name] == digest
            merged[name] = digest
        inputs.bind_map(mapping)
    assert len(merged) == a["verified_incoming_map_union_count"] == 35
    parent, checked, identities = quadratic_incoming(inputs, old_rows, 13, "spectral_quadratic_field", coefficients, keys)
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_two",
                  "source_file": "spectral_low_rank_projection_screen_record/source-13.json",
                  "source_sha256": "d001ef14a2a25a18cb50174494df61e44b37ff8b932455a5ced7febd9fda0cd6", "projection_joint_class_index": 3}
    allowed = [1, 2, 7, 11, 13, 19, 27]
    expected = [{"inherited_projection_identity": projection, "joint_leaf_index": 0, "field_class_index_by_factor": [0],
                 "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}]
    assert identities == binding["verified_leaf_identity"] == a["verified_leaf_identity"] == expected
    assert binding["inherited_projection_identity"] == projection and binding["allowed_deletion_index"] == allowed
    assert binding["verified_inherited_branch"] == checked["verified_inherited_branch"]
    assert binding["inherited_support_rejected_branch"] == checked["inherited_support_rejected_branch"] == []
    assert binding["ordinary_record_file"] == parent["ordinary_record_file"] and binding["ordinary_record_sha256"] == parent["ordinary_record_sha256"]
    leaf = parent["branch"][0]["leaf"][0]
    assert c["full_column_by_allowed_index"] == [list(map(str, column)) for column in leaf["full_column_by_allowed_index"]]
    assert c["full_target"] == leaf["full_target"] == ["59", "-59", "-413", "351", "154", "-128", "0"]
    assert len(c["full_column_by_allowed_index"]) == 7 and all(len(column) == 7 for column in c["full_column_by_allowed_index"])
    assert a["full_count_matrix_shape"] == [7, 7] and a["independent_count_minor_determinant"] == "68"
    for name in ("affine_dimension", "affine_origin", "augmented_rank", "coefficient_rank", "f_direction", "g_direction",
                 "prescribed_count_regime", "unordered_type_kernel", "minimal_derivative_at_rational_eigenvalue",
                 "weighted_basis_matrix", "weighted_trace_matrix", "weighted_rational_projector_diagonal_by_eigenvalue"):
        assert c[name] == a[name]
    assert c["coefficient_rank"] == c["augmented_rank"] == 5 and c["affine_dimension"] == 2
    assert c["forced_type13_count"] == "18"
    assert c["type13_count_multiplier"] == ["-52/17", "0", "0", "8/17", "7/17", "4/17", "-1/17"]
    assert [(regime["f"], regime["g"]) for regime in c["prescribed_count_regime"]] == [(6, 2), (4, 3), (2, 4), (3, 4)]
    assert c["beta_ascending"] == leaf["factor_frame"][0]["beta_ascending"]
    assert len(c["unordered_type_kernel"]) == a["verified_weighted_unordered_kernel_count_including_diagonal"] == 28
    assert a["verified_beta_square_identity_count"] == 7
    assert [row["g"] for row in c["gram_span"]] == [2, 3, 4]
    for row in c["gram_span"]:
        fixed = a["independent_fixed_gram_data"][str(row["g"])]
        for left, right in (("gram_matrix", "gram"), ("inverse_matrix", "inverse"), ("all_positive_all_ones_norm", "ones_norm_squared")):
            assert row[left] == fixed[right]
    for label, pairs in (
            ("g2", (("all_ones_quadratic_form_upper", "all_ones_upper"), ("type11_pair_sum_inner_product", "pair_cross"),
                    ("negative_pair_sum_norm", "pair_sum_negative_norm"), ("projection_norm", "q_norm_squared"),
                    ("residual_block_diagonal", "residual_diagonal"), ("residual_block_off_diagonal_upper", "residual_off_upper"))),
            ("g3", (("v_rank_upper", "V_rank_upper_bound"), ("v_rank_lower", "rank_lower_bound"), ("total_nullity_upper", "nullity_upper_bound"),
                    ("type13_projection_norm", "p_norm_squared"), ("type13_residual_norm", "type13_residual_norm_squared"),
                    ("type13_v_block_off_diagonal_values", "type13_V_offdiagonal"), ("type13_count", "type13_count"))),
            ("g4", (("type19_forced_cross_sum", "required_cross_sum"), ("type19_maximum_cross_sum", "maximum_cross_sum"),
                    ("type27_sum_norm", "p_sum_norm_squared"), ("type13_norm", "type13_norm_squared"),
                    ("actual_type19_norm", "type19_actual_norm_squared"), ("forced_type19_norm", "type19_forced_norm_squared"), ("norm_gap", "norm_gap")))):
        for left, right in pairs:
            assert c[label + "_certificate"][left] == a[label + "_scalar_audit"][right]
    g3p, g3a = c["g3_certificate"]["prescribed_k_case"], a["g3_scalar_audit"]["k_cases"]
    assert len(g3p) == len(g3a) == 4
    for original, verified in zip(g3p, g3a):
        for left, right in (("k", "k"), ("projection_inner_product_with_p", "projection_inner_product_with_p"),
                            ("required_residual_product", "required_residual_product"), ("projection_norm", "projection_norm_squared"),
                            ("residual_norm", "residual_norm_squared")):
            assert original[left] == verified[right]
    assert a["g2_scalar_audit"]["all_ones_upper"] == "-6/7"
    assert a["g3_scalar_audit"]["rank_lower_bound"] == 12 and a["g3_scalar_audit"]["V_rank_upper_bound"] == 8
    assert a["g4_scalar_audit"]["type19_actual_norm_squared"] == "30/13" and a["g4_scalar_audit"]["type19_forced_norm_squared"] == "4/13"
    assert a["unknown_projector_matrix_constructed"] is False
    return family(PAIR13 + ".json", PAIR13 + "_numeric_audit.json", {13}, {13}, {13: {"retained_union_deletion_index": []}},
                  {"completion_kind": "independently audited complete-leaf count reduction and four analytic geometry regimes",
                   "verified_leaf_identity": expected, "inherited_support_rejected_branch": [],
                   "complete_count_row_count": 7, "complete_count_column_count": 7, "row_rank": 5, "affine_dimension": 2,
                   "forced_type13_count": 18, "type13_count_multiplier": c["type13_count_multiplier"],
                   "prescribed_count_regime": c["prescribed_count_regime"], "capacity_certificate": c["capacity_certificate"],
                   "g2_scalar_audit": a["g2_scalar_audit"], "g3_scalar_audit": a["g3_scalar_audit"], "g4_scalar_audit": a["g4_scalar_audit"],
                   "all_four_prescribed_regimes_excluded": True, "historical_producer_independent_audit_complete": False, "whole_parent_excluded": True})


def source79(inputs, old_rows, coefficients, keys):
    p = bind_record(inputs, PAIR79 + ".json", "producer_sha256", PAIR79 + ".py")
    a = bind_record(inputs, PAIR79 + "_audit.json", "auditor_sha256", PAIR79 + "_audit.py")
    flags(p, ("assessment_complete", "source79_excluded", "complete_inherited_surviving_leaf_coverage_verified"))
    flags(a, ("audit_complete", "independent_standard_library_verifier", "source79_excluded", "complete_inherited_surviving_leaf_coverage_verified",
              "all_fourteen_producer_input_sha256_verified", "producer_program_and_output_sha256_verified",
              "all_producer_count_spectrum_square_normalization_and_congruence_claims_verified", "independent_pure_theory_audit_bound"))
    assert p["source_id"] == a["source_id"] == 79 and p["new_excluded_parent_source_id"] == a["new_excluded_parent_source_id"] == [79]
    assert len(p["input_sha256"]) == 14 and a["verified_input_sha256"] == {**p["input_sha256"], **{
        PAIR79 + suffix: inputs.expected[PAIR79 + suffix] for suffix in (".py", ".json")}}
    assert a["released_producer_program_sha256"] == p["producer_sha256"]
    inputs.bind(PAIR79 + ".json", a["released_producer_output_sha256"])
    parent, checked, identities = quadratic_incoming(inputs, old_rows, 79, "spectral_quadratic_field_remaining", coefficients, keys)
    projection = {"inherited_branch_index": 1, "support_case_index": 3, "family": "rank_one",
                  "source_file": "spectral_rank_one_general.json", "source_sha256": inputs.expected["spectral_rank_one_general.json"],
                  "projection_joint_class_index": 2}
    allowed = [2, 4, 8, 31, 70, 98, 169, 246, 552, 805]
    active = {"inherited_projection_identity": projection, "joint_leaf_index": 0, "field_class_index_by_factor": [0],
              "allowed_deletion_index": allowed, "configuration_status": "rationally feasible"}
    assert len(identities) == p["incoming_frozen_total_joint_leaf_count"] == a["incoming_frozen_total_joint_leaf_count"] == 112
    assert [row for row in identities if row["configuration_status"] == "rationally feasible"] == [active]
    assert p["incoming_retained_joint_leaf_count"] == a["incoming_retained_joint_leaf_count"] == 1
    assert p["incoming_leaf_identity"] == a["incoming_leaf_identity"] == [{"source_id": 79, **projection,
                                                                         "joint_leaf_index": 0, "field_class_index_by_factor": [0]}]
    assert p["allowed_deletion_index"] == a["allowed_deletion_index"] == parent["retained_union_deletion_index"] == allowed
    rejected = {"support_case_index": 1, "family": "rank_one", "source_file": "spectral_rank_one_general.json", "projection_joint_class_index": 0}
    assert checked["inherited_support_rejected_branch"] == [rejected] and a["preceding_rejected_support_branch_bound"] == rejected
    leaf = parent["branch"][1]["leaf"][0]
    count, audited_count = p["count"], a["count"]
    assert count["full_row_count"] == audited_count["full_row_count"] == 8
    assert count["full_column_count"] == audited_count["full_column_count"] == 10
    assert count["full_column_by_allowed_index"] == [list(map(str, column)) for column in audited_count["full_column_by_allowed_index"]]
    assert count["full_column_by_allowed_index"] == [list(map(str, column)) for column in leaf["full_column_by_allowed_index"]]
    assert count["full_target"] == list(map(str, audited_count["full_target"])) == leaf["full_target"]
    assert count["rank"] == audited_count["rank"] == 6 and count["affine_dimension"] == audited_count["affine_dimension"] == 4
    assert len(count["six_original_row_identity"]) == len(audited_count["six_verified_original_row_identity"]) == 6
    for row, verified in zip(count["six_original_row_identity"], audited_count["six_verified_original_row_identity"]):
        for name in ("name", "original_row_multiplier", "coefficient_in_allowed_order", "target"):
            assert row[name] == verified[name]
        assert len(row["original_row_multiplier"]) == 8 and len(row["coefficient_in_allowed_order"]) == 10
        flags(row, ("every_full_column_and_target_verified",))
        flags(verified, ("all_ten_full_columns_and_target_verified",))
    for name, value in (("integral_nonnegative_witness", [18, 0, 12, 15, 1, 2, 0, 8, 3, 0]),
                        ("integral_count_alone_excluded", False), ("forced_n169_values", [0, 2]),
                        ("n70_modulo3", 1), ("n70_lower_bound", 1), ("n8_upper_bound_when_n169_is2", 4),
                        ("n2_lower_bound", 18), ("four_type_even_sum", [4, 31, 70, 246]), ("active_count_sum", 14)):
        assert count[name] == audited_count[name] == value
    flags(audited_count, ("ordinary_target_rebuilt_from_spectral_multiplicity", "signed_norm_row_rebuilt_by_quadratic_conjugation",
                          "rank_upper_bound_from_two_universal_row_dependencies", "supplied_rref_verified_by_original_row_span_identities_without_rref",
                          "witness_all_eight_rows_verified"))
    for name in ("linear_eigenvalue_and_multiplicity", "minimal_polynomial_ascending", "quadratic_discriminant",
                 "quadratic_irreducibility_verified", "quadratic_multiplicity"):
        assert p["spectrum"][name] == a["spectrum"][name]
    assert p["spectrum"]["quadratic_factor_descending"] == list(map(str, a["spectrum"]["quadratic_factor_descending"])) == ["1", "-22", "101"]
    for eigenvalue in ("9", "14"):
        projector, audited_projector = p["spectrum"]["rational_projector"][eigenvalue], a["spectrum"]["rational_projector"][eigenvalue]
        assert projector["minimal_derivative"] == audited_projector["minimal_derivative"]
        for original_name, checked_name in (("h_evaluation_in_allowed_order", "raw_h_evaluation_by_allowed_index"),
                                            ("positive_polynomial_diagonal", "positive_rank_one_diagonal_by_allowed_index"),
                                            ("normalized_projector_diagonal", "projector_diagonal_by_allowed_index")):
            assert projector[original_name] == audited_projector[checked_name]
        flags(audited_projector, ("squared_norm_full_column_and_target_identity_verified",))
    q, aq = p["quadratic"], a["quadratic"]
    for name in ("representative_deletion_index", "beta_ascending_by_allowed_index", "h_mod_quadratic_by_allowed_index",
                 "signed_norm_by_allowed_index", "reference_trace_weight_ascending", "all_ten_square_identities_verified"):
        assert q[name] == aq[name]
    assert q["representative_deletion_index"] == 2
    flags(q, ("all_ten_square_identities_verified", "reference_type_present_verified", "common_rational_coordinate_switch_across_both_embeddings_required",
              "actual_rational_eigenvector_signs_retained_after_common_quadratic_switch"))
    flags(aq, ("reference_trace_weight_positive_at_both_embeddings", "all_ten_square_identities_verified",
               "common_rational_coordinate_switch_across_both_embeddings_valid"))
    orthogonal, audited_orthogonal = p["orthogonality"], a["orthogonality"]
    for name in ("active_type", "lambda9_beta_constant_row_scaled4", "lambda9_beta_negative_slope_row_scaled4",
                 "lambda9_sign_sum_integer_null_direction", "all_active_counts_forced_even", "lambda14_positive_amplitude_by_allowed_index",
                 "lambda9_lambda14_product_sign_coefficient", "uses_actual_coordinate_product_signs_not_independent_aggregate_signs",
                 "lambda14_beta_negative_slope_row_scaled4", "S_coefficient_in_allowed_order", "four_type_indicator_in_allowed_order",
                 "exact_mod4_difference_quotient", "S_modulo4_from_rational_eigenvector_orthogonality",
                 "S_modulo4_from_quadratic_eigenvector_orthogonality", "incompatible_residues_verified"):
        assert orthogonal[name] == audited_orthogonal[name]
    assert orthogonal["active_type"] == [8, 98, 169] and orthogonal["lambda9_sign_sum_integer_null_direction"] == [5, 1, -2]
    assert orthogonal["S_modulo4_from_rational_eigenvector_orthogonality"] == 2
    assert orthogonal["S_modulo4_from_quadratic_eigenvector_orthogonality"] == 0
    flags(orthogonal, ("lambda9_sign_sums_forced_zero", "all_active_counts_forced_even", "incompatible_residues_verified"))
    flags(audited_orthogonal, ("lambda9_sign_sums_forced_zero_by_count_bounds", "incompatible_residues_verified"))
    return family(PAIR79 + ".json", PAIR79 + "_audit.json", {79}, {79}, {79: {"retained_union_deletion_index": []}},
                  {"completion_kind": "independently audited complete-leaf count and actual-eigenvector-sign congruence contradiction",
                   "verified_leaf_identity": identities, "sole_retained_leaf_identity": active,
                   "inherited_support_rejected_branch": checked["inherited_support_rejected_branch"],
                   "inherited_joint_leaf_count": 112, "inherited_infeasible_joint_leaf_count": 111,
                   "complete_count_row_count": 8, "complete_count_column_count": 10, "row_rank": 6, "affine_dimension": 4,
                   "six_original_row_identity": count["six_original_row_identity"], "orthogonality_certificate": orthogonal,
                   "integral_count_alone_excluded": False, "whole_parent_excluded": True})


def source968(inputs, old_rows, coefficients, keys):
    p = bind_record(inputs, PAIR968 + ".json", "producer_sha256", PAIR968 + ".py")
    a = bind_record(inputs, PAIR968 + "_audit.json", "audit_program_sha256", PAIR968 + "_audit.py")
    flags(p, ("assessment_complete", "producer_certificate_complete", "complete_inherited_source_scope_verified", "complete_sole_retained_leaf_verified"))
    flags(a, ("assessment_complete", "audit_complete", "parent_excluded", "complete_inherited_source_scope_verified",
              "complete_sole_retained_leaf_verified", "no_nonnegative_integer_count_vector", "full_affine_space_verified"))
    assert p["source_id"] == a["source_id"] == 968 and a["status"] == "pass"
    assert p["independent_audit_complete"] is False and p["source_exclusion_pending_independent_audit"] is True
    inputs.bind(PAIR968 + ".json", a["producer_json_sha256"])
    assert p["verified_input_sha256"] == a["verified_input_sha256"] and len(p["verified_input_sha256"]) == 6
    old, checked, identities = quadratic_incoming(inputs, old_rows, 968, "spectral_quadratic_field", coefficients, keys)
    allowed = [1, 3, 5, 13, 14, 25, 59, 75]
    projection = {"inherited_branch_index": 0, "support_case_index": 1, "family": "rank_two",
                  "source_file": "spectral_low_rank_projection_screen_record/source-968.json",
                  "source_sha256": "538f97fcef49e1ff1e32783498408ba80c7a46a9a2bad1473183e1619c2ffac8", "projection_joint_class_index": 3}
    expected = [{"inherited_projection_identity": projection, "joint_leaf_index": j, "field_class_index_by_factor": [j],
                 "allowed_deletion_index": domain, "configuration_status": "infeasible" if j else "rationally feasible"}
                for j, domain in enumerate((allowed, [2]))]
    assert identities == p["old_joint_leaf_identity_and_status"] == a["verified_prior_leaf_identity"] == expected
    assert p["retained_leaf_identity"] == a["retained_leaf_identity"] == expected[0]
    assert p["old_joint_leaf_count"] == 2 and p["old_infeasible_joint_leaf_count"] == 1
    assert p["old_support_rejected_branch"] == checked["inherited_support_rejected_branch"] == []
    leaf = old["branch"][0]["leaf"][0]
    assert p["allowed_deletion_index"] == a["allowed_deletion_index"] == allowed
    assert p["full_count_matrix"] == a["full_count_matrix"]
    assert [list(column) for column in zip(*p["full_count_matrix"])] == [list(map(str, column)) for column in leaf["full_column_by_allowed_index"]]
    assert p["full_count_target"] == a["full_count_target"] == leaf["full_target"] and len(p["full_count_target"]) == 8
    assert len(p["full_count_matrix"]) == 8 and all(len(row) == 8 for row in p["full_count_matrix"])
    assert p["row_rank"] == p["augmented_rank"] == a["row_rank"] == a["augmented_rank"] == 6 and p["affine_dimension"] == 2
    assert p["beta_ascending_by_type"] == a["beta_ascending_by_type"] == leaf["factor_frame"][0]["beta_ascending"]
    assert p["affine_free_type_order"] == a["affine_free_type_order"] == [25, 59]
    assert p["affine_constant_in_allowed_order"] == a["affine_constant_in_allowed_order"]
    assert p["affine_coefficient_in_allowed_order"] == [list(pair) for pair in zip(a["affine_direction_n25"], a["affine_direction_n59"])]
    rows, audit_rows = p["three_integer_row_certificate"], a["integer_count_certificate"]
    assert len(rows) == len(audit_rows) == 3 and [row["name"] for row in rows] == ["divisibility", "lower_bound", "upper_bound"]
    for left, right in zip(rows, audit_rows):
        for lkey, rkey in (("name", "name"), ("full_eight_row_integer_multiplier", "row_multiplier"),
                           ("column_evaluation_in_allowed_order", "column_product"), ("target_evaluation", "target_product"),
                           ("normalization_divisor", "positive_scale"), ("normalized_column_evaluation", "normalized_column_product"),
                           ("normalized_target_evaluation", "normalized_target")):
            assert left[lkey] == right[rkey]
        assert len(right["row_multiplier"]) == len(right["column_product"]) == 8
    contradiction = {"parameter_deletion_type": 75, "divisibility_modulus": 3, "coprime_coefficients": [3, 4],
                     "lower_bound": "54/17", "upper_bound": "30/7", "strict_enclosing_consecutive_multiples": [3, 6],
                     "nonnegative_count_types_used": [1, 14, 25], "contains_no_multiple_of_three": True}
    assert p["integer_count_contradiction"] == contradiction
    assert a["forced_divisor_of_n75"] == 3 and a["n75_lower_bound"] == "54/17" and a["n75_upper_bound"] == "30/7"
    assert a["n75_over_three_strict_integer_bracket"] == [1, 2]
    return family(PAIR968 + ".json", PAIR968 + "_audit.json", {968}, {968}, {968: {"retained_union_deletion_index": []}},
                  {"completion_kind": "independently audited complete-leaf three-row integer-count contradiction",
                   "verified_leaf_identity": expected, "inherited_support_rejected_branch": [], "earlier_infeasible_field_leaf_index": [1],
                   "complete_count_row_count": 8, "complete_count_column_count": 8, "row_rank": 6, "affine_dimension": 2,
                   "three_integer_row_certificate": rows, "integer_count_contradiction": contradiction,
                   "historical_producer_independent_audit_complete": False,
                   "historical_producer_source_exclusion_pending_independent_audit": True, "whole_parent_excluded": True})


def complete_groups(inputs, result):
    inputs.bind(LAST + "_input.json", LAST_MANIFEST_SHA)
    m = inputs.get(LAST + "_input.json")
    flags(m, ("manifest_complete", "independent_audit_complete", "collection_classification_complete"))
    assert m["selected_source_id"] == LAST_ORDER and m["new_excluded_source_id"] == [296, 586, 778]
    assert m["retained_source_id"] == [1042] and m["collection_pending_source_id"] == []
    a = inputs.get(LAST + "_audit.json")
    assert m["collection_completed_source_id"] == a["collection_completed_source_id"] and len(m["collection_completed_source_id"]) == 28
    for name, size in (("frozen_new_artifact_sha256", 74), ("all_input_sha256", 96), ("frozen_b25_artifact_sha256", 18),
                       ("frozen_b24_artifact_sha256", 18), ("frozen_b23_artifact_sha256", 20), ("frozen_b22_summary_artifact_sha256", 6)):
        assert len(m[name]) == size
        inputs.bind_map(m[name])
        if name.startswith("frozen_b"):
            assert m[name] == a[name]
    assert m["new_artifact_count_excluding_manifest"] == 74 and m["new_artifact_count_including_manifest"] == 75 and m["all_input_file_count"] == 96
    assert set(m["new_artifact_byte_length"]) == set(m["frozen_new_artifact_sha256"])
    for name, size in m["new_artifact_byte_length"].items():
        assert type(size) is int and len(inputs.read(name)) == size
    groups = {"last_r1": sorted(set(m["frozen_new_artifact_sha256"]) | {LAST + "_input.json"}), **SINGLETON_GROUPS}
    required = set().union(*(set(names) for names in groups.values()))
    assert len(required) == sum(map(len, groups.values())) == len(FINAL_EVIDENCE) == 104
    assert required == set(FINAL_EVIDENCE) and result["complete_evidence_group_file"] == groups
    assert {name: len(names) for name, names in groups.items()} == {"last_r1": 75, "source4": 7, "source13": 6, "source79": 6, "source968": 10}
    assert FINAL_EVIDENCE[LAST + "_input.json"] == LAST_MANIFEST_SHA
    assert {name: FINAL_EVIDENCE[name] for name in m["frozen_new_artifact_sha256"]} == m["frozen_new_artifact_sha256"]
    inputs.bind_map(FINAL_EVIDENCE)
    assert m["independent_audit_file"] == LAST + "_audit.json"
    inputs.bind(m["independent_audit_file"], m["independent_audit_sha256"])
    assert m["profile_statistic"] == a["profile_statistic"]
    storage = {row["source_id"]: row for row in m["classified_parent_storage"]}
    assert set(storage) == LAST_SELECTED and len(m["classified_parent_storage"]) == 4
    assert all(storage[row["source_id"]] == row["verified_source_storage"] for row in a["candidate"])
    source_parts = {part["file"]: part["compressed_sha256"] for row in storage.values() for part in row["part"]}
    assert source_parts == a["verified_shard_sha256"] and len(source_parts) == m["classification_shard_count"] == 7
    assert m["metadata_test_shard_count"] == 40
    all_gzip = {name for name in groups["last_r1"] if name.endswith(".json.gz")}
    assert len(all_gzip) == 47 and set(source_parts) <= all_gzip
    codec = bind_record(inputs, LAST + "_codec_roundtrip.json", "producer_sha256", LAST + "_codec_roundtrip.py")
    flags(codec, ("complete", "metadata_only", "no_uncompressed_output_file_created", "exclusive_failure_progress_checked"))
    assert codec["failure"] is None and len(codec["case"]) == 2
    inputs.bind(codec["codec_file"], codec["codec_sha256"])
    fixtures = {}
    for case, source_id, count, chunk, length in zip(codec["case"], (900001, 900002), (38, 2), (7, 16777216), (264, 16777307)):
        item = case["manifest"]
        assert item["source_id"] == source_id and item["part_count"] == len(item["part"]) == count
        assert item["chunk_bytes"] == chunk and item["uncompressed_parent_byte_length"] == length
        for index, part in enumerate(item["part"]):
            assert part["part_index"] == index and part["file"] == f"{item['prefix']}_part_{index:06d}.json.gz"
            assert part["uncompressed_byte_length"] == min(chunk, length - index * chunk)
            assert part["file"] not in fixtures
            fixtures[part["file"]] = part["compressed_sha256"]
            assert part["compressed_byte_length"] == m["new_artifact_byte_length"][part["file"]]
    assert set(fixtures) == all_gzip - set(source_parts) and len(fixtures) == 40
    assert all(m["frozen_new_artifact_sha256"][name] == digest for name, digest in fixtures.items())
    assert len(codec["rejection_check"]) == len(unique(codec["rejection_check"])) == 12
    assert m["classification_compressed_byte_length"] == sum(part["compressed_byte_length"] for row in storage.values() for part in row["part"]) == 9991881
    assert m["classification_uncompressed_byte_length"] == sum(row["uncompressed_parent_byte_length"] for row in storage.values()) == 87865628
    assert m["mathematical_program_run_during_manifest_creation"] is False
    inputs.bind(PAIR968 + "_manifest.json", COUNT968_MANIFEST_SHA)
    m968 = inputs.get(PAIR968 + "_manifest.json")
    flags(m968, ("source_excluded", "producer_and_independent_audit_complete", "independent_theory_review_passed",
                 "root_pre_execution_theory_and_full_producer_static_review_passed", "historical_producer_pending_audit_flags_preserved"))
    assert m968["source_id"] == 968 and m968["count_matrix_dimension"] == [8, 8]
    assert m968["incoming_joint_leaf_count"] == 2 and m968["incoming_infeasible_joint_leaf_count"] == 1 and m968["incoming_support_rejected_branch_count"] == 0
    assert m968["completion_artifact"] == PAIR968 + "_audit.json"
    completed = inputs.get(m968["completion_artifact"])
    for name, value in m968["required_completion_field"].items():
        assert completed[name] == value
    mapping = {row["file"]: row["sha256"] for row in m968["file"]}
    assert len(mapping) == len(m968["file"]) == 9 and set(mapping) | {PAIR968 + "_manifest.json"} == set(groups["source968"])
    inputs.bind_map(mapping)
    for row in m968["file"]:
        assert len(inputs.read(row["file"])) == row["byte_count"] and FINAL_EVIDENCE[row["file"]] == row["sha256"]
    assert FINAL_EVIDENCE[PAIR968 + "_manifest.json"] == COUNT968_MANIFEST_SHA
    assert result["conditional_mm_input_sha256"] == CONDITIONAL_MM_INPUT_SHA256
    assert result["conditional_mm_new_case"] == "C4+D4 excluded only within its specified MM geometric branch; no additional global spectrum exclusion"
    assert not set(CONDITIONAL_MM_INPUT_SHA256) & required
    inputs.bind_map(CONDITIONAL_MM_INPUT_SHA256)
    return groups


def run():
    assert FINAL_READINESS_ACCEPTED and CPU_LIMIT is not None and EXPECTED_INPUT_COUNT is not None
    assert set(ARTIFACT) == {PREFIX + suffix for suffix in (".py", ".json", "_input.json", ".md")}
    assert ROOT_ACCEPTED_CUT == {4, 13, 79, 296, 586, 778, 968}
    raw_artifacts = {name: (WORK / name).read_bytes() for name in ARTIFACT}
    assert {name: sha(raw) for name, raw in raw_artifacts.items()} == ARTIFACT
    result, snapshot = [json.loads(raw_artifacts[PREFIX + suffix]) for suffix in (".json", "_input.json")]
    assert result["summary_script_sha256"] == ARTIFACT[PREFIX + ".py"]
    assert result["input_snapshot_file"] == PREFIX + "_input.json" and result["input_snapshot_sha256"] == ARTIFACT[PREFIX + "_input.json"]
    assert result["input_sha256"] == snapshot["input_sha256"] and len(snapshot["input_sha256"]) == result["checked_input_file_count"] == EXPECTED_INPUT_COUNT
    assert result["fixed_new_evidence_file_sha256"] == snapshot["final_evidence_sha256"] == FINAL_EVIDENCE
    assert result["new_method_priority_order"] == snapshot["new_method_priority_order"] == METHOD
    assert result["root_accepted_source_id"] == snapshot["root_accepted_source_id"] == sorted(ROOT_ACCEPTED_CUT)
    assert result["complete_evidence_group_file"] == snapshot["complete_evidence_group_file"]
    assert result["format_version"] == snapshot["format_version"] == 1
    assert result["frozen_batch"] == snapshot["frozen_batch"] == "B26" and result["scope"] == snapshot["scope"]
    assert not set(ARTIFACT) & set(snapshot["input_sha256"])
    inputs = Inputs(snapshot)
    base, previous_input, previous, old_rows, rows, coefficients, keys, methods, excluded, remaining = baseline(inputs, result, snapshot)
    groups = complete_groups(inputs, result)
    families = {METHOD[0]: last_r1(inputs, base, old_rows, coefficients, keys),
                METHOD[1]: source4(inputs, old_rows, coefficients, keys), METHOD[2]: source13(inputs, old_rows, coefficients, keys),
                METHOD[3]: source79(inputs, old_rows, coefficients, keys), METHOD[4]: source968(inputs, old_rows, coefficients, keys)}
    assert result["family_coverage"] == {name: family["coverage"] for name, family in families.items()}
    cuts = {name: family["excluded"] for name, family in families.items()}
    assert list(cuts) == METHOD and list(cuts.values()) == EXPECTED_CUT
    assert set().union(*cuts.values()) == ROOT_ACCEPTED_CUT and sum(map(len, cuts.values())) == 7
    assert ROOT_ACCEPTED_CUT <= remaining and not ROOT_ACCEPTED_CUT & excluded
    assert set().union(*(family["selected"] for family in families.values())) == ROOT_ACCEPTED_CUT | {1042}
    assert all(family["completed"] == family["selected"] and not family["pending"] for family in families.values())
    final_excluded, final_remaining = excluded | ROOT_ACCEPTED_CUT, remaining - ROOT_ACCEPTED_CUT
    assert len(final_excluded) == 1703 and len(final_remaining) == 15
    assert sorted(final_remaining) == [3, 16, 23, 24, 25, 36, 38, 55, 75, 80, 102, 263, 891, 1042, 1105]
    assert not set(METHOD) & set(methods)
    all_methods = {**methods, **cuts}
    assert set().union(*all_methods.values()) == final_excluded and sum(map(len, all_methods.values())) == 1703
    simple = {i for i, row in old_rows.items() if row["simple_integer_classification"] == "has-simple-integer-root"}
    no_simple = {i for i, row in old_rows.items() if row["simple_integer_classification"] == "no-simple-integer-root"}
    high = unique(base["profile_high_degree_only_source_id"])
    assert len(simple) == 289 and len(no_simple) == 353 and not simple & no_simple
    assert len(remaining & simple) == 16 and len(remaining & no_simple) == 6
    assert len(final_remaining & simple) == 11 and len(final_remaining & no_simple) == 4
    assert {4, 79, 296, 586, 778} <= simple and {13, 968} <= no_simple
    assert len(high) == 258 and not remaining & high and final_remaining <= simple | no_simple
    old_class = base["r1_quadratic_cumulative_coverage"]
    domain = unique(old_class["selected_source_id"])
    norm_cut = unique(old_class["norm_frame_excluded_source_id"]) | cuts[METHOD[0]]
    norm_retained = domain - norm_cut
    assert len(domain) == 28 and len(norm_cut) == 19 and len(norm_retained) == 9
    assert sorted(norm_retained) == [23, 75, 79, 80, 102, 129, 217, 263, 1042]
    assert norm_retained - final_remaining == {79, 129, 217}
    cumulative = {"selected_source_id": sorted(domain), "selected_parent_count": 28,
                  "completed_source_id": sorted(domain), "completed_parent_count": 28,
                  "pending_source_id": [], "pending_parent_count": 0, "assessment_complete": True, "independent_audit_complete": True,
                  "norm_frame_excluded_source_id": sorted(norm_cut), "norm_frame_retained_source_id": sorted(norm_retained),
                  "completed_still_globally_remaining_source_id": sorted(domain & final_remaining),
                  "norm_frame_retained_but_globally_excluded_source_id": sorted(norm_retained - final_remaining),
                  "scope_rule": "The complete 28-parent rational quadratic norm-frame classification does not assert Seidel existence or global exclusion completeness; downstream complete proofs may exclude a retained parent"}
    assert cumulative["completed_still_globally_remaining_source_id"] == [23, 75, 80, 102, 263, 1042]
    assert result["previous_r1_quadratic_cumulative_coverage"] == old_class
    assert result["r1_quadratic_cumulative_coverage"] == cumulative
    for i in sorted(rows):
        historical = old_rows[i]
        expected = dict(historical)
        expected.update({"previous_summary_file": BASE + ".json", "previous_summary_status": historical["status"],
                         "previous_new_parent_exclusion_evidence": historical.get("new_parent_exclusion_evidence", []),
                         "previous_r1_quadratic_latest_classification_status": historical["r1_quadratic_latest_classification_status"],
                         "previous_r1_quadratic_latest_classification_complete": historical["r1_quadratic_latest_classification_complete"],
                         "exclusion_method": [name for name, ids in all_methods.items() if i in ids],
                         "new_parent_exclusion_evidence": [name for name, ids in cuts.items() if i in ids],
                         "new_evidence_repeats_baseline_exclusion": False,
                         "status": "excluded" if i in final_excluded else "ordinary-feasible", "remain": i in final_remaining,
                         "r1_quadratic_latest_classification_status": "audited-infeasible" if i in norm_cut else
                             "audited-rationally-feasible" if i in domain else "outside-full-domain",
                         "r1_quadratic_latest_classification_complete": i in domain})
        for name, family_data in families.items():
            done = i in family_data["completed"]
            expected[name + "_status"] = "excluded" if i in family_data["excluded"] else "retained" if done else "outside-selected-scope"
            expected[name + "_parent_complete"] = done
            expected[name + "_parent_independently_audited"] = done
            expected[name + "_pending"] = False
            if done:
                expected[name + "_source_file"] = family_data["parent_source_file"][i]
                expected[name + "_retained_union_deletion_index"] = family_data["metadata"][i]["retained_union_deletion_index"]
        assert rows[i] == expected, i
    assert [row["source_id"] for row in result["candidate"]] == list(range(1, 1719))
    expected_top = {
        "new_excluded_source_id": sorted(ROOT_ACCEPTED_CUT), "new_excluded_count": 7,
        "raw_new_evidence_source_id": {name: sorted(ids) for name, ids in cuts.items()},
        "new_method_source_id": {name: sorted(ids) for name, ids in cuts.items()},
        "new_evidence_raw_exclusion_count": 7, "new_evidence_union_count": 7, "new_evidence_duplicate_count": 0,
        "new_evidence_overlap_source_id": {}, "new_evidence_already_excluded_source_id": [], "new_evidence_already_excluded_count": 0,
        "selected_evidence_already_excluded_source_id": [], "selected_evidence_already_excluded_count": 0,
        "new_evidence_selected_source_id": sorted(ROOT_ACCEPTED_CUT | {1042}), "new_evidence_selected_parent_count": 8,
        "new_evidence_completed_source_id": sorted(ROOT_ACCEPTED_CUT | {1042}), "new_evidence_completed_parent_count": 8,
        "new_evidence_pending_source_id": [], "new_evidence_pending_parent_count": 0,
        "exclusion_method_count": {name: len(ids) for name, ids in all_methods.items()},
        "method_source_id": {name: sorted(ids) for name, ids in all_methods.items()},
        "unconditional_excluded_count": 1703, "remaining_count": 15, "remaining_ordinary_feasible_count": 15,
        "ordinary_pending_count": 0, "ordinary_completed_count": 1214, "ordinary_excluded_count": 572, "ordinary_rationally_feasible_count": 642,
        "simple_integer_classification_domain_count": 642, "simple_integer_spectrum_count": 289, "no_simple_integer_spectrum_count": 353,
        "remaining_simple_integer_count": 11, "remaining_no_simple_integer_count": 4, "profile_high_degree_only_source_id": sorted(high),
        "remaining_high_degree_only_count": 0, "remaining_high_degree_only_source_id": [], "remaining_no_simple_integer_with_simple_quadratic_count": 4,
        "matrix_existence_status": "unsolved", "status_count": {"excluded": 1703, "ordinary-feasible": 15},
        "excluded_source_id": sorted(final_excluded), "remaining_source_id": sorted(final_remaining),
        "deduplication_rule": "All seven complete parent exclusions are mutually disjoint final-B25 survivors; the fully audited source1042 rational leaf remains unexcluded",
        "scope": "B26 complete-parent union of the last four R1 quadratic classifications and final source4,13,79,968 proofs; the full R1 domain is classified but matrix existence remains unresolved",
        "whole_parent_completion_gate": "Every counted parent has complete inherited alternative coverage and a frozen independent numerical audit plus accepted theory proof",
        "classification_completion_rule": "All 28 R1 quadratic parents are independently classified; this completion concerns rational norm-frame necessary conditions only",
        "excluded_from_union_scope": ["conditional K2 and K3 geometry", "conditional MM graph exclusions as standalone global spectrum exclusions",
                                      "later source16,25,80,263,3 investigations and all other evidence outside the fixed B26 proof groups"],
        "limitation": "Remaining rational counts and projected frames do not construct Seidel matrices; complete frozen metadata union and complete R1 classification do not mean the exploration is complete.",
    }
    for name, value in expected_top.items():
        assert result[name] == value, name
    flags(result, ("summary_complete", "source_enumeration_complete", "admissible_deletion_complete", "all_selected_new_evidence_parents_examined"))
    for name in ("deletion_complete", "inherited_simple_integer_classification_recomputed", "conditional_geometric_cases_counted_as_new_spectra",
                 "lp_or_old_mathematical_verification_rerun", "compressed_profile_decompressed_by_summary"):
        assert result[name] is False
    assert base["ordinary_pending_count"] == 0 and base["deletion_complete"] is False
    inputs.finish()
    return {"format_version": 1, "frozen_batch": "B26", "audit_complete": True, "freeze_recommended": True,
            "source_file": SOURCE, "source_sha256": SOURCE_SHA, "source_count": 1718,
            "artifact_sha256": ARTIFACT, "input_sha256": inputs.checked, "checked_input_file_count": len(inputs.checked),
            "previous_seventy_two_file_sha256": previous, "previous_seventy_two_summary_files_unchanged": True,
            "fixed_new_evidence_file_sha256": FINAL_EVIDENCE, "complete_evidence_group_file": groups,
            "conditional_mm_input_sha256": CONDITIONAL_MM_INPUT_SHA256, "conditional_mm_graph_case_counted_as_global_spectrum_exclusion": False,
            "root_accepted_source_id": sorted(ROOT_ACCEPTED_CUT), "new_excluded_source_id": sorted(ROOT_ACCEPTED_CUT), "new_excluded_count": 7,
            "unconditional_excluded_count": 1703, "remaining_count": 15, "remaining_simple_integer_count": 11, "remaining_no_simple_integer_count": 4,
            "new_evidence_selected_parent_count": 8, "new_evidence_completed_parent_count": 8, "new_evidence_pending_parent_count": 0,
            "new_evidence_pending_source_id": [], "all_1718_coefficient_keys_and_complete_candidate_rows_verified": True,
            "all_completed_parent_and_branch_identity_coverage_verified": True,
            "all_new_parent_exclusions_have_complete_independent_audit_coverage": True,
            "all_saved_last_2008_leaf_identities_and_20219_omission_inventories_verified": True,
            "all_seven_compressed_source_shards_and_forty_codec_fixtures_byte_bound": True,
            "historical_and_current_r1_classification_statuses_distinguished": True,
            "pending_parent_status_and_no_exclusion_verified": True,
            "previous_r1_quadratic_cumulative_coverage": old_class, "r1_quadratic_cumulative_coverage": cumulative,
            "family_coverage": {name: value["coverage"] for name, value in families.items()},
            "compressed_profile_decompressed_by_auditor": False, "mathematical_proof_or_old_audit_replayed": False,
            "producer_imported_or_executed": False, "working_cpu_limit_seconds_including_import": WORKING_CPU_LIMIT,
            "cpu_limit_seconds_including_import_and_output": CPU_LIMIT,
            "limitation": "This audit verifies frozen metadata and complete inherited proof coverage; it does not construct any Seidel matrix or resolve the remaining fifteen spectra."}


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
    assert result["elapsed_cpu_seconds_including_import_before_output"] < WORKING_CPU_LIMIT <= CPU_LIMIT
    body = json.dumps(result, indent=2) + "\n"
    destination.write_text(body)
    print(json.dumps({"audit_complete": True, "freeze_recommended": True, "audit_script_sha256": result["audit_script_sha256"],
                      "audit_json_sha256": sha(body.encode()), "checked_input_file_count": result["checked_input_file_count"],
                      "new_excluded_count": len(ROOT_ACCEPTED_CUT), "unconditional_excluded_count": 1696 + len(ROOT_ACCEPTED_CUT),
                      "remaining_count": 22 - len(ROOT_ACCEPTED_CUT), "new_evidence_pending_parent_count": 0,
                      "elapsed_cpu_seconds_including_import": time.process_time()}), flush=True)
    assert time.process_time() < CPU_LIMIT
    signal.setitimer(signal.ITIMER_PROF, 0)


if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CPU, (2, 2))
    main()
