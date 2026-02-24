from __future__ import annotations

import argparse
import json
from pathlib import Path

from .core import build_records, find_duplicate_groups
from .manifest import apply_manifest, build_manifest, write_manifest


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate and apply duplicate cleanup manifests.")
    sub = parser.add_subparsers(dest="command", required=True)

    scan = sub.add_parser("scan", help="Scan directory and write manifest JSON")
    scan.add_argument("root", type=Path)
    scan.add_argument("--output", type=Path, default=Path("dedup-manifest.json"))
    scan.add_argument(
        "--min-size",
        type=int,
        default=1,
        help="Ignore files below this size in bytes",
    )

    apply_cmd = sub.add_parser(
        "apply",
        help="Apply a manifest and delete only listed duplicate files",
    )
    apply_cmd.add_argument("root", type=Path)
    apply_cmd.add_argument("--manifest", type=Path, default=Path("dedup-manifest.json"))

    preview = sub.add_parser("preview", help="Preview manifest summary")
    preview.add_argument("--manifest", type=Path, default=Path("dedup-manifest.json"))

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "scan":
        root = args.root.resolve()
        records = build_records(root, min_size=args.min_size)
        groups = find_duplicate_groups(records)
        data = build_manifest(groups, root)
        write_manifest(data, args.output)
        print(f"Wrote {args.output} with {data['duplicate_group_count']} duplicate groups")
        return 0

    if args.command == "apply":
        root = args.root.resolve()
        deleted = apply_manifest(args.manifest, root)
        print(f"Deleted {len(deleted)} files")
        return 0

    if args.command == "preview":
        data = json.loads(args.manifest.read_text(encoding="utf-8"))
        print(
            f"groups={data.get('duplicate_group_count', 0)} "
            f"reclaimable_bytes={data.get('reclaimable_bytes', 0)}"
        )
        return 0

    parser.error("Unknown command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
