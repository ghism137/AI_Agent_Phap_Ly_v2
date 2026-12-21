"""Offline checks for the eval preflight (mock store)."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eval.checks import preflight


class CheckTests(unittest.TestCase):
    def test_unreachable_qdrant_stops_the_run(self):
        with patch("api.main.get_store", side_effect=ConnectionError("refused")), self.assertRaises(SystemExit) as caught:
            preflight()
        self.assertIn("docker start legal-qdrant", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
