"""Read-only local evidence identity boundary; no scientific claim evaluation."""
import hashlib
import json
import math
from pathlib import Path


def blob_id(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def finite_tree(value):
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("non-finite number")
    if isinstance(value, dict):
        for v in value.values():
            finite_tree(v)
    if isinstance(value, list):
        for v in value:
            finite_tree(v)


def verify_bytes(raw, expected_blob, limit=1048576):
    if len(raw) > limit:
        return {"status": "TOO_LARGE"}
    observed = blob_id(raw)
    if observed != expected_blob:
        return {"status": "DIGEST_MISMATCH", "observed_blob": observed}
    try:
        parsed = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
        finite_tree(parsed)
    except (ValueError, UnicodeError, RecursionError):
        return {"status": "INVALID_JSON"}
    if not isinstance(parsed, dict):
        return {"status": "INVALID_DOCUMENT"}
    return {"status": "BYTES_VERIFIED", "git_blob": observed,
            "sha256": hashlib.sha256(raw).hexdigest(), "byte_count": len(raw),
            "document": parsed}


def resolve(root, relative, manifest):
    # manifest is trusted configuration, never taken from a catalog record.
    if relative not in manifest["files"]:
        return {"status": "PATH_NOT_ALLOWED"}
    parts = Path(relative).parts
    if Path(relative).is_absolute() or ".." in parts:
        return {"status": "PATH_NOT_ALLOWED"}
    path = Path(root)
    if path.is_symlink():
        return {"status": "SYMLINK_REJECTED"}
    for part in parts:
        path = path / part
        if path.is_symlink():
            return {"status": "SYMLINK_REJECTED"}
    try:
        with path.open("rb") as handle:
            raw = handle.read(manifest["max_bytes"] + 1)
    except FileNotFoundError:
        return {"status": "MISSING_REFERENCE"}
    except OSError:
        return {"status": "READ_ERROR"}
    return verify_bytes(raw, manifest["files"][relative], manifest["max_bytes"])
