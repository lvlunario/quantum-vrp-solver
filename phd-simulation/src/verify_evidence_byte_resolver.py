"""Bounded byte-reader checks; never invokes a solver or migration."""
import hashlib
import json
import platform
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from evidence_byte_resolver import blob_id, resolve, verify_bytes

ROOT = Path(__file__).resolve().parents[1]


def main():
    manifest_path = ROOT / "docs/evidence-byte-manifest-v1.json"
    manifest = json.loads(manifest_path.read_text())
    retained = []
    for path in manifest["files"]:
        report = resolve(ROOT, path, manifest)
        report.pop("document", None)
        retained.append({"path": path, **report})
    checks = []
    def check(name, expected, observed):
        checks.append({"name": name, "expected": expected,
                       "observed": observed, "passed": expected == observed})
    for r in retained:
        check(r["path"], "BYTES_VERIFIED", r["status"])
    good = b'{"value":1}\n'
    fixtures = [
        ("unchanged_synthetic", good, blob_id(good), "BYTES_VERIFIED"),
        ("changed_bytes", b'{"value":2}\n', blob_id(good), "DIGEST_MISMATCH"),
        ("invalid_utf8", b'\xff', blob_id(b'\xff'), "INVALID_JSON"),
        ("duplicate_keys", b'{"a":1,"a":2}', blob_id(b'{"a":1,"a":2}'), "INVALID_JSON"),
        ("nan", b'{"a":NaN}', blob_id(b'{"a":NaN}'), "INVALID_JSON"),
        ("overflow_float", b'{"a":1e999}', blob_id(b'{"a":1e999}'), "INVALID_JSON"),
        ("not_object", b'[]', blob_id(b'[]'), "INVALID_DOCUMENT"),
    ]
    for name, raw, expected_blob, expected in fixtures:
        check(name, expected, verify_bytes(raw, expected_blob)["status"])
    check("size_bound", "TOO_LARGE", verify_bytes(good, blob_id(good), 2)["status"])
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        m = {"files": {"results/control.json": blob_id(good)}, "max_bytes": 1048576}
        check("missing", "MISSING_REFERENCE", resolve(root, "results/control.json", m)["status"])
        check("traversal", "PATH_NOT_ALLOWED", resolve(root, "../control.json", m)["status"])
        (root / "results").mkdir()
        (root / "target.json").write_bytes(good)
        (root / "results/control.json").symlink_to(root / "target.json")
        check("symlink", "SYMLINK_REJECTED", resolve(root, "results/control.json", m)["status"])
    assert all(c["passed"] for c in checks), checks
    sources = [manifest_path, Path(__file__), ROOT / "src/evidence_byte_resolver.py"]
    result = {
        "story_date": "2026-12-04", "status": "BYTE_IDENTITY_CHECKS_ONLY",
        "executed_at_utc": datetime.now(timezone.utc).isoformat(),
        "python": platform.python_version(),
        "command": "python3 phd-simulation/src/verify_evidence_byte_resolver.py",
        "source_commit": manifest["source_commit"],
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
        "data": "Four retained synthetic-development JSON files; deterministic synthetic byte fixtures embedded in verifier.",
        "summary": {"checks_passed": len(checks), "retained_files_verified": len(retained),
                    "scientific_claims_verified": 0, "catalog_migrations": 0},
        "retained_files": retained, "checks": checks,
        "resource_counters": {"protocol_mutants": 0, "sdk_statevectors": 0, "search_evaluations": 0,
                              "shots": 0, "hardware_jobs": 0, "pilot_baseline_reserved": False},
        "limitations": ["Trusted manifest required; no adversarial concurrent-filesystem protection.",
                       "No semantic witness verification, migration, scientific callback or current SDK preflight."]
    }
    with (ROOT / "results/2026-12-04-evidence-byte-resolver.json").open("x") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    print(json.dumps(result["summary"]))


if __name__ == "__main__":
    main()
