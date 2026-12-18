#!/usr/bin/env python3
"""Summarise primary mapped/unmapped read records in a SAM file."""
from __future__ import annotations

import argparse
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sam", type=Path)
    args = parser.parse_args()
    total = mapped = unmapped = 0
    with args.sam.open(encoding="utf-8") as handle:
        for line in handle:
            if not line or line.startswith("@"):
                continue
            fields = line.rstrip("\n").split("\t")
            if len(fields) < 11:
                raise ValueError("Malformed SAM alignment record")
            flag = int(fields[1])
            # Count one primary record per read; exclude secondary/supplementary.
            if flag & 0x100 or flag & 0x800:
                continue
            total += 1
            if flag & 0x4:
                unmapped += 1
            else:
                mapped += 1
    percentage = (100.0 * mapped / total) if total else 0.0
    print(f"Primary read records: {total}")
    print(f"Mapped: {mapped} ({percentage:.2f}%)")
    print(f"Unmapped: {unmapped}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
