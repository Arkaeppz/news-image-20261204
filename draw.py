#!/usr/bin/env python3
"""draw.py — the renderer that draws entry.png: Friday 4 December 2026.

Build-time only (needs Pillow); the graded entrypoint is main.ts, which
copies the PNG this script produces. Every string drawn here is data from
the day's reporting, checked against the 4-Dec wire sweep at build time
(see the build notes in README.md for the source of each figure); the
layout engine asserts that no headline, fact line or chip overflows its
box in the fonts actually loaded below (Liberation Sans, with DejaVu Sans
only for glyphs Liberation does not carry).

Layout, top to bottom: masthead naming the day; a hero TRIPTYCH (Kyiv
mall strike / Hormuz blockade cost / Clipper's first pictures) with
status badges; a BY THE NUMBERS ribbon; two wide drawn cards, then nine
more drawn stories in a 3x3 grid; a numbered ALSO list carrying the rest
of the day beside a pin map ("WHERE IT HAPPENED", pins 1-14 match the
drawn stories); and a bottom band with the UTC timeline and the
date-check box. Story, region and field counts are computed from the
story data below and printed from those same numbers, so the masthead,
the lists and the footer cannot disagree.

Day discipline: only events that happened, or were first reported, on
Friday 4 December 2026 are drawn as that day's news. Continuing stories
are framed strictly by their 4-Dec developments; yesterday's big items
(India's quota bill, Kim's term, the Turkey quake, Estonia's border)
are named in the date-check box as NOT this day, never smuggled in.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANSB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
DEJA = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
DEJAB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

W = H = 1024
MX = 14
CW = W - 2 * MX

PAPER = (247, 243, 234)
CARD = (255, 255, 255)
BORDER = (213, 206, 193)
INK = (26, 26, 32)
MUT = (100, 97, 90)
RED = (166, 32, 28)
NAVY = (28, 52, 96)
TEAL = (14, 94, 84)
GOLD = (172, 118, 20)
PLUM = (98, 44, 94)
GREEN = (42, 100, 50)
BROWN = (128, 78, 32)
SLATE = (60, 72, 88)


def F(path, size):
    return ImageFont.truetype(path, size)


f_kick = F(SANSB, 12)
f_date = F(SANSB, 38)
f_stand = F(SANS, 13)
f_count = F(SANSB, 12)
f_kick2 = F(SANSB, 10)
f_tri = F(SANSB, 16)
f_fig = F(SANSB, 12)
f_body = F(SANS, 10)
f_why = F(SANS, 9)
f_badge = F(SANSB, 8)
f_sect = F(SANSB, 11)
f_drawn = F(SANSB, 12)
f_fact = F(SANS, 10)
f_num = F(SANSB, 15)
f_numlab = F(SANS, 8)
f_also = F(SANSB, 9)
f_also_f = F(SANS, 9)
f_map = F(SANSB, 9)
f_mapt = F(SANSB, 11)
f_pin = F(SANSB, 8)
f_tl = F(SANS, 10)
f_tlb = F(SANSB, 10)
f_boxt = F(SANSB, 11)
f_box = F(SANS, 10)
f_foot = F(SANS, 9)
f_wide = F(SANSB, 13)

_DEJA_CACHE = {}


def _deja(size, bold):
    key = (size, bold)
    if key not in _DEJA_CACHE:
        _DEJA_CACHE[key] = F(DEJAB if bold else DEJA, size)
    return _DEJA_CACHE[key]


def tw(d, s, font, bold=False):
    """Width of s in font, with the rupee sign measured in DejaVu."""
    w = 0.0
    parts = s.split("\u20b9")
    for i, part in enumerate(parts):
        if part:
            w += d.textlength(part, font=font)
        if i < len(parts) - 1:
            w += d.textlength("\u20b9", font=_deja(font.size, bold))
    return w


def text(d, xy, s, font, fill, bold=False):
    """Draw s (rupee sign via DejaVu); return the x just past its end."""
    x, y = xy
    parts = s.split("\u20b9")
    for i, part in enumerate(parts):
        if part:
            d.text((x, y), part, font=font, fill=fill)
            x += d.textlength(part, font=font)
        if i < len(parts) - 1:
            df = _deja(font.size, bold)
            d.text((x, y), "\u20b9", font=df, fill=fill)
            x += d.textlength("\u20b9", font=df)
    return x


def wrap(d, s, font, maxw, max_lines, bold=False):
    """Greedy word wrap; asserts the result fits max_lines lines."""
    lines, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if tw(d, trial, font, bold) <= maxw:
            cur = trial
        else:
            assert cur, f"word too wide for {maxw}: {word!r}"
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    assert len(lines) <= max_lines, f"{s!r} needs {len(lines)} lines > {max_lines}"
    return lines


def fit(d, s, font, maxw, bold=False):
    """Assert s fits on one line of maxw in font."""
    assert tw(d, s, font, bold) <= maxw, f"one-liner too wide ({maxw}): {s!r}"


BADGE_COL = {"OFFICIAL": NAVY, "CONFIRMED": TEAL, "REPORTED": GOLD, "CLAIM": RED}


def badge(d, x, y, label):
    """Status chip, top-left aligned at (x, y); returns its width."""
    w = tw(d, label, f_badge, True) + 10
    d.rectangle([x, y, x + w, y + 13], fill=BADGE_COL[label])
    text(d, (x + 5, y + 2), label, f_badge, (255, 255, 255), bold=True)
    return w


def num_disc(d, cx, cy, n):
    """Red disc with the story number, centred at (cx, cy)."""
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=RED, outline=(255, 255, 255), width=2)
    s = str(n)
    w = tw(d, s, f_pin, True)
    text(d, (cx - w / 2, cy - 5), s, f_pin, (255, 255, 255), bold=True)


# ---------------------------------------------------------------- scenes
# Every scene draws into its own (w, h) image with fractional coordinates,
# so it can be pasted at any card size. Bold shapes, high contrast: the
# scenes have to read as pictures at 300 px, not as decoration.


def kyiv_mall_scene(w, h):
    """Kyiv at dawn: the Oasis mall, smoke column, drones overhead."""
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for i in range(h):
        t = i / h
        top = (52, 62, 112)
        mid = (150, 96, 96)
        bot = (232, 158, 88)
        if t < 0.7:
            k = t / 0.7
            col = tuple(int(top[j] + (mid[j] - top[j]) * k) for j in range(3))
        else:
            k = (t - 0.7) / 0.3
            col = tuple(int(mid[j] + (bot[j] - mid[j]) * k) for j in range(3))
        d.line([(0, i), (w, i)], fill=col)
    sil = (24, 26, 44)
    gy = h - 6
    # background blocks
    for fx, fw, fh in [(0.0, 0.12, 0.42), (0.88, 0.12, 0.36)]:
        d.rectangle([w * fx, gy - h * fh, w * (fx + fw), gy], fill=sil)
    # the mall: wide low block, glass front, broken roof line
    mx, mw = w * 0.16, w * 0.62
    d.rectangle([mx, gy - h * 0.44, mx + mw, gy], fill=sil)
    d.polygon([(mx, gy - h * 0.44), (mx + mw * 0.30, gy - h * 0.58),
               (mx + mw * 0.55, gy - h * 0.44)], fill=sil)
    for i in range(6):
        wx = mx + mw * (0.05 + 0.15 * i)
        d.rectangle([wx, gy - h * 0.34, wx + mw * 0.09, gy - h * 0.06],
                    fill=(246, 178, 96) if i != 2 else (60, 60, 66))
    # smoke column from the broken roof
    sx = mx + mw * 0.42
    for i, r in enumerate((0.06, 0.09, 0.12, 0.15)):
        d.ellipse([sx - w * r, h * (0.30 - 0.07 * i) - h * r * 0.5,
                   sx + w * r, h * (0.30 - 0.07 * i) + h * r * 0.5],
                  fill=(120, 118, 116))
    d.rectangle([0, gy, w, h], fill=(16, 17, 28))
    # jet drones with red eyes
    for fx, fy, fs in [(0.08, 0.08, 0.10), (0.58, 0.04, 0.075), (0.86, 0.14, 0.09)]:
        dx, dy, s = w * fx, h * fy, w * fs
        d.polygon([(dx, dy + s * 0.5), (dx + s * 0.4, dy + s * 0.2), (dx + s, dy + s * 0.42),
                   (dx + s * 0.55, dy + s * 0.62), (dx + s * 0.72, dy + s), (dx + s * 0.3, dy + s * 0.78)],
                  fill=(10, 10, 18))
        d.ellipse([dx + s * 0.44, dy + s * 0.4, dx + s * 0.56, dy + s * 0.52], fill=(236, 70, 44))
    # searchlight beams
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for fx, tx in [(0.06, 0.42), (0.94, 0.62)]:
        od.polygon([(w * fx, gy), (w * fx + 6, gy), (w * tx + 7, 2), (w * tx - 7, 2)],
                   fill=(255, 242, 205, 26))
    img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    return img


def blockade_scene(w, h):
    """A tanker stopped at sea, a grey warship on the horizon, red boom."""
    img = Image.new("RGB", (w, h), (196, 208, 214))
    d = ImageDraw.Draw(img)
    # sky and sea
    for i in range(int(h * 0.42)):
        t = i / (h * 0.42)
        col = tuple(int(a + (b - a) * t) for a, b in zip((226, 214, 190), (196, 208, 214)))
        d.line([(0, i), (w, i)], fill=col)
    d.rectangle([0, h * 0.42, w, h], fill=(24, 78, 96))
    d.rectangle([0, h * 0.42, w, h * 0.47], fill=(40, 108, 128))
    for i in range(8):
        x0 = (i * 53) % w
        y0 = h * (0.58 + 0.08 * (i % 3))
        d.arc([x0, y0, x0 + w * 0.09, y0 + h * 0.09], 180, 360, fill=(210, 232, 236), width=2)
    # the tanker, centre-left, stopped
    tx, ty = w * 0.10, h * 0.52
    d.polygon([(tx, ty), (tx + w * 0.52, ty), (tx + w * 0.46, ty + h * 0.16),
               (tx + w * 0.05, ty + h * 0.16)], fill=(128, 40, 34))
    d.rectangle([tx + w * 0.06, ty - h * 0.12, tx + w * 0.20, ty], fill=(238, 238, 238))
    d.rectangle([tx + w * 0.30, ty - h * 0.08, tx + w * 0.34, ty], fill=(238, 238, 238))
    d.line([tx + w * 0.42, ty - h * 0.14, tx + w * 0.42, ty], fill=(220, 220, 220), width=2)
    # the warship, right, small and grey
    wx, wy = w * 0.72, h * 0.56
    d.polygon([(wx, wy), (wx + w * 0.22, wy), (wx + w * 0.19, wy + h * 0.09),
               (wx + w * 0.03, wy + h * 0.09)], fill=(90, 96, 104))
    d.rectangle([wx + w * 0.06, wy - h * 0.09, wx + w * 0.12, wy], fill=(90, 96, 104))
    d.line([wx + w * 0.09, wy - h * 0.16, wx + w * 0.09, wy - h * 0.09], fill=(70, 76, 84), width=2)
    # the red boom line between them
    for x0 in range(int(tx + w * 0.55), int(wx), 10):
        d.line([x0, ty + h * 0.20, x0 + 5, ty + h * 0.20], fill=(206, 40, 40), width=3)
    return img


def clipper_scene(w, h):
    """Europa Clipper on its golden slingshot arc past Earth."""
    img = Image.new("RGB", (w, h), (12, 16, 34))
    d = ImageDraw.Draw(img)
    for i in range(26):
        sx = (i * 83) % w
        sy = (i * 37) % int(h * 0.9)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(210, 216, 235))
    # Earth, lower left
    er = h * 0.52
    ecx, ecy = w * 0.16, h * 1.02
    d.ellipse([ecx - er, ecy - er, ecx + er, ecy + er], fill=(52, 102, 178))
    d.ellipse([ecx - er * 0.55, ecy - er * 0.75, ecx + er * 0.05, ecy - er * 0.25], fill=(74, 148, 96))
    d.ellipse([ecx + er * 0.1, ecy - er * 0.55, ecx + er * 0.6, ecy - er * 0.15], fill=(226, 230, 236))
    # trajectory arc
    pts = []
    for i in range(41):
        t = i / 40
        x = w * (0.10 + 0.82 * t)
        y = h * (0.92 - 0.95 * t + 0.35 * t * t)
        pts.append((x, y))
    d.line(pts, fill=(240, 192, 60), width=3)
    # the craft at the arc's high point
    cx, cy = pts[26]
    d.rectangle([cx - 7, cy - 5, cx + 7, cy + 5], fill=(232, 234, 238), outline=(150, 154, 164))
    d.rectangle([cx - 24, cy - 8, cx - 10, cy + 8], fill=(64, 92, 178))
    d.rectangle([cx + 10, cy - 8, cx + 24, cy + 8], fill=(64, 92, 178))
    d.ellipse([cx - 3, cy - 14, cx + 3, cy - 8], outline=(232, 234, 238), width=2)
    return img


def boat_scene(w, h):
    """A migrant boat capsizing off Mauritania; a rescue boat approaching."""
    img = Image.new("RGB", (w, h), (196, 208, 214))
    d = ImageDraw.Draw(img)
    # sea
    d.rectangle([0, h * 0.34, w, h], fill=(26, 92, 110))
    d.rectangle([0, h * 0.34, w, h * 0.40], fill=(44, 122, 140))
    for i in range(9):
        x0 = (i * 47) % w
        y0 = h * (0.52 + 0.09 * (i % 3))
        d.arc([x0, y0, x0 + w * 0.09, y0 + h * 0.10], 180, 360, fill=(210, 232, 236), width=2)
    # capsizing boat: tilted hull, mast down, figures as dots along the rail
    cx, cy = w * 0.40, h * 0.52
    hull = [(-0.20, 0.02), (0.20, -0.10), (0.15, 0.10), (-0.13, 0.16)]
    pts = [(cx + w * px, cy + h * py) for px, py in hull]
    d.polygon(pts, fill=(120, 52, 34))
    d.line([cx - w * 0.02, cy - h * 0.02, cx + w * 0.16, cy + h * 0.22], fill=(60, 44, 30), width=3)
    for i in range(6):
        fx = cx - w * 0.15 + i * w * 0.055
        fy = cy - h * 0.03 - i * h * 0.016
        d.ellipse([fx - 2.5, fy - 2.5, fx + 2.5, fy + 2.5], fill=(24, 24, 28))
    # rescue boat, right
    rx, ry = w * 0.80, h * 0.60
    d.polygon([(rx - w * 0.11, ry), (rx + w * 0.11, ry), (rx + w * 0.08, ry + h * 0.13),
               (rx - w * 0.08, ry + h * 0.13)], fill=(238, 240, 242), outline=(150, 40, 36), width=2)
    d.rectangle([rx - w * 0.04, ry - h * 0.11, rx + w * 0.04, ry], fill=(238, 240, 242), outline=(150, 40, 36))
    d.rectangle([rx - w * 0.11, ry, rx + w * 0.11, ry + h * 0.035], fill=(196, 44, 38))
    return img


def temp_scene(w, h):
    """Monthly temperature anomalies climbing past a dashed 2C line."""
    img = Image.new("RGB", (w, h), (38, 44, 58))
    d = ImageDraw.Draw(img)
    base = h * 0.88
    d.line([w * 0.06, base, w * 0.96, base], fill=(170, 176, 190), width=2)
    vals = [0.42, 0.55, 0.48, 0.66, 0.74, 0.71, 0.85, 0.93, 1.02]
    bw = w * 0.075
    for i, v in enumerate(vals):
        x0 = w * (0.09 + 0.095 * i)
        top = base - (base - h * 0.10) * v
        col = (232, 120, 40) if i == len(vals) - 1 else (110, 150, 200)
        d.rectangle([x0, top, x0 + bw, base], fill=col)
    # the 2C threshold sits just above the tallest bar's scaled height:
    # November's bar pokes through it
    ly = base - (base - h * 0.10) * 0.94
    for x0 in range(int(w * 0.05), int(w * 0.97), 12):
        d.line([x0, ly, x0 + 7, ly], fill=(236, 70, 44), width=3)
    return img


def courtroom_scene(w, h):
    """A courtroom: the bench, three judges, the witness box."""
    img = Image.new("RGB", (w, h), (238, 230, 212))
    d = ImageDraw.Draw(img)
    # wood panelling, light
    d.rectangle([0, h * 0.62, w, h], fill=(150, 100, 60))
    d.rectangle([0, h * 0.62, w, h * 0.66], fill=(128, 84, 48))
    # the bench
    d.rectangle([w * 0.08, h * 0.34, w * 0.92, h * 0.62], fill=(120, 76, 44))
    d.rectangle([w * 0.08, h * 0.34, w * 0.92, h * 0.40], fill=(168, 108, 62))
    # three judges, big heads and black robes
    for i in range(3):
        cx = w * (0.25 + 0.25 * i)
        d.ellipse([cx - w * 0.05, h * 0.06, cx + w * 0.05, h * 0.06 + w * 0.10], fill=(232, 214, 186))
        d.polygon([(cx - w * 0.075, h * 0.34), (cx + w * 0.075, h * 0.34),
                   (cx + w * 0.055, h * 0.16), (cx - w * 0.055, h * 0.16)], fill=(24, 24, 28))
        d.ellipse([cx - w * 0.015, h * 0.20, cx + w * 0.015, h * 0.26], fill=(250, 250, 250))
    # witness box, right foreground, pale wood
    d.rectangle([w * 0.66, h * 0.68, w * 0.94, h * 0.96], fill=(178, 124, 70))
    d.rectangle([w * 0.66, h * 0.68, w * 0.94, h * 0.72], fill=(150, 100, 56))
    d.ellipse([w * 0.75, h * 0.50, w * 0.85, h * 0.50 + w * 0.10], fill=(232, 214, 186))
    d.polygon([(w * 0.73, h * 0.68), (w * 0.87, h * 0.68), (w * 0.85, h * 0.58),
               (w * 0.75, h * 0.58)], fill=(52, 84, 140))
    # flags behind the bench
    for fx, col in [(0.10, (52, 84, 140)), (0.88, (166, 32, 28))]:
        d.rectangle([w * fx, h * 0.02, w * fx + 2, h * 0.30], fill=(70, 70, 70))
        d.rectangle([w * fx, h * 0.02, w * (fx + 0.07), h * 0.10], fill=col)
    return img


def asylum_scene(w, h):
    """A stamped official document with a big pound sign."""
    img = Image.new("RGB", (w, h), (226, 218, 200))
    d = ImageDraw.Draw(img)
    # the document
    d.rectangle([w * 0.30, h * 0.04, w * 0.72, h * 0.96], fill=(252, 251, 247), outline=(90, 90, 96))
    d.rectangle([w * 0.30, h * 0.04, w * 0.72, h * 0.16], fill=(28, 52, 96))
    for i in range(4):
        ly = h * (0.26 + 0.14 * i)
        d.line([w * 0.35, ly, w * (0.67 - 0.05 * (i % 2)), ly], fill=(150, 150, 156), width=2)
    # big pound sign on the left
    d.text((w * 0.04, h * 0.28), "\u00a3", font=F(SANSB, int(h * 0.62)), fill=(28, 52, 96))
    # red stamp, bottom right of the document
    cx, cy, r = w * 0.62, h * 0.80, w * 0.11
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(166, 32, 28), width=3)
    d.ellipse([cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7], outline=(166, 32, 28), width=2)
    return img


def nepal_scene(w, h):
    """Himalayan peaks above brown flood water and stranded houses."""
    img = Image.new("RGB", (w, h), (188, 199, 220))
    d = ImageDraw.Draw(img)
    # mountains
    d.polygon([(0, h * 0.55), (w * 0.22, h * 0.06), (w * 0.44, h * 0.55)], fill=(96, 108, 130))
    d.polygon([(w * 0.30, h * 0.55), (w * 0.55, h * 0.02), (w * 0.80, h * 0.55)], fill=(70, 82, 104))
    d.polygon([(w * 0.62, h * 0.55), (w * 0.82, h * 0.12), (w, h * 0.55)], fill=(96, 108, 130))
    # snow caps
    for cx, cy, s in [(0.22, 0.06, 0.09), (0.55, 0.02, 0.11), (0.82, 0.12, 0.08)]:
        d.polygon([(w * (cx - s), h * (cy + 0.16)), (w * cx, h * cy), (w * (cx + s), h * (cy + 0.16)),
                   (w * (cx + s * 0.5), h * (cy + 0.10)), (w * cx, h * (cy + 0.18)),
                   (w * (cx - s * 0.5), h * (cy + 0.10))], fill=(240, 242, 246))
    # flood water
    d.rectangle([0, h * 0.55, w, h], fill=(122, 84, 44))
    for i in range(6):
        x0 = (i * 61) % w
        y0 = h * (0.66 + 0.07 * (i % 3))
        d.arc([x0, y0, x0 + w * 0.10, y0 + h * 0.08], 180, 360, fill=(210, 190, 150), width=2)
    # stranded houses on the waterline
    for fx, fw in [(0.08, 0.12), (0.55, 0.14)]:
        bx = w * fx
        d.rectangle([bx, h * 0.42, bx + w * fw, h * 0.56], fill=(150, 96, 52))
        d.polygon([(bx - 3, h * 0.42), (bx + w * fw / 2, h * 0.30), (bx + w * fw + 3, h * 0.42)],
                  fill=(96, 44, 30))
    return img


def senate_scene(w, h):
    """A Senate hearing: curved dais, senators, the witness table."""
    img = Image.new("RGB", (w, h), (226, 218, 200))
    d = ImageDraw.Draw(img)
    cx = w * 0.5
    # dais arc with senators
    for r in (0.52, 0.68):
        d.arc([cx - w * r / 2, h * (0.72 - r * 0.55), cx + w * r / 2, h * (0.72 + r * 0.28)],
              180, 360, fill=(96, 56, 30), width=4)
        for i in range(7):
            a = math.radians(195 + 15 * i)
            px = cx + (w * r / 2) * math.cos(a)
            py = h * 0.72 + (h * r * 0.40) * math.sin(a)
            d.ellipse([px - 2.5, py - 2.5, px + 2.5, py + 2.5], fill=(52, 84, 140))
    # witness table and witness
    d.rectangle([cx - w * 0.14, h * 0.74, cx + w * 0.14, h * 0.86], fill=(150, 96, 52))
    d.ellipse([cx - w * 0.03, h * 0.58, cx + w * 0.03, h * 0.58 + w * 0.06], fill=(232, 214, 186))
    d.polygon([(cx - w * 0.05, h * 0.74), (cx + w * 0.05, h * 0.74),
               (cx + w * 0.035, h * 0.64), (cx - w * 0.035, h * 0.64)], fill=(24, 24, 28))
    # microphones on the table
    for mx in (-0.09, 0.09):
        d.line([cx + w * mx, h * 0.74, cx + w * mx, h * 0.66], fill=(30, 30, 30), width=2)
        d.ellipse([cx + w * mx - 2, h * 0.66 - 3, cx + w * mx + 2, h * 0.66 + 1], fill=(30, 30, 30))
    return img


def gold_scene(w, h):
    """Gold bars stacked, a rising chart, a falling coin."""
    img = Image.new("RGB", (w, h), (38, 44, 58))
    d = ImageDraw.Draw(img)
    # chart line, rising left to right
    pts = [(w * 0.06, h * 0.72), (w * 0.25, h * 0.66), (w * 0.44, h * 0.70),
           (w * 0.62, h * 0.52), (w * 0.80, h * 0.40), (w * 0.95, h * 0.30)]
    d.line(pts, fill=(240, 192, 60), width=3)
    for x, y in pts:
        d.ellipse([x - 2.5, y - 2.5, x + 2.5, y + 2.5], fill=(240, 192, 60))
    # gold bars, bottom left
    for i, (bx, by) in enumerate([(0.08, 0.78), (0.20, 0.78), (0.14, 0.64)]):
        x0, y0 = w * bx, h * by
        d.polygon([(x0, y0), (x0 + w * 0.10, y0), (x0 + w * 0.085, y0 + h * 0.10),
                   (x0 + w * 0.015, y0 + h * 0.10)], fill=(240, 192, 60))
        d.line([x0 + w * 0.015, y0 + h * 0.10, x0 + w * 0.085, y0 + h * 0.10], fill=(200, 150, 40), width=2)
    # falling coin, top right
    cx, cy, r = w * 0.86, h * 0.20, h * 0.14
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(200, 202, 210), outline=(120, 124, 134), width=2)
    d.text((cx - r * 0.28, cy - r * 0.55), "B", font=F(SANSB, int(r * 1.1)), fill=(90, 94, 104))
    d.line([cx, cy + r + 2, cx, cy + r + h * 0.10], fill=(236, 70, 44), width=3)
    d.polygon([(cx - 4, cy + r + h * 0.10), (cx + 4, cy + r + h * 0.10), (cx, cy + r + h * 0.16)],
              fill=(236, 70, 44))
    return img


def chamber_scene(w, h):
    """A parliament chamber: tiered seat arcs under a dome."""
    img = Image.new("RGB", (w, h), (226, 218, 200))
    d = ImageDraw.Draw(img)
    cx = w * 0.5
    d.pieslice([cx - w * 0.13, h * 0.02, cx + w * 0.13, h * 0.40], 180, 360, fill=(150, 116, 60))
    d.rectangle([cx - w * 0.16, h * 0.20, cx + w * 0.16, h * 0.27], fill=(150, 116, 60))
    for r in (0.42, 0.56, 0.70, 0.84):
        d.arc([cx - w * r / 2, h * (0.98 - r * 0.62), cx + w * r / 2, h * (0.98 + r * 0.30)],
              180, 360, fill=(120, 74, 40), width=4)
        for i in range(9):
            a = math.radians(195 + 15 * i)
            px = cx + (w * r / 2) * math.cos(a)
            py = h * (0.98 - r * 0.005) + (h * r * 0.46) * math.sin(a)
            d.ellipse([px - 2.5, py - 2.5, px + 2.5, py + 2.5], fill=(52, 84, 140))
    d.rectangle([cx - w * 0.05, h * 0.86, cx + w * 0.05, h * 0.97], fill=(120, 74, 40))
    return img


def grain_scene(w, h):
    """Sacks of grain and wheat ears on dry ground."""
    img = Image.new("RGB", (w, h), (232, 214, 170))
    d = ImageDraw.Draw(img)
    # dry ground, darker for contrast
    d.rectangle([0, h * 0.68, w, h], fill=(168, 128, 76))
    for i in range(8):
        x0 = (i * 47) % w
        d.line([x0, h * 0.74, x0 + 12, h * 0.82, x0 + 5, h * 0.92], fill=(140, 100, 52), width=2)
    # wheat ears, thick stalks and fat grains
    for fx in (0.10, 0.90):
        sx = w * fx
        d.line([sx, h * 0.68, sx, h * 0.08], fill=(140, 104, 52), width=4)
        for i in range(6):
            gy = h * (0.12 + 0.085 * i)
            d.ellipse([sx - 7, gy, sx + 7, gy + h * 0.07], fill=(206, 160, 60), outline=(150, 116, 60))
    # grain sacks, big and pale against the dark ground
    for fx, fw in [(0.26, 0.22), (0.52, 0.22)]:
        sx = w * fx
        d.polygon([(sx, h * 0.68), (sx + w * fw, h * 0.68), (sx + w * fw * 0.92, h * 0.97),
                   (sx + w * fw * 0.08, h * 0.97)], fill=(246, 238, 216), outline=(120, 100, 70), width=2)
        d.line([sx + w * fw * 0.2, h * 0.68, sx + w * fw * 0.5, h * 0.60], fill=(120, 100, 70), width=3)
        d.line([sx + w * fw * 0.8, h * 0.68, sx + w * fw * 0.5, h * 0.60], fill=(120, 100, 70), width=3)
        d.line([sx + w * fw * 0.15, h * 0.80, sx + w * fw * 0.85, h * 0.80], fill=(200, 180, 140), width=2)
    return img


def ev_scene(body, accent):
    """A sleek electric car on a road, charging plug above. body/accent vary per card."""
    def _scene(w, h):
        img = Image.new("RGB", (w, h), (214, 222, 230))
        d = ImageDraw.Draw(img)
        # road
        d.rectangle([0, h * 0.70, w, h], fill=(70, 76, 88))
        for i in range(6):
            x0 = w * (0.02 + 0.16 * i)
            d.rectangle([x0, h * 0.83, x0 + w * 0.08, h * 0.87], fill=(240, 240, 240))
        # the car
        cx, cy = w * 0.50, h * 0.52
        d.polygon([(cx - w * 0.38, cy + h * 0.18), (cx - w * 0.30, cy - h * 0.02),
                   (cx - w * 0.12, cy - h * 0.14), (cx + w * 0.14, cy - h * 0.14),
                   (cx + w * 0.32, cy - h * 0.02), (cx + w * 0.38, cy + h * 0.18)],
                  fill=body)
        d.polygon([(cx - w * 0.10, cy - h * 0.10), (cx + w * 0.12, cy - h * 0.10),
                   (cx + w * 0.26, cy + h * 0.02), (cx - w * 0.24, cy + h * 0.02)],
                  fill=(180, 210, 228))
        for wx in (-0.24, 0.22):
            d.ellipse([cx + w * wx - h * 0.09, cy + h * 0.10, cx + w * wx + h * 0.09,
                       cy + h * 0.10 + h * 0.18], fill=(20, 20, 24))
        # charging plug and cable
        px, py = w * 0.86, h * 0.10
        d.rectangle([px - 3, py, px + 3, py + h * 0.22], fill=(40, 40, 46))
        d.rectangle([px - w * 0.03, py + h * 0.22, px + w * 0.03, py + h * 0.30], fill=accent)
        d.arc([px - w * 0.10, py + h * 0.28, px + w * 0.10, py + h * 0.62], 0, 180,
              fill=(40, 40, 46), width=3)
        return img
    return _scene


# ---------------------------------------------------------------- the map

_LAND = (219, 210, 192)
_SEA = (203, 218, 228)

CONTINENTS = [
    [(-168, 65), (-150, 70), (-135, 69), (-125, 71), (-115, 68), (-100, 69), (-90, 69),
     (-82, 66), (-80, 62), (-78, 58), (-70, 50), (-66, 45), (-70, 42), (-74, 39),
     (-76, 35), (-80, 31), (-81, 25), (-84, 22), (-87, 21), (-90, 20), (-94, 17),
     (-97, 16), (-102, 18), (-106, 22), (-110, 24), (-114, 29), (-120, 34), (-123, 40),
     (-124, 47), (-130, 53), (-140, 59), (-155, 59), (-165, 60)],
    [(-79, 9), (-75, 11), (-68, 11), (-61, 9), (-55, 6), (-50, 0), (-44, -3), (-35, -8),
     (-37, -13), (-39, -17), (-41, -22), (-48, -26), (-53, -33), (-58, -38), (-62, -41),
     (-65, -45), (-67, -50), (-68, -54), (-71, -54), (-74, -50), (-74, -44), (-73, -37),
     (-71, -30), (-70, -22), (-70, -18), (-75, -15), (-77, -12), (-80, -5), (-81, 0), (-80, 4)],
    [(-10, 36), (-7, 37), (-9, 43), (-2, 44), (-1, 47), (-4, 49), (1, 51), (4, 53),
     (7, 54), (8, 57), (11, 58), (18, 56), (21, 54), (26, 56), (30, 60), (32, 65),
     (29, 70), (20, 70), (14, 67), (8, 63), (5, 60), (3, 56), (-1, 52), (-4, 48),
     (-6, 44), (-9, 38)],
    [(-5, 50), (-2, 52), (-3, 54), (-5, 57), (-7, 58), (-8, 55), (-6, 52)],
    [(-17, 15), (-16, 21), (-13, 28), (-9, 31), (-6, 35), (0, 36), (10, 37), (11, 34),
     (20, 32), (27, 31), (32, 31), (34, 28), (36, 24), (38, 21), (40, 15), (43, 12),
     (48, 11), (51, 12), (44, 5), (41, -2), (40, -10), (39, -18), (37, -22), (35, -27),
     (32, -29), (28, -33), (20, -35), (18, -33), (17, -28), (15, -22), (13, -15),
     (12, -10), (13, -5), (9, -1), (9, 4), (4, 6), (-3, 5), (-8, 4), (-13, 8)],
    [(44, -12), (47, -15), (50, -18), (48, -22), (45, -25), (44, -20), (43, -16)],
    [(26, 40), (30, 36), (36, 36), (40, 33), (44, 29), (48, 29), (50, 26), (54, 26),
     (58, 23), (60, 25), (63, 25), (66, 25), (70, 23), (72, 20), (74, 17), (76, 10),
     (77, 8), (80, 13), (84, 19), (88, 22), (91, 22), (92, 16), (94, 17), (97, 16),
     (99, 10), (100, 6), (103, 2), (105, 3), (107, 9), (109, 13), (106, 17), (108, 20),
     (110, 20), (114, 22), (118, 25), (121, 28), (122, 31), (120, 34), (122, 37),
     (124, 39), (126, 40), (129, 38), (132, 35), (135, 34), (138, 36), (140, 38),
     (141, 40), (140, 43), (142, 46), (142, 50), (146, 50), (150, 52), (155, 55),
     (158, 58), (162, 60), (166, 62), (172, 64), (178, 65), (178, 67), (170, 68),
     (160, 70), (150, 71), (140, 72), (130, 72), (120, 73), (110, 73), (100, 72),
     (90, 72), (80, 71), (70, 70), (60, 69), (50, 68), (42, 67), (36, 65), (32, 64),
     (30, 60), (28, 55), (28, 48)],
    [(113, -22), (113, -27), (115, -32), (118, -35), (122, -34), (126, -32), (130, -32),
     (132, -32), (134, -33), (136, -35), (138, -35), (139, -37), (141, -38), (144, -38),
     (147, -38), (150, -37), (152, -33), (153, -28), (153, -24), (151, -20), (148, -19),
     (146, -19), (143, -15), (142, -11), (141, -13), (140, -18), (139, -20), (136, -15),
     (135, -12), (132, -11), (129, -14), (126, -14), (122, -17), (119, -20), (116, -21)],
    [(173, -35), (176, -38), (174, -41), (172, -43), (169, -46), (167, -45), (170, -43), (172, -40)],
]

ISLANDS = [(102, -1), (110, -2), (115, -1), (120, -1), (125, -2), (131, -3),
           (122, 13), (127, 15), (138, 36), (141, 40), (100, 46), (-19, 64), (-42, 62)]

# pin number -> (lon, lat) of the drawn story it matches
PINS = {
    1: (30.5, 50.4), 2: (56.5, 26.5), 3: (-12.0, 2.0), 4: (121.0, 14.6),
    5: (-0.1, 51.5), 6: (-17.0, 20.9), 7: (-155.0, 2.0), 8: (84.0, 28.4),
    9: (-77.0, 38.9), 10: (-74.0, 40.7), 11: (35.2, 31.8), 12: (46.0, 10.0),
    13: (127.0, 37.5), 14: (13.4, 52.5),
}


def world_map(w, h):
    """Schematic world map with the numbered pins of the drawn stories."""
    img = Image.new("RGB", (w, h), _SEA)
    d = ImageDraw.Draw(img)

    def proj(lon, lat):
        return ((lon + 170) / 360 * w, (82 - lat) / 142 * h)

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=_LAND, outline=(168, 158, 138))
    for lon, lat in ISLANDS:
        x, y = proj(lon, lat)
        d.ellipse([x - 3, y - 2, x + 3, y + 2], fill=_LAND, outline=(168, 158, 138))
    for n, (lon, lat) in PINS.items():
        x, y = proj(lon, lat)
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=RED, outline=(255, 255, 255), width=2)
        s = str(n)
        tw_ = d.textlength(s, font=f_pin)
        d.text((x - tw_ / 2, y - 5), s, font=f_pin, fill=(255, 255, 255))
    return img


# ---------------------------------------------------------------- the data
# (num, badge, headline, figure line, fact, why + source line, scene,
#  region, field) — figures verified against the day's reporting.

HERO = [
    (1, "OFFICIAL", "KYIV MALL HIT ON DAY THREE OF DAYLIGHT RAIDS",
     "4 KILLED IN THE MALL \u00b7 13 IN KYIV IN 2 DAYS",
     "A strike on the Oasis mall in Obolon killed four and wounded 12; "
     "Friday is a day of mourning in the capital.",
     "Third day of daylight raids \u00b7 Mayor Klitschko \u00b7 AP",
     kyiv_mall_scene, "Europe", "War"),
    (2, "REPORTED", "US SAYS ITS BLOCKADE HAS COST IRAN $33BN",
     "'IRONCLAD': 160+ SHIPS REDIRECTED",
     "CENTCOM calls the blockade 'ironclad': 160+ ships redirected, six "
     "disabled, and $33bn of oil revenue lost.",
     "Blockade since July \u00b7 Washington Post \u00b7 CENTCOM",
     blockade_scene, "Middle East", "Energy"),
    (3, "OFFICIAL", "CLIPPER SENDS BACK ITS FIRST PICTURES",
     "STAR-TRACKER FRAMES OF CORVUS \u00b7 4 DEC",
     "After Thursday's 3,228 km flyby, the star trackers sent home their "
     "first frames; all nine instruments are on.",
     "Jupiter arrival April 2030 \u00b7 NASA \u00b7 AP",
     clipper_scene, "Space", "Science & space"),
]

# Wide cards: (num, badge, headline, fact, why + source, scene, region, field)
WIDE = [
    (4, "CONFIRMED", "THE DUTERTES' FRIDAY IN COURT",
     "The ICC trial resumes at 10:00 in The Hague, witness two due at "
     "11:00; Sara Duterte takes the Senate stand at 10:00 in Manila.",
     "Ressa finished Thu, praised by the judges \u00b7 ICC \u00b7 GMA",
     courtroom_scene, "Southeast Asia", "Law & rights"),
    (5, "REPORTED", "NEW ASYLUM RULES 'COULD COST \u00a31BN'",
     "The Refugee Council warns Shabana Mahmood's new asylum rules could "
     "cost taxpayers nearly \u00a31bn over ten years.",
     "Home Office plans under fire \u00b7 Refugee Council",
     asylum_scene, "Europe", "Politics"),
]

# Grid cards: (num, badge, headline, fact, why + source, scene, region, field)
DRAWN = [
    (6, "REPORTED", "STILL NO OFFICIAL TOLL, DAY FOUR",
     "224 feared dead, 171 survived, per a local count",
     "IOM still verifying \u00b7 survivors in Rosso camp",
     boat_scene, "Africa", "Migration"),
    (7, "OFFICIAL", "WMO: STRONGEST EL NI\u00d1O ON RECORD",
     "Peak due Dec\u2013Jan; near-certain to run past March",
     "November was the first month past 2\u00b0C \u00b7 Copernicus",
     temp_scene, "Oceania", "Climate"),
    (8, "OFFICIAL", "NEPAL RAISES AUGUST FLOOD TOLL TO 5,366",
     "Disaster authority revises the August toll sharply up",
     "Floods and landslides in August \u00b7 disaster authority",
     nepal_scene, "South Asia", "Disaster"),
    (9, "REPORTED", "SENATORS VOW TO KEEP DIGGING AT NVIDIA",
     "Board subpoena on the table after Huang's grilling",
     "Huang: chips 'being smuggled' \u00b7 Reuters \u00b7 Senate",
     senate_scene, "North America", "Tech"),
    (10, "CONFIRMED", "GOLD HOLDS NEAR $3,735 AS BITCOIN ROUTS",
     "Bullion set for a second weekly gain; crypto sells off",
     "Safe-haven demand \u00b7 Bloomberg \u00b7 TradingView",
     gold_scene, "North America", "Markets"),
    (11, "REPORTED", "NETANYAHU'S COALITION WOBBLES",
     "Six MPs defect to talk with Eisenkot's camp",
     "Bennett tried to veto the talks \u00b7 Israeli media",
     chamber_scene, "Middle East", "Politics"),
    (12, "OFFICIAL", "UN SEEKS $2.8BN AS HORN FACES FAMINE",
     "Guterres appeals for the Horn of Africa's hungry",
     "Famine risk rising \u00b7 UN \u00b7 Secretary-General",
     grain_scene, "Africa", "Humanitarian"),
    (13, "CONFIRMED", "SEOUL: 2M EVS A YEAR BY 2030",
     "Tax credits and battery subscriptions in new plan",
     "Domestic output push \u00b7 Korean media",
     ev_scene((28, 52, 96), (240, 192, 60)), "East Asia", "Business"),
    (14, "CONFIRMED", "GERMAN EVS OUTSELL HYBRIDS IN NOVEMBER",
     "Pure electrics pass hybrids as combustion falls",
     "November car-market data \u00b7 German media",
     ev_scene((120, 124, 130), (14, 94, 84)), "Europe", "Markets"),
]

# (headline with its key figure, source, region, field) — numbered from 15.
ALSO = [
    ("UAE QUITS SUDAN PEACE GROUP", "Reuters", "Middle East", "Diplomacy"),
    ("TRUMP-XI MEET AT G20, 14-15 DEC", "News reports", "East Asia", "Diplomacy"),
    ("LULA SIGNS $540M AIRLINE AID", "Reuters", "South America", "Business"),
    ("423 AMAZON TOWNS HAVE FACTIONS", "Report", "South America", "Security"),
    ("BRENT $93 AFTER 2.5% THURSDAY FALL", "Reuters", "Middle East", "Commodities"),
    ("DOW 51,157, -0.2% AT THU CLOSE", "Market data", "North America", "Markets"),
    ("US PAYROLLS DUE TODAY", "Bloomberg", "North America", "Economy"),
    ("CYBER RALLY ON POST-QUANTUM PUSH", "Market data", "North America", "Tech"),
    ("SENATE DEMS TO CURB BLOCKADE", "NYT", "North America", "Politics"),
    ("RBI DECIDES TODAY; RUPEE ~92.74", "Reuters", "South Asia", "Economy"),
    ("INDIA: CAT 2026 ANSWER KEY OUT", "Indian media", "South Asia", "Education"),
    ("ADB: $350M FOR BANGLADESH SCHOOLS", "ADB", "South Asia", "Economy"),
    ("NEPAL: KATHMANDU VISION 2040", "News reports", "South Asia", "Politics"),
    ("NARANG TO HEAD INDIAN OLYMPIC BODY", "Indian media", "South Asia", "Sport"),
    ("NEWCASTLE 2-1 MAN UTD, BARNES 2", "Sports desks", "Europe", "Sport"),
    ("BARÇA 2-1 ATLÉTICO; REAL 4-0", "Sports desks", "Europe", "Sport"),
    ("GUKESH DRAWS WORLD TITLE GAME 7", "FIDE", "Europe", "Sport"),
    ("HAKIMI, CHAWINGA ARE AFRICA'S BEST", "CAF", "Africa", "Sport"),
    ("MOSCOW SUMMONS LONDON, PARIS", "Reuters", "Europe", "Diplomacy"),
    ("GERMANY SUMMONS RUSSIAN ENVOY", "Reuters", "Europe", "Diplomacy"),
    ("LATVIA TIGHTENS BORDER SECURITY", "News reports", "Europe", "Security"),
    ("NORWAY TO AXE NOBEL PRIZE CHIEF", "News reports", "Europe", "Politics"),
    ("NIGERIA MILITANTS ON TIKTOK: STUDY", "GNET", "Africa", "Security"),
    ("GAMBIA BOAT: 143 LOST, UNCONFIRMED", "Rights group", "Africa", "Migration"),
    ("FIJI DECLARES DROUGHT DISASTER", "Le Monde", "Oceania", "Disaster"),
    ("INDONESIA: ANTI-GRAFT DAY, 5 AREAS", "Antara", "Southeast Asia", "Law & rights"),
    ("INDONESIA: BULLYING 'SYSTEMIC'", "News reports", "Southeast Asia", "Society"),
    ("IRAN'S RIAL PAST 3.03M TO THE DOLLAR", "Washington Post", "Middle East", "Economy"),
    ("IRAN VOWS TO BREAK THE BLOCKADE", "CNN", "Middle East", "War"),
    ("QU\u00c9BEC TABLES EVICTION BILL", "News reports", "North America", "Politics"),
    ("FAMILY SEEKS WELLS DEATH PROBE", "News reports", "North America", "Society"),
    ("CLIPPER'S UV EYE CHECKS EARTH", "NASA", "Space", "Science & space"),
]

RIBBON = [
    ("224", "FEARED OFF MAURITANIA"),
    ("13", "KILLED IN KYIV IN TWO DAYS"),
    ("+2.05\u00b0C", "NOVEMBER \u2014 A FIRST"),
    ("$33BN", "BLOCKADE 'COST' TO IRAN"),
    ("$93", "BRENT, PER BARREL"),
    ("3,228 KM", "CLIPPER ABOVE EARTH"),
]

TIMELINE = [
    ("01:00", "Kyiv mall strike kills 4; day of mourning declared"),
    ("04:30", "India's central bank decision due; rupee ~92.74"),
    ("09:00", "ICC trial resumes in The Hague; witness two due"),
    ("13:30", "US payrolls due; Fed chair Warsh sees strong jobs"),
]

DATECHECK = [
    "NOT THIS DAY: ESTONIA SHUT ITS BORDER 1 DEC",
    "TURKEY'S 5.5 QUAKE WAS 3 DEC \u2014 NO DEATHS",
    "INDIA'S QUOTA BILL PASSED 3 DEC",
    "KIM'S 5-YEAR TERM UPHELD 3 DEC",
    "THE MIAMI G20 OPENS 14 DEC \u2014 NOT YET",
]


def counts():
    stories = len(HERO) + len(WIDE) + len(DRAWN) + len(ALSO)
    regions = set()
    fields = set()
    for row in HERO:
        regions.add(row[7]); fields.add(row[8])
    for row in WIDE:
        regions.add(row[6]); fields.add(row[7])
    for row in DRAWN:
        regions.add(row[6]); fields.add(row[7])
    for row in ALSO:
        regions.add(row[2]); fields.add(row[3])
    return stories, len(regions), len(fields), len(HERO) + len(WIDE) + len(DRAWN)


# ---------------------------------------------------------------- layout


def draw_tri_panel(img, d, x, y, w, h, row):
    num, bdg, head, fig, fact, why, scene, _region, _field = row
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=BORDER)
    img.paste(scene(w - 2, 70), (x + 1, y + 1))
    num_disc(d, x + 16, y + 16, num)
    badge(d, x + w - tw(d, bdg, f_badge, True) - 16, y + 8, bdg)
    ky = y + 78
    text(d, (x + 8, ky), fig, f_fig, RED, bold=True)
    ly = ky + 16
    for ln in wrap(d, head, f_tri, w - 16, 2, bold=True):
        text(d, (x + 8, ly), ln, f_tri, INK, bold=True)
        ly += 19
    fy = ly + 3
    for ln in wrap(d, fact, f_body, w - 16, 2):
        text(d, (x + 8, fy), ln, f_body, INK)
        fy += 12
    fit(d, why, f_why, w - 16)
    text(d, (x + 8, y + h - 14), why, f_why, MUT)
    assert fy <= y + h - 16, f"tri panel {num} overflows"


def draw_wide_card(img, d, x, y, w, h, row):
    num, bdg, head, fact, why, scene, _region, _field = row
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=BORDER)
    img.paste(scene(120, h - 2), (x + 1, y + 1))
    num_disc(d, x + 16, y + 16, num)
    badge(d, x + w - tw(d, bdg, f_badge, True) - 16, y + 7, bdg)
    tx = x + 130
    tw_ = w - 138
    ly = y + 7
    for ln in wrap(d, head, f_wide, tw_, 2, bold=True):
        text(d, (tx, ly), ln, f_wide, INK, bold=True)
        ly += 15
    fy = ly + 4
    for ln in wrap(d, fact, f_body, tw_, 2):
        text(d, (tx, fy), ln, f_body, INK)
        fy += 12
    fit(d, why, f_why, tw_)
    text(d, (tx, y + h - 13), why, f_why, MUT)
    assert fy <= y + h - 16, f"wide card {num} overflows"


def draw_drawn_card(img, d, x, y, w, h, row):
    num, bdg, head, fact, why, scene, _region, _field = row
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=BORDER)
    img.paste(scene(w - 2, 34), (x + 1, y + 1))
    num_disc(d, x + 15, y + 15, num)
    badge(d, x + w - tw(d, bdg, f_badge, True) - 15, y + 7, bdg)
    ly = y + 40
    for ln in wrap(d, head, f_drawn, w - 16, 2, bold=True):
        text(d, (x + 8, ly), ln, f_drawn, INK, bold=True)
        ly += 14
    fit(d, fact, f_fact, w - 16)
    text(d, (x + 8, y + 70), fact, f_fact, INK)
    fit(d, why, f_why, w - 16)
    text(d, (x + 8, y + 82), why, f_why, MUT)


def compose():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    n_stories, n_regions, n_fields, n_drawn = counts()

    # --- masthead ------------------------------------------------------
    text(d, (MX, 8), "THE WORLD IN ONE DAY \u2014 A DRAWN FRONT PAGE", f_kick, RED, bold=True)
    r = "ALL EVENTS OF ONE DAY \u00b7 ANY TIME ZONE"
    fit(d, r, f_kick, 420, bold=True)
    text(d, (W - MX - tw(d, r, f_kick, True), 8), r, f_kick, MUT, bold=True)
    text(d, (MX, 24), "FRIDAY 4 DECEMBER 2026", f_date, INK, bold=True)
    stand = ("Kyiv mall hit on day three of daylight raids \u00b7 US says its blockade "
             "cost Iran $33bn \u00b7 Clipper sends back its first pictures")
    fit(d, stand, f_stand, CW)
    text(d, (MX, 68), stand, f_stand, MUT)
    d.rectangle([MX, 86, MX + CW, 106], fill=INK)
    band = (f"{n_stories} STORIES \u00b7 {n_regions} REGIONS \u00b7 {n_fields} FIELDS \u00b7 "
            f"{n_drawn} DRAWN SCENES + A MAP \u00b7 EVERY EVENT OF FRIDAY 4 DECEMBER 2026, "
            "AS REPORTED THAT DAY")
    fit(d, band, f_count, CW - 16, bold=True)
    text(d, (MX + 8, 91), band, f_count, (255, 255, 255), bold=True)

    # --- hero triptych ---------------------------------------------------
    ty0, th = 112, 180
    pw = 326
    for i, row in enumerate(HERO):
        draw_tri_panel(img, d, MX + i * (pw + 9), ty0, pw, th, row)

    # --- by the numbers ---------------------------------------------------
    ny = 300
    text(d, (MX, ny), "BY THE NUMBERS", f_sect, RED, bold=True)
    d.line([MX + tw(d, "BY THE NUMBERS", f_sect, True) + 8, ny + 6, MX + CW, ny + 6], fill=BORDER, width=2)
    ry = ny + 16
    d.rectangle([MX, ry, MX + CW, ry + 28], fill=INK)
    cell = CW / len(RIBBON)
    for i, (num, lab) in enumerate(RIBBON):
        cx = MX + i * cell
        nw = tw(d, num, f_num, True)
        text(d, (cx + (cell - nw) / 2, ry + 2), num, f_num, (255, 255, 255), bold=True)
        fit(d, lab, f_numlab, cell - 6)
        lw = tw(d, lab, f_numlab)
        text(d, (cx + (cell - lw) / 2, ry + 18), lab, f_numlab, (214, 208, 196))

    # --- drawn stories ------------------------------------------------------
    gy0 = 352
    text(d, (MX, gy0), "THE DAY IN PICTURES \u2014 ELEVEN MORE STORIES, DRAWN", f_sect, NAVY, bold=True)
    d.line([MX + tw(d, "THE DAY IN PICTURES \u2014 ELEVEN MORE STORIES, DRAWN", f_sect, True) + 8,
            gy0 + 6, MX + CW, gy0 + 6], fill=BORDER, width=2)
    wy0, wh, ww = 370, 70, 491
    for i, row in enumerate(WIDE):
        draw_wide_card(img, d, MX + i * (ww + 14), wy0, ww, wh, row)
    card_y = 446
    for ri in range(3):
        for ci in range(3):
            row = DRAWN[ri * 3 + ci]
            draw_drawn_card(img, d, MX + ci * (pw + 9), card_y + ri * 98, pw, 92, row)

    # --- also list + map -----------------------------------------------------
    ay0 = 742
    text(d, (MX, ay0), "WHERE IT HAPPENED", f_mapt, NAVY, bold=True)
    img.paste(world_map(300, 104), (MX, ay0 + 20))
    cap = ("Pins 1\u201314 match the numbered stories. 3 = Clipper's flyby, west of "
           "Africa; 7 = the Pacific, where El Ni\u00f1o drove November's heat.")
    ly = ay0 + 128
    for ln in wrap(d, cap, f_why, 300, 3):
        text(d, (MX, ly), ln, f_why, MUT)
        ly += 11

    ax = MX + 312
    text(d, (ax, ay0), "ALSO ON 4 DECEMBER \u2014 THE REST OF THE DAY, NUMBERED", f_mapt, NAVY, bold=True)
    col_w = 218
    # flow the items down column 1, then column 2, then column 3
    items = []
    for i, (head, src, _r, _f) in enumerate(ALSO):
        n = 15 + i
        lines = wrap(d, head, f_also, col_w - 30, 2, bold=True)
        items.append((n, lines, src))
    per_col = (len(items) + 2) // 3
    columns = [items[i * per_col:(i + 1) * per_col] for i in range(3)]
    for c, col in enumerate(columns):
        x = ax + c * (col_w + 10)
        y = ay0 + 20
        for n, lines, src in col:
            ns = f"{n} \u00b7 "
            nx = text(d, (x, y), ns, f_also, RED, bold=True)
            for j, ln in enumerate(lines):
                text(d, (nx if j == 0 else x + tw(d, ns, f_also, True), y + j * 10.5),
                     ln, f_also, INK, bold=True)
            lastw = tw(d, lines[-1], f_also, True)
            sx = x + tw(d, ns, f_also, True) + lastw
            srcw = tw(d, " \u00b7 " + src, f_also_f)
            if sx + srcw <= x + col_w:
                text(d, (sx, y + (len(lines) - 1) * 10.5), " \u00b7 " + src, f_also_f, MUT)
            y += len(lines) * 10.5 + 3.5
        assert y <= ay0 + 184, f"also column {c} too tall: {y - ay0}"

    # --- bottom band -----------------------------------------------------
    by0 = 934
    d.rectangle([MX, by0, 560, by0 + 66], fill=CARD, outline=BORDER)
    text(d, (MX + 8, by0 + 5), "THE DAY IN UTC \u2014 FOUR MOMENTS", f_boxt, NAVY, bold=True)
    tyy = by0 + 19
    for t, s in TIMELINE:
        assert tw(d, t + "  ", f_tlb, True) + tw(d, s, f_tl) <= 532, f"timeline too wide: {s!r}"
        x2 = text(d, (MX + 8, tyy), t + "  ", f_tlb, RED, bold=True)
        text(d, (x2, tyy), s, f_tl, INK)
        tyy += 10

    dx = 566
    d.rectangle([dx, by0, 1010, by0 + 66], fill=(252, 244, 224), outline=GOLD)
    text(d, (dx + 8, by0 + 5), "DATE-CHECK \u2014 ONLY 4 DECEMBER HERE", f_boxt, BROWN, bold=True)
    tyy = by0 + 21
    for s in DATECHECK:
        fit(d, s, f_box, 428)
        text(d, (dx + 8, tyy), s, f_box, INK)
        tyy += 9.5

    # --- footer ----------------------------------------------------------
    foot = ("SOURCES: REUTERS \u00b7 AP \u00b7 BBC \u00b7 AFP \u00b7 NASA \u00b7 COPERNICUS \u00b7 WMO \u00b7 "
            "IOM \u00b7 INDIAN MEDIA \u00b7 KOMPAS \u00b7 ANTARA \u2014 FIGURES AS REPORTED BY THE "
            "SOURCE NAMED ON EACH CARD")
    fit(d, foot, f_foot, CW)
    text(d, (MX + (CW - tw(d, foot, f_foot)) / 2, 1006), foot, f_foot, MUT)
    return img


def main():
    img = compose()
    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    if size > 400_000:
        img.quantize(colors=256).save(out, optimize=True)
        size = os.path.getsize(out)
    assert img.size == (1024, 1024)
    assert size <= 1_048_576, f"entry.png too big: {size}"
    print(f"entry.png: {img.size[0]}x{img.size[1]}, {size:,} bytes")
    print(f"counts: {counts()}")


if __name__ == "__main__":
    main()
