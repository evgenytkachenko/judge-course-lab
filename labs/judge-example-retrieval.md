# Lesson 31 · Retrieve worked examples for an AI judge

Compare a rubric-only judge with the same judge using two retrieved worked examples. The six examples and four held-out refund replies are fictional. The model, rubric, held-out replies, seed and temperature stay the same. Retrieval uses case topic tags and regex token overlap; it does not train the model.

## Run the lab

Install [Ollama](https://ollama.com/download) and start it. From the folder containing `judge_lab/`, run:

```sh
ollama pull llama3.2:3b
python3 -m unittest discover -s tests
python3 -m judge_lab.retrieval_lab
```

No hosted model, API key, or extra Python package is required. The lab expects Ollama on localhost port 11434. It reports unavailable or invalid model results as unresolved and exits 2 if any call is unresolved.

## Read the evidence

1. Compare the IDs selected by the retriever with the reference IDs. The reference relevance list is for scoring only. This first metric tells you whether the retrieved examples are relevant, not whether the judge improved.
2. Compare each judge's grade with the held-out answer key. In particular, look for false passes: replies the judge passed even though the reference grade is fail.
3. Keep the example pool and the held-out evaluation set separate, including near-duplicates in a real dataset. Labels attached to worked examples are allowed in the prompt. The answer for the new case and its reference retrieval IDs stay outside the model request.

The lab uses pre-tagged topics and a tiny hand-reviewed fixture. An unchanged score is a valid result; a gain would be evidence for these cases only. For a larger collection, use more held-out cases across policy types and check that gains persist before changing the judge.
