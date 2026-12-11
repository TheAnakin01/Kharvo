# Kharvo

Turns Indian bank and UPI SMS into clean, validated transactions (amount, debit/credit, merchant, category), monthly summaries, and an Excel sheet.

## Why

Bank SMS are the most complete record of a student's spending, but they are messy text. Kharvo reads them cheaply and safely: regex rules handle the common formats, an LLM handles the rest, and the model is never trusted with money.

## How it works

```
SMS → filter → rules → LLM fallback → verify → merchant/category → API / SQLite / Excel
```

| Stage | File | What it does |
|---|---|---|
| Filter | `app/filters.py` | Drops OTPs, offers, reminders and anything without an amount. These never reach the LLM. |
| Rules | `app/rules.py` | Regex parsers for the 3 most common formats in my own SMS. |
| LLM fallback | `app/llm.py` | Groq (`openai/gpt-oss-120b`), JSON-only prompt, Pydantic validation, one retry. |
| Verify | `app/verify.py` | The amount must appear in the SMS and the direction must match its words. Otherwise `needs_review`. |
| Normalize | `app/merchants.py` | Alias table: `mmrda1.bdpg@kotakpay` → Mumbai Metro, Transport. |
| Store | `app/db.py` | SQLite, monthly totals. Flagged records are excluded. |

## API

| Endpoint | Purpose | Errors |
|---|---|---|
| `GET /health` | Liveness check | |
| `POST /parse` | One SMS in, one record out | 422 empty or over 1,000 chars, 502 LLM unreachable, 429 rate limit, never 500 |
| `POST /parse-batch` | Up to 50 SMS, stored for summaries | same |
| `GET /summary?month=YYYY-MM` | Totals by category and direction | 404 no data |
| `POST /upload` | A `.txt` (one SMS per line) in, an `.xlsx` out | 422 bad file |

## Run it on Windows (PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env        # then put your Groq key in .env
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs. Try `/upload` with `data\synthetic\sample_sms.txt`.

Tests (the LLM is mocked, so no key or internet is needed): `python -m pytest`

Eval (needs `data\raw\labels.csv`, which stays on your PC): `python -m eval.run_eval` (test split) or `python -m eval.run_eval --split dev`.

## Results

See [eval/results.md](eval/results.md). Baseline on 96 test messages, rules only: amount 100%, direction 100%, transaction precision 100%, recall 98.7%, rules coverage 98.7%, so almost no LLM calls are needed for my bank.

## What broke / what I learned

- About 80% of UPI SMS show only a UPI ID (a shop QR code or a person), not who was really paid. Merchant and category can't be read from the SMS alone. Those rows become "unknown shop / Other" or "friend / Transfers".
- PowerShell's `>` saves files as UTF-16, which broke `requirements.txt` on Linux.
- A network error from the LLM used to crash `/parse` with a 500. A test caught it, and it now returns 502.

## Next steps

Correct the category labels with my UPI app history, re-run the eval with the LLM on, add a correction endpoint that feeds the alias table, and compare 3 to 4 free models.

## Privacy

Real SMS and labels live only in `data/raw/` (git-ignored). The key lives in `.env` locally and in the host's environment variables when deployed. Only the last 4 digits of an account are stored.
