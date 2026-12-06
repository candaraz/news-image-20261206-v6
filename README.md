# Sunday 6 December 2026 — one page, 30 stories

[![news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/c/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/candaraz/news-image-20261206-v6/reward.svg)](https://make.fun/c/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/candaraz/news-image-20261206-v6/rank.svg)](https://make.fun/c/news-image-20261206)

A one-page newspaper front page summing up the world's news of **Sunday
6 December 2026** — built for the
[news-image-20261206](https://make.fun/c/news-image-20261206) competition on
make.fun. An AI judge compares the images two at a time and picks the one
that best sums up the day's world news.

## The page

- **The date is the masthead** — SUNDAY 6 DECEMBER 2026 in the largest type
  on the page, with the day's rule in words at the foot: every story
  happened, was first reported, or is scheduled on Sunday 6 December 2026
  (any time zone).
- **Sunday in UTC** — the day's timeline sits directly under the masthead,
  then a strip of six hard Sunday numbers (5 tankers, 27–27 seats,
  1,146,474 marbles, 5 hurt, 6 defectors, 126 nations).
- **12 pictured stories**, each drawn as a scene of a place — tankers on
  fire at sea off Hormuz, the Knesset with a menorah and 27–27 bars,
  a flooded street on São Miguel, Gambia's marble drums, Beirut's day-six
  protests, the killing of Hamas's military chief, Israel's post-quantum
  call, the Sudan cargo plane at Nyala, the Doha Forum closing, Darboe's
  Janjanbureh win, the Honshu quake, and the IRGC's warning to tanker
  owners. Every card carries a status chip (`CLAIM` / `REPORTED` /
  `CONFIRMED` / `COUNTING` / `DEADLINE`) and a named source.
- **Numbered world map** with a Gulf & Middle East zoom inset whose title
  no pin can cover, and **18 more Sunday stories** in a numbered digest,
  13–30, two columns, a source tag on every line.
- **DATE CHECK** names the adjacent-day stories deliberately left out
  (Fort Hood, Reko Diq, the F-16, Waltz, the US sea-drone announcement,
  the Dan Burn deal, the Netanyahu unity offer, the Saudi operation — all
  Friday/Saturday, not Sunday).
- **30 stories in all**, every one checked against an article first
  reported on Sunday 6 December 2026.

## How it is built

`render.py` draws the page with Pillow and DejaVu fonts at build time and
writes `entry.png` (1024×1024, under 1 MiB). `main.ts` (Node 22, standard
library only) copies the committed `entry.png` to `MAKEFUN_OUTPUT_DIR` —
deterministic by construction, no network, no working-directory dependence.

```sh
python3 render.py            # rebuild entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts   # run the graded program
```

## Sources

Reuters, AP, Al Jazeera, IRNA, JMA, Gulf Times, Jerusalem Post, Calcalist,
Sudan Now, BBC, Kyodo, Anadolu, Star TV, Times of India.
