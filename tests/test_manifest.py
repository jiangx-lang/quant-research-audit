import hashlib
import json

from quant_research_audit.manifest import verify_manifest


def write_manifest(tmp_path, files):
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps({"version": 1, "files": files}), encoding="utf-8")
    return path


def test_manifest_valid_hash(tmp_path):
    artifact = tmp_path / "artifact.txt"
    artifact.write_text("public example\n", encoding="utf-8")
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    assert verify_manifest(
        write_manifest(tmp_path, [{"path": "artifact.txt", "sha256": digest}])
    ).passed


def test_manifest_detects_hash_mismatch(tmp_path):
    (tmp_path / "artifact.txt").write_text("changed", encoding="utf-8")
    report = verify_manifest(
        write_manifest(tmp_path, [{"path": "artifact.txt", "sha256": "0" * 64}])
    )
    assert report.findings[0].code == "hash_mismatch"


def test_manifest_detects_missing_file(tmp_path):
    report = verify_manifest(write_manifest(tmp_path, [{"path": "missing", "sha256": "0" * 64}]))
    assert report.findings[0].code == "missing_file"


def test_manifest_rejects_parent_traversal(tmp_path):
    report = verify_manifest(write_manifest(tmp_path, [{"path": "../outside", "sha256": "0" * 64}]))
    assert report.findings[0].code == "unsafe_path"


def test_manifest_rejects_bad_schema(tmp_path):
    report = verify_manifest(write_manifest(tmp_path, [{"path": "x", "sha256": "bad"}]))
    assert report.findings[0].code == "invalid_manifest"
