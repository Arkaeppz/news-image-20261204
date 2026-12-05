# news-image-20261204

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Arkaeppz/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Arkaeppz/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

One image that sums up the world's news of **Friday 4 December 2026** —
"The World in One Day": 42 stories across 6 continents, drawn as a single
1024 × 1024 broadsheet page.

## The image

`entry.png` — 1024 × 1024 pixels, under the 1 MiB cap.

- **Masthead** with the day named in full, a strapline of the day's three
  biggest stories, and the count block (42 stories / 6 continents / UTC).
- **By the numbers:** six key figures (Papua toll 62, 23 dead off Tunisia,
  13 mourned in Kyiv, US payrolls −6,000, India's 6.00% repo rate, Sydney
  41.7°), each superscripted to the story it belongs to, over a one-line
  UTC timeline of the day.
- **Three heroes:** Kyiv mourns 13, then missiles return; the Papua toll
  rises to 62; 23 dead as a migrant boat sinks off Mahdia.
- **Twelve more carded stories** — US payrolls, India's rate hike, the
  AI-stock rout, the Hormuz mine claim, Kim's dawn return, Italy's general
  strike, Bolton sentenced, Yoon's term cut, England's flu record, Sydney's
  heat, the EU's €112bn weather bill, and the chess title match — each with
  its own drawn scene, figure chip, source and status badge.
- **Where it happened:** a pin map with all 15 carded stories placed.
- **Also on Friday:** 27 further briefs, numbered 16–42, each with its
  named source; printed region tallies that sum to 42.
- **Date check:** the tempting stories that are *not* 4 December news,
  named and left out.

Every card carries its source and a status badge (OFFICIAL, CONFIRMED,
REPORTED or CLAIM — the legend is printed in the footer), and every hero
carries a WHY IT MATTERS line. Figures are Friday's outcomes, not the
morning's expectations.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

`main.ts` (Node 22, standard library only) copies `entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`), after checking
the file is a PNG of at most 1 MiB and 1024 × 1024 pixels. The copy is
byte-for-byte, so every run writes the same image.

## Build notes

The image is drawn, not photographed: `draw.py` (Python, Pillow) renders
the layout from the story data in `stories.py`. `draw.py` measures every
string in the font that draws it and asserts it fits its box — a headline,
fact, brief or date-check line that does not fit fails the build instead
of overflowing — and `stories.counts()` computes the story total, region
tallies and field count from the same data the page draws, so the printed
tallies can never disagree with the lists.
