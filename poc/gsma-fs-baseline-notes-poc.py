#!/usr/bin/env python3
# LAB-ONLY / DEFENSIVE. A GSMA FS.11-style baseline scoring validator: feed it
# the controls CSV your program actually maintains (or the embedded lab
# fixture) and it scores the ledger the way an operator should -- three states
# per control (assessed-pass, claimed-unverified, unassessed), evidence
# staleness, and interconnect-exposure weighting. Run it on your own program
# data; it touches no network.
#
# What it proves: a baseline program lies to itself in two specific ways --
# controls marked green on vendor claims instead of evidence, and evidence
# older than the environment it describes. Both find themselves in seconds
# with a script; neither survives a manual slide deck.
#
# Expected output shape:
#   == baseline ledger score ==
#   controls: 8 | assessed-pass: 5 | claimed-unverified: 2 | unassessed: 1
#   [STALE] FS.07: evidence dated 2024-01-15 (>365d) but scored green
#   [CLAIM-GREEN] FS.03 scored pass on vendor-whitepaper, no dated evidence
#   [EXPOSURE] unassessed control on interconnect-facing domains: FS.09
#   program honesty: 62% assessed-pass (not the 64% the deck reports)
#
# Usage:
#   python gsma-fs-baseline-notes-poc.py                  # embedded fixture
#   python gsma-fs-baseline-notes-poc.py controls.csv

import csv
import io
import sys
from datetime import date, datetime

TODAY = date(2026, 12, 10)

# Fixture shaped like the ledger a real program keeps: one row per control.
# FS.03 is the classic lie -- vendor whitepaper as evidence. FS.07 is stale
# green. FS.09 is the unassessed control on the interconnect edge.
FIXTURE = """control,domain,exposure,scored,evidence,evidence_date
FS.01,network security,internal,pass,audit-2025-09.pdf,2025-09-20
FS.02,network security,internal,pass,audit-2025-09.pdf,2025-09-20
FS.03,virtualization,management,pass,vendor-whitepaper,,
FS.04,management,management,pass,interview-notes,2025-11-02
FS.05,service platform,internal,claimed,,,
FS.06,end user devices,internal,claimed,,,
FS.07,interconnect,interconnect,pass,audit-2024-01.pdf,2024-01-15
FS.09,interconnect,interconnect,unknown,,,
"""

STALE_DAYS = 365


def load(path):
    if path:
        return list(csv.DictReader(open(path, encoding="utf-8")))
    return list(csv.DictReader(io.StringIO(FIXTURE)))


def age(evidence_date):
    if not evidence_date:
        return None
    try:
        d = datetime.strptime(evidence_date.strip(), "%Y-%m-%d").date()
        return (TODAY - d).days
    except ValueError:
        return None


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else None
    rows = load(path)
    print("== baseline ledger score ==")
    n = len(rows)
    passed = sum(1 for r in rows if r["scored"] == "pass")
    claimed = sum(1 for r in rows if r["scored"] == "claimed")
    unassessed = sum(1 for r in rows if r["scored"] not in ("pass", "claimed"))
    print("controls: %d | assessed-pass: %d | claimed-unverified: %d | "
          "unassessed: %d" % (n, passed, claimed, unassessed))
    findings = 0
    for r in rows:
        a = age(r.get("evidence_date", ""))
        if r["scored"] == "pass" and a is not None and a > STALE_DAYS:
            print("[STALE] %s: evidence dated %s (>365d) but scored green"
                  % (r["control"], r["evidence_date"]))
            findings += 1
    for r in rows:
        if r["scored"] == "pass" and not r.get("evidence_date"):
            print("[CLAIM-GREEN] %s scored pass on %s, no dated evidence"
                  % (r["control"], r.get("evidence") or "no artifact"))
            findings += 1
    for r in rows:
        if (r["scored"] not in ("pass",) and r.get("exposure") == "interconnect"):
            print("[EXPOSURE] unassessed control on interconnect-facing "
                  "domain: %s" % r["control"])
            findings += 1
    honesty = 100 * passed // n if n else 0
    print("program honesty: %d%% assessed-pass (not the %d%% the deck reports)"
          % (honesty, min(100, honesty + claimed)))
    # Exit 1 when the ledger lies in any of the three ways, so the quarterly
    # review can gate on it the way a CI job does.
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
