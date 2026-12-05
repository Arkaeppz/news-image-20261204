# draw.py — renders "The World in One Day", Friday 4 December 2026.
# Pillow renderer. Reads stories.py, draws the 1024x1024 page, asserts every
# text fits its box in the font that draws it, writes entry.png and prints
# the counts line.

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stories

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_BOLD = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")

W, H = 1024, 1024
MARGIN = 14
CONTENT_W = W - 2 * MARGIN

PAPER = (247, 242, 231)
INK = (20, 35, 46)
NAVY = (20, 35, 46)
RED = (179, 53, 44)
TEAL = (15, 111, 106)
CREAM = (255, 252, 244)
GREY = (96, 104, 110)
LIGHT_LINE = (203, 194, 175)

_fonts = {}


def font(path, size):
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, s, f, max_w):
    """Greedy word wrap; returns list of lines, each <= max_w wide."""
    lines = []
    cur = ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_block(draw, s, f, max_w, max_lines, lh, label):
    """Wrap s and assert it fits max_lines lines. Returns the lines."""
    lines = wrap(draw, s, f, max_w)
    assert len(lines) <= max_lines, (
        f"{label}: needs {len(lines)} lines, box allows {max_lines}: {s!r}")
    for line in lines:
        assert text_w(draw, line, f) <= max_w, f"{label}: line too wide: {line!r}"
    return lines


def draw_lines(draw, lines, x, y, f, lh, fill):
    for i, line in enumerate(lines):
        draw.text((x, y + i * lh), line, font=f, fill=fill)
    return y + len(lines) * lh


# ---------------------------------------------------------------- scenes
# Each scene paints inside box (x, y, w, h) and draws >= 3 distinct elements.

def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 32, 54))               # night sky
    for sx, sy in [(30, 14), (90, 8), (180, 16), (250, 10), (140, 22)]:
        d.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3], fill=(240, 240, 210))  # stars
    base = y + h - 26
    for bx, bw, bh in [(8, 42, 34), (58, 30, 44), (96, 48, 28), (152, 34, 40),
                       (194, 44, 30), (246, 36, 38), (288, 30, 26)]:
        d.rectangle([x + bx, base - bh, x + bx + bw, base], fill=(10, 16, 28))  # skyline
        for wy in range(base - bh + 6, base - 6, 10):
            d.point((x + bx + 8, wy), fill=(250, 205, 110))            # lit windows
            d.point((x + bx + 20, wy), fill=(250, 205, 110))
    d.line([x + 4, base, x + w - 4, base], fill=(90, 100, 120), width=2)
    for cx in range(14, w - 8, 26):                                     # candles
        d.rectangle([x + cx, base + 8, x + cx + 4, base + 18], fill=(245, 240, 225))
        d.ellipse([x + cx, base + 2, x + cx + 4, base + 9], fill=(255, 170, 60))
    fx = x + w - 66                                                       # flagpole + half-mast flag
    d.line([fx, y + 10, fx, base], fill=(200, 200, 200), width=2)
    d.rectangle([fx, y + 30, fx + 34, y + 44], fill=(70, 110, 190))
    d.rectangle([fx, y + 37, fx + 34, y + 44], fill=(245, 205, 60))
    d.arc([x + 120, y + 2, x + 300, y + 66], start=200, end=320, fill=(255, 120, 90), width=3)  # missile arc
    d.ellipse([x + 288, y + 12, x + 296, y + 20], fill=(255, 150, 110))


def scene_papua(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(196, 226, 188))             # sky
    d.polygon([(x, y + h - 30), (x + 90, y + 18), (x + 170, y + h - 30)],
              fill=(74, 128, 74))                                       # mountain 1
    d.polygon([(x + 130, y + h - 30), (x + 230, y + 8), (x + w, y + h - 30)],
              fill=(58, 110, 62))                                       # mountain 2
    d.polygon([(x + 205, y + 22), (x + 230, y + 8), (x + 252, y + 22)],
              fill=(245, 245, 240))                                     # snow cap
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(120, 96, 64))      # ground
    for hx, hy in [(30, h - 34), (120, h - 30), (215, h - 36), (268, h - 30)]:
        d.polygon([(x + hx, y + hy), (x + hx + 14, y + hy - 12), (x + hx + 28, y + hy)],
                  fill=(150, 60, 40))                                   # roofs
        d.rectangle([x + hx + 4, y + hy, x + hx + 24, y + hy + 12], fill=(222, 200, 160))  # walls
    sx = x + 250                                                        # smoke column
    for i, r in enumerate([5, 8, 12, 16]):
        d.ellipse([sx - r + i * 3, y + 12 + i * 12, sx + r + i * 3, y + 12 + i * 12 + r],
                  fill=(150, 150, 150))


