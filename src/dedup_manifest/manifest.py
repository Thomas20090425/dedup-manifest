from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from .core import DuplicateGroup, choose_keep


def _to_rel(path: Path, root: Path) -> str:
    return str(path.relative_to(root))


def build_manifest(groups: list[DuplicateGroup], root: Path) -> dict:
    items = []
    reclaimable = 0
    for group in groups:
        keep = choose_keep(group.records)
        delete_candidates = [r for r in group.records if r != keep]
        reclaimable += sum(r.size for r in delete_candidates)
        items.append(
            {
                "digest": group.digest,
                "size": keep.size,
                "keep": _to_rel(keep.path, root),
                "delete": [_to_rel(r.path, root) for r in delete_candidates],
            }
        )

    return {
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "root": str(root),
        "duplicate_group_count": len(items),
        "reclaimable_bytes": reclaimable,
        "items": items,
    }


def write_manifest(data: dict, output: Path) -> None:
    output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def apply_manifest(manifest_path: Path, root: Path) -> list[Path]:
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    deleted: list[Path] = []
    for item in data.get("items", []):
        for rel in item.get("delete", []):
            target = root / rel
            if target.exists() and target.is_file():
                target.unlink()
                deleted.append(target)
    return deleted
