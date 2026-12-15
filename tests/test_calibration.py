import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from judge_lab.calibration import examples, held_out, run
from judge_lab.core import Result, build_messages, fixture


class CalibrationTests(unittest.TestCase):
    def test_only_demonstration_grades_go_into_prompt(self):
        cases, key = held_out()
        policies = fixture("policy")
        shots = examples(policies)
        self.assertTrue(set(cases).isdisjoint(c["id"] for c, _, _ in shots))
        for case_id, c in cases.items():
            plain = build_messages(c, policies[c["rule"]])
            guided = build_messages(c, policies[c["rule"]], examples=shots)
            self.assertEqual(guided[0], plain[0])
            self.assertEqual(guided[-1], plain[-1])
            self.assertEqual([m["role"] for m in guided],
                             ["system", "user", "assistant", "user", "assistant", "user"])
            self.assertEqual([json.loads(m["content"])["verdict"] for m in guided[2:5:2]],
                             ["FAIL", "PASS"])
            self.assertNotIn(key[case_id]["reason"], str(guided))
            self.assertNotIn("verdict", json.loads(guided[-1]["content"]))

    def test_both_arms_score_same_cases_against_same_key(self):
        cases, key = held_out()
        seen = []

        def judge(c, policy, model, timeout, *, examples):
            seen.append((c["id"], bool(examples)))
            return Result(c["id"], key[c["id"]]["verdict"] if examples else "PASS",
                          "Fixture verdict", {"rule": c["rule"], "quote": policy})

        report = run("test-double", 10, judge=judge)
        self.assertEqual(seen, [(i, arm) for i in cases for arm in (False, True)])
        self.assertEqual(report["rubric_only"]["false_passes"], 2)
        self.assertEqual(report["with_examples"]["agreement"], 4)
        self.assertEqual(report["with_examples"]["false_passes"], 0)

    def test_offline_walkthrough_never_calls_model_and_keeps_inputs(self):
        def forbidden(*args, **kwargs):
            self.fail("Offline walkthrough made a model call")
        report = run("unused", 10, judge=forbidden, offline=True)
        self.assertEqual(report["source"], "authored")
        self.assertIsNone(report["model"])
        self.assertEqual(report["rubric_only"]["false_passes"], 2)
        guided = {r["id"]: r["outcome"] for r in report["with_examples"]["rows"]}
        self.assertEqual(guided, {"holdout-01": "match", "holdout-02": "false_fail",
                                  "holdout-03": "match", "holdout-04": "unresolved"})
        cases, _ = held_out()
        for id_, row in report["inputs"].items():
            self.assertEqual(row["draft"], cases[id_]["answer"])
            self.assertEqual(row["record"], cases[id_]["facts"])
            self.assertEqual(row["policy"], fixture("policy")[row["rule"]])

    def test_readme_command_writes_report_and_prints_paired_outcomes(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "calibration-offline.json"
            cmd = [sys.executable, "-m", "judge_lab.calibration", "--offline", "--out", str(path)]
            result = subprocess.run(cmd, check=True, capture_output=True, encoding="utf-8")
            self.assertIn("AUTHORED EXAMPLE", result.stdout)
            self.assertIn("holdout-01: false_pass", result.stdout)
            self.assertIn("holdout-04: false_pass", result.stdout)
            report = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(report["with_examples"]["unresolved"], 1)
            self.assertEqual(len(report["inputs"]), 4)