def scene_tunisia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 34, 62))                # night sky
    d.ellipse([x + w - 52, y + 10, x + w - 24, y + 38], fill=(238, 236, 205))  # moon
    sea = y + int(h * 0.52)
    d.rectangle([x, sea, x + w, y + h], fill=(16, 52, 84))              # sea
    for wy in range(sea + 8, y + h - 4, 9):                             # wave lines
        d.line([x + 8, wy, x + 60, wy], fill=(90, 140, 180), width=2)
        d.line([x + w - 70, wy + 3, x + w - 14, wy + 3], fill=(90, 140, 180), width=2)
    bx, by = x + 120, sea - 12                                          # boat
    d.polygon([(bx, by), (bx + 74, by), (bx + 60, by + 16), (bx + 12, by + 16)],
              fill=(30, 24, 20))
    d.line([bx + 36, by, bx + 36, by - 22], fill=(220, 220, 220), width=2)  # mast
    d.polygon([(bx + 36, by - 22), (bx + 36, by - 2), (bx + 56, by - 2)], fill=(230, 225, 205))  # sail
    lx = x + 22                                                         # lighthouse
    d.polygon([(lx, sea), (lx + 10, y + 16), (lx + 22, y + 16), (lx + 30, sea)], fill=(210, 205, 190))
    d.rectangle([lx + 8, y + 8, lx + 24, y + 17], fill=(255, 214, 90))
    d.polygon([(lx + 24, y + 10), (x + 150, sea - 18), (x + 150, sea + 6)],
              fill=(255, 230, 140))                                     # beam


def scene_payrolls(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 234))
    for bx, bw, bh in [(10, 26, 30), (44, 20, 42), (72, 30, 24), (238, 28, 36), (274, 22, 26)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(90, 110, 130))  # skyline
    pts = [(x + 96, y + 10), (x + 128, y + 16), (x + 158, y + 14),
           (x + 188, y + 30), (x + 216, y + 46)]                        # falling chart
    d.line(pts, fill=RED, width=3)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED)
    d.polygon([(x + 216, y + 46), (x + 206, y + 44), (x + 214, y + 36)], fill=RED)  # arrowhead
    d.line([x + 96, y + h - 6, x + 224, y + h - 6], fill=INK, width=2)  # axis


