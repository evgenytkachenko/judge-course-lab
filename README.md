# Judge Lab | AI Trust Engineering

A runnable lab for Module 2 of [AI Trust Engineering](https://www.youtube.com/playlist?list=PLdPIH6V8uS54). An AI judge grades **fictional support drafts** against a short policy and a supplied record. Then tests grade the judge. Nothing is sent, booked, or changed.

## Run without a key, model, or installation

From this folder with Python 3.10+:

```sh
python3 -m unittest discover -s tests -v
python3 -m judge_lab replay --show case-02
python3 -m judge_lab replay
python3 -m judge_lab compare
python3 -m judge_lab triage
```

- **Lesson 8:** The refund record does not verify eligibility. The draft promises a refund. The example judge quotes a real policy exactly and nevertheless returns PASS. An exact citation checks where the words came from, not whether the verdict follows from them.
- **Lesson 9:** The judge agrees with the answer key on 7 of 8 cases. It also passes one of the four reference failures, and that one miss concerns a critical rule. These are fixture counts, not a reliability estimate.
- **Lesson 10:** The same refund promise is written two ways. In the illustrative comparison, the judge flips once across two pairs. This is a demo of a test design, not evidence that any live judge has this bias.
- **Lesson 11:** The workflow checks an independent eligibility signal and routes the case for review even if the judge passes it. The signal is supplied as fictional structured workflow data. It is not extracted from the judge or the draft. Nothing in this lab authorizes automatic action.

The answer key in `judge_lab/data/reference.json` is authored separately from the judge verdicts. It does not represent independent expert review or production data. The offline results are **authored teaching fixtures**, not a saved real model run. The live prompt does not receive the answer key.

## Try a real local judge

With Ollama running at `127.0.0.1:11434` and `llama3.2:3b` installed:

```sh
python3 -m judge_lab live --model llama3.2:3b --case case-01 --case case-02 --out my-run.json
```

You can use a different installed model. If you omit `--case`, the lab runs all eight. It checks the JSON shape and exact supplied policy quote, then compares the verdict with the answer key. Missing, malformed, or abstained verdicts count as unresolved rather than quietly dropping from the denominator. Local outputs can differ from the authored examples. No connection other than fixed loopback is used; the lab cannot accept an arbitrary model endpoint. The `--out` file must not already exist.

## Run on GitHub Actions

This repository’s workflow runs on pushes, pull requests, or via **Actions → Judge course lab → Run workflow**. It uses no secrets and calls no model. It validates the scorer, saves the synthetic reports, and verifies that the deliberately flawed judge is rejected by the sample critical-case rule. A green workflow means these checks behaved as designed; it does not approve the judge for real customer decisions.

No instructor scripts, private recordings, local model state, or unrelated course files belong in the learner repo.
