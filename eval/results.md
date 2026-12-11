# Eval results

Labels: 120 messages (100 own, redacted + 20 synthetic non-transactions), 24 dev / 96 test, seed 42.
Small sample: on the test set one error moves a percentage by about 1 point.

| Date | Change | Split | Amount | Direction | Category | Tx precision / recall | Rules coverage | Notes |
|---|---|---|---|---|---|---|---|---|
| 2026-12-12 | Baseline: filter + 3 rule formats, LLM off (`--no-llm`) | test | 78/78 (100%) | 78/78 (100%) | 78/78 (100%)* | 78/78 / 78/79 | 78/79 (98.7%) | The 1 miss is an SBI-format SMS with no rule; it goes to the LLM when it is on. |

\* Category and merchant labels were drafted with rules close to `merchants.py`, so those two scores are not independent yet. Re-check the labels by hand (UPI app history) before trusting them.

Next row to add: same run with the LLM on (`python -m eval.run_eval`), then one row per change.