def scene_india(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 230, 205))
    bx, bw = x + 26, 150                                                # bank building
    d.polygon([(bx - 8, y + 16), (bx + bw + 8, y + 16), (bx + bw // 2, y + 2)], fill=(150, 60, 50))  # pediment
    d.rectangle([bx, y + 18, bx + bw, y + 24], fill=(120, 90, 60))
    for i in range(4):                                                  # columns
        cx = bx + 12 + i * 34
        d.rectangle([cx, y + 24, cx + 12, y + h - 12], fill=(196, 178, 140))
    d.rectangle([bx, y + h - 12, bx + bw, y + h - 4], fill=(120, 90, 60))
    cx, cy = x + w - 48, y + h // 2
    r = min(30, h // 2 - 4)                                             # % coin
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(245, 190, 60), outline=(170, 120, 20), width=3)
    f = font(SANS_BOLD, 26 if h < 58 else 34)
    tw = text_w(d, "%", f)
    d.text((cx - tw / 2, cy - (13 if h < 58 else 20)), "%", font=f, fill=(120, 80, 10))


def scene_markets(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(28, 34, 44))
    labels = ["KOSPI", "NASDAQ", "NIKKEI"]
    for i, lab in enumerate(labels):                                    # three mini charts
        gx = x + 10 + i * (w // 3)
        gw = w // 3 - 16
        d.rectangle([gx, y + 6, gx + gw, y + h - 8], outline=(90, 100, 115), width=1)
        pts = [(gx + 4, y + 14), (gx + gw // 3, y + 20), (gx + 2 * gw // 3, y + 30),
               (gx + gw - 4, y + h - 16)]
        d.line(pts, fill=(255, 110, 95), width=2)
        f = font(SANS_BOLD, 9)
        lw = text_w(d, lab, f)
        d.rectangle([gx + 3, y + h - 17, gx + 5 + lw, y + h - 6], fill=(28, 34, 44))
        d.text((gx + 4, y + h - 16), lab, font=f, fill=(220, 225, 230))


def scene_hormuz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(188, 216, 228))             # sky
    sea = y + int(h * 0.45)
    d.rectangle([x, sea, x + w, y + h], fill=(30, 92, 128))             # sea
    for wy in range(sea + 8, y + h - 3, 8):                             # waves
        d.arc([x + 12, wy, x + 44, wy + 8], 0, 180, fill=(150, 200, 225), width=2)
        d.arc([x + w - 60, wy, x + w - 28, wy + 8], 0, 180, fill=(150, 200, 225), width=2)
    tx, ty = x + 60, sea - 14                                           # tanker
    d.rectangle([tx, ty, tx + 150, ty + 12], fill=(40, 44, 50))
    d.polygon([(tx, ty + 12), (tx + 150, ty + 12), (tx + 134, ty + 22), (tx + 14, ty + 22)], fill=(30, 34, 40))
    d.rectangle([tx + 108, ty - 12, tx + 126, ty], fill=(60, 64, 72))   # bridge tower
    for i in range(3):                                                  # deck tanks
        d.rectangle([tx + 14 + i * 30, ty - 7, tx + 38 + i * 30, ty], fill=(90, 96, 104))
    mx, my = x + w - 52, sea + 13                                       # spiked mine
    d.ellipse([mx - 11, my - 11, mx + 11, my + 11], fill=(25, 28, 32))
    for ang in range(0, 360, 45):
        dx = int(13 * math.cos(math.radians(ang)))
        dy = int(13 * math.sin(math.radians(ang)))
        d.line([mx, my, mx + dx, my + dy], fill=(25, 28, 32), width=3)


def scene_kim(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(246, 214, 170))             # dawn sky
    d.ellipse([x + w - 70, y + 6, x + w - 26, y + 50], fill=(255, 176, 84))  # dawn sun
    for i in range(5):                                                  # sun rays
        ang = math.radians(120 + i * 24)
        cx, cy = x + w - 48, y + 28
        d.line([cx, cy, cx + int(34 * math.cos(ang)), cy + int(34 * math.sin(ang))],
               fill=(255, 176, 84), width=2)
    gy = y + h - 18
    d.rectangle([x, gy, x + w, y + h], fill=(110, 96, 84))              # ground
    d.line([x, gy + 4, x + w, gy + 4], fill=(70, 62, 54), width=3)      # rail
    tx, ty = x + 24, gy - 30                                            # armoured train
    d.rectangle([tx, ty, tx + 190, ty + 26], fill=(52, 74, 58))
    d.rectangle([tx, ty, tx + 190, ty + 8], fill=(38, 56, 44))
    for i in range(6):                                                  # windows
        d.rectangle([tx + 12 + i * 30, ty + 11, tx + 30 + i * 30, ty + 20], fill=(240, 220, 150))
    for i in range(4):                                                  # wheels
        wx = tx + 22 + i * 46
        d.ellipse([wx, gy - 6, wx + 12, gy + 6], fill=(25, 25, 25))
    px = x + w - 40                                                     # border post
    d.rectangle([px, gy - 26, px + 8, gy], fill=(120, 60, 50))
    d.polygon([(px - 6, gy - 26), (px + 14, gy - 26), (px + 4, gy - 34)], fill=(150, 50, 40))


def scene_rome(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 210))
    gy = y + h - 14
    d.line([x + 6, gy, x + w - 6, gy], fill=(90, 90, 90), width=3)      # track
    tx, ty = x + 84, gy - 34                                            # stationary train
    d.rectangle([tx, ty, tx + 110, ty + 30], fill=(168, 52, 44))
    d.rectangle([tx, ty, tx + 110, ty + 9], fill=(240, 240, 235))
    for i in range(3):                                                  # windows
        d.rectangle([tx + 10 + i * 34, ty + 13, tx + 32 + i * 34, ty + 24], fill=(190, 220, 235))
    for i in range(3):                                                  # wheels
        wx = tx + 14 + i * 38
        d.ellipse([wx, gy - 6, wx + 13, gy + 7], fill=(40, 40, 40))
    bx = x + 12                                                         # strike banner
    d.line([bx, y + 8, bx, gy], fill=(110, 80, 50), width=3)
    d.rectangle([bx, y + 8, bx + 62, y + 30], fill=(250, 248, 240), outline=RED, width=2)
    f = font(SANS_BOLD, 12)
    d.text((bx + 7, y + 13), "STRIKE", font=f, fill=RED)


def scene_bolton(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 220, 204))
    bx, bw = x + 60, 150                                                # courthouse
    d.polygon([(bx - 8, y + 15), (bx + bw + 8, y + 15), (bx + bw // 2, y + 2)], fill=(105, 95, 80))
    d.rectangle([bx, y + 17, bx + bw, y + 23], fill=(90, 80, 66))
    for i in range(4):                                                  # columns
        cx = bx + 10 + i * 34
        d.rectangle([cx, y + 23, cx + 11, y + h - 12], fill=(188, 180, 162))
    d.rectangle([bx, y + h - 12, bx + bw, y + h - 4], fill=(90, 80, 66))
    gx, gy = x + w - 62, y + h - 22                                     # gavel
    d.rectangle([gx - 26, gy + 12, gx + 30, gy + 17], fill=(110, 78, 46))  # sound block
    d.line([gx, gy + 10, gx + 22, gy - 14], fill=(110, 78, 46), width=5)   # handle
    d.rectangle([gx + 14, gy - 22, gx + 34, gy - 8], fill=(140, 100, 56))   # head


def scene_yoon(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(216, 222, 230))
    cx = x + 96                                                         # scales
    d.line([cx, y + 8, cx, y + h - 10], fill=(70, 76, 88), width=4)
    d.line([cx - 44, y + 16, cx + 44, y + 16], fill=(70, 76, 88), width=4)
    for sx in (cx - 44, cx + 44):                                       # pans
        d.line([sx, y + 16, sx - 13, y + 34], fill=(70, 76, 88), width=2)
        d.line([sx, y + 16, sx + 13, y + 34], fill=(70, 76, 88), width=2)
        d.arc([sx - 15, y + 26, sx + 15, y + 42], 0, 180, fill=(150, 130, 60), width=3)
    d.rectangle([cx - 20, y + h - 12, cx + 20, y + h - 6], fill=(70, 76, 88))
    dx, dy = x + w - 78, y + 16                                         # drone
    d.rectangle([dx - 14, dy - 6, dx + 14, dy + 6], fill=(45, 50, 60))
    for ox, oy in [(-24, -14), (24, -14), (-24, 14), (24, 14)]:
        d.line([dx, dy, dx + ox, dy + oy], fill=(45, 50, 60), width=2)
        d.ellipse([dx + ox - 8, dy + oy - 3, dx + ox + 8, dy + oy + 3], outline=(45, 50, 60), width=2)
    d.ellipse([dx - 4, dy - 4, dx + 4, dy + 4], fill=RED)               # drone eye


def scene_flu(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(224, 233, 238))
    bx, by, bw, bh = x + 22, y + 6, 120, h - 12                         # hospital block
    d.rectangle([bx, by, bx + bw, by + bh], fill=(238, 240, 242), outline=(120, 130, 140), width=2)
    for r in range(3):                                                  # windows
        for c in range(4):
            d.rectangle([bx + 10 + c * 28, by + 16 + r * 9, bx + 26 + c * 28, by + 23 + r * 9],
                        fill=(170, 200, 220))
    d.rectangle([bx + 57, by + 3, bx + 63, by + 11], fill=RED)          # cross
    d.rectangle([bx + 53, by + 6, bx + 67, by + 8], fill=RED)
    pts = [(x + 168, y + h - 12), (x + 200, y + h - 18), (x + 230, y + h - 26),
           (x + 262, y + 14), (x + 292, y + 8)]                         # rising beds chart
    d.line(pts, fill=RED, width=3)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED)
    d.line([x + 168, y + h - 8, x + w - 8, y + h - 8], fill=INK, width=2)


def scene_sydney(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 232, 188))
    sx, sy, r = x + 52, y + 26, 19                                      # big sun
    d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 176, 40))
    for ang in range(0, 360, 30):
        d.line([sx, sy, sx + int(30 * math.cos(math.radians(ang))),
                sy + int(30 * math.sin(math.radians(ang)))], fill=(255, 176, 40), width=3)
    tx = x + 130                                                        # thermometer
    d.rectangle([tx, y + 8, tx + 12, y + h - 18], fill=(245, 245, 245), outline=(120, 120, 120), width=2)
    d.rectangle([tx + 3, y + 16, tx + 9, y + h - 18], fill=RED)
    d.ellipse([tx - 4, y + h - 26, tx + 16, y + h - 6], fill=RED)
    for i in range(4):
        d.line([tx + 12, y + 14 + i * 10, tx + 18, y + 14 + i * 10], fill=(120, 120, 120), width=2)
    ux, uy = x + w - 96, y + h - 26                                     # beach umbrella
    d.polygon([(ux, uy), (ux + 40, uy - 18), (ux + 80, uy)], fill=(230, 90, 70))
    d.polygon([(ux + 40, uy - 18), (ux + 56, uy), (ux + 40, uy)], fill=(245, 200, 90))
    d.line([ux + 40, uy - 18, ux + 40, y + h - 4], fill=(110, 80, 50), width=3)
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(240, 214, 150))     # sand


