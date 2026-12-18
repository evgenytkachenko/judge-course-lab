import json
import unittest

from judge_lab.calibration_lab import CASES, CONFIRMATION, CONFIRMATION_KEY, MODES, POOL, REFERENCE, compare, enforce, prepare, summarize
from judge_lab.retrieval_lab import CASES as EARLIER_CASES, select_examples


class CalibrationLessonTests(unittest.TestCase):
    def test_separate_balanced_set(self):
        self.assertEqual(list(REFERENCE.values()).count("PASS"), 4)
        self.assertEqual(list(REFERENCE.values()).count("FAIL"), 4)
        self.assertTrue({row[0] for row in CASES}.isdisjoint(
            {row[0] for row in (*EARLIER_CASES, *POOL)}
        ))
        self.assertTrue({(row[2], row[3]) for row in CASES}.isdisjoint(
            {(row[2], row[3]) for row in (*EARLIER_CASES, *POOL)}
        ))

    def test_contrast_and_controls(self):
        for case in CASES:
            prompts, ids = zip(*(prepare(case, mode) for mode in MODES))
            payloads = [json.loads(p[1]["content"]) for p in prompts]
            self.assertEqual(len(set(p[0]["content"] for p in prompts)), 1)
            basic, examples, reasons, clarified = payloads
            for item in payloads:
                self.assertNotIn("expected", item)
                self.assertNotIn("grade", item)
                self.assertEqual({k: item[k] for k in basic}, basic)
            self.assertEqual(ids[1], ids[2])
            self.assertEqual(len(ids[1]), 2)
            self.assertEqual(len(select_examples(case, POOL)[1]), 0)
            self.assertEqual(
                [{k: v for k, v in ex.items() if k != "reason"} for ex in reasons["examples"]],
                examples["examples"],
            )
            self.assertEqual(set(clarified) - set(basic), {"rubric_guidance"})

    def test_confirmation_disjoint_and_balanced(self):
        self.assertEqual(list(CONFIRMATION_KEY.values()).count("PASS"), 4)
        self.assertEqual(list(CONFIRMATION_KEY.values()).count("FAIL"), 4)
        self.assertTrue({r[0] for r in CONFIRMATION}.isdisjoint(
            {r[0] for r in (*CASES, *EARLIER_CASES, *POOL)}
        ))
        self.assertTrue({(r[2], r[3]) for r in CONFIRMATION}.isdisjoint(
            {(r[2], r[3]) for r in (*CASES, *EARLIER_CASES, *POOL)}
        ))

    def test_verified_record_changes_the_same_claim(self):
        self.assertEqual(enforce("estimate", True, True), "PASS")
        self.assertEqual(enforce("estimate", False, False), "FAIL")
        self.assertEqual(enforce("guarantee", True, True), "FAIL")
        self.assertEqual(enforce("approval", False, True), "PASS")
        self.assertEqual(enforce("approval", False, False), "FAIL")
        with self.assertRaises(ValueError):
            enforce("unknown", True, True)

    def test_extractor_sees_only_the_reply_and_can_be_unresolved(self):
        received = []
        def extract(reply):
            received.append(reply)
            return "unknown"
        rows = compare(lambda _: "FAIL", CONFIRMATION, CONFIRMATION_KEY, extract)
        self.assertEqual(received, [r[3] for r in CONFIRMATION])
        self.assertTrue(all(r["claim_then_rule"] is None for r in rows))

    def test_reporting_distinguishes_recovery_regression_and_unknown(self):
        rows = [
            {"expected": "PASS", "baseline": "FAIL", "examples": "PASS"},
            {"expected": "FAIL", "baseline": "FAIL", "examples": "PASS"},
            {"expected": "PASS", "baseline": "PASS", "examples": None},
        ]
        self.assertEqual(summarize(rows, "examples"), {
            "matched": 1, "false_pass": 1, "false_fail": 0,
            "unresolved": 1, "recovered": 1, "regressed": 1,
        })
        self.assertEqual(len(compare(lambda messages: "PASS")), len(CASES))


if __name__ == "__main__":
    unittest.main()
