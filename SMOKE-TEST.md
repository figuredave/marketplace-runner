# SMOKE TEST — Marketplace Runner, real runs, 2026-12-25

Every output below is pasted from an actual run of `marketplacerunner.py` on the day it was built. Nothing is mocked. The venues in the samples are generic (Venue A/B/C) with invented rules.

## Run 1 — one venue clears, two stop with reasons (exit 1)

```
MARKETPLACE RUNNER - one product, every venue's rules
item: Hand-knitted wool scarf, deep red, 180 cm
Venue A        2026-01-05  CLEAR
Venue B        2026-01-07  STOP
                  - 4 hashtags - this venue caps at 3
                  - a link rides in the body - this venue keeps links out of the body (move it to a comment)
Venue C        2026-01-09  STOP
                  - title is 41 characters - this venue caps at 30
run sheet recorded to sample-runlog.jsonl (planning record only - nothing was posted)
RESULT: 2 venue(s) STOP - fix the reasons before the run
```

Exit code: 1

## Run 2 — the fixed item: CLEAR at every venue (exit 0)

```
MARKETPLACE RUNNER - one product, every venue's rules
item: Wool scarf, red
Venue A        2026-01-05  CLEAR
Venue B        2026-01-07  CLEAR
Venue C        2026-01-09  CLEAR
RESULT: CLEAR at every venue - the run may go, at the planned pace
```

Exit code: 0

## Run 3 — run sheet missing: NOT-RUN (exit 2)

```
MARKETPLACE RUNNER - one product, every venue's rules
NOT-RUN: could not read the run sheet ([Errno 2] No such file or directory: 'missing.json')
RESULT: NOT-RUN - a checker measuring nothing proves nothing
```

Exit code: 2

## Notes from the build

- The runner plans and records only; it never posts. The --log file from Run 1 (sample-runlog.jsonl) is kept in this folder as the planning record of that run.
- Pace: venues are spaced by the item's pace_gap_days (2 in the samples), so the same product never lands everywhere on one day.
