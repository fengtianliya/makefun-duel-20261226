# High Noon on the High Pile

A single strand of yarn is all that stands between a robot vacuum and its worst nightmare. An original AI-assisted miniature western, staged at bristle height.

The indexed artwork in `art.png` is the starting point. The offline Python 3 renderer decodes the filtered scanlines, softens the window light and the foreground rug, adds reflections to the four eyes, and lights the taut yarn and its shadow. It uses a fixed seed for the grain and keeps the original palette in the 1024 × 1024 PNG. It runs with the standard library alone.

```sh
MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py
```

Output is one `entry.png`, by default in `/output`.

[![make.fun](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![rank](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/fengtianliya/makefun-duel-20261226/rank.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/leaderboard)
[![reward](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/fengtianliya/makefun-duel-20261226/reward.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
