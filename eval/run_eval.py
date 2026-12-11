"""Score Kharvo against your hand-labelled SMS.

Usage (from the kharvo folder):
    python -m eval.run_eval                      # test split, rules + LLM
    python -m eval.run_eval --split dev          # tune on dev only
    python -m eval.run_eval --no-llm             # rules only, no API calls
"""
import argparse
import csv
from collections import Counter
from decimal import Decimal

from app import llm
from app.pipeline import parse_message


def pct(n, d):
    return f"{n}/{d} ({100 * n / d:.1f}%)" if d else "n/a"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--labels", default="data/raw/labels.csv")
    ap.add_argument("--split", default="test", choices=["dev", "test", "all"])
    ap.add_argument("--no-llm", action="store_true", help="skip the LLM (unmatched SMS count as misses)")
    args = ap.parse_args()
    if args.no_llm:
        llm.llm_parse = lambda text: None

    rows = list(csv.DictReader(open(args.labels, encoding="utf-8-sig")))
    rows = [r for r in rows if args.split == "all" or r["split"] == args.split]

    tp = fp = fn = 0
    amount_ok = dir_ok = merch_ok = cat_ok = both_tx = 0
    rules = flagged = 0
    confusion = Counter()
    for r in rows:
        truth = r["is_transaction"].strip().upper() == "TRUE"
        rec = parse_message(r["text_redacted"])
        pred = rec.is_transaction
        tp += truth and pred
        fp += pred and not truth
        fn += truth and not pred
        flagged += rec.needs_review
        rules += pred and rec.source.value == "rules"
        if truth and pred:
            both_tx += 1
            amount_ok += Decimal(r["amount"]) == rec.amount
            dir_ok += r["direction"] == rec.direction.value
            merch_ok += (r["merchant"] or "").strip().lower() == (rec.merchant or "").strip().lower()
            cat_ok += r["category"] == rec.category.value
            if r["category"] != rec.category.value:
                confusion[(r["category"], rec.category.value)] += 1

    n_tx = tp + fn
    print(f"Split: {args.split}, {len(rows)} messages ({n_tx} transactions). Small sample: 1 error ~ {100 / max(len(rows), 1):.1f} points.")
    print("Amount accuracy     ", pct(amount_ok, both_tx))
    print("Direction accuracy  ", pct(dir_ok, both_tx))
    print("Merchant accuracy   ", pct(merch_ok, both_tx))
    print("Category accuracy   ", pct(cat_ok, both_tx))
    print("Transaction precision", pct(tp, tp + fp))
    print("Transaction recall   ", pct(tp, n_tx))
    print("Rules coverage      ", pct(rules, n_tx))
    print("needs_review rate   ", pct(flagged, len(rows)))
    print(f"LLM calls {llm.usage['calls']}, tokens {llm.usage['tokens']}"
          f" (per 100 messages: {100 * llm.usage['calls'] / max(len(rows), 1):.0f} calls)")
    if confusion:
        print("\nCategory confusion (true -> predicted: count)")
        for (t, p), c in confusion.most_common():
            print(f"  {t} -> {p}: {c}")


if __name__ == "__main__":
    main()
