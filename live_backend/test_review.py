import unittest
from core.analysis import ipl


class ProjectionTests(unittest.TestCase):
    def test_ipl_ranges(self):
        sample = ipl({"over": 10, "runs": 85, "wickets": 3})
        self.assertEqual(sample["historical_range"], [147, 205])
        self.assertEqual(sample["reference_states"], 216)
        self.assertTrue(ipl({"over": 5, "runs": 300, "wickets": 9})["outside_history"])
        for over in range(5, 20):
            result = ipl({"over": over, "runs": 8 * over, "wickets": 4})
            lower, upper = result["historical_range"]
            self.assertLessEqual(8 * over, lower)
            self.assertLessEqual(lower, result["projected"])
            self.assertLessEqual(result["projected"], upper)