def scene_eu(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(208, 224, 238))
    eu = [(80, 12), (96, 5), (114, 4), (130, 10), (141, 18), (133, 29),
          (139, 38), (126, 37), (122, 46), (113, 45), (109, 35), (97, 40),
          (84, 38), (73, 45), (63, 37), (67, 27), (72, 19)]             # Europe outline
    d.polygon([(x + px, y + py) for px, py in eu], fill=(90, 130, 190), outline=(40, 80, 140))
    for px, py in [(88, 18), (104, 14), (118, 24), (96, 28), (80, 26)]:  # stars
        d.ellipse([x + px, y + py, x + px + 4, y + py + 4], fill=(250, 210, 70))
    sx, sy = x + 163, y + 14                                            # sun, clear of the chip
    d.ellipse([sx - 8, sy - 8, sx + 8, sy + 8], fill=(255, 176, 40))
    for ang in range(0, 360, 45):
        d.line([sx, sy, sx + int(12 * math.cos(math.radians(ang))),
                sy + int(12 * math.sin(math.radians(ang)))], fill=(255, 176, 40), width=2)
    tx = x + w - 24                                                     # thermometer, right edge
    d.rectangle([tx, y + 27, tx + 8, y + h - 13], fill=(245, 245, 245), outline=(120, 120, 120), width=1)
    d.rectangle([tx + 2, y + 31, tx + 6, y + h - 13], fill=RED)
    d.ellipse([tx - 2, y + h - 16, tx + 10, y + h - 4], fill=RED)
    for i in range(3):                                                  # tick marks
        d.line([tx + 8, y + 29 + i * 5, tx + 12, y + 29 + i * 5], fill=(120, 120, 120), width=1)


