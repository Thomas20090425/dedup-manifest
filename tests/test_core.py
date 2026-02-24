from pathlib import Path

from dedup_manifest.core import build_records, find_duplicate_groups


def _write(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)


def test_find_duplicates(tmp_path: Path) -> None:
    _write(tmp_path / "a.txt", b"hello")
    _write(tmp_path / "b.txt", b"hello")
    _write(tmp_path / "c.txt", b"world")

    records = build_records(tmp_path)
    groups = find_duplicate_groups(records)

    assert len(groups) == 1
    assert len(groups[0].records) == 2
