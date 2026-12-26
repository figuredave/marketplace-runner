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
        title_cap = rules.get("max_title_chars")
        if title_cap is not None and len(title) > title_cap:
            reasons.append(
                "title is %d characters - this venue caps at %d"
                % (len(title), title_cap))
        hashtag_cap = rules.get("max_hashtags")
        if hashtag_cap is not None and item.get("hashtags", 0) > hashtag_cap:
            reasons.append(
                "%d hashtags - this venue caps at %d"
                % (item["hashtags"], hashtag_cap))
        if item.get("has_link_in_body") and rules.get("links_in_body") is False:
            reasons.append(
                "a link rides in the body - this venue keeps links "
                "out of the body (move it to a comment)")
        if rules.get("price_required") and not item.get("price"):
            reasons.append("this venue requires a price and the item has none")
        rows.append((name, day.isoformat(), reasons))
        day += timedelta(days=gap_days)
    return rows


def not_run(reason):
    """The NOT-RUN report: header, the reason, the RESULT line.
    Returns the NOT-RUN exit code."""
    print("MARKETPLACE RUNNER - one product, every venue's rules")
    print("NOT-RUN: %s" % reason)
    print("RESULT: NOT-RUN - a checker measuring nothing proves nothing")
    return 2


def sheet_problem(item, venues):
    """Name the first thing wrong with the run sheet, or None.
    The sheet is user-supplied input: a bad value must read as a
    named problem, never as a crash or a silently wrong plan."""
    if not isinstance(item, dict) or not isinstance(venues, dict):
        return "the item and the venues must each be a JSON object"
    title = item.get("title")
    if title is not None and not isinstance(title, str):
        return "the item's title is not text"
    hashtags = item.get("hashtags")
    if hashtags is not None and not isinstance(hashtags, (int, float)):
        return "the item's hashtags count %r is not a number" % (hashtags,)
    for name, rules in venues.items():
        if not isinstance(rules, dict):
            return "venue %r has rules that are not an object" % name
        cap = rules.get("max_title_chars")
        if cap is not None and not isinstance(cap, (int, float)):
            return ("venue %r has a max_title_chars of %r - caps are "
                    "numbers" % (name, cap))
        cap = rules.get("max_hashtags")
        if cap is not None and not isinstance(cap, (int, float)):
            return ("venue %r has a max_hashtags of %r - caps are "
                    "numbers" % (name, cap))
    return None


def gap_problem(raw_gap):
    """(gap_days, problem): the pace gap as a whole number of days,
    or the reason it cannot be read as one."""
    if isinstance(raw_gap, float) and not raw_gap.is_integer():
        return None, ("pace_gap_days %r is not a whole number of days"
                      % (raw_gap,))
    try:
        gap = int(raw_gap)
    except (TypeError, ValueError):
        return None, ("pace_gap_days %r is not a whole number of days"
                      % (raw_gap,))
    if gap < 0:
        return None, ("pace_gap_days is negative - a run does not "
                      "travel backwards in time")
    return gap, None


USAGE = ("usage: marketplacerunner.py ITEM.json VENUES.json "
         "[--log RUNLOG.jsonl]")


def take_log_path(args):
    """Remove --log and its path from args and return the path - None
    when the flag is absent; ValueError when it has no value."""
    if "--log" not in args:
        return None
    i = args.index("--log")
    if i + 1 >= len(args):
        raise ValueError("--log needs a path")
    path = args[i + 1]
    del args[i:i + 2]
    return path


def record_run_log(log_path, records, title):
    """Append the run's records to the log; return the error when the
    log cannot be written, else None."""
    try:
        with open(log_path, "a") as f:
            for rec in records:
                rec["item"] = title
                f.write(json.dumps(rec, separators=(",", ":")) + "\n")
    except OSError as exc:
        return exc
    return None


def main(argv):
    args = list(argv[1:])
    try:
        log_path = take_log_path(args)
    except ValueError as exc:
        print(exc)
        print(USAGE)
        return 2
    if len(args) != 2:
        print(USAGE)
        return 2
    try:
        item = json.load(open(args[0]))
        venues = json.load(open(args[1]))
    except Exception as exc:
        return not_run("could not read the run sheet (%s)" % exc)
    problem = sheet_problem(item, venues)
    if problem:
        return not_run(problem)
    if not venues or not item.get("title"):
        return not_run("no venues on the sheet, or the item has no title")
    gap, problem = gap_problem(item.get("pace_gap_days", 1))
    if problem:
        return not_run(problem)
    print("MARKETPLACE RUNNER - one product, every venue's rules")
    print("item: %s" % item["title"])
    try:
        rows = plan(item, venues, gap)
    except (TypeError, ValueError):
        return not_run("the item's start_date %r is not a YYYY-MM-DD "
                       "date" % (item.get("start_date"),))
    stops = 0
    records = []
    for name, day, reasons in rows:
        if reasons:
            stops += 1
            print("%-14s %s  STOP" % (name, day))
            for reason in reasons:
                print("%-14s %s   - %s" % ("", "", reason))
        else:
            print("%-14s %s  CLEAR" % (name, day))
        records.append({
            "venue": name, "date": day,
            "verdict": "STOP" if reasons else "CLEAR",
            "reasons": reasons})
    if log_path:
        log_error = record_run_log(log_path, records, item["title"])
        if log_error is not None:
            print("could not record the run sheet to %s (%s)"
                  % (log_path, log_error))
            return 2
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
