# Release notes

## 1.0.0 — initial documented release candidate

This release packages the cleaned educational DNA read-matching practical and its validation/documentation work.

### Included

- Single-record FASTA reference parsing and validation.
- Four-line FASTQ sequence parsing and validation.
- DNA alphabet validation for A/C/G/T/N.
- FASTQ sequence/quality length checks and printable quality-character checks.
- Reverse-complement generation.
- Naive exact substring matching, including overlapping hits.
- First-seed matching in forward and reverse-complement orientations.
- Per-read counting (a read is counted once even when multiple positions match).
- Command-line interface with required input paths, configurable seed length, and read limit.
- Automated unit and subprocess-based CLI tests (35 tests in the release candidate).
- GitHub Actions CI and an implementation/study guide.

### Verification

- The test workflow passed on the merged `main` commit `cdf2bdee22f2497a1169847b7e970cbfc648e7ba`.
- Tests use synthetic inputs and temporary files.
- No performance benchmark on real sequencing datasets is included.

### Known limitations

- Exact matching only; no mismatches, insertions, or deletions.
- Only the first seed from each read is searched.
- One FASTA reference record and four-line FASTQ records only.
- Quality scores are not interpreted or used in matching.
- Naive search has O(n × m) worst-case time complexity.
- No k-mer index, suffix array, BLAST integration, approximate aligner, or assembly workflow is implemented.
- External course datasets are not bundled.
- No software licence is declared; check course-material permissions before redistribution.

### Reproducibility

Run the tests with:

```bash
python -m unittest discover -s tests -v
```

Run the program with:

```bash
python sequence_read_matching.py --reference data/phix.fa --reads data/ERR266411_1.first1000.fastq --seed-length 30 --limit 1000
```

Use `--limit 0` to process all reads.

This document records the proposed 1.0.0 release scope. A GitHub Release/tag should be published only after the repository owner confirms the release version and final publication.
