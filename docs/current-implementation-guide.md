# Current Implementation: Study and Interview Guide

This guide explains the code that is already present in the repository. It is a learning aid, not a claim that every concept has been independently mastered by the author.

## 1. What problem does the program solve?

The program takes one reference DNA sequence from a FASTA file and a collection of sequencing reads from a four-line FASTQ file. For each read, it takes the first `seed_length` bases and checks whether that seed occurs **exactly** in the reference in either orientation:

- the seed as written in the read (forward orientation);
- the reverse complement of the seed (opposite DNA strand).

A read is counted as matched if at least one of those searches finds a hit. A read contributes at most one to the matched-read count, even if it has several hit positions.

This is exact substring matching, not full read alignment.

## 2. Data formats

### FASTA reference

A FASTA record starts with a header line beginning with `>`; the following sequence lines are concatenated. The current reader intentionally accepts exactly one non-empty reference record. It converts bases to uppercase and accepts only `A`, `C`, `G`, `T`, and `N`.

### Four-line FASTQ reads

Each record is expected to contain four lines:

1. a header beginning with `@`;
2. the DNA sequence;
3. a separator beginning with `+`;
4. the quality string.

The reader checks the record structure and that sequence and quality strings have equal lengths. It returns the sequences only. Quality characters are not interpreted as quality scores or used in matching. Wrapped/multiline FASTQ records are outside the current implementation's scope.

## 3. Main functions and their responsibilities

| Function | Responsibility |
| --- | --- |
| `_validate_dna` | Uppercase a sequence and reject symbols outside the supported alphabet. |
| `read_fasta` | Read and validate one reference record. |
| `read_fastq_sequences` | Read sequence lines from four-line FASTQ records, optionally stopping at a limit. |
| `reverse_complement` | Complement each base and reverse the resulting string. |
| `naive_exact_matches` | Return every exact occurrence of a pattern in a text. |
| `count_reads_with_exact_seed_match` | Test each read's leading seed in both orientations and count matched reads. |
| `main` | Parse command-line arguments, call the functions, and print the summary. |

## 4. How the naive search works

For a pattern of length `m` and reference text of length `n`, the algorithm tries every possible starting position from `0` through `n - m`.

At each position it compares the pattern with the corresponding text characters from left to right:

- if a character differs, it stops comparing at that position and tries the next start;
- if every character matches, it records that start offset;
- it continues scanning, so overlapping matches are included.

The returned positions are zero-based. The worst-case time complexity is **O(n × m)**, and the output list can contain multiple positions.

Example: searching for `AAA` in `AAAAA` returns `[0, 1, 2]`.

## 5. Why use a reverse complement?

DNA is double-stranded. A sequence read may correspond to either strand of the reference. The reverse complement represents the same biological sequence when read in the opposite direction.

The implementation first maps bases using A↔T, C↔G, and N↔N, then reverses the string. It searches both the original seed and its reverse complement against the stored reference.

In this code, `N` is treated as an ordinary exact-match symbol: `N` matches `N`, but it is not treated as a wildcard matching any base.

## 6. End-to-end execution flow

1. `main` parses the reference path, reads path, seed length, and read limit.
2. `read_fasta` loads and validates the single reference sequence.
3. `read_fastq_sequences` loads up to the requested number of reads. A CLI limit of `0` is converted to `None`, meaning all reads.
4. `count_reads_with_exact_seed_match` processes the reads one by one.
5. For each non-empty read, it extracts the leading seed, searches the forward seed, creates the reverse complement, and searches that too.
6. It increments the matched count once if either search returns at least one position.
7. `main` prints matched reads, total reads, and the percentage.

## 7. Important limitations to explain honestly

- Matching is exact; mismatches, insertions, and deletions are not supported.
- Only the first `seed_length` bases of each read are searched, not the complete read.
- The program expects one reference FASTA record and standard four-line FASTQ records.
- FASTQ quality strings are length-checked but quality scores are not analysed.
- The search is naive and can be slow for large references or many reads.
- This repository does not currently implement k-mer indexing, suffix arrays, BLAST, approximate alignment, or genome assembly.

## 8. What the current tests cover

The current validation branch contains 35 unit tests using small synthetic inputs and temporary files. They cover:

