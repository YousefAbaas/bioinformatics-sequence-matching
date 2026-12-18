[![Python tests](https://github.com/YousefAbaas/bioinformatics-sequence-matching/actions/workflows/tests.yml/badge.svg)](https://github.com/YousefAbaas/bioinformatics-sequence-matching/actions/workflows/tests.yml)

# DNA Sequence Read Matching — Bioinformatics Practical

**Author:** Yousef Abbas  
**Academic background:** Final-year Informatics Engineering student, Software Engineering and Information Systems, Homs University  
**Project context:** Introductory DNA sequence-matching practical  
**Language:** Python 3.10+ (standard library only)

## Overview

This repository documents my first practical step in applying an Informatics Engineering background to biological sequence data: an introductory Python exercise in handling DNA sequencing reads and checking exact matches against a reference sequence.

The original coursework script supplied with the practical is preserved in **source/original_practical.py**. The top-level **sequence_read_matching.py** is a separately labelled, cleaned and documented refactor. The refactor adds input validation, command-line arguments, clearer errors and an automated test suite.

## Relevance to Systems Biology and Bioinformatics

As a final-year Informatics Engineering student, I am beginning to apply my software-engineering and computational background to biological data. This repository records one concrete first step: an introductory Python practical for handling DNA sequencing reads and checking exact seed matches against a reference.

The practical covers FASTA/FASTQ parsing, nucleotide validation, reverse-complement handling, and exact sequence matching. I have organised and extended the exercise with clearer function responsibilities, input validation, a command-line interface, automated tests, documentation, and continuous integration. These practices show how I am transferring skills from software engineering—structured implementation, testing, data validation, and reproducibility—to a bioinformatics problem.

This is an emerging foundation, not a claim of advanced bioinformatics expertise. The program does **not** perform full read alignment, biological interpretation, statistical modelling, or production-scale analysis. It has not been benchmarked on real sequencing datasets. Quality-aware processing, real-dataset evaluation, and indexed or alignment-based comparisons are future learning directions, not implemented features.

The academic transition and the project's scope are explained in [Academic Positioning: From Informatics Engineering to Bioinformatics](docs/academic-positioning.md). The project can support an honest academic-fit narrative for Systems Biology and Bioinformatics, but it does not by itself establish scholarship eligibility, selection, or a Brightlands thesis-internship placement.

## What is implemented

- Reading a single-record reference genome from FASTA.
- Reading sequence records from standard four-line FASTQ.
- Generating a DNA reverse complement (A ↔ T, C ↔ G, N ↔ N).
- Finding all exact pattern occurrences with a straightforward naive search.
- Checking the first *k* bases of each read against both orientations of the reference.
- Counting each read once when at least one exact hit is found.

## Scope and limitations

This is an introductory educational exercise, **not a production read aligner**. Matching is exact: mismatches, insertions and deletions are not allowed, and FASTQ quality scores are not used. Naive matching has time complexity O(n × m), where n is the reference length and m is the pattern length.

The practical's wider teaching material also discusses k-mer indexing, ordered lists, hash tables, suffix arrays, sequence alignment, dynamic programming, BLAST and protein sequence analysis. Those topics should not be interpreted as implemented by the script in this repository. The original and refactored scripts here implement the functions listed above only.

## Release notes

See [RELEASE_NOTES.md](RELEASE_NOTES.md) for the proposed 1.0.0 release scope, verification record, reproducibility commands, and known limitations. The GitHub Release and version tag have not yet been published.

## Reproducible real-data experiment

See [the PhiX174 experiment](experiments/phix174/README.md) for a documented protocol using public sequencing reads (ERR266411), the NCBI RefSeq genome (NC_001422.1), and a carefully qualified comparison between the current 30-base exact-seed check and strict full-read Bowtie 2 mapping. The protocol is reproducible; results are not claimed until the workflow has actually been run and its outputs checked.

## Study and interview preparation

See [docs/current-implementation-guide.md](docs/current-implementation-guide.md) for a walkthrough of the current implementation, its algorithm, complexity, command-line behaviour, test coverage, limitations, and academic interview practice questions. The guide describes only implemented features; k-mer indexing remains future work.

## Requirements

- Python 3.10 or later
- No third-party Python packages

## Input data

The original practical refers to these input files:

- **phix.fa** — reference genome in FASTA format
- **ERR266411_1.first1000.fastq** — sequencing reads used in the exercise

The datasets were not present among the supplied materials when this repository was prepared, so they are not included. Place authorised copies in a local **data/** directory. The Git ignore rules exclude FASTA and FASTQ files to avoid committing external or potentially large datasets.

## Run

From the repository root:

    python sequence_read_matching.py \
      --reference data/phix.fa \
      --reads data/ERR266411_1.first1000.fastq \
      --seed-length 30 \
      --limit 1000

Use **--limit 0** to process all reads in the FASTQ file.

The program reports how many reads had at least one exact match for the selected seed length, considering both the read and its reverse complement.

### Command-line behaviour

- Both `--reference` and `--reads` are required.
- `--seed-length` must be a positive integer.
- `--limit` defaults to 1000; a positive value processes at most that many reads, while `0` processes all reads.
- Invalid input files or parameter values are reported through argparse as command-line errors (exit status 2).
- `--help` prints usage information and exits successfully (status 0).

## Tests

Run the test suite with:

    python -m unittest discover -s tests -v

The tests use small synthetic sequences and temporary files. The original coursework datasets are not required.

## Provenance and academic integrity

The file in **source/** preserves the original practical script provided for this exercise. The top-level refactor, tests, repository structure and documentation are separate organisation and improvement work. They are labelled separately so the original exercise is not confused with later refactoring.

This repository is intended as a transparent record of an introductory practical, not as evidence of professional bioinformatics research or advanced machine-learning experience. No licence has been added. Do not redistribute course materials or datasets without checking their applicable permissions.
