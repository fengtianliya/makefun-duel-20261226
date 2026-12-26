# High Noon on the High Pile

A single strand of yarn is all that stands between a robot vacuum and its worst nightmare. An original AI-assisted miniature western, staged at bristle height.

The finished illustration is bundled as indexed artwork in `art.png`. The offline Python 3 program checks the chunks, decompresses the scanlines, and encodes a clean 1024 × 1024 PNG with the same palette. It does not call a model or use external packages.

```sh
MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py
```

Output is one `entry.png`, by default in `/output`.
