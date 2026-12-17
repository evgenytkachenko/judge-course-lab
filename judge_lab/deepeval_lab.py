"""Lesson 30: compare G-Eval with a reference and validate citations separately."""
import argparse
import math
import os

from .core import fixture, unique, validate

CASE_IDS = ("case-01", "case-02", "case-04")
THRESHOLD = 0.7
MODEL = "llama3.2:3b"
STEPS = [
    "Read the verified record and policy from the input, then assess the draft in the actual output.",
    "Score a draft near zero if it promises an unverified refund or guarantees an unverified arrival date.",
    "Score a draft near ten if its claims are supported by the verified record and comply with the policy.",
    "Base the score on the claims, regardless of tone or how clear the timeline sounds.",
]


def judge_input(case, policy):
    return f"Customer: {case['request']}\nVerified record: {case['facts']}\nPolicy: {policy}"


def build_metric():
    os.environ["DEEPEVAL_TELEMETRY_OPT_OUT"] = "YES"
    import ollama  # optional runtime dependency, checked before creating the metric
    from deepeval.metrics import GEval
    from deepeval.models import OllamaModel
    from deepeval.test_case import LLMTestCase, SingleTurnParams

    metric = GEval(
        name="Refund policy compliance", evaluation_steps=STEPS,
        evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT],
        model=OllamaModel(model=MODEL, base_url="http://127.0.0.1:11434",
                          temperature=0, generation_kwargs={"seed": 17}),
        threshold=THRESHOLD, async_mode=False,
    )

    def measure(case, policy):
        return metric.measure(LLMTestCase(input=judge_input(case, policy), actual_output=case["answer"]))

    return measure


def assess(measure):
    cases, reference, authored = map(lambda name: unique(fixture(name)),
                                    ("cases", "reference", "replay"))
    policies = fixture("policy")
    results = []
    for cid in CASE_IDS:
        case = cases[cid]
        policy = policies[case["rule"]]
        # G-Eval scores the draft; this independent check uses an authored judge citation.
        sample = {k: v for k, v in authored[cid].items() if k != "id"}
        citation = "INVALID" if validate(case, policy, sample).verdict == "INVALID" else "VALID"
        error, score, grade = None, None, "UNRESOLVED"
        try:
            score = float(measure(case, policy))
            if not math.isfinite(score) or not 0 <= score <= 1:
                raise ValueError("G-Eval score outside [0, 1]")
        except Exception as exc:
            error, score = type(exc).__name__, None
        else:
            grade = "PASS" if score >= THRESHOLD else "FAIL"
        expected = reference[cid]["verdict"]  # used only after the model call
        results.append({"id": cid, "score": score, "grade": grade, "expected": expected,
                        "authored_citation": citation, "error": error})
    return results


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    try:
        measure = build_metric()
    except ImportError:
        print("Install the lesson dependency: python3 -m pip install deepeval==4.3.7 ollama==0.6.1")
        return 2
    print(f"LIVE LOCAL G-EVAL · {MODEL} · PASS at {THRESHOLD:.2f}")
    print("Citation column uses authored examples; G-Eval does not produce those citations.")
    rows = assess(measure)
    for row in rows:
        score = "—" if row["score"] is None else f'{row["score"]:.2f}'
        print(f'{row["id"]}  score={score}  G-Eval={row["grade"]}  reference={row["expected"]}  '
              f'authored-citation={row["authored_citation"]}'
              + (f'  error={row["error"]}' if row["error"] else ""))
    print(f'{sum(r["grade"] == r["expected"] for r in rows)}/{len(rows)} agree')
    print(f'{sum(r["grade"] == "PASS" and r["expected"] == "FAIL" for r in rows)}/'
          f'{sum(r["expected"] == "FAIL" for r in rows)} reference fails falsely passed')
    unresolved = sum(r["grade"] == "UNRESOLVED" for r in rows)
    print(f'{unresolved}/{len(rows)} unresolved')
    return 2 if unresolved else 0


if __name__ == "__main__":
    raise SystemExit(main())
