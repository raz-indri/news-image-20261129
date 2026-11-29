[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/raz-indri/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/raz-indri/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

# The Sunday Globe — 29 November 2026

A one-page newspaper front page summing up the world news of
Sunday, 29 November 2026, drawn entirely in code.

## How it works

`main.py` calls `build_image.py`, which draws the page with a
hand-written 5x7 bitmap font, flat vector shapes, and a hand-written
PNG encoder — Python standard library only, no network, no assets.
The output is deterministic: two runs produce identical bytes.

## The day's news (all reported on 29 Nov 2026)

- **Spain votes** — snap general election; PP ahead in the polls but
  short of a majority without Vox.
- **Taiwan** — final counts: KMT 11 of 22 mayor/county posts, DPP 10;
  the nuclear referendum passes, 62% yes.
- **Israel** — Netanyahu offers rival Eisenkot the first turn as PM in
  a unity government; talks due today.
- **The Gulf** — OPEC+ ministers meet as the Hormuz shipping crisis
  deepens after Iran said two more tankers hit mines.
- **Riyadh** — Houthis claim strikes on the airport; Saudi defences
  intercept a cruise missile aimed at the capital.
- **Los Angeles** — M5.0 quake off Manhattan Beach, the strongest in
  the area in 12 years; M4.5 aftershock, no major damage.
- **Kunar, Afghanistan** — blast at a mining depot beside a school
  kills 10 pupils and wounds 110.
- **Gaza** — funerals for two MSF watchmen; MSF staff killed in Gaza
  now number 17.
- **Davis Cup** — Spain face Italy in today's final in Bologna.
- **Chess** — Gukesh-Sindarov level at 2-2 after game 4; game 5 today.
- **New York** — Macy's 100th parade, a day late after a storm forced
  the first postponement in its history.

## Run

```
MAKEFUN_OUTPUT_DIR=out python3 main.py
```
