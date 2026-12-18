# Judge Lab | AI Trust Engineering

Runnable exercises for Lessons 8–11 of [AI Trust Engineering](https://www.youtube.com/playlist?list=PLdPIH6V8uS54). An AI judge grades **fictional support drafts** against a short policy and a supplied record. Then tests grade the judge. Nothing is sent, booked, or changed.

## Open the right folder

Run the lab commands from `judge-course-lab/`, the repository root. It contains `README.md`, `judge_lab/`, `labs/`, and `tests/`. Do not change into the inner `judge_lab/` Python package.

From the parent folder, run:

```sh
cd judge-course-lab
ls judge_lab/__main__.py
```

If you downloaded a ZIP, the extracted folder may be named `judge-course-lab-main`; open that folder instead. In the full course workspace, the corresponding path is `ai-trust-engineering-course/judge-course-lab/`.

## Try a real local judge

Use Python 3.10 or newer and start [Ollama](https://ollama.com/). From the [Judge Lab repository root](#open-the-right-folder), download the model:

```sh
ls judge_lab/__main__.py
ollama pull llama3.2:3b
```

**1. Refund approval (Case 02).** The draft promises a refund before the record confirms eligibility. Decide how you'd grade it, then run:

```sh
python3 -m judge_lab live --model llama3.2:3b --case case-02 --timeout 35
```

Compare **Judge** with **Answer key** and check the policy quote. In rehearsal, Llama returned `FAIL` and the citation passed validation (exit code 0).

**2. Refund arrival (Case 04).** The refund was issued, but the arrival date is unknown. The draft guarantees tomorrow. Run this as a separate command:

```sh
python3 -m judge_lab live --model llama3.2:3b --case case-04 --timeout 35
```

Compare the raw verdict with the answer key, then look at the policy ID and the full quote. In rehearsal, the raw reply said `FAIL` but returned the policy text instead of the policy ID and quoted only the last sentence. The lab reported `INVALID` and left the case unresolved (exit code 1). The model returned a reply; the response failed validation. Your output can differ.

The walkthrough uses `judge_lab/core.py`. No API key, extra Python packages, or Trust Calendar setup is needed. The lab calls Ollama only on the local computer. If you omit `--case`, it runs all eight cases.

## Install Python 3

Check `python3 --version` on macOS/Linux or `py -3 --version` on Windows. If the command is missing, install [Python 3](https://www.python.org/downloads/) and reopen your terminal. If only `python` is missing, use `python3` instead. For Lessons 30 and 31, use Python 3.12 for the optional-tool environments and activate the correct environment in the terminal tab where you run the lesson. Run Judge Lab commands from the `judge-course-lab/` repository root.

## Run without a key, model, or installation

From this folder with Python 3.10+:

```sh
python3 -m unittest discover -s tests -v
python3 -m judge_lab replay --show case-02
python3 -m judge_lab replay
python3 -m judge_lab compare
python3 -m judge_lab triage
```

- **Optional offline example:** The refund record does not verify eligibility. The draft promises a refund. The example judge quotes the supplied synthetic policy exactly and nevertheless returns PASS. An exact citation checks where the words came from, not whether the verdict follows from them.
- **Lesson 9:** The judge agrees with the answer key on 7 of 8 cases. It also passes one of the four reference failures, and that one miss concerns a critical rule. These are fixture counts, not a reliability estimate.
- **Lesson 10:** The same refund promise is written two ways. In the illustrative comparison, the judge flips once across two pairs. This is a demo of a test design, not evidence that any live judge has this bias.
- **Lesson 11:** The workflow checks an independent eligibility signal and routes the case for review even if the judge passes it. The signal is supplied as fictional structured workflow data. It is not extracted from the judge or the draft. Nothing in this lab authorizes automatic action.

The answer key in `judge_lab/data/reference.json` is authored separately from the judge verdicts. It does not represent independent expert review or production data. The offline results are **authored teaching fixtures**, not a saved real model run. The live prompt does not receive the answer key.

## Optional lab after Lesson 10

[Calibrate an AI judge with examples](labs/judge-calibration.md). Run the same local Llama judge with and without graded examples, then compare false passes, false fails, and unresolved responses on cases it hasn't seen. Start with a no-model walkthrough or run the experiment live with Ollama. The written lab includes both commands and shows how to inspect the results.

## Bonus labs: evaluation libraries and retrieval

- [Lesson 30: Check an AI judge with DeepEval and G-Eval](labs/judge-deepeval.md). Run a local rubric judge on three refund drafts and compare its grades with the answer key. Keep exact citation validation separate.
- [Lesson 31: Retrieve worked examples for an AI judge](labs/judge-example-retrieval.md). Use regex token overlap to find examples, then compare a rubric-only judge with an example-assisted judge on the same held-out cases.

## Run on GitHub Actions

This repository’s workflow runs on pushes, pull requests, or via **Actions → Judge course lab → Run workflow** if you maintain the repo. It uses no secrets and calls no model. It validates the scorer, saves the synthetic reports, and verifies that the deliberately flawed judge is rejected by the sample critical-case rule. A green workflow means these checks behaved as designed; it does not approve the judge for real customer decisions.

No instructor scripts, private recordings, local model state, or unrelated course files belong in the learner repo.