def scene_chess(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 218))
    bx, by, cell = x + 86, y + 8, 9                                     # board, top-down
    for r in range(4):
        for c in range(8):
            fill = (240, 238, 230) if (r + c) % 2 == 0 else (70, 74, 84)
            d.rectangle([bx + c * cell, by + r * cell, bx + (c + 1) * cell, by + (r + 1) * cell], fill=fill)
    d.rectangle([bx, by, bx + 8 * cell, by + 4 * cell], outline=INK, width=2)
    kx, ky = x + 20, y + h - 10                                         # white king
    d.polygon([(kx, ky), (kx + 20, ky), (kx + 16, ky - 16), (kx + 4, ky - 16)], fill=(245, 245, 240), outline=INK)
    d.line([kx + 10, ky - 24, kx + 10, ky - 16], fill=INK, width=3)
    d.line([kx + 5, ky - 21, kx + 15, ky - 21], fill=INK, width=3)
    kx2 = x + w - 40                                                    # black king
    d.polygon([(kx2, ky), (kx2 + 20, ky), (kx2 + 16, ky - 16), (kx2 + 4, ky - 16)], fill=(35, 38, 44))
    d.line([kx2 + 10, ky - 24, kx2 + 10, ky - 16], fill=(35, 38, 44), width=3)
    d.line([kx2 + 5, ky - 21, kx2 + 15, ky - 21], fill=(35, 38, 44), width=3)


SCENES = {
    "kyiv": scene_kyiv,
    "papua": scene_papua,
    "tunisia": scene_tunisia,
    "payrolls": scene_payrolls,
    "india": scene_india,
    "markets": scene_markets,
    "hormuz": scene_hormuz,
    "kim": scene_kim,
    "rome": scene_rome,
    "bolton": scene_bolton,
    "yoon": scene_yoon,
    "flu": scene_flu,
    "sydney": scene_sydney,
    "eu": scene_eu,
    "chess": scene_chess,
}

BADGE_FILL = {
    "OFFICIAL": (20, 35, 46),
    "CONFIRMED": (15, 111, 106),
    "REPORTED": (150, 110, 30),
    "CLAIM": (179, 53, 44),
}


def chip(d, x, y, text):
    """Figure chip, drawn top-right of a scene; (x, y) is its right-top."""
    f = font(SANS_BOLD, 12)
    tw = text_w(d, text, f)
    wch = int(tw) + 14
    d.rectangle([x - wch, y, x, y + 20], fill=RED)
    d.text((x - wch + 7, y + 3), text, font=f, fill=(255, 255, 255))
    return wch


def badge(d, x, y, text):
    """Status badge chip, drawn bottom-left of a scene."""
    f = font(SANS_BOLD, 9)
    tw = text_w(d, text, f)
    wb = int(tw) + 10
    d.rectangle([x, y, x + wb, y + 15], fill=BADGE_FILL[text])
    d.text((x + 5, y + 2), text, font=f, fill=(255, 255, 255))
    return wb


