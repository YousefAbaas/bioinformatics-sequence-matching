#!/usr/bin/env bash
set -euo pipefail

RUN_ACCESSION="ERR266411"
REFERENCE_ACCESSION="NC_001422.1"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RAW="$ROOT/data/raw"
WORK="$ROOT/data/experiment/phix174"
mkdir -p "$RAW" "$WORK"

for command in curl prefetch fasterq-dump bowtie2 bowtie2-build python sha256sum; do
  command -v "$command" >/dev/null 2>&1 || {
    echo "Missing required command: $command" >&2
    exit 1
  }
done

echo "[1/6] Downloading the versioned PhiX174 reference from NCBI"
curl --fail --location --silent --show-error \
  "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id=${REFERENCE_ACCESSION}&rettype=fasta&retmode=text" \
  -o "$WORK/reference.fa"

echo "[2/6] Downloading public sequencing run ${RUN_ACCESSION}"
prefetch "$RUN_ACCESSION"
fasterq-dump --split-files "$RUN_ACCESSION" --outdir "$RAW"

if [[ -s "$RAW/${RUN_ACCESSION}_1.fastq" ]]; then
  SOURCE_FASTQ="$RAW/${RUN_ACCESSION}_1.fastq"
elif [[ -s "$RAW/${RUN_ACCESSION}.fastq" ]]; then
  SOURCE_FASTQ="$RAW/${RUN_ACCESSION}.fastq"
else
  echo "Could not locate the expected FASTQ output for ${RUN_ACCESSION}" >&2
  exit 1
fi

echo "[3/6] Recording run metadata and preparing a deterministic 1,000-read subset"
curl --fail --location --silent --show-error --get \
  "https://www.ebi.ac.uk/ena/portal/api/filereport" \
  --data-urlencode "accession=${RUN_ACCESSION}" \
  --data-urlencode "result=read_run" \
  --data-urlencode "fields=run_accession,study_accession,sample_accession,experiment_accession,scientific_name,instrument_platform,instrument_model,library_strategy,library_source,library_selection,read_count,base_count,fastq_ftp,fastq_bytes,fastq_md5" \
  --data-urlencode "format=tsv" > "$WORK/run-metadata.tsv"

python "$ROOT/scripts/subset_fastq.py" \
  --input "$SOURCE_FASTQ" --output "$WORK/first-1000.fastq" --records 1000

echo "[4/6] Running the repository's exact 30-base seed matcher"
python "$ROOT/sequence_read_matching.py" \
  --reference "$WORK/reference.fa" --reads "$WORK/first-1000.fastq" \
  --seed-length 30 --limit 0 | tee "$WORK/exact-seed-results.txt"

echo "[5/6] Building Bowtie 2 index and checking full-read exact end-to-end mapping"
bowtie2-build "$WORK/reference.fa" "$WORK/phix174-index"
bowtie2 --end-to-end --very-sensitive --score-min C,0,0 \
  -x "$WORK/phix174-index" -U "$WORK/first-1000.fastq" \
  -S "$WORK/bowtie2-exact.sam" 2> "$WORK/bowtie2.log"
python "$ROOT/scripts/summarize_sam.py" "$WORK/bowtie2-exact.sam" \
  | tee "$WORK/bowtie2-exact-results.txt"

echo "[6/6] Recording software versions and checksums"
{
  python --version
  prefetch --version 2>&1 | head -n 2 || true
  fasterq-dump --version 2>&1 | head -n 2 || true
  bowtie2 --version | head -n 1
} > "$WORK/tool-versions.txt"
(
  cd "$WORK"
  sha256sum reference.fa first-1000.fastq run-metadata.tsv \
    exact-seed-results.txt bowtie2-exact-results.txt > SHA256SUMS
)

echo "Experiment outputs are in: $WORK"
echo "Raw sequencing files are intentionally excluded from Git."
