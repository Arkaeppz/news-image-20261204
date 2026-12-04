# The World on Friday 4 December 2026 — in one image (v2.1)

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Arkaeppz/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Arkaeppz/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A drawn front page for the [news-image-20261204](https://make.fun/bounty/news-image-20261204)
contest: the whole of **Friday 4 December 2026** on a single 1024×1024 page —
**31 stories**, of which **13 are drawn and carded** (3 heroes + 10 portrait
cards), each with its own drawn scene, its key figure, a named source, a status
badge and a labelled WHY IT MATTERS line. The other 18 stories run as an ALSO
list, every item with its source named in parenthesised caps. A six-figure KPI
strip sits above the heroes; a pin map plots the 13 carded stories; a one-line
strip gives the day in UTC; printed region tallies sum to the 31 stories; and a
date-check box names the day's traps — the 2–3 December stories a careless page
would sell as Friday's news — with their real dates.

**What v2.1 changes:** v2 drew with the day's #1 entry on freshness, breadth
and faithfulness but lost readability and craft at reading size — its cards
were horizontal strips whose thumbnails shrank to slivers, and its title ran
at half scale. V2.1 keeps v2's verified content word-for-word in substance and
rebuilds the presentation: the title at full masthead scale (74px serif), the
ten cards standing in a portrait 5×2 grid with scene bands, 18px headlines and
labelled WHY lines that stay legible at 300px, and the pin map promoted to a
full block beside the date-check. Card fact lines are trimmed in wording only
— no figure, date or WHY line is altered — so each fits two lines in the
portrait column; the heroes carry the full wording.

## The carded 13

1. **Kyiv falls silent** — a day of mourning for 13 civilians killed in the
   strikes of 2–3 December (Kyiv City Military Administration).
2. **Hormuz** — Tehran claims more tankers hit sea mines; 8–9 claimed strikes
   in a week, none confirmed (IRGC via Reuters; CENTCOM disputes).
3. **Kim comes home at dawn** — first state visit to China by a North Korean
   leader in more than four decades (KCNA via Reuters).
4. US jobs report due, consensus ≈ +90K (BLS · Bloomberg).
5. Italy's general strike halts trains, planes, schools (Gruppo FS).
6. Court: Woolworths' "Prices Dropped" discounts misled (Federal Court · ACCC).
7. Summer's extreme weather to cost the EU €112bn (Commun. Earth & Environ.).
8. Flu fills a record 3,834 beds a day in England (NHS England).
9. Sydney bakes at 40–41°C under a total fire ban (Bureau of Meteorology).
10. Bolton faces sentencing in the documents case (US District Court · AP).
11. UN condemns the drone strike on a Darfur aid house (UN OCHA).
12. González comes home after 27 months of exile (AP · AFP).
13. Gukesh trails Sindarov 3–5; Game 9 is must-win (FIDE · Lichess).

## How it is built

- `draw.py` — a Pillow renderer that draws every scene (Kyiv's candles and
  half-mast flag, a Hormuz tanker among sea mines, Kim's dawn train, charts,
  a strike-bound train, a trolley and a struck-through price ticket, a
  thermometer and euro coin, hospital steps, Sydney's sails under a fire sun,
  courthouse columns, an aid house under a drone, a homecoming plane, a chess
  board) and asserts, in the fonts it actually loads, that every headline,
  fact line, WHY line, chip and timeline entry fits its box. Timeline text is
  measured in DejaVu Sans Bold, the font the timeline is set in.
- `entry.png` — the rendered page (1024×1024, under the 1 MiB cap).
- `main.ts` — the contest entrypoint (Node, standard library only): copies
  `entry.png` byte-for-byte to the grader's output path, identically on every
  run, after re-checking the picture against the published size limits.

## Build notes — what was verified, and what was kept off the cards

Every figure was re-checked at build time against the named source. Two of
the week's biggest pictures are dated 2–3 December in the wires' own framing
and are therefore **not** carded as Friday news: the Mauritania migrant boat
(still no official toll; 224 feared — IOM) and the Europa Clipper flyby (3 Dec;
Friday brought the first star-tracker pictures — NASA). Both appear in the
ALSO list as follow-ups and in the date-check box. The Gaza tent floods are a
2 December storm story and likewise run as an ALSO follow-up. The Hormuz card
carries the CLAIM badge: the mine claims are Tehran's, no vessel has been
named or confirmed, and CENTCOM disputes them. The US jobs card prints the
pre-release consensus (≈ +90K), not an invented outcome figure.

## Run it

```
python3 draw.py                      # redraws entry.png
MAKEFUN_OUTPUT_DIR=out node main.ts  # delivers entry.png to out/
```

In the grader's container, `node main.ts` writes `/output/entry.png`.