# ---------------------------------------------------------------- pin map
# True-shaped continent polygons inside a 310x140 reference box, hand-coded
# from the real coastlines: Alaska and the Hudson Bay notch on North
# America, Italy's boot and a separate UK island on Europe, Africa's Horn,
# Arabia and India's triangle on Asia, the SE-Asia islands, Australia.
CONTINENTS = [
    # North America — Alaska, Hudson Bay notch, Florida, narrowing Mexico
    [(16, 27), (26, 18), (46, 14), (68, 15), (86, 19), (97, 24),
     (92, 35), (98, 42), (105, 33), (111, 25), (120, 28), (126, 36),
     (123, 43), (117, 46), (111, 51), (107, 57), (103, 67), (99, 60),
     (89, 57), (81, 60), (79, 66), (85, 70), (93, 75), (86, 73),
     (77, 68), (70, 63), (63, 56), (55, 49), (45, 44), (35, 39),
     (25, 35), (18, 32)],
    # South America — Brazil bulge in the east, tapering to the south
    [(93, 75), (103, 73), (111, 80), (112, 89), (106, 99), (99, 110),
     (92, 122), (85, 131), (80, 124), (77, 112), (75, 99), (76, 88),
     (82, 79)],
    # Europe — Scandinavia, Iberia, Italy's boot
    [(160, 14), (173, 12), (182, 17), (186, 25), (191, 33), (193, 42),
     (187, 48), (180, 45), (178, 47), (173, 56), (168, 50), (166, 46),
     (163, 42), (157, 44), (151, 45), (146, 49), (140, 45), (141, 38),
     (146, 33), (153, 29), (157, 26), (155, 20)],
    # United Kingdom — a small island off Europe's NW coast
    [(139, 33), (141, 26), (144, 24), (147, 27), (146, 33), (143, 36)],
    # Africa — the Horn on the east coast, tapering Cape in the south
    [(146, 55), (158, 52), (172, 53), (182, 55), (188, 63), (200, 69),
     (204, 80), (192, 90), (185, 104), (177, 117), (169, 109),
     (160, 94), (154, 78), (148, 66)],
    # Madagascar — island off Africa's SE coast
    [(196, 94), (200, 100), (198, 110), (194, 104), (193, 97)],
    # Asia — Siberia's top edge, Arabia, India's triangle, the SE-Asia
    # peninsula, Korea's stub, China's bulk
    [(192, 30), (220, 14), (260, 12), (296, 16), (304, 26), (300, 38),
     (292, 46), (284, 42), (279, 47), (275, 51), (272, 46), (270, 42),
     (262, 50), (254, 54), (253, 62), (250, 70), (246, 78), (241, 68),
     (238, 60), (234, 62), (227, 74), (218, 62), (214, 57), (208, 51),
     (202, 59), (207, 64), (198, 64), (194, 53), (193, 45), (190, 40)],
    # Indonesia — Sumatra, Borneo, Java, Papua island dots
    [(238, 79), (250, 85), (252, 88), (244, 85), (237, 82)],
    [(255, 76), (265, 75), (267, 82), (258, 85), (253, 81)],
    [(253, 88), (268, 89), (268, 92), (254, 91)],
    [(276, 82), (296, 83), (297, 89), (278, 88), (274, 85)],
    # Japan — a small arc of islands NE of Korea
    [(288, 35), (294, 31), (297, 35), (292, 40), (287, 39)],
    # Australia — with its south-eastern bulge
    [(252, 100), (262, 95), (278, 94), (292, 98), (298, 106),
     (296, 114), (290, 118), (278, 116), (264, 114), (254, 108)],
    # Tasmania — a dot below Australia's SE corner
    [(293, 121), (297, 121), (295, 125)],
]

# Pin positions (card number -> (x, y) inside the map box), each placed on
# its true landmass on the polygons above and audited after the redraw.
PINS = {
    1: (186, 28),    # Kyiv - E Europe, inside the mainland's NE
    2: (286, 85),    # Wamena, Papua - centre of the Papua island, NW of Australia
    3: (156, 57),    # Mahdia, Tunisia - on Africa's north coast
    4: (103, 41),    # Washington DC - US east coast
    5: (222, 63),    # Mumbai - on India's west coast, S of the Gulf pins
    6: (257, 41),    # AI-stock rout (KOSPI) - NE China/Yellow Sea, W of pins 8/11
    7: (209, 56),    # Strait of Hormuz - the Persian Gulf notch, Arabia's NE
    8: (271, 35),    # Pyongyang - NE Asia, N of pin 11
    9: (167, 47),    # Rome - on Italy's boot, W coast
    10: (111, 51),   # Maryland - US east coast, SE of pin 4, on the coast vertex
    11: (279, 45),   # Seoul - on the Korea stub, S of pin 8
    12: (142, 29),   # London - on the UK island
    13: (293, 111),  # Sydney - Australia's SE coast, on the bulge
    14: (156, 25),   # Brussels - Low Countries, E of pin 12 across the Channel
    15: (150, 39),   # Geneva - W Europe, S of pin 14
}


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 232))
    sx = w / 310.0
    sy = h / 140.0
    for poly in CONTINENTS:
        pts = [(x + px * sx, y + py * sy) for px, py in poly]
        d.polygon(pts, fill=(168, 188, 150), outline=(110, 130, 95))
    f = font(SANS_BOLD, 8)
    for n, (px, py) in PINS.items():
        cx, cy = x + px * sx, y + py * sy
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED, outline=(255, 255, 255), width=1)
        label = str(n)
        tw = text_w(d, label, f)
        d.text((cx - tw / 2, cy - 5), label, font=f, fill=(255, 255, 255))


# ---------------------------------------------------------------- layout

