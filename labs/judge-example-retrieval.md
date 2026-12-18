# Lesson 31 · Retrieve worked examples for an AI judge

RAES stands for **Retrieval-Augmented Example Selection**. It selects relevant worked examples before the judge scores a new case. Examples and their reviewed grades can guide the judge; the held-out answer and the retrieval reference IDs stay outside the prompt. This lab uses six invented examples and four different held-out refund replies. It does not train the model.

Check `python3 --version` before running the lab. If it is missing, install [Python 3](https://www.python.org/downloads/) and reopen your terminal. Use Python 3.12 for the optional Ragas audit, with its separate environment active. On Windows, use `py -3` outside a virtual environment.

## Run the live comparison

Install [Ollama](https://ollama.com/download) and start it. From the `judge-course-lab/` repository root:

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

## Apply it to your own feature

Write the rubric around the outcome your app promises. Different wording can be fine when it preserves the facts and the action. Check exact dates, times, citations and permissions in code where you can. Keep a separate rubric for a justified refusal if it is a valid outcome in your workflow.
