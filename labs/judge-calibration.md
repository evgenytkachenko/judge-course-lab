# Calibrate an AI judge with examples

**Optional lab after Lesson 10** · About 15 minutes · No video needed.

Lesson 10 showed how to spot a judge that changes its grade when the wording changes. Here you'll test one way to clarify how the judge should apply a rubric: show it two graded examples, then see how it handles cases those examples never showed it.

## Run both prompts

Follow the [local setup in the README](../README.md#try-a-real-local-judge). With Ollama running and `llama3.2:3b` installed, open Terminal in the folder containing `judge_lab/`.

```sh
python3 -m judge_lab.calibration --out calibration.json
```

This runs eight local model calls: four fictional drafts with the rubric alone, then the same four with the rubric and two examples (paired by case). Use a new filename when you rerun. A timeout, invalid response, or abstention is reported as unresolved; look at the individual rows before interpreting the totals.

## See what changed

Open [`judge_lab/calibration.py`](../judge_lab/calibration.py) and look at `examples()`, `held_out()`, and `run()`. One example shows a friendly draft that promises a refund before eligibility has been verified. The other shows a draft supported by the record. Both runs use the same model, policy, rubric, and output checks. The examples' grades go into the prompt; the held-out answer key is used only to score results afterward.

Showing examples in the prompt is **few-shot prompting**. It leaves the model weights unchanged.

## Make the call

1. Compare false passes, false fails, and unresolved cases across the two reports. A false pass lets through a draft that should have failed. A false fail rejects a draft that should have passed.
2. Pick one case whose grade changed and check the draft, policy, and reason in `calibration.json`. If a false pass becomes unresolved, the judge still hasn't produced a usable grade for that case.
3. Write down whether you'd keep testing the new prompt and what fresh cases you'd add next. No change, worse results, and mixed results are all useful findings. Four cases illustrate the method; they aren't enough to establish reliability. Keep the next test set separate if you use these results to revise the prompt.

The lab uses authored teaching labels and fictional data. Nothing is sent to a customer or changed in an external system.