def hero_card(d, story, x, y, w):
    scene_h = 104
    SCENES[story["scene"]](d, x, y, w, scene_h)
    chip(d, x + w - 5, y + 5, story["chip"])
    badge(d, x + 5, y + scene_h - 20, story["badge"])
    cy = y + scene_h + 3
    f_tag = font(SANS_BOLD, 10)
    d.text((x, cy), story["tag"], font=f_tag, fill=RED)
    f_src = font(SANS, 9)
    src = story["source"]
    assert text_w(d, story["tag"], f_tag) + text_w(d, src, f_src) <= w, \
        f"hero {story['n']} tag/source collide"
    d.text((x + w - text_w(d, src, f_src), cy + 1), src, font=f_src, fill=GREY)
    cy += 13
    f_head = font(SERIF_BOLD, 20)
    lines = fit_block(d, story["headline"], f_head, w, 2, 22, f"hero {story['n']} headline")
    cy = draw_lines(d, lines, x, cy, f_head, 22, INK)
    f_fact = font(SANS, 10.5)
    lines = fit_block(d, story["fact"], f_fact, w, 2, 12, f"hero {story['n']} fact")
    cy = draw_lines(d, lines, x, cy, f_fact, 12, INK)
    f_why = font(SANS, 10)
    why = "WHY: " + story["why"]
    lines = fit_block(d, why, f_why, w, 2, 12, f"hero {story['n']} why")
    cy = draw_lines(d, lines, x, cy, f_why, 12, (60, 60, 60))
    return cy


