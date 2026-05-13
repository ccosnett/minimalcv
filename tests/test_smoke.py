from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class MinimalCVSmokeTest(unittest.TestCase):
    def test_example_yaml_renders_pdf(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "cv.pdf"
            result = subprocess.run(
                [sys.executable, str(ROOT / "minimalcv.py"), str(ROOT / "example.yaml"), str(output_path)],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(output_path.exists())
            self.assertEqual(output_path.read_bytes()[:4], b"%PDF")


if __name__ == "__main__":
    unittest.main()
