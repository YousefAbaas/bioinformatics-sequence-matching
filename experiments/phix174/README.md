# Reproducible real-data experiment: PhiX174 read matching

## Research question

On a small, reproducible sample of public PhiX174 sequencing reads, how does the repository's current **exact 30-base seed-presence check** compare with a strict, full-read, end-to-end exact mapping run using Bowtie 2?

This is a computational methods exercise. It is not a biological discovery, a clinical analysis, or a claim that either method establishes the biological origin of every read.

## Dataset and reference

- **Public read run:** ENA/NCBI SRA run accession `ERR266411`.
- **Organism:** *Escherichia* phage phiX174. The Biotite sequencing quality-control tutorial uses this run as whole-genome sequencing data for phiX174 and demonstrates retrieval through the SRA Toolkit.
- **Reference:** NCBI RefSeq `NC_001422.1`, the complete phiX174 genome (5,386 nt).
- **Analysis subset:** first 1,000 records from the first-read FASTQ output, in file order. The script preserves original quality strings. The exact input file selected and the run metadata are retained in the output directory.
- **Data access:** public data retrieved using NCBI SRA Toolkit; run metadata retrieved from the ENA Portal API. The reference is fetched by accession from NCBI E-utilities.

The run accession and reference accession are fixed in the script. Do not silently substitute another run or reference. The ENA metadata file is retained because run-level details such as instrument, library strategy, read count, file location, and checksums are important provenance.

## Methods

### Method A — repository implementation

Run the current program on all 1,000 selected records with `seed_length=30`. A read is counted once if its first 30 bases occur exactly in the reference in either forward or reverse-complement orientation.

This is a **seed-presence test**, not full-read alignment. It does not use quality scores, tolerate mismatches, or report mapping coordinates.

### Method B — Bowtie 2 strict full-read mapping

Build an index from the same reference and run Bowtie 2 in end-to-end mode with a zero minimum alignment score (`--score-min C,0,0`). With the end-to-end scoring scheme, this is intended to retain only full-length, zero-penalty alignments. The SAM summary counts primary mapped read records once and excludes secondary and supplementary records.

Bowtie 2 is an independent alignment implementation; it uses an indexed reference and alignment scoring, unlike the repository's naive substring search. Review the Bowtie 2 log and SAM flags when interpreting the result.

### Important comparison caveat

The two measurements are deliberately **not equivalent**:
- Method A asks whether only the first 30 bases match exactly somewhere.
- Method B asks whether the complete read has a strict end-to-end exact alignment.

Therefore, the seed-match percentage may be higher. A difference is not automatically an error in either tool; it reflects different definitions of a match. Do not describe this as an accuracy benchmark or a head-to-head speed comparison.

## Reproduction

Requirements:
- Python 3.10+
- NCBI SRA Toolkit (`prefetch`, `fasterq-dump`)
- Bowtie 2 (`bowtie2`, `bowtie2-build`)
- `curl` and `sha256sum`

From the repository root:

```bash
bash scripts/run_phix174_experiment.sh
```

The script downloads the reference and public run, records ENA metadata, extracts the first 1,000 records, runs both methods, records tool versions, and writes SHA-256 checksums. Downloaded reads, indexes, SAM files, and outputs stay under `data/` and are excluded from Git.

Key outputs:
- `data/experiment/phix174/run-metadata.tsv`
- `data/experiment/phix174/tool-versions.txt`
- `data/experiment/phix174/exact-seed-results.txt`
- `data/experiment/phix174/bowtie2-exact-results.txt`
- `data/experiment/phix174/bowtie2.log`
- `data/experiment/phix174/SHA256SUMS`

## Interpretation and limitations

Report the actual counts and percentages only after running the script successfully. Include the run metadata, the exact number of records processed, tool versions, and checksums with any reported result.

Known limitations:
- Only the first 1,000 records in file order are analysed; this is a small convenience subset, not a random or statistically representative sample.
- The analysis uses the first-read FASTQ file if the run is split into multiple files; it does not combine paired mates.
- The current program checks only the first 30 bases and ignores quality scores.
- The current program treats `N` as a literal symbol and rejects other ambiguity codes.
- Bowtie 2 uses a linear reference representation; neither workflow here explicitly handles circular wrap-around at the phiX174 genome origin.
- Repetitive sequence can yield multiple possible locations; the repository only reports whether a seed occurs, not its coordinates.
- A mapping result does not by itself establish sample purity, biological function, or experimental validity.

This experiment can demonstrate that the student has begun applying computational methods to real, accessioned biological sequence data, while learning to distinguish a simple exact-match baseline from a more complete read-alignment method. It should be described as a small exploratory computational experiment, not advanced bioinformatics research.

## Sources

- Biotite's [sequencing quality-control example](https://www.biotite-python.org/latest/examples/gallery/sequence/sequencing/quality_control.html) identifies ERR266411 as a whole-genome sequencing run for *Escherichia* virus phiX174 and demonstrates retrieving it with the SRA Toolkit.
- NCBI's [PhiX174 RefSeq record](https://www.ncbi.nlm.nih.gov/nuccore/NC_001422.1) identifies the versioned complete genome used as the reference.
- NCBI's [SRA download guide](https://www.ncbi.nlm.nih.gov/sra/docs/sradownload/) documents public-run retrieval with `prefetch` and FASTQ conversion with `fasterq-dump`.
- ENA's [programmatic retrieval documentation](https://ena-docs.readthedocs.io/en/latest/retrieval/programmatic-access/advanced-search.html) describes its API for retrieving run-level data and metadata.
- The [Bowtie 2 manual](https://bowtie-bio.sourceforge.net/bowtie2/manual.shtml) documents end-to-end alignment, scoring thresholds, and SAM output.