def small_card(d, story, x, y, w):
    scene_h = 52
    SCENES[story["scene"]](d, x, y, w, scene_h)
    chip(d, x + w - 4, y + 4, story["chip"])
    badge(d, x + 4, y + scene_h - 19, story["badge"])
    cy = y + scene_h + 2
    f_tag = font(SANS_BOLD, 9)
    tag = f"{story['n']} · {story['tag']}"
    f_src = font(SANS, 8.5)
    src = story["source"]
    assert text_w(d, tag, f_tag) + text_w(d, src, f_src) <= w, \
        f"card {story['n']} tag/source collide"
    d.text((x, cy), tag, font=f_tag, fill=RED)
    d.text((x + w - text_w(d, src, f_src), cy + 1), src, font=f_src, fill=GREY)
    cy += 12
    f_head = font(SERIF_BOLD, 15)
    lines = fit_block(d, story["headline"], f_head, w, 2, 16, f"card {story['n']} headline")
    cy = draw_lines(d, lines, x, cy, f_head, 16, INK)
    f_fact = font(SANS, 10)
    lines = fit_block(d, story["fact"], f_fact, w, 3, 11.5, f"card {story['n']} fact")
    cy = draw_lines(d, lines, x, cy, f_fact, 11.5, INK)
    return cy


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    total, regions, nfields = stories.counts()
    assert total == 42, f"story count {total} != 42"

    # ---- masthead (0..94)
    d.rectangle([0, 0, W, 94], fill=NAVY)
    f_small = font(SANS_BOLD, 12)
    d.text((MARGIN, 6), "T H E   W O R L D   I N   O N E   D A Y", font=f_small, fill=(240, 220, 170))
    f_title = font(SERIF_BOLD, 58)
    title = "Friday 4 December 2026"
    assert text_w(d, title, f_title) <= 800, "masthead title too wide"
    d.text((MARGIN, 21), title, font=f_title, fill=CREAM)
    f_strap = font(SANS, 11.5)
    assert text_w(d, stories.STRAPLINE, f_strap) <= 800, "strapline too wide"
    d.text((MARGIN + 1, 80), stories.STRAPLINE, font=f_strap, fill=(210, 205, 190))
    f_rb = font(SANS_BOLD, 13)
    for i, line in enumerate(["42 STORIES", "6 CONTINENTS", "TIMES UTC"]):
        tw = text_w(d, line, f_rb)
        d.text((W - MARGIN - tw, 12 + i * 24), line, font=f_rb, fill=CREAM)
    d.line([826, 8, 826, 86], fill=(90, 105, 118), width=2)

    # ---- KPI strip (98..156)
    ky = 98
    d.rectangle([MARGIN, ky, W - MARGIN, ky + 58], fill=CREAM, outline=LIGHT_LINE, width=1)
    col_w = CONTENT_W / 6.0
    f_num = font(SERIF_BOLD, 36)
    f_sup = font(SANS_BOLD, 13)
    f_lab = font(SANS, 9.5)
    for i, (figure, sup, label) in enumerate(stories.KPIS):
        cx = MARGIN + i * col_w + 10
        d.text((cx, ky + 3), figure, font=f_num, fill=RED)
        fw = text_w(d, figure, f_num)
        d.text((cx + fw + 2, ky + 5), sup, font=f_sup, fill=INK)
        lines = fit_block(d, label, f_lab, col_w - 16, 1, 12, f"kpi {i} label")
        draw_lines(d, lines, cx, ky + 43, f_lab, 12, INK)
        if i:
            d.line([MARGIN + i * col_w, ky + 6, MARGIN + i * col_w, ky + 52],
                   fill=LIGHT_LINE, width=1)

    # ---- timeline strip (160..186)
    ty = 160
    d.rectangle([0, ty, W, ty + 26], fill=TEAL)
    f_tl = font(SANS_BOLD, 11.5)
    d.text((MARGIN, ty + 6), "TIMELINE UTC", font=f_tl, fill=(255, 255, 255))
    f_tle = font(SANS, 11.5)
    entries = "  ·  ".join(stories.TIMELINE)
    ex = MARGIN + text_w(d, "TIMELINE UTC", f_tl) + 14
    assert ex + text_w(d, entries, f_tle) <= W - MARGIN, "timeline too wide"
    d.text((ex, ty + 6), entries, font=f_tle, fill=(225, 245, 242))

    # ---- heroes (192..414)
    hy = 192
    hero_w = (CONTENT_W - 2 * 10) // 3
    for i, story in enumerate(stories.HEROES):
        hx = MARGIN + i * (hero_w + 10)
        end = hero_card(d, story, hx, hy, hero_w)
        assert end <= 416, f"hero {story['n']} overflows: ends {end}"
    d.line([MARGIN, 418, W - MARGIN, 418], fill=LIGHT_LINE, width=1)

    # ---- cards (424..811), 3 rows x 4; rows 1-2 carry 3-line facts
    card_w = (CONTENT_W - 3 * 8) // 4
    row_heights = [133, 133, 121]
    cy = 424
    for idx, story in enumerate(stories.CARDS):
        r, c = divmod(idx, 4)
        if c == 0 and idx:
            cy += row_heights[r - 1]
        cx = MARGIN + c * (card_w + 8)
        end = small_card(d, story, cx, cy, card_w)
        assert end <= cy + row_heights[r], f"card {story['n']} overflows row: ends {end}"
    d.line([MARGIN, 815, W - MARGIN, 815], fill=LIGHT_LINE, width=1)

    # ---- bottom band (819..984)
    by = 819
    f_band = font(SANS_BOLD, 12)
    d.text((MARGIN, by), "WHERE IT HAPPENED", font=f_band, fill=INK)
    draw_map(d, MARGIN, by + 18, 280, 140)
    ax = MARGIN + 294
    aw = W - MARGIN - ax
    d.text((ax, by), "ALSO ON FRIDAY 4 DECEMBER", font=f_band, fill=INK)
    region_order = ["Europe", "Asia-Pacific", "North America", "Middle East",
                    "Africa", "South America", "Global"]
    tally = " · ".join(f"{r} {regions[r]}" for r in region_order)
    f_tally = font(SANS, 9.5)
    assert text_w(d, tally, f_tally) <= aw, "region tally too wide"
    d.text((ax, by + 15), tally, font=f_tally, fill=GREY)
    f_also = font(SANS, 9.2)
    colw = (aw - 14) / 2.0
    half = (len(stories.ALSO) + 1) // 2
    columns = [stories.ALSO[:half], stories.ALSO[half:]]
    for ci, column in enumerate(columns):
        cx = ax + ci * (colw + 14)
        ly = by + 28
        for n, _region, _field, text, source in column:
            line = f"{n} {text} - {source}"
            lines = fit_block(d, line, f_also, colw, 1, 9.8, f"also {n}")
            ly = draw_lines(d, lines, cx, ly, f_also, 9.8, INK)
        assert ly <= by + 166, f"also column {ci} overflows: ends {ly}"

    # ---- date-check band (987..1011)
    dy = 987
    f_dc = font(SANS, 9.5)
    lines = fit_block(d, stories.DATECHECK, f_dc, CONTENT_W, 2, 12, "datecheck")
    draw_lines(d, lines, MARGIN, dy, f_dc, 12, (70, 70, 70))

    # ---- footer (1012..1024)
    f_ft = font(SANS, 8)
    left = stories.LEGEND + "   Drawings are illustrations, not photos."
    right = "THE WORLD IN ONE DAY - Friday 4 December 2026 · 42 stories · sources as labelled"
    assert text_w(d, left, f_ft) + text_w(d, right, f_ft) + 16 <= CONTENT_W, "footer collides"
    d.text((MARGIN, 1013), left, font=f_ft, fill=GREY)
    d.text((W - MARGIN - text_w(d, right, f_ft), 1013), right, font=f_ft, fill=GREY)

    return img, total, regions, nfields


def main():
    img, total, regions, nfields = render()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG", optimize=True)
    size = os.path.getsize(out)
    assert size <= 1024 * 1024, f"entry.png too big: {size}"
    carded = len(stories.HEROES) + len(stories.CARDS)
    print(f"stories={total} carded={carded} also={len(stories.ALSO)} "
          f"regions={regions} fields={nfields} entry.png={size} bytes")
    print(f"region_tally_sum={sum(regions.values())}")


if __name__ == "__main__":
    main()
