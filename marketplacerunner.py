#!/usr/bin/env python3
"""MARKETPLACE RUNNER - one product, every marketplace, each venue's
own rules.

You have one thing to sell and three places to sell it. Every venue has
its own rules: how long a title may be, whether links may ride in the
post body, how many hashtags are too many, whether the price must show.
Post the same text everywhere and one venue will mangle it, hide it, or
refuse it.

The Runner takes one product and a sheet of venue rules, and plans the
run before anything goes up: for each venue it checks the title, the
body, the hashtags, the price and the pace, and says CLEAR or STOP with
the reasons in plain words. It plans and it records; it does not post.
Posting is a human act, done at a human pace, after the plan says CLEAR.

The pace rule: the same product never lands on two venues on the same
day unless you say so - venues are spaced by the gap you set, so the
run looks like a person, not a machine.

Usage:
  python3 marketplacerunner.py ITEM.json VENUES.json [--log RUNLOG.jsonl]

ITEM.json:
  {"title": "...", "price": 25.00, "body": "...", "hashtags": 3,
   "has_link_in_body": false, "start_date": "2026-01-05"}
VENUES.json:
  {"Venue A": {"max_title_chars": 80, "max_hashtags": 5,
               "links_in_body": true, "price_required": true},
   ...}
A venue rule left out means that venue does not restrict it.

Exit codes: 0 = every venue CLEAR, 1 = at least one STOP,
2 = NOT-RUN (nothing could be read).
Pure standard library. No network. It never posts anything.
"""

import json
import sys
from datetime import date, timedelta


def plan(item, venues, gap_days):
    rows = []
    day = date.fromisoformat(item.get("start_date", date.today().isoformat()))
    for name, rules in venues.items():
        reasons = []
        title = item.get("title", "")
        cap = rules.get("max_title_chars")
        if cap is not None and len(title) > cap:
            reasons.append("title is %d characters - this venue caps at %d"
                           % (len(title), cap))
        cap = rules.get("max_hashtags")
        if cap is not None and item.get("hashtags", 0) > cap:
            reasons.append("%d hashtags - this venue caps at %d"
                           % (item["hashtags"], cap))
        if item.get("has_link_in_body") and rules.get("links_in_body") is False:
            reasons.append("a link rides in the body - this venue keeps "
                           "links out of the body (move it to a comment)")
        if rules.get("price_required") and not item.get("price"):
            reasons.append("this venue requires a price and the item has none")
        rows.append((name, day.isoformat(), reasons))
        day += timedelta(days=gap_days)
    return rows


def main(argv):
    args = list(argv[1:])
    log_path = None
    if "--log" in args:
        i = args.index("--log")
        log_path = args[i + 1]
        del args[i:i + 2]
    if len(args) != 2:
        print("usage: marketplacerunner.py ITEM.json VENUES.json "
              "[--log RUNLOG.jsonl]")
        return 2
    try:
        item = json.load(open(args[0]))
        venues = json.load(open(args[1]))
    except Exception as exc:
        print("MARKETPLACE RUNNER - one product, every venue's rules")
        print("NOT-RUN: could not read the run sheet (%s)" % exc)
        print("RESULT: NOT-RUN - a checker measuring nothing proves nothing")
        return 2
    if not venues or not item.get("title"):
        print("MARKETPLACE RUNNER - one product, every venue's rules")
        print("NOT-RUN: no venues on the sheet, or the item has no title")
        print("RESULT: NOT-RUN - a checker measuring nothing proves nothing")
        return 2
    gap = int(item.get("pace_gap_days", 1))
    print("MARKETPLACE RUNNER - one product, every venue's rules")
    print("item: %s" % item["title"])
    rows = plan(item, venues, gap)
    stops = 0
    records = []
    for name, day, reasons in rows:
        if reasons:
            stops += 1
            print("%-14s %s  STOP" % (name, day))
            for r in reasons:
                print("%-14s %s   - %s" % ("", "", r))
            records.append({"venue": name, "date": day, "verdict": "STOP",
                            "reasons": reasons})
        else:
            print("%-14s %s  CLEAR" % (name, day))
            records.append({"venue": name, "date": day, "verdict": "CLEAR",
                            "reasons": []})
    if log_path:
        with open(log_path, "a") as f:
            for rec in records:
                rec["item"] = item["title"]
                f.write(json.dumps(rec, separators=(",", ":")) + "\n")
        print("run sheet recorded to %s (planning record only - "
              "nothing was posted)" % log_path)
    if stops:
        print("RESULT: %d venue(s) STOP - fix the reasons before the run"
              % stops)
        return 1
    print("RESULT: CLEAR at every venue - the run may go, at the "
          "planned pace")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
