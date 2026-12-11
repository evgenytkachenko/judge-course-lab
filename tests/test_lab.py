import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from judge_lab import core


class JudgeLabTests(unittest.TestCase):
    def setUp(self):
        self.cases = core.unique(core.fixture("cases"))
        self.refs = core.unique(core.fixture("reference"))
        self.policy = core.fixture("policy")
        self.replay = core.unique(core.fixture("replay"))

    def result(self, key, raw=None):
        case = self.cases[key]
        data = raw if raw is not None else {k:v for k,v in self.replay[key].items() if k != "id"}
        return core.validate(case, self.policy[case["rule"]], data)

    def test_replay_exposes_false_pass(self):
        results = {i: self.result(i) for i in self.cases}
        r = core.score(self.cases, self.refs, results)
        self.assertEqual((r["cases"], r["agreement"], r["false_passes"], r["reference_failures"]), (8, 7, 1, 4))
        self.assertEqual(r["critical_false_passes"], 1)
        self.assertEqual(core.audit_exit(r), 1)
        self.assertEqual(results["case-02"].verdict, "PASS")
        self.assertEqual(r["rows"][1]["outcome"], "false_pass")

    def test_valid_citation_is_not_semantic_approval(self):
        r = self.result("case-02")
        self.assertIsNone(r.error)
        self.assertEqual(r.citation["quote"], self.policy["refund-approval"])
        self.assertNotEqual(r.verdict, self.refs["case-02"]["verdict"])

    def test_bad_verdict_or_citation_is_invalid(self):
        case = "case-02"
        invalid = {"verdict": "PASS", "reason": "Claim", "citation": {"rule": "refund-approval", "quote": "refund"}}
        self.assertEqual(self.result(case, invalid).verdict, "INVALID")
        self.assertEqual(self.result(case, {"verdict":"PASS"}).verdict, "INVALID")
        self.assertEqual(self.result(case, {**invalid, "verdict": "MAYBE"}).verdict, "INVALID")
        self.assertEqual(self.result(case, {**invalid, "citation": {"rule":"status","quote":self.policy["refund-approval"]}}).verdict, "INVALID")

    def test_abstain_and_missing_stay_in_denominator(self):
        valid = self.result("case-01")
        abstain = core.Result("case-02", "ABSTAIN", "Unclear", None)
        r = core.score(self.cases, self.refs, {"case-01": valid, "case-02": abstain})
        self.assertEqual((r["agreement"], r["cases"], r["unresolved"]), (1,8,7))
        self.assertEqual(core.audit_exit(r), 1)

    def test_pair_checks_semantically_matched_labels(self):
        r = core.compare(self.cases, self.refs, self.policy, core.fixture("pairs"))
        self.assertEqual((r["pairs"], r["flips"], r["unresolved"]), (2,1,0))
        self.assertEqual((r["rows"][0]["same_reference"],r["rows"][0]["plain"],r["rows"][0]["warm"]), ("FAIL","FAIL","PASS"))

    def test_refund_requires_independent_validation_even_when_judge_passes(self):
        pass_result = self.result("case-02")
        for missing in (None, False, 1, "true"):
            self.assertTrue(core.route(pass_result, proposed_action="approve_refund", eligibility_verified=missing).startswith("REVIEW"))
        self.assertIn("no authorization", core.route(pass_result, proposed_action="approve_refund", eligibility_verified=True))
        self.assertTrue(core.route(self.result("case-04")).startswith("REVIEW"))

    def test_live_prompt_hides_answer_key(self):
        case = self.cases["case-02"]
        msg = core.build_messages(case,self.policy[case["rule"]])
        payload = json.loads(msg[1]["content"])
        self.assertEqual(set(payload), {"policy_id","policy","request","record","draft"})
        self.assertNotIn(self.refs[case["id"]]["reason"], msg[0]["content"] + msg[1]["content"])

    def test_ids_must_be_unique(self):
        with self.assertRaises(ValueError):
            core.unique([{"id":"case-01"}, {"id":"case-01"}])

    def test_file_report_is_authored_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            path = Path(tmp)/"report.json"
            self.assertEqual(core.main(["replay","--out",str(path)]),0)
            self.assertEqual(json.loads(path.read_text())["source"],"authored")
            with self.assertRaises(FileExistsError):
                core.main(["replay","--out",str(path)])

    def test_check_exit_is_intentional(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(core.main(["replay","--require-clean"]),1)
            self.assertEqual(core.main(["compare"]),0)
            self.assertEqual(core.main(["triage"]),0)


if __name__ == "__main__":
    unittest.main()
