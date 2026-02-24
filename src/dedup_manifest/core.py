from __future__ import annotations

import hashlib
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class FileRecord:
    path: Path
    size: int
    digest: str


@dataclass(frozen=True)
class DuplicateGroup:
    digest: str
    records: list[FileRecord]


def iter_files(root: Path) -> list[Path]:
    files = [p for p in root.rglob("*") if p.is_file()]
    files.sort()
    return files


def hash_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(chunk_size):
            h.update(chunk)
    return h.hexdigest()


def build_records(root: Path, min_size: int = 1) -> list[FileRecord]:
    records: list[FileRecord] = []
    for p in iter_files(root):
        size = p.stat().st_size
        if size < min_size:
            continue
        records.append(FileRecord(path=p, size=size, digest=hash_file(p)))
    return records


def find_duplicate_groups(records: list[FileRecord]) -> list[DuplicateGroup]:
    by_digest: dict[str, list[FileRecord]] = defaultdict(list)
    for record in records:
        by_digest[record.digest].append(record)

    groups = [
        DuplicateGroup(digest=digest, records=sorted(group, key=lambda r: str(r.path)))
        for digest, group in by_digest.items()
        if len(group) > 1
    ]
    groups.sort(key=lambda g: g.digest)
    return groups


def choose_keep(records: list[FileRecord]) -> FileRecord:
    return sorted(records, key=lambda r: (len(str(r.path)), str(r.path)))[0]
