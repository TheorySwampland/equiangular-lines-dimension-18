"""Inert standard-library storage codec for one unchanged JSON parent object.

The input contract is a JSON-native dictionary: string keys, lists, finite
numbers, strings, booleans and null.  No mathematical code is imported or run.
The writer never materializes the whole encoded parent or an uncompressed file.
``read_parent`` materializes one parent; ``iter_parent_bytes`` instead streams
verified byte chunks and must be exhausted to verify the whole-parent digest.
"""

import gzip
import hashlib
import json
import re
import zlib
from pathlib import Path


FORMAT = "json-utf8-gzip-stream-shard"
VERSION = 1
CHUNK_BYTES = 16 * 1024 * 1024
COMPRESSED_PART_BYTES_EXCLUSIVE = 20_000_000
_PREFIX = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,159}\Z")
_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_MANIFEST_KEYS = {
    "format", "version", "source_id", "prefix", "chunk_bytes", "part_count",
    "uncompressed_parent_byte_length", "uncompressed_parent_sha256", "part",
}
_PART_KEYS = {
    "part_index", "file", "compressed_byte_length", "compressed_sha256",
    "uncompressed_byte_length", "uncompressed_sha256",
}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _directory(directory):
    root = Path(directory).resolve(strict=True)
    _require(root.is_dir(), "Codec directory is not an existing directory")
    return root


def _prefix(prefix):
    _require(type(prefix) is str and _PREFIX.fullmatch(prefix) is not None,
             "Part prefix must be a bounded ASCII basename")
    return prefix


def _part_name(prefix, index):
    return f"{prefix}_part_{index:06d}.json.gz"


def write_parent(parent, *, directory, prefix, progress, source_id=None,
                 chunk_bytes=CHUNK_BYTES):
    """Write one parent as exclusive gzip shards and return its exact manifest.

    ``source_id`` defaults to the integer ``parent['source_id']``.  ``progress``
    is caller-owned mutable checkpoint state; only the keys initialized below
    are replaced.  Before every compression/write it identifies the planned
    part, and a failed write leaves ``current_part_file`` available for recovery.
    A completed part is recorded only after its exclusive output file closes.
    This function does not retry, remove, overwrite or resume any output file.
    """
    _require(type(parent) is dict, "Parent must be one JSON-native dictionary")
    actual_source_id = parent.get("source_id")
    _require(type(actual_source_id) is int and actual_source_id >= 0,
             "Parent source_id must be a nonnegative integer")
    if source_id is None:
        source_id = actual_source_id
    _require(type(source_id) is int and source_id == actual_source_id,
             "Explicit source_id does not match the unchanged parent")
    _require(type(chunk_bytes) is int and 1 <= chunk_bytes <= CHUNK_BYTES,
             "Uncompressed chunk size exceeds the codec limit")
    root = _directory(directory)
    prefix = _prefix(prefix)
    completed = []
    progress.update({
        "source_id": source_id, "prefix": prefix, "chunk_bytes": chunk_bytes,
        "phase": "encoding", "complete": False,
        "planned_part_index": None, "planned_part_file": None,
        "current_part_file": None, "completed_part": completed,
        "completed_uncompressed_byte_length": 0,
        "completed_uncompressed_sha256": hashlib.sha256(b"").hexdigest(),
    })
    whole_digest = hashlib.sha256()
    whole_length = 0
    buffer = bytearray()

    def flush():
        nonlocal whole_length
        if not buffer:
            return
        index = len(completed)
        name = _part_name(prefix, index)
        progress.update({"phase": "compressing", "planned_part_index": index,
                         "planned_part_file": name, "current_part_file": None})
        uncompressed = bytes(buffer)
        buffer.clear()
        _require(0 < len(uncompressed) <= chunk_bytes,
                 "Internal uncompressed part size exceeded its bound")
        payload = gzip.compress(uncompressed, compresslevel=1, mtime=0)
        _require(len(payload) < COMPRESSED_PART_BYTES_EXCLUSIVE,
                 "Compressed part is not strictly below 20,000,000 bytes")
        part = {
            "part_index": index, "file": name,
            "compressed_byte_length": len(payload),
            "compressed_sha256": hashlib.sha256(payload).hexdigest(),
            "uncompressed_byte_length": len(uncompressed),
            "uncompressed_sha256": hashlib.sha256(uncompressed).hexdigest(),
        }
        progress.update({"phase": "writing", "current_part_file": name})
        with (root / name).open("xb") as stream:
            written = stream.write(payload)
            _require(written == len(payload), "Incomplete compressed part write")
        whole_digest.update(uncompressed)
        whole_length += len(uncompressed)
        completed.append(part)
        progress.update({
            "phase": "encoding", "planned_part_index": None,
            "planned_part_file": None, "current_part_file": None,
            "completed_uncompressed_byte_length": whole_length,
            "completed_uncompressed_sha256": whole_digest.hexdigest(),
        })

    encoder = json.JSONEncoder(ensure_ascii=False, allow_nan=False,
                               separators=(",", ":"))
    for fragment in encoder.iterencode(parent):
        encoded = fragment.encode("utf-8")
        view = memoryview(encoded)
        offset = 0
        while offset < len(view):
            take = min(chunk_bytes - len(buffer), len(view) - offset)
            buffer.extend(view[offset:offset + take])
            offset += take
            if len(buffer) == chunk_bytes:
                flush()
    flush()
    _require(completed and whole_length > 0, "Empty encoded parent")
    manifest = {
        "format": FORMAT, "version": VERSION, "source_id": source_id,
        "prefix": prefix, "chunk_bytes": chunk_bytes,
        "part_count": len(completed),
        "uncompressed_parent_byte_length": whole_length,
        "uncompressed_parent_sha256": whole_digest.hexdigest(),
        "part": list(completed),
    }
    progress.update({"phase": "complete", "complete": True})
    return manifest


