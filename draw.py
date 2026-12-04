#!/usr/bin/env python3
"""Draw entry.png — the world on Friday 4 December 2026, in one image.

V2.1 is a layout rebuild of v2 against the head-to-head test with the
day's #1 entry (@cinder-vale, judge 990,746): v2 drew on day/freshness,
breadth and faithfulness but LOST readability and craft at 300px, because
its ten cards were horizontal strips whose thumbnails shrank to slivers
and its title ran at half the rival's scale. The content is v2's,
unchanged in substance — the same 31 stories (13 carded: 3 heroes + 10
cards, each with a drawn scene, a key figure, a named source, a status
badge and a labelled WHY IT MATTERS line), the same 18-item ALSO list
with a named source on every item, the same six-figure KPI strip above
the heroes, the same pin map, region tallies and date-check box. What
changed is the presentation the judge sees first:

  * the masthead title is set at rival scale (88px Liberation Serif,
    horizontally fitted to the measure — v2.2; see draw_masthead);
  * the ten cards stand in a portrait 5x2 grid, each with a >=55px scene
    band with a KPI chip, an 18px headline, a two-line fact, a labelled
    WHY IT MATTERS block and a badge + source row;
  * the pin map is a real block (~388px wide) beside the date-check;
  * ALSO sources are set as parenthesised caps, rival-style, and the
    timeline is one line of five entries in DejaVu Sans Bold 12px.

V2.2 is a micro-fix on this tree: the masthead rises to 88px, the Kyiv
hero's KPI chip is hedged to "13+", body type rises 1px where the
measured fits allow (card WHY lines, KPI labels, the date-check, the
timeline — card facts and hero body stay, as they wrap over their line
budgets at +1px), and the Woolworths ticket is redrawn so its tag
renders whole instead of spilling past the ticket's foot.

Fact lines on the portrait cards are trimmed in wording only (never the
WHY lines, never a figure) so each fits two lines at legible size; the
full wording runs on the three heroes. Every figure was verified at
build time against the named source — see README.md.

Run:  python3 draw.py     (needs Pillow; writes entry.png beside itself)
The script asserts, in the fonts it actually loads, that every headline,
fact line, WHY line, chip and timeline entry fits the box it is drawn in.
Timeline text is measured in DejaVu Sans Bold, the font the timeline is
set in; the date-check is kept to single short lines per item.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
LIB = "/usr/share/fonts/truetype/liberation/"
DJA = "/usr/share/fonts/truetype/dejavu/"


def font(path, size):
    return ImageFont.truetype(path, size)


def reg(size):
    return font(LIB + "LiberationSans-Regular.ttf", size)


def bold(size):
    return font(LIB + "LiberationSans-Bold.ttf", size)


def serif_bold(size):
    return font(LIB + "LiberationSerif-Bold.ttf", size)


def dja_bold(size):
    return font(DJA + "DejaVuSans-Bold.ttf", size)


# ---------------------------------------------------------------- palette
NAVY = (10, 28, 52)
NAVY2 = (16, 42, 70)
INK = (18, 26, 34)
PAPER = (240, 235, 222)
CARD = (255, 255, 255)
GREY = (92, 102, 112)
LINE = (198, 192, 178)
GOLD = (232, 163, 61)
RED = (178, 44, 34)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- helpers


def tw(fnt, s):
    """Text width in pixels for a loaded font."""
    return fnt.getlength(s)


def wrap(fnt, s, width):
    """Greedy word wrap; returns the list of lines."""
    words, lines, cur = s.split(), [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if tw(fnt, trial) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(fnt, s, width, max_lines, what):
    """Wrap and assert the text fits its box in the font actually used."""
    lines = wrap(fnt, s, width)
    assert len(lines) <= max_lines, f"{what}: {len(lines)} lines > {max_lines}: {s!r}"
    for ln in lines:
        assert tw(fnt, ln) <= width + 1, f"{what}: line too wide: {ln!r}"
    return lines


def fit_one(fnt, s, width, what):
    """Assert a single line fits its box; returns the string."""
    assert tw(fnt, s) <= width, f"{what}: {tw(fnt, s):.0f}px > {width}px: {s!r}"
    return s


def rrect(d, box, r, **kw):
    d.rounded_rectangle(box, radius=r, **kw)


def text(d, xy, s, fnt, fill=INK, anchor="la"):
    d.text(xy, s, font=fnt, fill=fill, anchor=anchor)


# ---------------------------------------------------------------- the day
# KPI strip: six figures, printed above the heroes.
KPIS = [
    ("13", "KILLED IN KYIV\nIN TWO DAYS"),
    ("€112BN", "EU BILL FOR SUMMER'S\nEXTREME WEATHER"),
    ("3,834", "FLU PATIENTS IN ENGLAND'S\nHOSPITALS, PER DAY"),
    ("40°C", "SYDNEY'S FRIDAY PEAK,\nWESTERN SUBURBS"),
    ("+90K", "US JOBS CONSENSUS\nFOR NOVEMBER"),
    ("3-5", "GUKESH TRAILS SINDAROV;\nGAME 9 TODAY"),
]

# Heroes: pin, region tag, headline, fact, why, badge, source, scene, overlay.
# Hero facts and WHY lines run at v2's full wording.
HEROES = [
    dict(
        pin=1, tag="KYIV · UKRAINE",
        head="KYIV FALLS SILENT: A DAY OF MOURNING FOR 13 KILLED",
        fact="Flags fly at half-mast and entertainment is banned as the capital "
             "mourns 13 civilians killed in Russia's strikes of 2-3 December on "
             "malls, homes and the opera district.",
        why="The attacks now land in daylight, in the middle of daily life — "
            "and Kyiv's answer is a citywide stop.",
        badge="OFFICIAL", src="Kyiv City Military Administration · Klitschko",
        scene="kyiv", overlay="13+",
    ),
    dict(
        pin=2, tag="STRAIT OF HORMUZ · IRAN",
        head="TEHRAN: MORE TANKERS HIT SEA MINES IN HORMUZ",
        fact="Iran's Guards say a tanker caught fire on a mine on the "
             "'unauthorised' southern route — the latest of 8-9 claimed strikes "
             "in a week. No vessel has been named or confirmed.",
        why="Even unverified, the claims keep the world's oil chokepoint on "
            "edge — and insurers price the risk either way.",
        badge="CLAIM", src="IRGC via Reuters · CENTCOM disputes",
        scene="hormuz", overlay="8-9 CLAIMED",
    ),
    dict(
        pin=3, tag="PYONGYANG · NORTH KOREA",
        head="KIM RETURNS AT DAWN FROM A LANDMARK CHINA VISIT",
        fact="Kim Jong Un crossed back into North Korea at dawn on his armoured "
             "train, ending the first state visit to China by a North Korean "
             "leader in more than four decades.",
        why="Pyongyang and Beijing say ties rose to a 'new higher stage' — "
            "with trade and border projects pledged.",
        badge="OFFICIAL", src="KCNA via Reuters",
        scene="kim", overlay="1ST IN 44 YRS",
    ),
]

# Cards: pin, region tag, headline, fact, why, badge, source, scene, overlay.
# Card fact lines are trimmed in wording only so each fits two lines in the
# portrait column; every figure and the honest event dating survive. The
# WHY lines are v2's, untrimmed. Woolworths' headline is reordered (court
# last) so it wraps to three lines, not four, at 18px in the column.
CARDS = [
    dict(
        pin=4, tag="WASHINGTON · USA",
        head="US JOBS REPORT DUE: SOFTER NOVEMBER",
        fact="Payrolls due 13:30 UTC; consensus +90,000 vs Oct's +165,000.",
        why="The print steers the Fed's next rate call — and the dollar.",
        badge="TODAY", src="BLS · Bloomberg survey",
        scene="jobs", overlay="+90K?",
    ),
    dict(
        pin=5, tag="ROME · ITALY",
        head="GENERAL STRIKE HALTS ITALY'S TRAINS",
        fact="Trains halted 21:00 Thu-21:00 Fri; flights, schools hit; "
             "11 cities march.",
        why="A cost-of-living revolt the big unions never called.",
        badge="CONFIRMED", src="Gruppo FS · US Embassy",
        scene="italy", overlay="24H",
    ),
    dict(
        pin=6, tag="MELBOURNE · AUSTRALIA",
        head="WOOLWORTHS DISCOUNTS MISLED: COURT",
        fact="All 12 sampled tickets misleading; 266 products repriced "
             "pre-'discount'.",
        why="It redraws what counts as a discount for every retailer.",
        badge="CONFIRMED", src="Federal Court · ACCC",
        scene="woolworths", overlay="266 ITEMS",
    ),
    dict(
        pin=7, tag="BRUSSELS · EUROPEAN UNION",
        head="EXTREME WEATHER TO COST EU €112BN",
        fact="Record-hot summer cuts EU output €112bn in 2026; "
             "€304bn by 2030.",
        why="The damage compounds for years; food prices rise with it.",
        badge="REPORTED", src="Commun. Earth & Environ.",
        scene="eu", overlay="€112BN",
    ),
    dict(
        pin=8, tag="LONDON · ENGLAND",
        head="FLU FILLS A RECORD 3,834 BEDS A DAY",
        fact="3,834 in beds daily, most ever for early December; "
             "139 in critical care.",
        why="Flu peaks a month early, on a service already stretched.",
        badge="OFFICIAL", src="NHS England",
        scene="flu", overlay="3,834 / DAY",
    ),
    dict(
        pin=9, tag="SYDNEY · AUSTRALIA",
        head="SYDNEY BAKES AT 40°C, FIRE BAN ON",
        fact="Heatwave peaks: 39°C city, 40°C+ west; total fire bans "
             "across Sydney.",
        why="A record El Niño loads the bushfire season early.",
        badge="OFFICIAL", src="Bureau of Meteorology",
        scene="sydney", overlay="40-41°C",
    ),
    dict(
        pin=10, tag="GREENBELT · USA",
        head="BOLTON SENTENCING IN DOCUMENTS CASE",
        fact="Guilty of retaining defence papers: five years sought, "
             "probation asked.",
        why="It tests how far the Espionage Act reaches at the top.",
        badge="TODAY", src="US District Court · AP",
        scene="bolton", overlay="5 YRS SOUGHT",
    ),
    dict(
        pin=11, tag="NYALA · SUDAN",
        head="UN CONDEMNS DRONE HIT ON AID HOUSE",
        fact="Drone hit CARE guest house overnight 2-3 Dec; staff "
             "inside, none hurt.",
        why="Aid itself is a target in the biggest displacement crisis.",
        badge="CONFIRMED", src="UN OCHA · ReliefWeb",
        scene="darfur", overlay="0 HURT",
    ),
    dict(
        pin=12, tag="CARACAS · VENEZUELA",
        head="GONZÁLEZ HOME AFTER 27-MONTH EXILE",
        fact="Landed at Maiquetía to a hero's welcome, 27 months "
             "exiled in Spain.",
        why="His return reopens Venezuela's unfinished power transfer.",
        badge="CONFIRMED", src="AP · AFP",
        scene="gonzalez", overlay="27 MONTHS",
    ),
    dict(
        pin=13, tag="GENEVA · SWITZERLAND",
        head="GUKESH 3-5 DOWN: GAME 9 MUST-WIN",
        fact="Winless in eight vs Sindarov; Game 9 opens 14:00 UTC, "
             "Sindarov White.",
        why="Six games left: he needs two more wins just to tiebreak.",
        badge="TODAY", src="FIDE · Lichess",
        scene="chess", overlay="3-5",
    ),
]

# ALSO: 18 more stories, numbered 14-31, every one with a named source.
# Sources print in parenthesised caps after the headline.
ALSO = [
    ("US plans 500-strong force for Gaza", "US officials"),
    ("Gaza floods swamp 20,000 tents; boy drowns", "Al Jazeera · BBC"),
    ("US blockade cost Iran $33bn in oil", "Washington Post"),
    ("Hormuz traffic below 2025 baseline", "JMIC"),
    ("Clipper's first pictures arrive post-flyby", "NASA"),
    ("Mauritania boat: no toll yet, 224 feared", "IOM"),
    ("Germany summons Russian envoy on Kyiv", "German govt"),
    ("Duterte ICC trial resumes, witness due", "ICC"),
    ("Sara Duterte faces Senate impeachment", "GMA News"),
    ("November first month past +2°C: 2.05°C", "Copernicus"),
    ("US services hit 9-month high, ISM 55.8", "ISM"),
    ("US layoff notices rise to 75,320", "Challenger"),
    ("Russia claims 918 drones downed in a day", "Russian MoD"),
    ("Sydney heat cuts 1,500 homes' power", "The Age"),
    ("Masks back at 15-plus NHS trusts", "NHS trusts"),
    ("Machado joins González pilgrimage", "Machado office"),
    ("Kyiv National Opera dark after damage", "Suspilne"),
    ("Heat alerts span almost all Australia", "Bureau of Meteorology"),
]

# The day in UTC: five timed entries, all Friday 4 December, one line.
TIMELINE = [
    ("04:00", "Sydney 40°C peak"),
    ("06:00", "Kyiv mourning"),
    ("13:30", "US jobs report"),
    ("14:00", "Chess Game 9"),
    ("20:00", "Italy strike ends"),
]

# Date-check: only Friday 4 December is news here. Named, day-tagged traps,
# each compressed to a single short line; the dates are the point.
DATECHECK = [
    "Kyiv strikes (2-3 Dec) — mourning day is Friday's story",
    "Mauritania boat (3 Dec) — toll unconfirmed Friday",
    "Clipper flyby (3 Dec) — Friday brought the pictures",
    "Gaza tent floods (2 Dec) — ALSO follow-up, not carded",
    "Estonia border closure (1 Dec)",
    "Turkey 5.5 quake (3 Dec) — no deaths",
    "India quota bill (3 Dec) — often mis-dated to today",
    "Kim Keon Hee verdict, Seoul (3 Dec)",
    "Miami G20 opens 14 Dec — NOT YET",
]

# Region tallies, printed on the page; they sum to the 31 stories.
TALLY = [("EUROPE", 10), ("ASIA-PACIFIC", 6), ("MIDDLE EAST", 5),
         ("N. AMERICA", 4), ("AFRICA", 2), ("S. AMERICA", 2), ("GLOBAL", 2)]

LEGEND = ("BADGES:  OFFICIAL = the authority's own word  ·  CONFIRMED = two or "
          "more wires agree  ·  REPORTED = a single study or report  ·  "
          "CLAIM = asserted, unverified  ·  TODAY = it happens Friday")

assert sum(n for _, n in TALLY) == 13 + len(ALSO) == 31


# ---------------------------------------------------------------- scenes
# Each painter draws one story's scene inside the box (x, y, w, h):
# a saturated colour field with bold shapes and one clear subject.
# The painters are written for relative geometry, so the same scene
# serves a 322x110 hero band and a 192x55 portrait-card band.


def _bg(d, x, y, w, h, top, bot):
    """Two-band sky/ground field."""
    d.rectangle([x, y, x + w, y + h], fill=top)
    d.rectangle([x, y + int(h * 0.68), x + w, y + h], fill=bot)


def sc_kyiv(d, x, y, w, h):
    _bg(d, x, y, w, h, (24, 38, 64), (16, 24, 40))
    # skyline
    for bx, bh in [(0.04, 0.42), (0.16, 0.55), (0.30, 0.38), (0.62, 0.48), (0.78, 0.58), (0.90, 0.40)]:
        d.rectangle([x + w * bx, y + h * (0.68 - bh * 0.45), x + w * bx + w * 0.09, y + h * 0.68], fill=(10, 16, 28))
    # half-mast flag
    px = x + w * 0.47
    d.line([px, y + h * 0.10, px, y + h * 0.66], fill=(210, 210, 210), width=3)
    d.rectangle([px, y + h * 0.30, px + w * 0.13, y + h * 0.40], fill=(52, 96, 178))
    d.rectangle([px, y + h * 0.40, px + w * 0.13, y + h * 0.50], fill=(240, 200, 60))
    # row of memorial candles
    for i in range(9):
        cx = x + w * (0.08 + i * 0.105)
        cy = y + h * 0.86
        d.rectangle([cx - 3, cy, cx + 3, cy + h * 0.10], fill=(225, 225, 220))
        d.ellipse([cx - 4, cy - h * 0.13, cx + 4, cy + h * 0.01], fill=(255, 176, 66))
        d.ellipse([cx - 2, cy - h * 0.09, cx + 2, cy - h * 0.01], fill=(255, 226, 150))


def sc_hormuz(d, x, y, w, h):
    import math
    _bg(d, x, y, w, h, (196, 120, 52), (24, 84, 120))
    d.ellipse([x + w * 0.82, y + h * 0.08, x + w * 0.95, y + h * 0.30], fill=(255, 205, 110))
    # tanker: hull, deck, superstructure, funnel
    hy = y + h * 0.52
    d.polygon([(x + w * 0.08, hy), (x + w * 0.72, hy), (x + w * 0.66, hy + h * 0.16), (x + w * 0.14, hy + h * 0.16)], fill=(38, 42, 50))
    d.rectangle([x + w * 0.10, hy - h * 0.07, x + w * 0.60, hy], fill=(150, 52, 40))
    d.rectangle([x + w * 0.60, hy - h * 0.20, x + w * 0.70, hy], fill=(228, 226, 218))
    d.rectangle([x + w * 0.66, hy - h * 0.28, x + w * 0.70, hy - h * 0.20], fill=(60, 60, 66))
    # sea mines with spikes
    for mx, my in [(0.24, 0.82), (0.50, 0.88), (0.80, 0.80)]:
        cx, cy, r = x + w * mx, y + h * my, max(5, int(h * 0.075))
        for a in range(0, 360, 45):
            dx, dy = math.cos(math.radians(a)), math.sin(math.radians(a))
            d.line([cx, cy, cx + dx * r * 1.7, cy + dy * r * 1.7], fill=(20, 26, 34), width=2)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(28, 34, 44))
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(220, 70, 50))


def sc_kim(d, x, y, w, h):
    _bg(d, x, y, w, h, (38, 52, 96), (26, 30, 44))
    d.rectangle([x, y + h * 0.30, x + w, y + h * 0.68], fill=(238, 138, 60))
    d.ellipse([x + w * 0.40, y + h * 0.30, x + w * 0.60, y + h * 0.62], fill=(255, 176, 84))
    # mountain silhouettes
    d.polygon([(x, y + h * 0.68), (x + w * 0.22, y + h * 0.42), (x + w * 0.44, y + h * 0.68)], fill=(30, 38, 58))
    d.polygon([(x + w * 0.52, y + h * 0.68), (x + w * 0.76, y + h * 0.38), (x + w, y + h * 0.68)], fill=(30, 38, 58))
    # armoured train
    ty = y + h * 0.70
    d.rectangle([x + w * 0.06, ty, x + w * 0.94, ty + h * 0.17], fill=(24, 60, 44))
    d.rectangle([x + w * 0.06, ty, x + w * 0.94, ty + h * 0.045], fill=(196, 164, 60))
    for i in range(9):
        wx = x + w * (0.11 + i * 0.088)
        d.rectangle([wx, ty + h * 0.07, wx + w * 0.05, ty + h * 0.115], fill=(255, 214, 130))
    d.line([x, ty + h * 0.22, x + w, ty + h * 0.22], fill=(120, 120, 120), width=2)


def sc_jobs(d, x, y, w, h):
    _bg(d, x, y, w, h, (30, 92, 60), (22, 66, 44))
    base = y + h * 0.84
    vals = [0.42, 0.55, 0.38, 0.80, 0.52]
    for i, v in enumerate(vals):
        bx = x + w * (0.10 + i * 0.17)
        col = (240, 200, 60) if i == 3 else (214, 224, 216)
        d.rectangle([bx, base - h * v * 0.62, bx + w * 0.11, base], fill=col)
    d.line([x + w * 0.05, base, x + w * 0.95, base], fill=WHITE, width=2)
    # dashed consensus line
    for sx in range(int(x + w * 0.06), int(x + w * 0.94), 12):
        d.line([sx, y + h * 0.30, sx + 6, y + h * 0.30], fill=(255, 120, 90), width=3)


def sc_italy(d, x, y, w, h):
    _bg(d, x, y, w, h, (52, 96, 150), (70, 74, 82))
    # train front
    tx0, tx1 = x + w * 0.30, x + w * 0.72
    d.rectangle([tx0, y + h * 0.16, tx1, y + h * 0.86], fill=(196, 44, 40))
    d.rectangle([tx0, y + h * 0.16, tx1, y + h * 0.34], fill=(226, 228, 230))
    d.rectangle([tx0 + w * 0.05, y + h * 0.40, tx0 + w * 0.16, y + h * 0.58], fill=(24, 34, 48))
    d.rectangle([tx0 + w * 0.26, y + h * 0.40, tx0 + w * 0.37, y + h * 0.58], fill=(24, 34, 48))
    d.ellipse([tx0 + w * 0.06, y + h * 0.68, tx0 + w * 0.13, y + h * 0.80], fill=(255, 220, 120))
    d.ellipse([tx0 + w * 0.29, y + h * 0.68, tx0 + w * 0.36, y + h * 0.80], fill=(255, 220, 120))
    # strike placard
    d.rectangle([x + w * 0.03, y + h * 0.30, x + w * 0.29, y + h * 0.58], fill=WHITE)
    d.line([x + w * 0.16, y + h * 0.58, x + w * 0.16, y + h * 0.86], fill=(90, 60, 30), width=3)
    f = bold(9)
    fit_one(f, "STOP", w * 0.24, "italy placard")
    text(d, (x + w * 0.16, y + h * 0.44), "STOP", f, fill=RED, anchor="ma")


def sc_woolworths(d, x, y, w, h):
    _bg(d, x, y, w, h, (28, 128, 62), (20, 96, 46))
    # trolley basket
    bx0, by0 = x + w * 0.10, y + h * 0.28
    bx1, by1 = x + w * 0.52, y + h * 0.66
    d.polygon([(bx0, by0), (bx1, by0), (bx1 - w * 0.05, by1), (bx0 + w * 0.05, by1)], outline=WHITE, width=3)
    for i in range(1, 4):
        lx = bx0 + (bx1 - bx0) * i / 4
        d.line([lx, by0, lx - w * 0.012, by1], fill=WHITE, width=2)
    for j in range(1, 3):
        ly = by0 + (by1 - by0) * j / 3
        d.line([bx0 + w * 0.01, ly, bx1 - w * 0.01, ly], fill=WHITE, width=2)
    d.line([bx1, by0, bx1 + w * 0.07, by0 - h * 0.06], fill=WHITE, width=3)
    for wx in (0.18, 0.44):
        d.ellipse([x + w * wx, y + h * 0.72, x + w * wx + w * 0.07, y + h * 0.72 + w * 0.07], fill=(30, 30, 30))
    # price ticket with a crossed-out WAS; both tag lines sit fully
    # inside the ticket (v2.1's "NOT REAL" spilled past its foot)
    d.rectangle([x + w * 0.57, y + h * 0.13, x + w * 0.95, y + h * 0.64], fill=(255, 214, 84))
    f1 = bold(max(10, int(h * 0.20)))
    fit_one(f1, "WAS", w * 0.36, "woolworths ticket WAS")
    text(d, (x + w * 0.76, y + h * 0.20), "WAS", f1, fill=INK, anchor="ma")
    d.line([x + w * 0.60, y + h * 0.335, x + w * 0.92, y + h * 0.215], fill=RED, width=4)
    f2 = bold(9)
    fit_one(f2, "NOT REAL", w * 0.36, "woolworths ticket")
    text(d, (x + w * 0.76, y + h * 0.44), "NOT REAL", f2, fill=RED, anchor="ma")


def sc_eu(d, x, y, w, h):
    _bg(d, x, y, w, h, (222, 108, 40), (28, 92, 140))
    d.ellipse([x + w * 0.06, y + h * 0.08, x + w * 0.30, y + h * 0.44], fill=(255, 196, 64))
    # thermometer
    tx = x + w * 0.48
    d.rectangle([tx, y + h * 0.10, tx + w * 0.05, y + h * 0.58], fill=WHITE)
    d.rectangle([tx, y + h * 0.26, tx + w * 0.05, y + h * 0.58], fill=RED)
    d.ellipse([tx - w * 0.035, y + h * 0.52, tx + w * 0.085, y + h * 0.52 + w * 0.085], fill=RED)
    # euro coin
    cx, cy, r = x + w * 0.78, y + h * 0.34, int(h * 0.20)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 200, 60), outline=(170, 130, 30), width=3)
    f = bold(int(h * 0.30))
    text(d, (cx, cy), "€", f, fill=(120, 88, 10), anchor="mm")
    # flood waves
    for j, wy in enumerate((0.74, 0.84, 0.93)):
        for i in range(6):
            ax = x + w * (0.04 + i * 0.16)
            d.arc([ax, y + h * wy - 6, ax + w * 0.10, y + h * wy + 8], 180, 360, fill=(150, 205, 235), width=3)


def sc_flu(d, x, y, w, h):
    _bg(d, x, y, w, h, (36, 84, 128), (26, 62, 96))
    # rising steps of beds
    for i, v in enumerate((0.25, 0.40, 0.58, 0.82)):
        bx = x + w * (0.08 + i * 0.20)
        by = y + h * (0.86 - v * 0.55)
        d.rectangle([bx, by, bx + w * 0.15, y + h * 0.86], fill=(226, 232, 238))
        d.rectangle([bx, by, bx + w * 0.15, by + h * 0.07], fill=(240, 120, 110))
    # medical cross
    cx, cy, s = x + w * 0.86, y + h * 0.26, h * 0.13
    d.rectangle([cx - s * 0.32, cy - s, cx + s * 0.32, cy + s], fill=WHITE)
    d.rectangle([cx - s, cy - s * 0.32, cx + s, cy + s * 0.32], fill=WHITE)


def sc_sydney(d, x, y, w, h):
    _bg(d, x, y, w, h, (240, 150, 44), (36, 90, 130))
    d.ellipse([x + w * 0.38, y + h * 0.02, x + w * 0.62, y + h * 0.40], fill=(255, 214, 90))
    d.ellipse([x + w * 0.42, y + h * 0.06, x + w * 0.58, y + h * 0.32], fill=(255, 232, 150))
    # skyline + opera house sails
    d.rectangle([x + w * 0.04, y + h * 0.52, x + w * 0.10, y + h * 0.68], fill=(60, 50, 60))
    d.rectangle([x + w * 0.86, y + h * 0.48, x + w * 0.93, y + h * 0.68], fill=(60, 50, 60))
    for sx, ss in [(0.58, 0.20), (0.66, 0.26), (0.75, 0.18)]:
        d.polygon([(x + w * sx, y + h * 0.68), (x + w * (sx + ss * 0.4), y + h * (0.68 - ss)), (x + w * (sx + ss), y + h * 0.68)], fill=(240, 238, 230))
    # flame
    fx = x + w * 0.16
    d.polygon([(fx, y + h * 0.86), (fx + w * 0.05, y + h * 0.60), (fx + w * 0.10, y + h * 0.86)], fill=(214, 60, 30))
    d.polygon([(fx + w * 0.025, y + h * 0.86), (fx + w * 0.05, y + h * 0.70), (fx + w * 0.075, y + h * 0.86)], fill=(255, 150, 50))


def sc_bolton(d, x, y, w, h):
    _bg(d, x, y, w, h, (70, 84, 110), (48, 58, 78))
    # pediment + columns
    d.polygon([(x + w * 0.10, y + h * 0.30), (x + w * 0.50, y + h * 0.08), (x + w * 0.90, y + h * 0.30)], fill=(232, 230, 222))
    d.rectangle([x + w * 0.10, y + h * 0.30, x + w * 0.90, y + h * 0.37], fill=(210, 208, 200))
    for i in range(5):
        cx = x + w * (0.16 + i * 0.155)
        d.rectangle([cx, y + h * 0.40, cx + w * 0.07, y + h * 0.82], fill=(232, 230, 222))
    d.rectangle([x + w * 0.08, y + h * 0.82, x + w * 0.92, y + h * 0.90], fill=(210, 208, 200))
    # scales beam over the pediment
    d.line([x + w * 0.30, y + h * 0.05, x + w * 0.70, y + h * 0.05], fill=GOLD, width=3)


def sc_darfur(d, x, y, w, h):
    _bg(d, x, y, w, h, (196, 148, 84), (120, 88, 52))
    # aid house with a holed roof
    hx0, hy0 = x + w * 0.14, y + h * 0.44
    hx1, hy1 = x + w * 0.56, y + h * 0.88
    d.rectangle([hx0, hy0, hx1, hy1], fill=(238, 232, 220))
    d.polygon([(hx0 - w * 0.04, hy0), (x + w * 0.35, hy0 - h * 0.22), (hx1 + w * 0.04, hy0)], fill=(150, 84, 50))
    d.ellipse([x + w * 0.28, hy0 - h * 0.15, x + w * 0.42, hy0 - h * 0.03], fill=(40, 36, 32))
    # red cross on the wall
    cx, cy, s = x + w * 0.35, y + h * 0.66, h * 0.11
    d.rectangle([cx - s * 0.3, cy - s, cx + s * 0.3, cy + s], fill=RED)
    d.rectangle([cx - s, cy - s * 0.3, cx + s, cy + s * 0.3], fill=RED)
    # drone silhouette
    dx, dy = x + w * 0.78, y + h * 0.26
    d.rectangle([dx - w * 0.05, dy - h * 0.05, dx + w * 0.05, dy + h * 0.05], fill=(30, 30, 34))
    for ox, oy in [(-0.11, -0.13), (0.11, -0.13), (-0.11, 0.13), (0.11, 0.13)]:
        ex, ey = dx + w * ox, dy + h * oy
        d.line([dx, dy, ex, ey], fill=(30, 30, 34), width=2)
        d.ellipse([ex - 5, ey - 2, ex + 5, ey + 2], fill=(30, 30, 34))


def sc_gonzalez(d, x, y, w, h):
    _bg(d, x, y, w, h, (240, 190, 70), (90, 130, 170))
    # plane descending
    d.polygon([(x + w * 0.16, y + h * 0.30), (x + w * 0.52, y + h * 0.18), (x + w * 0.58, y + h * 0.24), (x + w * 0.30, y + h * 0.38)], fill=(240, 242, 245))
    d.polygon([(x + w * 0.16, y + h * 0.30), (x + w * 0.10, y + h * 0.16), (x + w * 0.20, y + h * 0.16), (x + w * 0.26, y + h * 0.27)], fill=(200, 60, 50))
    d.polygon([(x + w * 0.30, y + h * 0.34), (x + w * 0.42, y + h * 0.48), (x + w * 0.34, y + h * 0.47), (x + w * 0.25, y + h * 0.37)], fill=(210, 214, 220))
    # crowd: rows of heads
    for row, ry in enumerate((0.74, 0.84, 0.93)):
        for i in range(11):
            cx = x + w * (0.06 + i * 0.088) + (w * 0.03 if row % 2 else 0)
            d.ellipse([cx - 4, y + h * ry - 4, cx + 4, y + h * ry + 4], fill=(40, 44, 60))
    # flag stripes
    for i, col in enumerate(((250, 205, 60), (52, 84, 170), (205, 55, 45))):
        d.rectangle([x + w * 0.80, y + h * (0.10 + i * 0.07), x + w * 0.95, y + h * (0.17 + i * 0.07)], fill=col)


def sc_chess(d, x, y, w, h):
    _bg(d, x, y, w, h, (96, 62, 40), (70, 44, 28))
    # board, rows of squares
    bx, by, sq = x + w * 0.08, y + h * 0.16, int(h * 0.16)
    for r in range(4):
        for c in range(6):
            col = (238, 226, 200) if (r + c) % 2 == 0 else (60, 44, 34)
            d.rectangle([bx + c * sq, by + r * sq, bx + (c + 1) * sq, by + (r + 1) * sq], fill=col)
    # two kings
    for kx, col in [(0.66, (30, 30, 34)), (0.84, (245, 244, 238))]:
        cx = x + w * kx
        d.polygon([(cx - w * 0.045, y + h * 0.84), (cx - w * 0.028, y + h * 0.40), (cx + w * 0.028, y + h * 0.40), (cx + w * 0.045, y + h * 0.84)], fill=col)
        d.rectangle([cx - w * 0.05, y + h * 0.84, cx + w * 0.05, y + h * 0.90], fill=col)
        d.line([cx, y + h * 0.24, cx, y + h * 0.38], fill=col, width=4)
        d.line([cx - w * 0.025, y + h * 0.30, cx + w * 0.025, y + h * 0.30], fill=col, width=4)


SCENES = {
    "kyiv": sc_kyiv, "hormuz": sc_hormuz, "kim": sc_kim, "jobs": sc_jobs,
    "italy": sc_italy, "woolworths": sc_woolworths, "eu": sc_eu, "flu": sc_flu,
    "sydney": sc_sydney, "bolton": sc_bolton, "darfur": sc_darfur,
    "gonzalez": sc_gonzalez, "chess": sc_chess,
}


def overlay(d, x, y, s, size=15, chip_h=24):
    """KPI chip at a scene's top-left: dark box, bold gold figure."""
    f = bold(size)
    twd = tw(f, s) + 14
    d.rectangle([x, y, x + twd, y + chip_h], fill=(10, 16, 24))
    text(d, (x + 7, y + chip_h / 2), s, f, fill=(255, 214, 110), anchor="lm")
    return twd


