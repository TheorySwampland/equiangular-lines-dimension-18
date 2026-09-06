"""One bounded metadata-only check of the last-parent stream storage codec.

No classification, square decision, mathematical certificate replay or LP is
performed.  Only new codec-test gzip shards and this test's result are written.
"""

import resource
import signal
import time


CPU_LIMIT = 3
WORK_LIMIT = 2.5
if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT, CPU_LIMIT))

import copy
import hashlib
import json
from pathlib import Path


WORK = Path(__file__).resolve().parent
OUTPUT = Path(__file__).with_suffix(".json")
CODEC_NAME = "spectral_quadratic_field_last_codec.py"
CODEC_SHA256 = "e571ecc4f2bdf58ee0fceed100e722d78d127c5322320753688cf196831a5374"
RESULT = {
    "scope": "One metadata-only lossless JSON stream-shard roundtrip and corruption-rejection check",
    "complete": False, "failure": None, "metadata_only": True,
    "new_square_decisions_run": False, "linear_programs_run": False,
    "mathematical_certificate_replay_run": False,
    "codec_file": CODEC_NAME, "codec_sha256": CODEC_SHA256,
    "budget_whole_process_cpu_seconds": CPU_LIMIT,
    "working_cpu_deadline_seconds_including_import": WORK_LIMIT,
    "active_case": None, "active_progress": {}, "case": [],
    "rejection_check": [],
}


class BudgetExpired(BaseException):
    pass


def expire(signum, frame):
    raise BudgetExpired()


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def expect_failure(name, callback, exception=ValueError):
    try:
        callback()
    except exception:
        RESULT["rejection_check"].append(name)
    else:
        raise AssertionError("Malformed metadata unexpectedly accepted: " + name)


