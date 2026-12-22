import json
from pathlib import Path
import unittest

import replay as model


class TestAnalysis(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads(Path(__file__).with_name('example.json').read_text(encoding="utf-8"))

    def test_events_and_stop(self):
        r=model.analyze(self.sample)
        self.assertEqual([e["kind"] for e in r["events"]],["enter","exit","gap"])
        self.assertEqual(r["stops"][0]["seconds"],180)

    def test_gap(self):
        r=model.analyze(dict(self.sample,fixes=[[0,0,0],[600,5,5]]))
        self.assertEqual(r["distance_m"],0)

    def test_time(self):
        self.sample["fixes"].reverse()
        with self.assertRaises(ValueError):
            model.analyze(self.sample)

    def test_dateline(self):
        self.assertLess(model.distance([0,179.999],[0,-179.999]),225)


if __name__ == "__main__":
    unittest.main()
