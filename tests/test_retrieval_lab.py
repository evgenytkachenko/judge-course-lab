import json
import unittest

from judge_lab.retrieval_lab import CASES, EXAMPLES, RELEVANT, compare, prompt, retrieve


class RetrievalTest(unittest.TestCase):
    def test_reference_example_ids(self):
        for case_id, topic, _, _ in CASES:
            self.assertEqual({r[0] for r in retrieve(topic)}, RELEVANT[case_id])
        self.assertEqual(retrieve("irrelevant"), [])

    def test_prompt_does_not_include_case_ids_or_answer_key(self):
        for case in CASES:
            body = json.loads(prompt(case, retrieve(case[1]))[1]["content"])
            self.assertEqual(set(body), {"record", "reply", "policy", "examples"})
            self.assertNotIn(case[0], json.dumps(body))
            self.assertEqual({key for e in body["examples"] for key in e}, {"record", "reply", "grade"})
            self.assertTrue(set((e[2], e[3]) for e in EXAMPLES).isdisjoint((c[2], c[3]) for c in CASES))

    def test_all_cases_in_each_arm(self):
        calls = []
        rows = compare(lambda payload: calls.append(payload) or "PASS")
        self.assertEqual(len(calls), 2 * len(CASES))
        self.assertEqual(len(rows), len(CASES))

    def test_model_failure_remains_unresolved(self):
        def fail(_):
            raise OSError("unavailable")
        self.assertTrue(all(r["rubric_only"] is None and r["retrieved_examples"] is None for r in compare(fail)))
