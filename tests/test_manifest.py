import json
from pathlib import Path

from dedup_manifest.core import build_records, find_duplicate_groups
from dedup_manifest.manifest import apply_manifest, build_manifest, write_manifest


def _write(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)


def test_manifest_roundtrip(tmp_path: Path) -> None:
    _write(tmp_path / "x/one.txt", b"same")
    _write(tmp_path / "x/two.txt", b"same")
    _write(tmp_path / "x/three.txt", b"diff")

    manifest_path = tmp_path / "manifest.json"

    records = build_records(tmp_path)
    groups = find_duplicate_groups(records)
    data = build_manifest(groups, tmp_path)
    write_manifest(data, manifest_path)

    loaded = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert loaded["duplicate_group_count"] == 1

    deleted = apply_manifest(manifest_path, tmp_path)
    assert len(deleted) == 1
    assert (tmp_path / "x/three.txt").exists()
