import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT_ROOT / "sequence_read_matching.py"


class CommandLineInterfaceTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def make_inputs(self, directory, reference=">ref\nAAACCC\n", reads="@r1\nAAA\n+\nIII\n"):
        ref = Path(directory) / "reference.fa"
        fastq = Path(directory) / "reads.fastq"
        ref.write_text(reference, encoding="utf-8")
        fastq.write_text(reads, encoding="utf-8")
        return ref, fastq

    def test_help_exits_successfully(self):
        result = self.run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Count FASTQ reads", result.stdout)

    def test_successful_run_reports_counts_and_percentage(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            ref, reads = self.make_inputs(
                temp_dir,
                reads="@r1\nAAA\n+\nIII\n@r2\nGGG\n+\nIII\n@r3\nTTT\n+\nIII\n",
            )
            result = self.run_cli("--reference", ref, "--reads", reads, "--seed-length", 3)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2 / 3 reads matched exactly (66.67%).", result.stdout)

    def test_zero_limit_processes_all_reads(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            ref, reads = self.make_inputs(
                temp_dir,
                reads="@r1\nAAA\n+\nIII\n@r2\nCCC\n+\nIII\n",
            )
            result = self.run_cli("--reference", ref, "--reads", reads, "--seed-length", 3, "--limit", 0)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2 / 2 reads matched exactly", result.stdout)

    def test_positive_limit_processes_only_requested_reads(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            ref, reads = self.make_inputs(
                temp_dir,
                reads="@r1\nAAA\n+\nIII\n@r2\nCCC\n+\nIII\n",
            )
            result = self.run_cli("--reference", ref, "--reads", reads, "--seed-length", 3, "--limit", 1)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("1 / 1 reads matched exactly", result.stdout)

    def test_missing_required_argument_exits_with_usage_error(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 2)
        self.assertIn("--reference", result.stderr)
        self.assertIn("--reads", result.stderr)

    def test_invalid_seed_length_is_reported_as_cli_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            ref, reads = self.make_inputs(temp_dir)
            result = self.run_cli("--reference", ref, "--reads", reads, "--seed-length", 0)
        self.assertEqual(result.returncode, 2)
        self.assertIn("seed_length must be a positive integer", result.stderr)

    def test_negative_limit_is_reported_as_cli_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            ref, reads = self.make_inputs(temp_dir)
            result = self.run_cli("--reference", ref, "--reads", reads, "--limit", -1)
        self.assertEqual(result.returncode, 2)
        self.assertIn("limit must be a positive integer", result.stderr)

    def test_malformed_fasta_is_reported_as_cli_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            ref, reads = self.make_inputs(temp_dir, reference="ACGT\n")
            result = self.run_cli("--reference", ref, "--reads", reads)
        self.assertEqual(result.returncode, 2)
        self.assertIn("before the header", result.stderr)

    def test_malformed_fastq_is_reported_as_cli_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            ref, reads = self.make_inputs(temp_dir, reads="@r1\nACGT\n-\nIIII\n")
            result = self.run_cli("--reference", ref, "--reads", reads)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Invalid FASTQ separator", result.stderr)

    def test_missing_input_file_is_reported_as_cli_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            ref = Path(temp_dir) / "missing.fa"
            reads = Path(temp_dir) / "missing.fastq"
            result = self.run_cli("--reference", ref, "--reads", reads)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Could not read FASTA file", result.stderr)


if __name__ == "__main__":
    unittest.main()
