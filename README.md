# MARKETPLACE RUNNER — one product, every venue, each venue's rules

*Technical name: Multi-channel listing syndication with per-marketplace compliance rules.*

![Marketplace Runner](marketplace-runner.png)


Part of **The Jacket** (David Morales, 2026).

**The family — one system, every piece on its own page:**

- [The Jacket](https://github.com/figuredave/the-jacket-muse) — the whole system these pieces came from
- [Grid Judge](https://github.com/figuredave/grid-judge) — see the exact thumbnail tile phones serve, pass or fail, before you post
- [Never-Twice Bank](https://github.com/figuredave/never-twice-bank) — a content bank that refuses duplicates by record — nothing the same twice
- [Proof Pack Builder](https://github.com/figuredave/proof-pack-builder) — packs the screenshot proof behind a claim, stamped with address and time
- [Profile Doctor](https://github.com/figuredave/profile-doctor) — reads a public profile with cold eyes and flags what a stranger cannot find
- [Receipt Checker](https://github.com/figuredave/receipt-checker) — checks a listing's claims against the source record before money moves
- [Town Crier](https://github.com/figuredave/town-crier) — one announcement fitted to every platform, scheduled like a person, not a machine
- [Listing Coldscan](https://github.com/figuredave/listing-coldscan) — the cold eye for sale listings — the gaps a stranger bounces off
- [Served-Page Checker](https://github.com/figuredave/served-page-checker) — reads the page the public is actually served, never the settings copy
- [Handover Diary](https://github.com/figuredave/handover-diary) — the never-trimmed honest record a replacement inherits

## The law it comes from

Every venue has its own rules, and the same text is not the same post
in two places.

One venue caps a title at 140 characters; another at 30. One lets links
ride in the body; another buries posts that do. Paste the same listing
everywhere and it does not land the same anywhere — it lands mangled,
hidden, or refused, one venue at a time. The Runner's law: plan the run
against each venue's rules BEFORE anything goes up, and space the
venues out like a person would, because a run that lands everywhere in
one minute looks like a machine, and venues treat it like one.

## What it does

You give it one product and a sheet of venue rules. For each venue it
checks:

- the **title** against that venue's character cap,
- the **hashtags** against that venue's cap,
- **links in the body** against that venue's rule,
- the **price**, where that venue requires one,

and it lays the venues out on dates spaced by the pace gap you set.
Each venue comes back **CLEAR** or **STOP**, with every reason in plain
words. With `--log` it records the plan, venue by venue — a planning
record, honest about the fact that nothing has been posted yet.

## How to run it

You need Python 3. Nothing to install.

```sh
python3 marketplacerunner.py ITEM.json VENUES.json [--log RUNLOG.jsonl]
```

The item file holds the product (title, price, hashtags, whether a link
rides in the body, a start date, a pace gap). The venues file holds
each venue's rules; a rule left out means that venue does not restrict
it. Samples ship in this folder. Example output:

```
Venue B        2026-01-07  STOP
                  - 4 hashtags - this venue caps at 3
```

Exit codes: `0` = CLEAR at every venue, `1` = at least one STOP,
`2` = NOT-RUN.

## What it does NOT do

- **It does not post.** No accounts, no uploads, no network. It plans
  and records; posting is a human act done at the planned pace.
- **It does not write your listing.** It checks the one you wrote
  against the rules you gave it. Venue rules change — keep the sheet
  honest.
- **It does not bend a rule it finds.** A STOP stays a STOP until the
  item or the rule sheet changes.

## Where it sits in the Jacket

The Runner family carries finished work out to the world. Marketplace
Runner is the seller's version: the Gatekeeper's discipline — verify
first, know the venue, respect the pace, record everything — pointed
at a price tag.
