import tempfile
import unittest
from pathlib import Path

from sequence_read_matching import (
    count_reads_with_exact_seed_match,
    naive_exact_matches,
    read_fasta,
    read_fastq_sequences,
    reverse_complement,
)


class SequenceReadMatchingTests(unittest.TestCase):
    def test_reverse_complement(self):
        self.assertEqual(reverse_complement("ACGTN"), "NACGT")

    def test_naive_search_returns_overlapping_zero_based_offsets(self):
        self.assertEqual(naive_exact_matches("AAA", "AAAAA"), [0, 1, 2])

    def test_fasta_reader(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "reference.fa"
            path.write_text(">reference\nacgt\nac\n", encoding="utf-8")
            self.assertEqual(read_fasta(path), "ACGTAC")

    def test_fasta_reader_rejects_multiple_records(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "multiple.fa"
            path.write_text(">one\nACGT\n>two\nTGCA\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "more than one"):
                read_fasta(path)

    def test_fasta_reader_rejects_sequence_before_header(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "missing_header.fa"
            path.write_text("ACGT\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "before the header"):
                read_fasta(path)

    def test_fasta_reader_rejects_empty_header(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "empty_header.fa"
            path.write_text(">   \nACGT\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Empty FASTA header"):
                read_fasta(path)

    def test_fasta_reader_rejects_empty_record(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "empty_record.fa"
            path.write_text(">reference\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "non-empty FASTA record"):
                read_fasta(path)

    def test_fastq_reader(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "reads.fastq"
            path.write_text("@read1\nACGT\n+\nIIII\n@read2\nTGCA\n+\nJJJJ\n", encoding="utf-8")
            self.assertEqual(read_fastq_sequences(path, limit=1), ["ACGT"])
            self.assertEqual(read_fastq_sequences(path), ["ACGT", "TGCA"])

    def test_fastq_reader_rejects_quality_length_mismatch(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "bad.fastq"
            path.write_text("@read1\nACGT\n+\nIII\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_fastq_sequences(path)

    def test_counting_checks_both_strands_and_counts_reads_once(self):
        matched, total = count_reads_with_exact_seed_match(
            "AACCGGTT", ["AAC", "CCG", "TTT"], seed_length=3
        )
        self.assertEqual((matched, total), (2, 3))


    def test_fastq_reader_rejects_invalid_header(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "bad_header.fastq"
            path.write_text("read1\\nACGT\\n+\\nIIII\\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid FASTQ header"):
                read_fastq_sequences(path)

    def test_fastq_reader_rejects_invalid_separator(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "bad_separator.fastq"
            path.write_text("@read1\\nACGT\\n-\\nIIII\\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid FASTQ separator"):
                read_fastq_sequences(path)

    def test_fastq_reader_rejects_truncated_record(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "truncated.fastq"
            path.write_text("@read1\\nACGT\\n+\\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Incomplete FASTQ record"):
                read_fastq_sequences(path)

    def test_fastq_reader_rejects_unsupported_dna_symbols(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "invalid_dna.fastq"
            path.write_text("@read1\\nACGX\\n+\\nIIII\\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unsupported DNA symbols"):
                read_fastq_sequences(path)

    def test_naive_search_rejects_empty_pattern(self):
        with self.assertRaisesRegex(ValueError, "pattern must not be empty"):
            naive_exact_matches("", "ACGT")

if __name__ == "__main__":
    unittest.main()
