"""Offline regression tests for the public composition engine."""

import itertools
import json
import subprocess
import sys
import unittest
from pathlib import Path

from research_generator import ResearchGenerator
from tiered_generator import base_units, combine_units

ROOT = Path(__file__).resolve().parent


class CompositionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = ResearchGenerator()

    def test_inventory(self):
        g = self.engine
        self.assertEqual(len(g.roots), 35)
        self.assertEqual(
            {(x["row"], x["column"]) for x in g.roots.values()},
            set(itertools.product("日月火水木金土", "名乍然时则")),
        )
        self.assertEqual(set(g.supplemental.roots), set("日月金木水火土名乍然时则"))
        self.assertEqual(len(g.input_roots), 47)

    def test_examples(self):
        rows = json.loads((ROOT / "examples/readings.json").read_text(encoding="utf8"))
        for example in rows:
            with self.subTest(example=example):
                r = self.engine.compose(example["sequence"], example["reading"])
                for field in ["meaning", "reading", "status"]:
                    self.assertEqual(r[field], example[field])
                if r["status"] == "parameterized":
                    self.assertTrue(r["open_parameters"])
                self.assertIsNone(r["single_character"])
                self.assertFalse(r["formal_admission"])

    def test_scope(self):
        self.assertIn("同一被追踪的移行实体", self.engine.compose("旦行")["open_parameters"])
        result = self.engine.compose("夕＋耳＋視＋既", "sensory_channel")
        self.assertEqual(result["semantic_key"][:2], ["time", "夕"])
        self.assertEqual(result["semantic_key"][2][0], "cessation")
        self.assertEqual(result["semantic_transform"]["nsm_equivalence"], "not_established")

    def test_invalid(self):
        for seq, reading in [
            ("旦", "target"),
            ("旦耳視既既", "target"),
            ("耳视", "target"),
            ("舌視", "sensory_channel"),
            ("耳視", "unknown"),
        ]:
            with self.subTest(sequence=seq), self.assertRaises(ValueError):
                self.engine.compose(seq, reading)

    def test_pairs(self):
        for a, b in itertools.product(self.engine.input_roots, repeat=2):
            row = self.engine.compose(a + b)
            self.assertEqual(row["sequence"], [a, b])
            self.assertFalse(row["formal_admission"])
        # Ear + attention has a second reading.
        self.assertEqual(self.engine.batch("pairs")["total_sequences"], 47**2 + 1)

    def test_tiers(self):
        units = base_units(self.engine)
        self.assertEqual(len(units), 3381)
        first = combine_units(*units[:2])
        second = combine_units(*units[2:4])
        parent = combine_units(first, second, tier="肆")
        self.assertEqual(parent["children"][0]["children"][0], units[0])
        self.assertFalse(parent["formal_admission"])
        self.assertTrue(parent["semantic_warnings"])
        with self.assertRaises(ValueError):
            combine_units(first, units[0], tier="肆")
        with self.assertRaises(ValueError):
            combine_units(units[0], units[0])

    def test_cli(self):
        for args in (["耳視", "--reading", "sensory_channel"], ["--roots"], ["--examples"]):
            raw = subprocess.check_output(
                [sys.executable, str(ROOT / "metachinese.py"), *args, "--json"]
            )
            data = json.loads(raw)
            self.assertTrue(data)
            if args[0] == "耳視":
                self.assertEqual(data["semantic_key"][0], "sensory_channel")


if __name__ == "__main__":
    unittest.main()
