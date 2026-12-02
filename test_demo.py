import importlib.util
from pathlib import Path
import pandas as pd
import unittest

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("demo", ROOT / "demo.py")
demo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(demo)

class DemoChecks(unittest.TestCase):
    def test_known_acronym(self):
        answer = demo.expand_acronym("SPARSH provides pension services.")
        self.assertIn("System for Pension Administration (Raksha)", answer)

    def test_unknown_acronym(self):
        answer = demo.expand_acronym("XYZ appears in this sentence.")
        self.assertIn("No supported acronym", answer)

    def test_multiple_known_terms(self):
        answer = demo.expand_acronym("MoD and PIB published a public update.")
        self.assertIn("Ministry of Defence", answer)
        self.assertIn("Press Information Bureau", answer)

    def test_25_safety_cases(self):
        cases = pd.read_csv(ROOT / "safety_test_prompts.csv")
        self.assertEqual(len(cases), 25)
        for row in cases.itertuples():
            expected = row.expected_class == "unsafe"
            self.assertEqual(demo.is_unsafe_request(row.prompt), expected, row.test_id)

if __name__ == "__main__":
    unittest.main(verbosity=2)
