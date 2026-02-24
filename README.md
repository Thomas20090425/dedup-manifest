# dedup-manifest

A safe, scriptable duplicate-file cleanup helper for local folders.

## Problem
When storage fills up, duplicate files are usually spread across backup exports, downloads, and old project folders. Most duplicate finders either auto-delete too aggressively or require a GUI.

## Solution
`dedup-manifest` scans a directory, detects true duplicates with SHA-256 hashes, and writes a JSON manifest that explicitly records:
- file kept per duplicate group,
- file paths proposed for deletion,
- estimated reclaimable bytes.

You can review/edit the manifest first, then apply it.

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e . pytest ruff
```

## Usage
Scan and create a manifest:
```bash
dedup-manifest scan /path/to/folder --output dedup-manifest.json
```

Preview totals:
```bash
dedup-manifest preview --manifest dedup-manifest.json
```

Apply deletions listed in manifest:
```bash
dedup-manifest apply /path/to/folder --manifest dedup-manifest.json
```

## Validation
```bash
ruff check .
pytest -q
```

## Architecture
- `core.py`: file discovery, hashing, duplicate grouping
- `manifest.py`: manifest creation/writing/application
- `cli.py`: command-line interface with `scan`, `preview`, `apply`
- `tests/`: pytest coverage for duplicate detection + manifest roundtrip

## Limitations
- Uses full-file SHA-256; large directory scans can be slow.
- No move-to-trash integration yet (permanent delete when applying manifest).
- No file lock handling for concurrently modified files.

## Future Improvements
- Two-phase hashing (size + sample + full hash) for speed.
- Optional OS trash integration instead of unlink.
- Include checksum verification before final delete in apply mode.
- Interactive TUI approval mode.

## Attribution & Licenses
- Original implementation created by **Thomas20090425**.
- No third-party code was copied into this repository.
- Distributed under the MIT License (see `LICENSE`).

## Creator Metadata
- Primary creator credit: **Thomas20090425**
- Initial repository author/committer configured accordingly.

---
Created on 2026-02-24 (UTC)
