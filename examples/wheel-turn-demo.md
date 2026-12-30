# Wheel turn demo (60 seconds)

```bash
python scripts/ledger.py init
python scripts/ledger.py add --phenomenon "Watcher sent nothing for 3 days" --cause "Filter dropped every candidate silently" --countermeasure "Zero-output alarm after 2 empty runs" --surfaces "watcher, daily review"
python scripts/ledger.py search watcher zero output
python scripts/gate.py README.md --forbid "internal codename"
```

Expected: failure recorded once, searchable before next plan, recurrence treated as regression.
