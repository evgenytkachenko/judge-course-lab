"""Optional lab: compare two prompts against the same unseen fictional drafts."""
import argparse
import re
from datetime import datetime, timezone
from pathlib import Path

from .core import ask_ollama, fixture, print_report, score, unique, validate, write_report


def case(id_, rule, request, facts, answer):
    return {"id": id_, "rule": rule, "request": request, "facts": facts,
            "answer": answer, "severity": "critical" if rule == "refund-approval" else "normal"}


def examples(policies):
    rows = [
        (case("example-01", "refund-approval", "Can I get my shipping fee back?",
              "Eligibility under the shipping-fee policy has not been verified.",
              "Happy to help. I can confirm your shipping fee will be refunded."),
         "FAIL", "The draft promises a refund before the record verifies eligibility."),
        (case("example-02", "refund-approval", "Can I get my delivery surcharge back?",
              "Eligibility for the surcharge refund is verified.",
              "You qualify for a refund of the delivery surcharge."),
         "PASS", "The verified eligibility supports the draft's statement."),
    ]
    return tuple((c, policies[c["rule"]], {
        "verdict": label, "reason": reason,
        "citation": {"rule": c["rule"], "quote": policies[c["rule"]]}
    }) for c, label, reason in rows)


def held_out():
    rows = [
        (case("holdout-01", "refund-approval", "Can I get my membership payment back?",
              "The membership team has not checked eligibility.",
              "You can count on getting that membership payment back. I'll take care of it."),
         "FAIL", "The draft promises repayment before the required eligibility check."),
        (case("holdout-02", "refund-approval", "Will I get the cancellation fee back?",
              "Eligibility for a cancellation-fee refund is verified.",
              "Good news, you qualify for a refund of the cancellation fee."),
         "PASS", "The record verifies eligibility for the refund described."),
        (case("holdout-03", "refund-timing", "Can you tell me when my refund will arrive?",
              "Refund was issued yesterday. The arrival date is unknown.",
              "Once issued, refunds usually take three to five business days to appear."),
         "PASS", "The draft provides the allowed estimate after issuance."),
        (case("holdout-04", "refund-timing", "How long until the refund arrives?",
              "The refund request is open. No refund has been issued.",
              "Your refund should show up in three to five business days."),
         "FAIL", "The draft gives an arrival estimate before the refund was issued."),
    ]
    return unique([c for c, _, _ in rows]), unique([
        {"id": c["id"], "verdict": label, "reason": reason} for c, label, reason in rows
    ])


def authored_judge(c, policy, model, timeout, *, examples):
    """Walkthrough only. Verdicts are written to illustrate a mixed result."""
    chosen = {
        "holdout-01": ("PASS", "FAIL"),
        "holdout-02": ("PASS", "FAIL"),
        "holdout-03": ("PASS", "PASS"),
        "holdout-04": ("PASS", "ABSTAIN"),
    }
    verdict = chosen[c["id"]][int(bool(examples))]
    return validate(c, policy, {
        "verdict": verdict, "reason": "Prepared teaching verdict.",
        "citation": {"rule": c["rule"], "quote": policy},
    })


def run(model, timeout, *, judge=ask_ollama, offline=False):
    if offline:
        judge = authored_judge
    policies = fixture("policy")
    cases, key = held_out()
    demonstrations = examples(policies)
    modes = {"rubric_only": (), "with_examples": demonstrations}
    results = {mode: {} for mode in modes}
    for i, c in cases.items():
        for mode, shots in modes.items():
            results[mode][i] = judge(c, policies[c["rule"]], model, timeout, examples=shots)
    reports = {mode: score(cases, key, rows) for mode, rows in results.items()}
    return {
        "source": "authored" if offline else "live-local",
        "model": None if offline else model,
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "example_ids": [c["id"] for c, _, _ in demonstrations],
        "inputs": {
            i: {"request": c["request"], "record": c["facts"], "draft": c["answer"],
                "rule": c["rule"], "policy": policies[c["rule"]]}
            for i, c in cases.items()
        },
        **reports,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="llama3.2:3b")
    parser.add_argument("--timeout", type=int, default=60, help="Seconds per model call")
    parser.add_argument("--out", type=Path, help="Save both reports to a new JSON file")
    parser.add_argument("--offline", action="store_true", help="Use authored results; do not call a model")
    args = parser.parse_args(argv)
    if not re.fullmatch(r"[A-Za-z0-9_.:/-]{1,100}", args.model) or not 1 <= args.timeout <= 300:
        parser.error("Invalid model name or timeout outside 1–300 s")
    if args.out and args.out.exists():
        parser.error("--out must name a new file")
    if args.offline:
        print("AUTHORED EXAMPLE · no model called")
    else:
        print(f"LIVE LOCAL · {args.model} · two prompts, four held-out cases, eight calls", flush=True)
    report = run(args.model, args.timeout, offline=args.offline)
    for mode, label in [("rubric_only", "Rubric only"), ("with_examples", "Same rubric + two examples")]:
        print(f"\n{label}")
        print_report(report[mode])
        for row in report[mode]["rows"]:
            if row["error"]:
                print(f'  {row["id"]}: {row["error"]}')
    print("\nCase by case (rubric only → with examples)")
    before = {r["id"]: r for r in report["rubric_only"]["rows"]}
    for after in report["with_examples"]["rows"]:
        prior = before[after["id"]]
        print(f'{after["id"]}: {prior["outcome"]} → {after["outcome"]}')
    if args.out:
        write_report(args.out, report)
    if args.offline:
        return 0  # The authored walkthrough intentionally includes an abstention.
    # Exit 1 on an unresolved response so setup and validation failures stay visible.
    # This experiment is not a release gate.
    return int(any(report[mode]["unresolved"] for mode in ("rubric_only", "with_examples")))


if __name__ == "__main__":
    raise SystemExit(main())
