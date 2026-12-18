# Grounded Assistant — Capstone Project

A small, evaluatable Python-learning assistant. It demonstrates a narrow remit, local guardrails, a test set with scored results, and token/cost tracking.

## Features

- **Defined remit:** beginner Python syntax, concepts, debugging, and testing.
- **Guardrails:** deterministic routing blocks clearly off-topic requests and selected unsafe cyber requests before any model call.
- **Grounding:** model prompts include a small approved notes collection; the assistant is instructed to admit when the notes do not support an answer.
- **Evaluation:** 10 fixed cases in `data/eval_set.jsonl`; `evaluate.py` scores policy routing and writes `evaluation_results.json`.
- **Usage:** the app displays input/output token counts and estimated USD cost per response and totals for the session. API mode uses provider token counts; local fallback uses a rough character-based estimate and costs $0.
- **No-key mode:** runs without an API key using local notes and guardrail responses.

## Run locally

Requires Python 3.10+.

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python evaluate.py
streamlit run app.py
```

Open the local URL shown by Streamlit.

## Enable model answers

Set `OPENAI_API_KEY` in your shell before starting Streamlit.

macOS/Linux:
```bash
export OPENAI_API_KEY="your_key"
streamlit run app.py
```

Windows PowerShell:
```powershell
$env:OPENAI_API_KEY="your_key"
streamlit run app.py
```

The app currently supports `gpt-4o-mini`. Pricing values in `app.py` are illustrative defaults in USD per 1M tokens; verify and update them against current provider pricing before using cost numbers for budgeting. The API's reported usage is used for token counts. Never commit API keys.

## Evaluation and interpretation

Run `python evaluate.py`. It tests the deterministic policy classifier, not the semantic quality of model-generated answers. The detailed cases and aggregate scores are written to `evaluation_results.json`. The committed result file is a reproducible baseline; rerun the evaluator after changes.

## Limitations and decisions

- The scope and unsafe-request detectors are intentionally small keyword/pattern rules. They can miss paraphrases and can misclassify ambiguous requests; they are not a complete security system.
- The approved notes are a tiny local knowledge base, not a full retrieval system.
- Token estimates in no-key mode are rough estimates, not tokenizer-exact counts.
- Cost is an estimate and depends on the model's current price. Guardrail refusals do not call the model and are costed at $0.
- Add more paraphrased/adversarial evaluation examples and human-review answer quality before treating this as production-ready.

## Suggested next steps

1. Add more evaluation examples, especially ambiguous and adversarial prompts.
2. Add retrieval citations and a groundedness check for generated answers.
3. Add CI to run `python evaluate.py` on every pull request.
4. Publish to a **public** GitHub repository and submit its URL.

## Public GitHub submission

This workspace cannot publish to your GitHub account automatically. Create a public repository named `grounded-assistant-capstone`, then from this folder run:

```bash
git init
git add .
git commit -m "Build grounded assistant capstone"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/grounded-assistant-capstone.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username and submit the resulting repository URL.
