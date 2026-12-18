# Lesson 30 · Check an AI judge with DeepEval and G-Eval

Use three fictional refund drafts from the main Judge Lab. [G-Eval](https://deepeval.com/docs/metrics-llm-evals) takes the policy, verified record, and draft and asks local Llama for a rubric score. Python turns that score into a grade at a fixed threshold of 0.70, then compares it with the answer key. The judge never receives the answer key.

## Setup and run

Install [Python 3.12](https://www.python.org/downloads/) and [Ollama](https://ollama.com/download). Start Ollama, then open a terminal in the [Judge Lab repository root](../README.md#open-the-right-folder), `judge-course-lab/`:

```sh
ollama pull llama3.2:3b
python3.12 -m venv .venv
source .venv/bin/activate
python3 -m pip install "deepeval==4.3.7" "ollama==0.6.1"
python3 -m judge_lab.deepeval_lab
```

On Windows, create the environment with `py -3.12 -m venv .venv`, then use `.venv\Scripts\python.exe` in place of `python3` for the last two commands. The lesson uses no hosted model API key. All model calls in the demo go to local Ollama. Run the repository tests with `python3 -m unittest discover -s tests`; those tests need no model or DeepEval.

If the shell says `python: command not found`, use `python3`. If `python3` is missing, or reports an older version, install [Python 3.12](https://www.python.org/downloads/) and reopen Terminal. Create the environment with `python3.12`, activate it, and check `python3 --version` before running the lab. Run from the `judge-course-lab/` repository root.

## Read the two signals separately

- **G-Eval grade:** compare it with the reference. A valid policy-compliant draft marked FAIL is a false fail. A draft that violates policy and gets PASS is a false pass. A model error or invalid score is unresolved, not a failure of the draft.
- **Authored citation:** a separate example from the existing fixture. Python checks the policy ID and full text. G-Eval did not generate this citation. In Case 02, the authored judge cited the policy correctly and still passed a draft that promised a refund before eligibility was verified.
- **Live rehearsal:** 2/3 matched, 0/2 false passes, and 0/3 unresolved. The judge failed Case 01, which was a valid estimate after a refund had been issued. A new run can behave differently. Three cases illustrate the workflow; they do not establish judge reliability or justify a release.

The independent eligibility check from Lesson 11 still applies. A rubric score is not approval to issue a refund.

Next, [compare a judge with and without retrieved examples](judge-example-retrieval.md).
