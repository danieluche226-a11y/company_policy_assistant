# Company Policy Q&A Assistant

A local, retrieval-based policy assistant for the fictional Kestrel Nova Ltd assessment.

## Requirements

- Python 3.10+
- The supplied Markdown policies in `documents/policies/`

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
```

The default port is 8000. Set `PORT` to change it.

## Test the service

In another terminal:

```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"How much paternity leave do I get?"}'
```

## Models and design choices

- **LLM:** No external LLM is used. The assessment permits a local or provider model, but this implementation uses deterministic, source-grounded answer templates to avoid unsupported generated facts and API keys.
- **Document format:** Markdown policy files.
- **Chunking:** Each top-level numbered `## N. Heading` section is one chunk. This preserves the policy's section number for citations and avoids splitting a rule away from its heading.
- **Retrieval:** Scikit-learn `TfidfVectorizer` with unigrams and bigrams ranks policy sections against the employee question.
- **Retrieved chunks:** Up to 5 sections are retrieved. Topic-specific answer rules select only the relevant source sections for the final answer.
- **Citations:** Citation quotes are copied directly from the original Markdown policy lines. Each citation includes the filename without `.md` and its top-level section number.
- **Refusal:** Questions about subjects not covered by the supplied policy set return `answered: false` with an empty citations list. In particular, pension contribution rates, office pets, and stock-option vesting are not covered.
- **API:** `GET /health` and `POST /ask` follow the supplied API contract. Invalid questions return HTTP 422; internal errors return HTTP 500.

## Evaluation

Start the API, then in another terminal run:

```bash
python evaluate.py
```

This writes `results.csv` with all 15 assessment questions. Review each row and verify the answer and citation quotes against the policy files before submitting. The script's initial outcome labels are a preliminary automated check, not a substitute for human review.

## Evaluation summary

Update these counts after running `evaluate.py` and reviewing `results.csv`:

- Correct answers: pending evaluation
- Correct refusals: pending evaluation
- Failures: pending evaluation

## Security

No API keys or passwords are required. Keep any future secrets in environment variables and never commit `.env`.
