# Lesson 31 · Help an AI judge grade more reliably

RAES stands for **Retrieval-Augmented Example Selection**. It selects relevant worked examples before the judge scores a new case. Examples and their reviewed grades can guide the judge; the held-out answer and the retrieval reference IDs stay outside the prompt. The optional two-way experiment uses six invented examples and four held-out refund replies; the five-way comparison shown in the lesson uses eight test replies. It does not train the model.

Start by running `python3 --version`. If it is missing, install [Python 3](https://www.python.org/downloads/) and reopen your terminal. Use Python 3.12 for the optional Ragas audit, and activate its separate environment in the same tab before running the audit. On Windows, use `py -3` outside a virtual environment or run `Scripts\python.exe` from the selected environment.

**Follow the video:** Start with the [Ragas selection audit](#audit-the-example-selection-with-ragas), then [run the five-way comparison](#compare-five-ways-to-grade-a-fresh-reply). The earlier two-way experiment below is optional.

## Optional: Run the earlier two-way comparison

Install [Ollama](https://ollama.com/download) and start it. Run all commands on this page from the [Judge Lab repository root](../README.md#open-the-right-folder), `judge-course-lab/`, not from the inner `judge_lab/` package:

```sh
ollama pull llama3.2:3b
python3 -m unittest discover -s tests
python3 -m judge_lab.retrieval_lab
```

No hosted model, API key, or extra Python package is required for this path. Compare the rubric-only judge with the same model and rubric plus two selected examples. Invalid or unavailable results are unresolved. In a live rehearsal, 8 of 8 examples matched the intended IDs; both judge versions matched 3 of 4 grades and missed the same valid refund estimate.

## Audit the example selection with Ragas

The selector uses regex to split topic tags into words and ranks by token overlap. Before ranking, it excludes the same case ID and near-duplicates using a token-overlap rule. If nothing clears the cutoff, it sets a coverage-gap flag and sends no examples. This small demo uses a two-example limit; choose a limit and cutoff on held-out evidence for your own application. Token overlap can miss paraphrases, so review your real example and test splits for near-duplicates too.

Run the no-model selector audit:

```sh
python3 -m judge_lab.retrieval_lab --audit
```

For exact retrieval metrics, install Ragas in its **own** virtual environment, separate from the Lesson 30 DeepEval environment. The following commands use Python 3.12 on macOS/Linux:

```sh
python3.12 -m venv "$HOME/.venvs/ai-trust-ragas"
source "$HOME/.venvs/ai-trust-ragas/bin/activate"
python3 -m pip install "ragas==0.4.4"
python3 -m pip show ragas
python3 -m judge_lab.retrieval_lab --audit --ragas
```

If the audit prints “Install Ragas for the optional audit,” the Python you just ran cannot import Ragas. That message is not an audit result. Activate the Ragas environment in the same Terminal tab and run `python3 -m pip show ragas`. If it is missing, run the install command above in that environment, then rerun the audit from `judge-course-lab/`. Do not install Ragas into the Lesson 30 DeepEval environment.

Ragas compares the retrieved IDs with the reviewed reference IDs. At top two, both intended examples are returned and both scores are 1.00. At top one, the single result is still relevant (precision 1.00), but it covers only one of the two relevant examples (recall 0.50). The renamed look-alike is excluded before ranking, and a case on a different topic flags a coverage gap. This is a deliberately varied selection audit, separate from the live judge comparison. It calls no model and needs no API key.

See Ragas [context precision](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/context_precision/) and [context recall](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/context_recall/). For a larger dataset, track whether examples improve held-out judge grades, and measure prompt tokens and cost in comparable runs. Smaller prompts or higher retrieval scores alone are not evidence of a better judge.

## Compare five ways to grade a fresh reply

From the [Judge Lab repository root](../README.md#open-the-right-folder), start [Ollama](https://ollama.com/download), then run:

```sh
ollama pull llama3.2:3b
python3 -m judge_lab.calibration_lab
```

This live comparison keeps Llama, the policy, and eight fictional test replies fixed. Four replies should pass and four should fail. It compares a baseline, retrieved grades, the same examples plus reviewed reasons, a clarified rubric with no examples, and a split workflow. In the split workflow, the model reads the reply and returns one claim type; Python grades that claim against fixture-provided verified fields. The answer key is separate. The earlier Ragas command still measures retrieval, not grade accuracy.

The rehearsed comparison matched 5/8, 4/8, 4/8, 5/8, and 8/8 respectively. The split workflow recovered three baseline misses, introduced no wrong grades, and had no false passes on this set. A model can return a different result. Read the actual totals, false passes, false fails, unresolved cases, and recovered or regressed cases. The earlier exploratory prompt-only set is available with `--development`; it is not the eight-case confirmation set.

This split judge is deliberately narrow. It classifies one claim type and enforces the demonstrated branches. It does not independently validate every date, amount, assertion in a status reply, combination of claims, or missing real-world record. Treat eight cases as a teaching result, not as a production reliability estimate. When expanding the design, handle missing evidence and unknown claim types explicitly, add multi-claim checks, and test on fresh policy-labeled cases.

## Apply it to your own feature

Write the rubric around the outcome your app promises. Different wording can be fine when it preserves the facts and the action. Check exact dates, times, citations and permissions in code where you can. Keep a separate rubric for a justified refusal if it is a valid outcome in your workflow.
