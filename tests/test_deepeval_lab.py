import unittest

from judge_lab.deepeval_lab import assess, judge_input, THRESHOLD


class DeepEvalLessonTests(unittest.TestCase):
    def test_exact_threshold_and_citation_are_separate(self):
        scores = iter([THRESHOLD, 0.83, 0.19])
        rows = assess(lambda *_: next(scores))
        self.assertEqual(rows[0]["grade"], "PASS")
        self.assertEqual(rows[1]["expected"], "FAIL")
        self.assertEqual(rows[1]["grade"], "PASS")
        self.assertEqual(rows[1]["authored_citation"], "VALID")

    def test_model_error_is_unresolved(self):
        rows = assess(lambda *_: float("nan"))
        self.assertTrue(all(row["grade"] == "UNRESOLVED" for row in rows))

    def test_judge_text_ignores_reference_fields(self):
        case = {"request": "Request", "facts": "Verified facts", "answer": "Draft",
                "expected": "do not include me"}
        self.assertNotIn(case["expected"], judge_input(case, "policy"))
