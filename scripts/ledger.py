#!/usr/bin/env python3
"""Adaptation ledger (JSON Lines) with full history.
Path: $COUNTERTURN_LEDGER, else <skill folder>/../counterturn-data/ledger.jsonl (survives skill upgrades)."""
import argparse, datetime as dt, json, os, pathlib, sys

DEFAULT = pathlib.Path(__file__).resolve().parents[2] / "counterturn-data" / "ledger.jsonl"
PATH = pathlib.Path(os.environ.get("COUNTERTURN_LEDGER") or DEFAULT)

def load():
    if not PATH.exists():
        sys.exit(f"LEDGER MISSING: {PATH}\nFirst install: run `init`. Otherwise restore it; do not assume zero history.")
    rows = []
    for n, line in enumerate(PATH.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            r = json.loads(line)
            r["history"], r["id"], r["status"], r["phenomenon"]
            rows.append(r)
        except (ValueError, KeyError, TypeError):
            sys.exit(f"LEDGER CORRUPT: {PATH} line {n}. Nothing was changed. Repair or restore it, and tell the owner.")
    return rows

def save(rows):
    PATH.parent.mkdir(parents=True, exist_ok=True)
    if PATH.exists():
        PATH.with_suffix(".bak").write_bytes(PATH.read_bytes())
    tmp = PATH.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    tmp.replace(PATH)

def show(r, full=False):
    last = r["history"][-1]
    print(f"#{r['id']} [{r['status']}] {last['date']} | {r['phenomenon']} | cause: {last['cause']} | fix: {last['fix']} | surfaces: {last['surfaces']} | failed fixes: {failed(r)}")
    if full:
        for h in r["history"]:
            print("   ", json.dumps(h, ensure_ascii=False))

def failed(r):
    return sum(h["event"] == "regressed" for h in r["history"])

def event(kind, **kw):
    return dict(event=kind, date=dt.date.today().isoformat(), **kw)

def main():
    p = argparse.ArgumentParser()
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("init")
    s.add_parser("brief")
    a = s.add_parser("add")
    for f in ("phenomenon", "cause", "fix", "surfaces"):
        a.add_argument("--" + f, required=True)
    v = s.add_parser("verify"); v.add_argument("id", type=int); v.add_argument("--proof", required=True)
    g = s.add_parser("regress"); g.add_argument("id", type=int); g.add_argument("--proof", required=True)
    f_ = s.add_parser("refix"); f_.add_argument("id", type=int)
    for f in ("cause", "fix", "surfaces"):
        f_.add_argument("--" + f, required=True)
    f_.add_argument("--strategy", help="required after 3 failed fixes: what is different now")
    s.add_parser("show").add_argument("id", type=int)
    s.add_parser("search").add_argument("words", nargs="+")
    args = p.parse_args()

    if args.cmd == "init":
        if PATH.exists():
            sys.exit(f"already exists: {PATH}")
        save([]); print(f"created {PATH}"); return
    rows = load()

    if args.cmd == "add":
        if any(x["phenomenon"].casefold() == args.phenomenon.casefold() for x in rows):
            sys.exit("phenomenon already recorded: use `regress <id>` then `refix <id>`")
        r = dict(id=max((x["id"] for x in rows), default=0) + 1, phenomenon=args.phenomenon, status="applied",
                 history=[event("applied", cause=args.cause, fix=args.fix, surfaces=args.surfaces)])
        save(rows + [r]); show(r)
    elif args.cmd == "search":
        for r in rows:
            text = json.dumps(r, ensure_ascii=False).casefold()
            if any(w.casefold() in text for w in args.words):
                show(r)
    elif args.cmd == "brief":
        for r in rows:
            if r["status"] != "verified":
                show(r)
                age = (dt.date.today() - dt.date.fromisoformat(r["history"][-1]["date"])).days
                if age > 7:
                    print(f"   OVERDUE ({age} days): report to owner")
        print(f"total={len(rows)} verified={sum(r['status'] == 'verified' for r in rows)} ledger={PATH}")
    else:
        r = next((x for x in rows if x["id"] == args.id), None)
        if not r:
            sys.exit(f"no entry #{args.id}")
        if args.cmd == "show":
            show(r, full=True); return
        last = r["history"][-1]
        keep = {k: last[k] for k in ("cause", "fix", "surfaces")}
        if args.cmd == "verify":
            if r["status"] != "applied":
                sys.exit("only an applied fix can be verified; after a regression run `refix` first")
            r["status"] = "verified"
            r["history"].append(event("verified", proof=args.proof, **keep))
        elif args.cmd == "regress":
            if r["status"] == "regressed":
                sys.exit("already regressed: apply a new fix with `refix`")
            r["status"] = "regressed"
            r["history"].append(event("regressed", proof=args.proof, **keep))
        else:
            n = failed(r)
            if r["status"] != "regressed":
                sys.exit("`refix` follows `regress`")
            if n >= 5:
                sys.exit("STOP: 5 failed fixes. Report to the owner.")
            if n >= 3 and not args.strategy:
                sys.exit("STOP: 3 failed fixes. Change strategy and state it with --strategy.")
            if args.fix.strip().casefold() in {h["fix"].strip().casefold() for h in r["history"]}:
                sys.exit("this fix was already tried")
            r["status"] = "applied"
            r["history"].append(event("applied", cause=args.cause, fix=args.fix, surfaces=args.surfaces,
                                      strategy=args.strategy or ""))
        save(rows); show(r)

if __name__ == "__main__":
    main()
