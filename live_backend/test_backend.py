"""Run with python -m unittest test_backend from live_backend."""

import unittest
from core.analysis import WORKFLOWS


class Backend(unittest.TestCase):
    def test_example(self):
        result = WORKFLOWS["ipl"]({"app": "ipl", "over": 10, "runs": 85, "wickets": 3})
        for key, value in {"projected": 176, "run_rate": 170}.items():
            self.assertEqual(result[key], value)

    def test_empty(self):
        with self.assertRaises(ValueError):
            WORKFLOWS["ipl"]({})