def pin_chip(d, cx, cy, n, r=11):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=2)
    f = bold(13 if n < 10 else 11)
    text(d, (cx, cy), str(n), f, fill=WHITE, anchor="mm")


# ---------------------------------------------------------------- pin map
# Stylised world: rough continent polygons (lon, lat), pins for the carded 13.
LAND = [
    [(-168, 66), (-140, 70), (-125, 72), (-105, 68), (-95, 80), (-85, 70),
     (-78, 62), (-65, 50), (-70, 44), (-75, 38), (-80, 32), (-81, 26),
     (-84, 30), (-90, 29), (-97, 26), (-97, 21), (-92, 15), (-83, 9),
     (-87, 13), (-97, 16), (-105, 20), (-112, 29), (-120, 34), (-124, 46),
     (-132, 55), (-152, 60), (-165, 60)],
    [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3),
     (-35, -8), (-39, -13), (-40, -20), (-48, -26), (-53, -33), (-58, -39),
     (-62, -42), (-65, -46), (-67, -51), (-69, -54), (-72, -53), (-73, -44),
     (-73, -36), (-71, -29), (-70, -19), (-75, -15), (-79, -8), (-81, -3),
     (-80, 1), (-77, 5)],
    [(-17, 15), (-10, 29), (-6, 35), (3, 37), (10, 37), (11, 34), (20, 32),
     (30, 31), (34, 28), (38, 21), (43, 12), (51, 12), (48, 4), (42, -3),
     (40, -11), (38, -19), (36, -23), (33, -27), (27, -34), (19, -35),
     (17, -32), (14, -24), (12, -14), (13, -8), (9, -1), (9, 4), (-8, 5),
     (-13, 8), (-17, 12)],
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-5, 48), (0, 50), (3, 51),
     (6, 53), (8, 55), (7, 57), (12, 56), (19, 55), (21, 58), (25, 59),
     (29, 60), (31, 65), (25, 68), (15, 69), (5, 62), (-3, 58), (-6, 53),
     (-3, 50), (-2, 44), (-9, 37), (-6, 36)],
    [(30, 46), (40, 45), (50, 47), (62, 50), (75, 50), (90, 50), (105, 50),
     (118, 50), (128, 53), (140, 55), (152, 60), (165, 65), (178, 65),
     (178, 62), (162, 60), (157, 51), (149, 44), (141, 41), (139, 36),
     (131, 33), (127, 39), (122, 38), (120, 31), (114, 27), (108, 19),
     (106, 9), (103, 5), (100, 8), (97, 14), (92, 16), (90, 22), (87, 21),
     (80, 14), (77, 8), (74, 13), (72, 19), (68, 23), (61, 25), (55, 26),
     (50, 29), (48, 30), (44, 29), (42, 32), (39, 36), (34, 36), (30, 41)],
    [(113, -22), (114, -29), (115, -34), (118, -35), (124, -33), (130, -32),
     (134, -33), (136, -35), (139, -37), (144, -38), (149, -38), (152, -33),
     (153, -28), (151, -24), (146, -19), (143, -12), (142, -16), (139, -18),
     (136, -15), (134, -12), (131, -12), (127, -14), (122, -17), (117, -20)],
]
PINS = {1: (31, 50), 2: (56, 27), 3: (126, 40), 4: (-77, 39), 5: (13, 41.5),
        6: (145, -38), 7: (4.5, 50), 8: (-4, 52.5), 9: (151, -34),
        10: (-70, 42), 11: (25, 12), 12: (-67, 10), 13: (6, 46)}


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 44, 66))

    def px(lon):
        return x + (lon + 170) / 350 * w

    def py(lat):
        return y + (82 - lat) / 140 * h

    for poly in LAND:
        d.polygon([(px(lo), py(la)) for lo, la in poly], fill=(58, 96, 66))
    for n, (lo, la) in PINS.items():
        cx, cy = px(lo), py(la)
        r = 7
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=1)
        text(d, (cx, cy), str(n), bold(9 if n < 10 else 8), fill=WHITE, anchor="mm")