def run():
    require(hashlib.sha256((WORK / CODEC_NAME).read_bytes()).hexdigest() == CODEC_SHA256,
            "Codec changed after independent static review")
    from spectral_quadratic_field_last_codec import (
        CHUNK_BYTES, COMPRESSED_PART_BYTES_EXCLUSIVE,
        iter_parent_bytes, read_parent, write_parent,
    )
    require(CHUNK_BYTES == 16 * 1024 * 1024
            and COMPRESSED_PART_BYTES_EXCLUSIVE == 20_000_000,
            "Production storage limits changed")
    small = {
        "source_id": 900001,
        "unicode": "雪☃é𝄞🙂雪☃é𝄞🙂",
        "escape": "line\nquote\"\\slash\t\b\f\r",
        "number": [0, -17, 2 ** 100, 0.125, -2.5e-10],
        "shape": {"empty": [], "null": None, "true": True,
                  "false": False, "list": [{"value": "结束"}, [1, 2, 3]]},
    }
    before = copy.deepcopy(small)
    RESULT["active_case"] = "tiny_multibyte"
    progress = {}
    RESULT["active_progress"] = progress
    manifest = write_parent(small, directory=WORK,
                            prefix="spectral_quadratic_field_last_codec_roundtrip_small", progress=progress,
                            source_id=900001, chunk_bytes=7)
    expected = json.dumps(small, ensure_ascii=False, allow_nan=False,
                          separators=(",", ":")).encode("utf-8")
    chunks = list(iter_parent_bytes(manifest, directory=WORK))
    require(b"".join(chunks) == expected, "Tiny stream changed exact UTF-8 JSON bytes")
    require(read_parent(manifest, directory=WORK) == small == before,
            "Tiny metadata object or input changed")
    require(manifest["uncompressed_parent_byte_length"] == len(expected)
            and manifest["uncompressed_parent_sha256"] == hashlib.sha256(expected).hexdigest(),
            "Tiny whole-stream digest or length differs from independent encoding")
    split_multibyte = False
    for chunk in chunks:
        try:
            chunk.decode("utf-8")
        except UnicodeDecodeError:
            split_multibyte = True
    require(split_multibyte, "Tiny chunks did not exercise a split UTF-8 code point")
    require(progress["complete"] is True and progress["phase"] == "complete"
            and progress["current_part_file"] is None
            and progress["planned_part_file"] is None
            and progress["completed_part"] == manifest["part"],
            "Successful writer checkpoint state is inconsistent")
    RESULT["case"].append({"name": "tiny_multibyte", "manifest": manifest,
                           "exact_utf8_bytes_checked": True,
                           "split_multibyte_boundary_checked": True,
                           "unchanged_input_object_checked": True})

    bad = copy.deepcopy(manifest)
    bad["part"][0], bad["part"][1] = bad["part"][1], bad["part"][0]
    expect_failure("ordered_part_identity", lambda: list(iter_parent_bytes(bad, directory=WORK)))
    bad = copy.deepcopy(manifest)
    bad["part"][0]["file"] = "../outside.json.gz"
    expect_failure("basename_path_boundary", lambda: list(iter_parent_bytes(bad, directory=WORK)))
    bad = copy.deepcopy(manifest)
    bad["part"][0]["compressed_sha256"] = "0" * 64
    expect_failure("compressed_digest", lambda: list(iter_parent_bytes(bad, directory=WORK)))
    bad = copy.deepcopy(manifest)
    bad["part"][0]["uncompressed_sha256"] = "0" * 64
    expect_failure("uncompressed_digest", lambda: list(iter_parent_bytes(bad, directory=WORK)))
    bad = copy.deepcopy(manifest)
    bad["part"][0]["compressed_byte_length"] -= 1
    expect_failure("physical_compressed_length", lambda: list(iter_parent_bytes(bad, directory=WORK)))
    bad = copy.deepcopy(manifest)
    bad["uncompressed_parent_sha256"] = "0" * 64
    expect_failure("whole_parent_digest_at_iterator_exhaustion",
                   lambda: list(iter_parent_bytes(bad, directory=WORK)))
    bad = copy.deepcopy(manifest)
    bad["uncompressed_parent_byte_length"] += 1
    expect_failure("whole_parent_length", lambda: list(iter_parent_bytes(bad, directory=WORK)))
    bad = copy.deepcopy(manifest)
    bad["chunk_bytes"] = CHUNK_BYTES + 1
    expect_failure("uncompressed_chunk_limit", lambda: list(iter_parent_bytes(bad, directory=WORK)))
    bad = copy.deepcopy(manifest)
    bad["part"][0]["compressed_byte_length"] = COMPRESSED_PART_BYTES_EXCLUSIVE
    expect_failure("strict_compressed_part_limit", lambda: list(iter_parent_bytes(bad, directory=WORK)))
    bad = copy.deepcopy(manifest)
    bad["chunk_bytes"] = 1
    bad["part"] = [bad["part"][0]]
    bad["part_count"] = 1
    bad["part"][0]["uncompressed_byte_length"] = 1
    bad["uncompressed_parent_byte_length"] = 1
    expect_failure("bounded_decompression_rejects_excess_output",
                   lambda: list(iter_parent_bytes(bad, directory=WORK)))
    bad = copy.deepcopy(manifest)
    bad["source_id"] = 900003
    expect_failure("decoded_source_identity", lambda: read_parent(bad, directory=WORK))
    refused_progress = {}
    expect_failure("exclusive_write_refuses_existing_part",
                   lambda: write_parent(small, directory=WORK,
                                        prefix="spectral_quadratic_field_last_codec_roundtrip_small",
                                        progress=refused_progress, chunk_bytes=7),
                   FileExistsError)
    require(refused_progress["complete"] is False
            and refused_progress["phase"] == "writing"
            and refused_progress["planned_part_file"] == manifest["part"][0]["file"]
            and refused_progress["current_part_file"] == manifest["part"][0]["file"]
            and refused_progress["completed_part"] == [],
            "Failed exclusive write did not retain its planned/current filename")
    require(hashlib.sha256((WORK / manifest["part"][0]["file"]).read_bytes()).hexdigest()
            == manifest["part"][0]["compressed_sha256"],
            "Refused duplicate write changed the existing part")
    RESULT["exclusive_failure_progress_checked"] = True
    del chunks, expected, before, small, bad

    RESULT["active_case"] = "production_16mib_boundary"
    large = {"source_id": 900002, "kind": "production-boundary",
             "blob": "A" * CHUNK_BYTES + "尾🙂", "tail": [-123, None, False]}
    progress = {}
    RESULT["active_progress"] = progress
    manifest = write_parent(large, directory=WORK,
                            prefix="spectral_quadratic_field_last_codec_roundtrip_boundary", progress=progress)
    require(manifest["chunk_bytes"] == CHUNK_BYTES and manifest["part_count"] == 2,
            "Production boundary did not use exactly two default-size chunks")
    require(manifest["part"][0]["uncompressed_byte_length"] == CHUNK_BYTES
            and 0 < manifest["part"][1]["uncompressed_byte_length"] < CHUNK_BYTES,
            "Production test missed an exact full 16 MiB chunk")
    require(all(part["compressed_byte_length"] < COMPRESSED_PART_BYTES_EXCLUSIVE
                for part in manifest["part"]), "Production compressed byte limit")
    recovered = read_parent(manifest, directory=WORK)
    require(recovered == large, "Production boundary parent did not roundtrip exactly")
    require(progress["complete"] is True and progress["completed_part"] == manifest["part"]
            and progress["completed_uncompressed_byte_length"] == manifest["uncompressed_parent_byte_length"]
            and progress["completed_uncompressed_sha256"] == manifest["uncompressed_parent_sha256"],
            "Production completed checkpoint digest/length mismatch")
    RESULT["case"].append({"name": "production_16mib_boundary", "manifest": manifest,
                           "exact_full_16mib_chunk_and_decoder_eof_checked": True,
                           "exact_parent_roundtrip_checked": True})
    del large, recovered
    RESULT["active_case"] = None
    RESULT["active_progress"] = {}
    RESULT["no_uncompressed_output_file_created"] = True


def main():
    require(not OUTPUT.exists(), "Roundtrip output exists; no second metadata test is authorized")
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, max(0.001, WORK_LIMIT - time.process_time()))
    status = 1
    try:
        run()
        signal.setitimer(signal.ITIMER_PROF, 0)
        RESULT["complete"] = True
        status = 0
    except BudgetExpired:
        RESULT["complete"] = False
        RESULT["failure"] = "Metadata-only whole-process working CPU budget expired"
    except Exception as exc:
        RESULT["complete"] = False
        RESULT["failure"] = type(exc).__name__ + ": " + str(exc)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        RESULT["producer_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        RESULT["elapsed_cpu_seconds_including_import_before_output"] = time.process_time()
        with OUTPUT.open("x") as stream:
            stream.write(json.dumps(RESULT, indent=2, ensure_ascii=False) + "\n")
        print(json.dumps({key: value for key, value in RESULT.items()
                          if key not in ("case", "active_progress")}, indent=2))
        print(json.dumps({"elapsed_cpu_seconds_including_import_and_artifact_output": time.process_time()}))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
