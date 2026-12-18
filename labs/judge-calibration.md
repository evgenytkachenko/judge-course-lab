# Calibrate an AI judge with examples

**Optional lab after Lesson 10** · About 15 minutes · No video needed.

Lesson 10 showed how to spot a judge that changes its grade when the wording changes. Here you'll test one way to clarify how the judge should apply a rubric: show it two graded examples, then see how it handles cases those examples never showed it.

## Start with a no-model walkthrough

From the `judge-course-lab/` repository root, run this with Python 3.10 or newer:

```sh
python3 -m judge_lab.calibration --offline --out calibration-offline.json
```

The output is labeled **AUTHORED EXAMPLE**. In the paired results, `holdout-01` goes from a false pass to a match, `holdout-02` goes from a match to a false fail, and `holdout-04` goes from a false pass to unresolved. So the false-pass count drops by two, and only one of those drafts gets a usable, corrected grade. The walkthrough completes successfully even though it includes an intentional abstention. These are teaching results, not results from Llama.

## Run both prompts with Llama

Follow the [local setup in the README](../README.md#try-a-real-local-judge). With Ollama running and `llama3.2:3b` installed, open Terminal at the `judge-course-lab/` repository root.

```sh
python3 -m judge_lab.calibration --out calibration.json
```

This runs eight local model calls: each fictional draft is graded once with the rubric alone and once with the rubric plus two examples. Use a new filename when you rerun. A timeout, invalid response, or abstention is reported as unresolved; look at the individual rows before interpreting the totals.

## See what changed

Open [`judge_lab/calibration.py`](../judge_lab/calibration.py) and look at `examples()`, `held_out()`, and `run()`. One example shows a friendly draft that promises a refund before eligibility has been verified. The other shows a draft supported by the record. Both runs use the same model, policy, rubric, and output checks. The examples' grades go into the prompt; the held-out answer key is used only to score results afterward.

Showing examples in the prompt is **few-shot prompting**. It leaves the model weights unchanged.

## Make the call

1. Compare false passes, false fails, and unresolved cases across the two reports. A false pass lets through a draft that should have failed. A false fail rejects a draft that should have passed.
2. Use the case-by-case output to pick one case whose outcome changed. If nothing changed, pick a shared miss or unresolved case. If both prompts got all four right, use `holdout-01` and note what the four cases leave untested. In `calibration.json`, find the draft, record, and policy under `inputs`, then compare the two verdicts and reasons in the reports. For an invalid response, check the error and any raw reply. A false pass that becomes unresolved still needs review.
3. Write down whether you'd keep testing the new prompt and what fresh cases you'd add next. No change, worse results, and mixed results are all useful findings. Four cases illustrate the method; they aren't enough to establish reliability. Keep the next test set separate if you use these results to revise the prompt.

The lab uses authored teaching labels and fictional data. Nothing is sent to a customer or changed in an external system.