- reverse-complement generation and exact matching at overlapping, zero-based offsets;
- FASTA sequence concatenation, uppercasing, and rejection of missing, empty, or multiple records;
- FASTQ record parsing, read limits, malformed headers and separators, truncated records, unsupported DNA symbols, and sequence/quality length mismatches;
- rejection of non-printable FASTQ quality characters (the quality scores are validated for format but are not interpreted);
- positive-integer validation for read limits and seed lengths;
- short reads, empty references, and the literal (non-wildcard) treatment of N;
- forward and reverse-complement matching, including reverse-only hits and multiple occurrences without double-counting a read.

These tests verify the implemented behaviour on controlled examples. They do not measure performance or establish biological accuracy on a real sequencing dataset. The command-line interface is also tested in subprocesses: help output, successful summaries and percentages, positive limits, the zero-means-all convention, missing arguments, invalid parameters, malformed FASTA/FASTQ files, and missing input paths. The GitHub Actions workflow runs the full unit-test suite on pushes and pull requests.

## 9. Interview practice questions

Try answering these aloud without reading the guide:

1. What is the difference between FASTA and FASTQ?
2. Why does the FASTA reader reject more than one record?
3. Why does the program search the reverse complement?
4. What does `naive_exact_matches` return, and why are its positions zero-based?
5. How does the algorithm find overlapping occurrences?
6. What is the worst-case time complexity, and what do `n` and `m` represent?
7. Why is a read counted once even when there are multiple hit positions?
8. What does the program do with `N`?
9. Are FASTQ quality scores used? What validation is performed on them?
10. Name three limitations that prevent this from being described as a production read aligner.

A strong interview answer should distinguish clearly between what the code does, what the wider course covered, what you personally contributed, and what could be implemented as future work. Follow applicable academic rules on disclosing AI assistance, and be prepared to explain every implementation choice.

## 10. Suggested next learning step

Before adding an optimization, be able to trace one short example by hand: choose a reference, a read, and a seed length; write the forward seed, its reverse complement, every matching offset, and the final matched/total counts.

Only after the current implementation is understood should a separate k-mer indexing experiment be designed, tested, and benchmarked against this naive baseline.

## 11. How this practical connects to Systems Biology and Bioinformatics

This repository is a modest computational foundation rather than a complete bioinformatics workflow. Its relevant learning outcomes are:

- handling common sequence-data containers (single-record FASTA and four-line FASTQ);
- validating nucleotide sequences and basic FASTQ structure;
- representing the opposite DNA strand through reverse complementation;
- finding exact sequence occurrences and understanding zero-based coordinates;
- testing software behaviour systematically and documenting reproducible command-line use.

These tasks are relevant to the computational side of Systems Biology and Bioinformatics, where sequence data are one of several data types used to investigate biological systems. The current program does not interpret biological function, model biological networks, analyse multi-omics data, or infer a biological conclusion.

### How to discuss the project in an academic application or interview

Describe it as an educational DNA read-matching practical that you worked to organise, refactor, validate, test, and document. Be precise about your personal contribution and disclose collaboration or AI assistance where required. Explain one concrete example of forward/reverse-complement matching and be ready to discuss the limitations of exact seed matching.

Do not describe the repository as a production read mapper, a complete sequencing pipeline, or a real-world biomedical discovery. The tests use synthetic examples; no real-dataset performance benchmark or biological validation is reported.

### Credible next steps

A future research-oriented extension could investigate quality-aware read filtering, evaluate the method on an authorised public sequencing dataset, and compare naive exact matching with an indexed or alignment-based method. Each extension should have its own tests, reproducible benchmark, and explicit description of assumptions. None of these extensions is implemented in the current repository.

For the UM NL Brightlands Talent Scholarship, this project can support the academic-fit narrative for the MSc Systems Biology and Bioinformatics. It cannot replace the scholarship's broader evidence of academic excellence, active citizenship, personal development potential, ambassador commitment, or willingness to complete the mandatory thesis-internship assignment for a Brightlands company.

For a concise, consistent explanation of the transition from Informatics Engineering to bioinformatics—including application wording, interview framing, and a realistic learning progression—see [Academic Positioning: From Informatics Engineering to Bioinformatics](academic-positioning.md).

