#!/usr/bin/env python3
"""Write the first N records of a standard four-line FASTQ file."""
from __future__ import annotations

import argparse
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--records", type=int, default=1000)
    args = parser.parse_args()
    if args.records < 1:
        parser.error("--records must be positive")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    with args.input.open(encoding="ascii", newline="") as source, args.output.open(
        "w", encoding="ascii", newline=""
    ) as target:
        while written < args.records:
            record = [source.readline() for _ in range(4)]
            if record[0] == "":
                break
            if any(line == "" for line in record):
                raise ValueError(f"Incomplete FASTQ record {written + 1}")
            header, sequence, separator, quality = record
            if not header.startswith("@") or not separator.startswith("+"):
                raise ValueError(f"Malformed FASTQ record {written + 1}")
            sequence = sequence.rstrip("\r\n")
            quality = quality.rstrip("\r\n")
            if not sequence or len(sequence) != len(quality):
                raise ValueError(f"Invalid sequence/quality length in record {written + 1}")
            target.writelines(record)
            written += 1

    if written == 0:
        raise ValueError("The input FASTQ contains no records")
    print(f"Wrote {written} FASTQ records to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