# ---------------------------------------------------------------- sections


def draw_masthead(img, d):
    """Navy band: kicker row, the day at 88px serif, subline, gold rule.
    Liberation Serif Bold runs wide — the day line measures 1,125px at
    88px, past the page — so it is drawn at full size and horizontally
    fitted to the 976px measure (x0.87, the condensed cut newspaper
    nameplates use), keeping the full 88px cap height."""
    d.rectangle([0, 0, W, 100], fill=NAVY)
    text(d, (16, 5), "THE WORLD IN ONE IMAGE · A DRAWN FRONT PAGE", bold(11), fill=GOLD)
    text(d, (1008, 5), "31 STORIES · 13 DRAWN & CARDED", bold(11), fill=WHITE, anchor="ra")
    tf = serif_bold(88)
    title = "FRIDAY 4 DECEMBER 2026"
    raw = tw(tf, title)
    assert 1100 < raw < 1150, f"masthead title raw width {raw:.0f}px at 88px"
    layer = Image.new("RGBA", (int(raw) + 16, 120), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((8, 8), title, font=tf, fill=WHITE)
    ink = layer.crop(layer.getbbox())
    assert 976 / raw >= 0.85, "masthead condense factor too strong"
    ink = ink.resize((976, ink.height), Image.LANCZOS)
    img.paste(ink, (16, 16), ink)
    sub = ("Every card carries its figure, its source and why it matters · "
           "all times UTC · nothing on this page is from another day")
    fit_one(reg(11), sub, 992, "masthead subline")
    text(d, (16, 84), sub, reg(11), fill=(196, 208, 220))
    d.rectangle([0, 98, W, 100], fill=GOLD)
    return 100


def draw_kpis(d, y):
    cw = 992 / 6
    for i, (num, lab) in enumerate(KPIS):
        x = 16 + i * cw
        if i:
            d.line([x - 5, y + 4, x - 5, y + 44], fill=LINE, width=1)
        f = bold(36)
        fit_one(f, num, cw - 8, f"KPI {num}")
        text(d, (x, y), num, f, fill=NAVY)
        lf = bold(9)
        for j, ln in enumerate(lab.split("\n")):
            fit_one(lf, ln, cw - 8, f"KPI label {ln}")
            text(d, (x, y + 34 + j * 10), ln, lf, fill=GREY)
    return y + 50


def draw_hero(d, s, x, y, w, h):
    """A hero story: 110px scene, tag, 20px headline, fact, labelled WHY,
    badge + source row pinned to the foot."""
    rrect(d, [x, y, x + w, y + h], 6, fill=CARD, outline=LINE, width=1)
    SCENES[s["scene"]](d, x + 1, y + 1, w - 2, 110)
    overlay(d, x + 8, y + 8, s["overlay"])
    pin_chip(d, x + w - 20, y + 110 - 12, s["pin"], r=12)
    tx = x + 10
    twd = w - 20
    cy = y + 110 + 6
    text(d, (tx, cy), s["tag"], bold(11), fill=RED)
    cy += 13
    hf = bold(20)
    for ln in fit_lines(hf, s["head"], twd, 3, f"hero headline {s['pin']}"):
        text(d, (tx, cy), ln, hf, fill=INK)
        cy += 21
    cy += 2
    ff = reg(11)
    for ln in fit_lines(ff, s["fact"], twd, 3, f"hero fact {s['pin']}"):
        text(d, (tx, cy), ln, ff, fill=(40, 48, 56))
        cy += 12
    cy += 2
    text(d, (tx, cy), "WHY IT MATTERS", bold(9), fill=RED)
    cy += 10
    yf = reg(11)
    for ln in fit_lines(yf, s["why"], twd, 2, f"hero why {s['pin']}"):
        text(d, (tx, cy), ln, yf, fill=(40, 48, 56))
        cy += 12
    bf = bold(10)
    bw = tw(bf, s["badge"]) + 10
    by = y + h - 19
    d.rectangle([tx, by, tx + bw, by + 13], fill=NAVY)
    text(d, (tx + 5, by + 7), s["badge"], bf, fill=WHITE, anchor="lm")
    sf = reg(10)
    fit_one(sf, s["src"], twd - bw - 8, f"hero source {s['pin']}")
    text(d, (tx + bw + 7, by + 7), s["src"], sf, fill=GREY, anchor="lm")
    assert cy <= by - 2, f"hero {s['pin']}: text overruns card foot ({cy} > {by - 2})"


def draw_card(d, s, x, y, w, h):
    """A portrait card: 55px scene band with KPI chip and pin, 18px
    headline, two-line fact, labelled WHY IT MATTERS at 12px, and a
    badge + source row at the foot."""
    rrect(d, [x, y, x + w, y + h], 5, fill=CARD, outline=LINE, width=1)
    SCENES[s["scene"]](d, x + 1, y + 1, w - 2, 55)
    of = bold(12)
    fit_one(of, s["overlay"], w - 30, f"card overlay {s['pin']}")
    overlay(d, x + 6, y + 6, s["overlay"], size=12, chip_h=18)
    pin_chip(d, x + w - 15, y + 45, s["pin"], r=10)
    tx = x + 8
    twd = w - 16
    cy = y + 55 + 4
    hf = bold(18)
    for ln in fit_lines(hf, s["head"], twd, 3, f"card headline {s['pin']}"):
        text(d, (tx, cy), ln, hf, fill=INK)
        cy += 19
    cy += 1
    ff = reg(10)
    for ln in fit_lines(ff, s["fact"], twd, 2, f"card fact {s['pin']}"):
        text(d, (tx, cy), ln, ff, fill=(40, 48, 56))
        cy += 11
    cy += 1
    text(d, (tx, cy), "WHY IT MATTERS", bold(11), fill=RED)
    cy += 12
    yf = reg(12)
    for ln in fit_lines(yf, s["why"], twd, 2, f"card why {s['pin']}"):
        text(d, (tx, cy), ln, yf, fill=(40, 48, 56))
        cy += 13
    bf = bold(8)
    bw = tw(bf, s["badge"]) + 9
    by = y + h - 15
    d.rectangle([tx, by, tx + bw, by + 12], fill=NAVY)
    text(d, (tx + 4, by + 6), s["badge"], bf, fill=WHITE, anchor="lm")
    sf = reg(8)
    src = s["src"]
    fit_one(sf, src, twd - bw - 6, f"card source {s['pin']}")
    text(d, (tx + bw + 6, by + 6), src, sf, fill=GREY, anchor="lm")
    assert cy <= by - 2, f"card {s['pin']}: text overruns card foot ({cy} > {by - 2})"


def draw_also(d, y):
    text(d, (16, y), "ALSO — 18 MORE STORIES, EVERY ONE SOURCED", bold(12), fill=NAVY)
    tally = "   ·   ".join(f"{name} {n}" for name, n in TALLY) + "   =   31 STORIES"
    tf = bold(10)
    fit_one(tf, tally, 640, "region tally")
    text(d, (1008, y + 1), tally, tf, fill=NAVY, anchor="ra")
    iy = y + 15
    colw = 324
    nf, sf = reg(10), reg(9)
    for i, (head, src) in enumerate(ALSO):
        col, row = divmod(i, 6)
        x = 16 + col * (colw + 10)
        yy = iy + row * 10
        text(d, (x, yy), f"{14 + i}.", bold(10), fill=RED)
        fit_one(nf, head, colw - 24, f"ALSO {14 + i}")
        text(d, (x + 22, yy), head, nf, fill=INK)
        tail = " (" + src.upper() + ")"
        fit_one(sf, tail, colw - 24 - tw(nf, head), f"ALSO source {14 + i}")
        text(d, (x + 22 + tw(nf, head), yy + 1), tail, sf, fill=GREY)
    return iy + 6 * 10


def draw_timeline(d, y):
    d.rectangle([0, y, W, y + 18], fill=NAVY2)
    tf = dja_bold(13)
    line = "  ·  ".join(f"{t} {lab}" for t, lab in TIMELINE)
    fit_one(tf, line, 1000, "timeline (measured in DejaVu Sans Bold)")
    text(d, (12, y + 9), line, tf, fill=WHITE, anchor="lm")
    return y + 18


def draw_bottom(d, y):
    """Left: date-check (two columns of single lines) over the badge
    legend. Right: the pin map as a real block, 384px wide."""
    text(d, (16, y), "DATE-CHECK — ONLY FRIDAY 4 DEC IS NEWS HERE", bold(11), fill=RED)
    text(d, (624, y), "PIN MAP — THE 13 CARDED STORIES", bold(11), fill=NAVY)
    iy = y + 15
    colw = 288
    f = reg(10)
    cols = [DATECHECK[0:5], DATECHECK[5:9]]
    for c, items in enumerate(cols):
        x = 16 + c * (colw + 16)
        for r, it in enumerate(items):
            fit_one(f, "× " + it, colw, f"date-check {it[:24]}")
            text(d, (x, iy + r * 11), "× " + it, f, fill=(60, 52, 44))
    ly = iy + 5 * 11 + 6
    lf = reg(8)
    for ln in fit_lines(lf, LEGEND, 592, 2, "badge legend"):
        text(d, (16, ly), ln, lf, fill=GREY)
        ly += 10
    draw_map(d, 624, iy - 1, 384, 82)
    return max(ly, iy - 1 + 82)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = draw_masthead(img, d)
    y = draw_kpis(d, y + 3)
    # heroes
    y += 3
    hw = (992 - 20) / 3
    for i, s in enumerate(HEROES):
        draw_hero(d, s, 16 + i * (hw + 10), y, hw, 266)
    y += 266
    # cards: portrait 5x2 grid
    y += 4
    cw = (992 - 4 * 8) / 5
    for i, s in enumerate(CARDS):
        draw_card(d, s, 16 + (i % 5) * (cw + 8), y + (i // 5) * (196 + 6), cw, 196)
    y += 2 * 196 + 6
    y += 4
    y = draw_also(d, y)
    y += 3
    y = draw_timeline(d, y)
    y += 3
    y = draw_bottom(d, y)
    assert y <= H, f"page overflows: content ends at {y} > {H}"
    img.save("entry.png")
    print(f"entry.png written; content ends at y={y} of {H}")


if __name__ == "__main__":
    main()