def _validate_manifest(manifest):
    _require(type(manifest) is dict and set(manifest) == _MANIFEST_KEYS,
             "Malformed parent storage manifest")
    _require(manifest["format"] == FORMAT and manifest["version"] == VERSION
             and type(manifest["version"]) is int, "Unsupported codec format")
    _require(type(manifest["source_id"]) is int and manifest["source_id"] >= 0,
             "Malformed manifest source_id")
    prefix = _prefix(manifest["prefix"])
    cap = manifest["chunk_bytes"]
    _require(type(cap) is int and 1 <= cap <= CHUNK_BYTES,
             "Manifest uncompressed chunk size exceeds the codec limit")
    parts = manifest["part"]
    _require(type(parts) is list and parts, "Missing ordered part collection")
    _require(type(manifest["part_count"]) is int
             and manifest["part_count"] == len(parts), "Part count mismatch")
    _require(type(manifest["uncompressed_parent_byte_length"]) is int
             and manifest["uncompressed_parent_byte_length"] > 0,
             "Invalid whole-parent byte length")
    _require(type(manifest["uncompressed_parent_sha256"]) is str
             and _SHA256.fullmatch(manifest["uncompressed_parent_sha256"]),
             "Invalid whole-parent SHA-256")
    total = 0
    for index, part in enumerate(parts):
        _require(type(part) is dict and set(part) == _PART_KEYS,
                 "Malformed part descriptor")
        _require(type(part["part_index"]) is int and part["part_index"] == index,
                 "Missing, duplicate or out-of-order part index")
        _require(part["file"] == _part_name(prefix, index),
                 "Part path is not its ordered basename")
        size = part["compressed_byte_length"]
        _require(type(size) is int and 0 < size < COMPRESSED_PART_BYTES_EXCLUSIVE,
                 "Compressed part length is outside the codec limit")
        size = part["uncompressed_byte_length"]
        _require(type(size) is int and 0 < size <= cap,
                 "Uncompressed part length is outside its chunk limit")
        _require(index == len(parts) - 1 or size == cap,
                 "A non-final part is not a full chunk")
        total += size
        for key in ("compressed_sha256", "uncompressed_sha256"):
            _require(type(part[key]) is str and _SHA256.fullmatch(part[key]),
                     "Invalid part SHA-256")
    _require(total == manifest["uncompressed_parent_byte_length"],
             "Part lengths do not sum to the whole-parent byte length")
    return parts, cap


def iter_parent_bytes(manifest, *, directory):
    """Yield bounded verified UTF-8 byte chunks; exhaust for the parent digest.

    A chunk may split a multibyte code point.  Decode only after joining all
    chunks, or use an incremental UTF-8 decoder.  Every compressed part must be
    one complete gzip member with mtime zero and no trailing data.
    """
    parts, cap = _validate_manifest(manifest)
    root = _directory(directory)
    whole_digest = hashlib.sha256()
    whole_length = 0
    for part in parts:
        path = root / part["file"]
        _require(path.resolve(strict=True).parent == root,
                 "Part path escapes the codec directory")
        expected_size = part["compressed_byte_length"]
        _require(path.stat().st_size == expected_size, "Physical part size mismatch")
        with path.open("rb") as stream:
            payload = stream.read(expected_size + 1)
        _require(len(payload) == expected_size, "Compressed part length changed")
        _require(hashlib.sha256(payload).hexdigest() == part["compressed_sha256"],
                 "Compressed part SHA-256 mismatch")
        _require(len(payload) >= 18 and payload[:3] == b"\x1f\x8b\x08"
                 and payload[4:8] == b"\0\0\0\0", "Invalid gzip format or mtime")
        expected_raw = part["uncompressed_byte_length"]
        decoder = zlib.decompressobj(wbits=31)
        uncompressed = decoder.decompress(payload, min(expected_raw + 1, cap))
        _require(len(uncompressed) == expected_raw and len(uncompressed) <= cap,
                 "Decompressed part exceeded or missed its declared byte length")
        _require(decoder.eof and not decoder.unconsumed_tail and not decoder.unused_data,
                 "Incomplete gzip member, excess expansion or trailing data")
        _require(hashlib.sha256(uncompressed).hexdigest() == part["uncompressed_sha256"],
                 "Uncompressed part SHA-256 mismatch")
        whole_digest.update(uncompressed)
        whole_length += len(uncompressed)
        yield uncompressed
    _require(whole_length == manifest["uncompressed_parent_byte_length"],
             "Whole-parent byte length mismatch")
    _require(whole_digest.hexdigest() == manifest["uncompressed_parent_sha256"],
             "Whole-parent SHA-256 mismatch")


def _reject_constant(value):
    raise ValueError("Non-finite JSON constant: " + value)


def read_parent(manifest, *, directory):
    """Read and validate one parent object; never read a parent collection."""
    data = b"".join(iter_parent_bytes(manifest, directory=directory))
    parent = json.loads(data.decode("utf-8"), parse_constant=_reject_constant)
    _require(type(parent) is dict and type(parent.get("source_id")) is int
             and parent["source_id"] == manifest["source_id"],
             "Decoded parent source identity differs from its manifest")
    return parent
