"""Emit one original indexed illustration as a self-contained PNG, offline."""
import os
from functools import lru_cache
from pathlib import Path
from random import Random
from struct import pack, unpack_from
from zlib import crc32, decompress, compress


def chunk(kind, data):
    return pack(">I", len(data)) + kind + data + pack(">I", crc32(kind + data))


def scanlines(data):
    """Undo the Sub and Paeth filters used by the indexed master."""
    above = bytes(1024)
    for start in range(0, len(data), 1025):
        mode = data[start]
        if mode not in (1, 4):
            raise ValueError("Unexpected filter in art.png")
        row = bytearray(data[start + 1:start + 1025])
        left = corner = 0
        for x, up in enumerate(above):
            predictor = left
            if mode == 4:
                a, b = up - corner, left - corner
                da, db, dc = abs(a), abs(b), abs(a + b)
                if da > min(db, dc):
                    predictor = up if db <= dc else corner
            row[x] = left = (row[x] + predictor) & 255
            corner = up
        yield row
        above = row


def nearest(colors, r, g, b):
    return min(range(len(colors)), key=lambda i: (
        2 * (colors[i][0] - r)**2 + 3 * (colors[i][1] - g)**2
        + (colors[i][2] - b)**2))


def stage(rows, colors):
    # Flag the window and the foreground rug, leaving the duel in sunlight.
    # A little seeded grain breaks up contours on the bright window panes.
    grain = Random(37)
    tables = {0: bytes(range(256))}
    for y, row in enumerate(rows):
        t = max(0, (365 - y) / 365, (y - 709) / 315)
        if not t:
            yield row.copy()
            continue
        shade = 26 * t * t * (3 - 2 * t)
        lit = bytearray(row)
        for x, index in enumerate(row):
            level = round(shade + min(1, shade / 3) * (grain.random() - .5) * 5)
            if level not in tables:
                # Keep amber in the highlights instead of turning the sun grey.
                fade = level / 64
                tables[level] = bytes(nearest(colors, r * (1 - .75 * fade),
                                              g * (1 - fade), b * (1 - 1.22 * fade))
                                      for r, g, b in colors)
            lit[x] = tables[level][index]
        yield lit


def taut_yarn(frame, colors):
    # The window is behind the yarn. Cast its shadow towards the viewer,
    # softest at mid-span, fading into the brush and toe contact shadows.
    @lru_cache(None)
    def tone(index, amount):
        r, g, b = colors[index]
        if amount < 0:
            light = 1 + amount / 32
            return nearest(colors, r * light, g * light, b * light)
        return nearest(colors, min(255, r + amount * 4), g + amount * 3, b)

    for x in range(316, 698):
        u = (x - 316) / 382
        lift = 4 * u * (1 - u)
        center = 655 + 12 * u
        strength = min(1, 6 * u, 9 * (1 - u))
        for y in range(int(center) - 9, int(center) + 27):
            offset = y - center
            if offset > 6:
                distance = abs(offset - 9 - 6 * lift)
                shade = max(0, 1 - distance / (5 + 5 * lift))
                change = -round(14 * strength * shade)
            else:
                # Backlight the twisted fibres along the upper edge only.
                change = round(12 * strength * max(0, 1 - abs(offset + 5) / 3))
            if change:
                frame[y][x] = tone(frame[y][x], change)


def catchlights(frame, colors):
    # Pinpoint window reflections just under the four lowered brows.
    for cx, cy, radius in [(371, 545, 3.2), (449, 528, 2.6),
                           (839, 512, 2.1), (887, 504, 2.7)]:
        for y in range(cy - 4, cy + 5):
            for x in range(cx - 4, cx + 5):
                distance = ((x - cx)**2 + (y - cy)**2)**.5
                alpha = min(1, max(0, radius + .6 - distance))
                if alpha:
                    original = colors[frame[y][x]]
                    tint = [v + (target - v) * alpha
                            for v, target in zip(original, (255, 244, 217))]
                    frame[y][x] = nearest(colors, *tint)


def render():
    # Check the indexed master before applying the lighting pass.
    source = Path(__file__).with_name("art.png").read_bytes()
    signature = b"\x89PNG\r\n\x1a\n"
    if not source.startswith(signature):
        raise ValueError("Missing PNG signature")
    parts = {}
    pos = len(signature)
    while pos < len(source):
        n, kind = unpack_from(">I4s", source, pos)
        end = pos + 8 + n
        body = source[pos+8:end]
        if crc32(kind + body) != unpack_from(">I", source, end)[0]:
            raise ValueError("Damaged chunk")
        parts.setdefault(kind, []).append(body)
        pos = end + 4
    header, = parts[b"IHDR"]
    palette, = parts[b"PLTE"]
    if unpack_from(">IIBBBBB", header) != (1024, 1024, 8, 3, 0, 0, 0):
        raise ValueError("Expected square indexed art")
    if parts.get(b"IEND") != [b""] or len(palette) % 3 or not 0 < len(palette) <= 768:
        raise ValueError("Incomplete picture")
    rows = decompress(b"".join(parts[b"IDAT"]))
    if len(rows) != 1025 * 1024:
        raise ValueError("Unexpected scanline length")
    colors = list(zip(palette[::3], palette[1::3], palette[2::3]))
    lit = list(stage(scanlines(rows), colors))
    taut_yarn(lit, colors)
    catchlights(lit, colors)
    rows = b"".join(b"\0" + row for row in lit)
    png = (signature + chunk(b"IHDR", header) + chunk(b"PLTE", palette)
           + chunk(b"IDAT", compress(rows, 9)) + chunk(b"IEND", b""))
    if len(png) > 2**20:
        raise ValueError("Picture exceeds one MiB")
    return png


if __name__ == "__main__":
    folder = Path(os.getenv("MAKEFUN_OUTPUT_DIR") or "/output")
    folder.mkdir(exist_ok=True, parents=True)
    (folder / "entry.png").write_bytes(render())
