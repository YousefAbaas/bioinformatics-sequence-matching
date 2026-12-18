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

    def test_fastq_reader_rejects_non_printable_quality_characters(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "invalid_quality.fastq"
            for quality in ("I I ", "éIII"):
                with self.subTest(quality=quality):
                    path.write_text(
                        f"@read1\\nACGT\\n+\\n{quality}\\n",
                        encoding="utf-8",
                    )
                    with self.assertRaisesRegex(ValueError, "Invalid FASTQ quality character"):
                        read_fastq_sequences(path)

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
            path.write_text("read1\nACGT\n+\nIIII\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid FASTQ header"):
                read_fastq_sequences(path)

    def test_fastq_reader_rejects_invalid_separator(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "bad_separator.fastq"
            path.write_text("@read1\nACGT\n-\nIIII\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid FASTQ separator"):
                read_fastq_sequences(path)

    def test_fastq_reader_rejects_truncated_record(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "truncated.fastq"
            path.write_text("@read1\nACGT\n+\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Incomplete FASTQ record"):
                read_fastq_sequences(path)

    def test_fastq_reader_rejects_unsupported_dna_symbols(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "invalid_dna.fastq"
            path.write_text("@read1\nACGX\n+\nIIII\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unsupported DNA symbols"):
                read_fastq_sequences(path)

    def test_naive_search_rejects_empty_pattern(self):
        with self.assertRaisesRegex(ValueError, "pattern must not be empty"):
            naive_exact_matches("", "ACGT")


    def test_fastq_reader_rejects_empty_identifier(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "empty_identifier.fastq"
            path.write_text("@   \nACGT\n+\nIIII\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid FASTQ header"):
                read_fastq_sequences(path)

    def test_fastq_limit_only_reads_requested_records(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "limited.fastq"
            path.write_text(
                "@read1\nACGT\n+\nIIII\n"
                "malformed trailing record\n",
                encoding="utf-8",
            )
            self.assertEqual(read_fastq_sequences(path, limit=1), ["ACGT"])

    def test_fastq_limit_must_be_positive_integer(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "reads.fastq"
            path.write_text("@read1\nACGT\n+\nIIII\n", encoding="utf-8")
            for invalid_limit in (0, -1, 1.5, True):
                with self.subTest(limit=invalid_limit):
                    with self.assertRaisesRegex(ValueError, "limit must be a positive integer"):
                        read_fastq_sequences(path, limit=invalid_limit)

    def test_short_reads_use_their_full_length_as_seed(self):
        matched, total = count_reads_with_exact_seed_match(
            "AACCGGTT", ["AAC", "TTT"], seed_length=10
        )
        self.assertEqual((matched, total), (1, 2))

    def test_seed_length_must_be_positive_integer(self):
        for invalid_length in (0, -1, 2.5, True):
            with self.subTest(seed_length=invalid_length):
                with self.assertRaisesRegex(ValueError, "seed_length must be a positive integer"):
                    count_reads_with_exact_seed_match("ACGT", ["AC"], invalid_length)

    def test_empty_reference_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "reference must not be empty"):
            count_reads_with_exact_seed_match("", ["AC"], seed_length=2)

    def test_ambiguous_base_n_is_literal_not_a_wildcard(self):
        self.assertEqual(naive_exact_matches("AN", "AAN"), [1])
        self.assertEqual(naive_exact_matches("AN", "AAC"), [])


    def test_reverse_complement_only_match_is_counted(self):
        matched, total = count_reads_with_exact_seed_match(
            "AAACCC", ["GGG"], seed_length=3
        )
        self.assertEqual((matched, total), (1, 1))

    def test_multiple_occurrences_count_a_read_only_once(self):
        matched, total = count_reads_with_exact_seed_match(
            "AAACCCAAA", ["AAA"], seed_length=3
        )
        self.assertEqual((matched, total), (1, 1))

if __name__ == "__main__":
    unittest.main()
