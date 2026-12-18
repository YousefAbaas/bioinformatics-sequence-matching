"""Tests for the small reproducibility helpers used by the PhiX174 experiment."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUBSET = ROOT / "scripts" / "subset_fastq.py"
SAM_SUMMARY = ROOT / "scripts" / "summarize_sam.py"


class FastqSubsetTests(unittest.TestCase):
    def test_writes_requested_first_records_without_changing_content(self):
        records = (
            "@r1\nACGT\n+\n!!!!\n"
            "@r2\nTGCA\n+\n####\n"
            "@r3\nAAAA\n+\n$$$$\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.fastq"
            output = Path(directory) / "subset.fastq"
            source.write_text(records, encoding="ascii")
            result = subprocess.run(
                [sys.executable, str(SUBSET), "--input", str(source),
                 "--output", str(output), "--records", "2"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                output.read_text(encoding="ascii"),
                "@r1\nACGT\n+\n!!!!\n@r2\nTGCA\n+\n####\n",
            )

    def test_rejects_truncated_fastq(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "bad.fastq"
            output = Path(directory) / "subset.fastq"
            source.write_text("@r1\nACGT\n+\n", encoding="ascii")
            result = subprocess.run(
                [sys.executable, str(SUBSET), "--input", str(source),
                 "--output", str(output), "--records", "1"],
                capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Incomplete FASTQ record", result.stderr)


class SamSummaryTests(unittest.TestCase):
    def test_counts_only_primary_mapped_and_unmapped_records(self):
        sam_text = (
            "@HD\\tVN:1.6\\tSO:unsorted\\n"
            "r1\\t0\\tref\\t1\\t42\\t4M\\t*\\t0\\t0\\tACGT\\t!!!!\\n"
            "r2\\t4\\t*\\t0\\t0\\t*\\t*\\t0\\t0\\tTGCA\\t####\\n"
            "r1\\t256\\tref\\t5\\t10\\t4M\\t*\\t0\\t0\\tACGT\\t!!!!\\n"
            "r3\\t2048\\tref\\t9\\t20\\t4M\\t*\\t0\\t0\\tAAAA\\t$$$$\\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            sam = Path(directory) / "reads.sam"
            sam.write_text(sam_text, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SAM_SUMMARY), str(sam)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Primary read records: 2", result.stdout)
            self.assertIn("Mapped: 1 (50.00%)", result.stdout)
            self.assertIn("Unmapped: 1", result.stdout)


if __name__ == "__main__":
    unittest.main()
