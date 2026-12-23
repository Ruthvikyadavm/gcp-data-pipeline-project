"""Run from the project root with python tests/check_batch.py."""
import csv
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

JOB = Path(__file__).resolve().parents[1] / "week3_spark_dataproc/process_big_data.py"


class BatchTest(unittest.TestCase):
    def test_clean_csv(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "trips.csv"
            output = Path(folder) / "output"
            source.write_text("Zone,Fare\nMidtown,18\nHarlem,\n,12\nQueens,0\n")
            subprocess.run(
                [sys.executable, str(JOB), "--input", str(source), "--output", str(output)],
                check=True, timeout=120,
                env={**os.environ, "PYSPARK_SUBMIT_ARGS": "--master local[2] pyspark-shell"},
            )
            rows = []
            for part in output.glob("part-*.csv"):
                with part.open(newline="") as stream:
                    reader = csv.DictReader(stream)
                    self.assertEqual(reader.fieldnames, ["zone", "fare"])
                    rows.extend(reader)
            self.assertCountEqual(rows, [
                {"zone": "Midtown", "fare": "18"},
                {"zone": "Queens", "fare": "0"},
            ])


if __name__ == "__main__":
    unittest.main()
