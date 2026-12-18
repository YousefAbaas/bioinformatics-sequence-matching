#!/usr/bin/env python3
"""Educational DNA read-matching practical using naive exact matching.

This is a cleaned, documented refactor of the accompanying original practical
script. It uses only the Python standard library.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable

DNA_ALPHABET = frozenset("ACGTN")


def _validate_dna(sequence: str, *, label: str) -> str:
    """Return an uppercase DNA sequence or raise a clear validation error."""
    normalized = sequence.upper()
    invalid = sorted(set(normalized) - DNA_ALPHABET)
    if invalid:
        raise ValueError(f"{label} contains unsupported DNA symbols: {''.join(invalid)}")
    return normalized


def read_fasta(path: str | Path) -> str:
    """Read a single-reference FASTA file and return its sequence.

    This educational exercise expects one reference record. Rejecting multiple
    records avoids creating artificial matches across concatenated contigs.
    """
    fasta_path = Path(path)
    current: list[str] | None = None
    header_count = 0

    try:
        with fasta_path.open("r", encoding="utf-8") as handle:
            for line_number, raw_line in enumerate(handle, start=1):
                line = raw_line.strip()
                if not line:
                    continue
                if line.startswith(">"):
                    header_count += 1
                    if header_count > 1:
                        raise ValueError(
                            f"Expected exactly one FASTA record in '{fasta_path}', "
                            "but found more than one."
                        )
                    if not line[1:].strip():
                        raise ValueError(f"Empty FASTA header on line {line_number}")
                    current = []
                    continue
                if current is None:
                    raise ValueError(
                        f"FASTA sequence data appears before the header on line {line_number}"
                    )
                current.append(_validate_dna(line, label=f"FASTA line {line_number}"))
    except OSError as exc:
        raise OSError(f"Could not read FASTA file '{fasta_path}': {exc}") from exc

    if header_count != 1 or not current:
        raise ValueError(
            f"Expected exactly one non-empty FASTA record in '{fasta_path}'. "
            f"Found {header_count} header(s) and "
            f"{len(current) if current is not None else 0} sequence line(s)."
        )
    sequence = "".join(current)
    if not sequence:
        raise ValueError(f"FASTA record in '{fasta_path}' has an empty sequence")
    return sequence


def read_fastq_sequences(path: str | Path, limit: int | None = None) -> list[str]:
    """Read sequence lines from a standard four-line FASTQ file.

    Quality strings are checked for matching lengths but are not analysed.
    Set limit to process only the first N reads, as in the original exercise.
    """
    if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or limit < 1):
        raise ValueError("limit must be a positive integer or None")

    fastq_path = Path(path)
    sequences: list[str] = []
    try:
        with fastq_path.open("r", encoding="utf-8") as handle:
            record_number = 0
            while limit is None or len(sequences) < limit:
                header = handle.readline()
                if header == "":
                    break
                sequence_line = handle.readline()
                plus_line = handle.readline()
                quality_line = handle.readline()
                record_number += 1

                if not sequence_line or not plus_line or not quality_line:
                    raise ValueError(f"Incomplete FASTQ record {record_number} in '{fastq_path}'")
                if not header.startswith("@") or not header[1:].strip():
                    raise ValueError(f"Invalid FASTQ header in record {record_number}")
                if not plus_line.startswith("+"):
                    raise ValueError(f"Invalid FASTQ separator in record {record_number}")

                sequence = _validate_dna(
                    sequence_line.strip(), label=f"FASTQ sequence in record {record_number}"
                )
                quality = quality_line.rstrip("\r\n")
                if any(ord(char) < 33 or ord(char) > 126 for char in quality):
                    raise ValueError(
                        f"Invalid FASTQ quality character in record {record_number}; "
                        "quality characters must be printable ASCII (33-126)"
                    )
                if len(sequence) != len(quality):
                    raise ValueError(
                        f"Sequence/quality length mismatch in FASTQ record {record_number}"
                    )
                if not sequence:
                    raise ValueError(f"Empty sequence in FASTQ record {record_number}")
                sequences.append(sequence)
    except OSError as exc:
        raise OSError(f"Could not read FASTQ file '{fastq_path}': {exc}") from exc

    return sequences


def reverse_complement(sequence: str) -> str:
    """Return the reverse complement for DNA strings containing A/C/G/T/N."""
    normalized = _validate_dna(sequence, label="DNA sequence")
    complements = str.maketrans({"A": "T", "C": "G", "G": "C", "T": "A", "N": "N"})
    return normalized.translate(complements)[::-1]


def naive_exact_matches(pattern: str, text: str) -> list[int]:
    """Return all zero-based exact-match offsets, including overlapping hits.

    Time complexity: O(n * m), where n is the text length and m is the
    pattern length. No mismatches or insertions/deletions are allowed.
    """
    pattern = _validate_dna(pattern, label="Pattern")
    text = _validate_dna(text, label="Reference sequence")
    if not pattern:
        raise ValueError("pattern must not be empty")

    offsets: list[int] = []
    last_start = len(text) - len(pattern)
    for start in range(last_start + 1):
        for offset, base in enumerate(pattern):
            if text[start + offset] != base:
                break
        else:
            offsets.append(start)
    return offsets


def count_reads_with_exact_seed_match(
    reference: str,
    reads: Iterable[str],
    seed_length: int = 30,
) -> tuple[int, int]:
    """Count reads whose first seed has an exact hit in either strand.

    Each read contributes at most one to the matched count, even if the seed
    has multiple occurrences or matches on both strands.
    """
    reference = _validate_dna(reference, label="Reference sequence")
    if isinstance(seed_length, bool) or not isinstance(seed_length, int) or seed_length < 1:
        raise ValueError("seed_length must be a positive integer")
    if not reference:
        raise ValueError("reference must not be empty")

    total_reads = 0
    matched_reads = 0
    for read in reads:
        normalized_read = _validate_dna(read, label="Read")
        if not normalized_read:
            continue
        total_reads += 1
        seed = normalized_read[:seed_length]
        forward_hits = naive_exact_matches(seed, reference)
        reverse_hits = naive_exact_matches(reverse_complement(seed), reference)
        if forward_hits or reverse_hits:
            matched_reads += 1
    return matched_reads, total_reads


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Count FASTQ reads with an exact seed match in a single FASTA reference."
    )
    parser.add_argument("--reference", required=True, help="Path to a single-record FASTA reference")
    parser.add_argument("--reads", required=True, help="Path to a four-line FASTQ reads file")
    parser.add_argument(
        "--seed-length", type=int, default=30,
        help="Number of leading read bases to search (default: 30)",
    )
    parser.add_argument(
        "--limit", type=int, default=1000,
        help="Maximum number of reads to process (default: 1000; use 0 for all reads)",
    )
    args = parser.parse_args()

    try:
        reference = read_fasta(args.reference)
        limit = None if args.limit == 0 else args.limit
        reads = read_fastq_sequences(args.reads, limit=limit)
        matched, total = count_reads_with_exact_seed_match(
            reference, reads, seed_length=args.seed_length
        )
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    percentage = (100.0 * matched / total) if total else 0.0
    print(f"{matched} / {total} reads matched exactly ({percentage:.2f}%).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
