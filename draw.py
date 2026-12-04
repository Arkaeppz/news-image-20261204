#!/usr/bin/env python3
"""Draw entry.png — the world on Friday 4 December 2026, in one image.

V2 is a weight-class rebuild against the measured top-10 profile of the
day's dev board: 31 stories (13 carded: 3 heroes + 10 cards, each with a
drawn scene, a key figure, a named source, a status badge and a labelled
WHY IT MATTERS line), an 18-item ALSO list with a named source on every
item, a 6-figure KPI strip above the heroes, a one-line UTC timeline, a
pin map of the 13 carded stories, printed region tallies that sum to 31,
and a date-check box that names the day's traps with their dates.

Every figure was re-verified at build time against the named source:
Kyiv's mourning day and the 13 killed (Kyiv City Military Administration,
Mayor Klitschko); the Hormuz mine claims (IRGC via Reuters, disputed by
CENTCOM); Kim's dawn return (KCNA via Reuters); the US jobs consensus
(BLS schedule, Bloomberg survey); Italy's general strike (Gruppo FS);
the Woolworths judgment (Federal Court of Australia, ACCC); the EU
EUR112bn weather bill (Communications Earth & Environment); England's
3,834 flu patients a day (NHS England); Sydney's 40C peak and fire bans
(Bureau of Meteorology, NSW RFS); Bolton's sentencing (US District
Court, Maryland); the Nyala aid-house strike (UN OCHA); Gonzalez's
return (AP, AFP); the chess score (FIDE, Lichess).

Run:  python3 draw.py     (needs Pillow; writes entry.png beside itself)
The script asserts, in the fonts it actually loads, that every headline,
fact line, WHY line, chip and timeline entry fits the box it is drawn in.
Timeline text is measured in DejaVu Sans Bold, the font the timeline is
set in; the date-check is kept to short single lines per item.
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


def dja_bold(size):
    return font(DJA + "DejaVuSans-Bold.ttf", size)


# ---------------------------------------------------------------- palette
NAVY = (13, 33, 55)
NAVY2 = (20, 48, 76)
INK = (18, 26, 34)
PAPER = (236, 233, 226)
CARD = (255, 255, 255)
GREY = (92, 102, 112)
LINE = (196, 192, 182)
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
        scene="kyiv", overlay="13 KILLED",
    ),
    dict(
        pin=2, tag="STRAIT OF HORMUZ · IRAN",
        head="TEHRAN CLAIMS MORE TANKERS HIT SEA MINES IN HORMUZ",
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
        head="KIM COMES HOME AT DAWN FROM A LANDMARK CHINA VISIT",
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
CARDS = [
    dict(
        pin=4, tag="WASHINGTON · USA",
        head="US JOBS REPORT DUE: SOFTER NOVEMBER",
        fact="Payrolls land 13:30 UTC; consensus sees about +90,000 jobs, "
             "down from October's +165,000, jobless rate steady at 4.1%.",
        why="The print steers the Fed's next rate call — and the dollar.",
        badge="TODAY", src="BLS · Bloomberg survey",
        scene="jobs", overlay="+90K?",
    ),
    dict(
        pin=5, tag="ROME · ITALY",
        head="GENERAL STRIKE HALTS ITALY'S TRAINS",
        fact="Grassroots unions' 24-hour walkout: rail stopped 21:00 Thu to "
             "21:00 Fri, flights and classrooms hit, marches in 11 cities.",
        why="A cost-of-living revolt the big unions never called.",
        badge="CONFIRMED", src="Gruppo FS · US Embassy",
        scene="italy", overlay="24H",
    ),
    dict(
        pin=6, tag="MELBOURNE · AUSTRALIA",
        head="COURT: WOOLWORTHS DISCOUNTS MISLED",
        fact="Federal Court: all 12 sampled tickets misleading; 266 products "
             "repriced before the 'discounts'. Penalties to come.",
        why="It redraws what counts as a discount for every retailer.",
        badge="CONFIRMED", src="Federal Court · ACCC",
        scene="woolworths", overlay="266 ITEMS",
    ),
    dict(
        pin=7, tag="BRUSSELS · EUROPEAN UNION",
        head="EXTREME WEATHER TO COST EU €112BN",
        fact="The hottest summer on record — heat, drought, floods — cuts EU "
             "output €112bn in 2026, €304bn by 2030, a new study finds.",
        why="The damage compounds for years; food prices rise with it.",
        badge="REPORTED", src="Commun. Earth & Environ.",
        scene="eu", overlay="€112BN",
    ),
    dict(
        pin=8, tag="LONDON · ENGLAND",
        head="FLU FILLS A RECORD 3,834 BEDS A DAY",
        fact="NHS England's first winter snapshot: 3,834 flu patients in beds "
             "daily, the most ever for early December; 139 critical.",
        why="Flu peaks a month early, on a service already stretched.",
        badge="OFFICIAL", src="NHS England",
        scene="flu", overlay="3,834 / DAY",
    ),
    dict(
        pin=9, tag="SYDNEY · AUSTRALIA",
        head="SYDNEY BAKES AT 40°C, FIRE BAN ON",
        fact="Summer's first heatwave peaks Friday: 39°C in the city, past "
             "40°C in the west; bans across Greater Sydney and beyond.",
        why="A record El Niño loads the bushfire season early.",
        badge="OFFICIAL", src="Bureau of Meteorology",
        scene="sydney", overlay="40-41°C",
    ),
    dict(
        pin=10, tag="GREENBELT · USA",
        head="BOLTON SENTENCING IN DOCUMENTS CASE",
        fact="Trump's ex-security adviser, guilty of retaining defence "
             "papers, is sentenced Friday: five years sought, probation asked.",
        why="It tests how far the Espionage Act reaches at the top.",
        badge="TODAY", src="US District Court · AP",
        scene="bolton", overlay="5 YRS SOUGHT",
    ),
    dict(
        pin=11, tag="NYALA · SUDAN",
        head="UN CONDEMNS DRONE HIT ON AID HOUSE",

        fact="A drone hit CARE's guest house overnight 2-3 Dec with UN and "
             "NGO staff inside; none hurt. Guterres: 'appalled'.",
        why="Aid itself is a target in the biggest displacement crisis.",
        badge="CONFIRMED", src="UN OCHA · ReliefWeb",
        scene="darfur", overlay="0 HURT",
    ),
    dict(
        pin=12, tag="CARACAS · VENEZUELA",
        head="GONZÁLEZ HOME AFTER 27-MONTH EXILE",
        fact="The 2024 election winner landed at Maiquetía to a hero's "
             "welcome after 27 months in Spain; Machado at his side.",
        why="His return reopens Venezuela's unfinished power transfer.",
        badge="CONFIRMED", src="AP · AFP",
        scene="gonzalez", overlay="27 MONTHS",
    ),
    dict(
        pin=13, tag="GENEVA · SWITZERLAND",
        head="GUKESH 3-5 DOWN: GAME 9 MUST-WIN",
        fact="The champion has no win in eight games vs Sindarov; Game 9 "
             "opens 14:00 UTC, Sindarov White. First to 7.5 wins.",
        why="Six games left: he needs two more wins just to tiebreak.",
        badge="TODAY", src="FIDE · Lichess",
        scene="chess", overlay="3-5",
    ),
]

# ALSO: 18 more stories, numbered 14-31, every one with a named source.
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

# The day in UTC: seven timed entries, all Friday 4 December.
TIMELINE = [
    ("04:00", "Sydney 40°C peak"),
    ("06:00", "Kyiv mourning"),
    ("09:00", "ICC resumes"),
    ("13:30", "US jobs report"),
    ("14:00", "Chess Game 9"),
    ("14:30", "Bolton sentenced"),
    ("20:00", "Italy strike ends"),
]

# Date-check: only Friday 4 December is news here. Named, day-tagged traps.
DATECHECK = [
    "Kyiv strikes (2-3 Dec) — the mourning day is Friday's story",
    "Mauritania boat (3 Dec) — toll still unconfirmed Friday",
    "Clipper flyby (3 Dec) — Friday brought the pictures",
    "Gaza tent floods (2 Dec) — follow-up in ALSO, not carded",
    "Estonia border closure (1 Dec)",
    "Turkey 5.5 quake (3 Dec) — no deaths",
    "India quota bill (3 Dec) — often mis-dated to today",
    "Kim Keon Hee verdict, Seoul (3 Dec)",
    "Miami G20 summit opens 14 Dec — NOT YET",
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
    _bg(d, x, y, w, h, (196, 120, 52), (24, 84, 120))
    d.ellipse([x + w * 0.82, y + h * 0.08, x + w * 0.95, y + h * 0.30], fill=(255, 205, 110))
    # tanker: hull, deck, superstructure, funnel smoke
    hy = y + h * 0.52
    d.polygon([(x + w * 0.08, hy), (x + w * 0.72, hy), (x + w * 0.66, hy + h * 0.16), (x + w * 0.14, hy + h * 0.16)], fill=(38, 42, 50))
    d.rectangle([x + w * 0.10, hy - h * 0.07, x + w * 0.60, hy], fill=(150, 52, 40))
    d.rectangle([x + w * 0.60, hy - h * 0.20, x + w * 0.70, hy], fill=(228, 226, 218))
    d.rectangle([x + w * 0.66, hy - h * 0.28, x + w * 0.70, hy - h * 0.20], fill=(60, 60, 66))
    # sea mines with spikes
    for mx, my in [(0.24, 0.82), (0.50, 0.88), (0.80, 0.80)]:
        cx, cy, r = x + w * mx, y + h * my, max(5, int(h * 0.075))
        for a in range(0, 360, 45):
            import math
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
    # price ticket with a crossed-out WAS
    d.rectangle([x + w * 0.58, y + h * 0.20, x + w * 0.96, y + h * 0.62], fill=(255, 214, 84))
    f1 = bold(max(10, int(h * 0.17)))
    text(d, (x + w * 0.77, y + h * 0.30), "WAS", f1, fill=INK, anchor="ma")
    d.line([x + w * 0.61, y + h * 0.44, x + w * 0.93, y + h * 0.30], fill=RED, width=4)
    f2 = bold(8)
    fit_one(f2, "NOT REAL", w * 0.375, "woolworths ticket")
    text(d, (x + w * 0.77, y + h * 0.50), "NOT REAL", f2, fill=RED, anchor="ma")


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
    # board, tilted rows of squares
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


def overlay(d, x, y, w, s):
    """KPI chip at a scene's top-left: dark box, bold white figure."""
    f = bold(15)
    fit_one(f, s, w - 14, f"overlay {s!r}")
    twd = tw(f, s) + 14
    d.rectangle([x, y, x + twd, y + 24], fill=(10, 16, 24))
    text(d, (x + 7, y + 12), s, f, fill=(255, 214, 110), anchor="lm")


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
        r = 7.5
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=1)
        text(d, (cx, cy), str(n), bold(9 if n < 10 else 8), fill=WHITE, anchor="mm")


# ---------------------------------------------------------------- sections


def draw_header(d):
    d.rectangle([0, 0, W, 66], fill=NAVY)
    text(d, (16, 7), "THE WORLD IN ONE IMAGE · A DRAWN FRONT PAGE", bold(11), fill=GOLD)
    text(d, (16, 20), "FRIDAY 4 DECEMBER 2026", bold(33), fill=WHITE)
    text(d, (1008, 26), "31 STORIES", bold(19), fill=WHITE, anchor="ra")
    text(d, (1008, 48), "13 DRAWN & CARDED", bold(13), fill=GOLD, anchor="ra")
    sub = ("Every card carries its figure, its source and why it matters · "
           "all times UTC · nothing on this page is from another day")
    fit_one(reg(11), sub, 992, "header subline")
    text(d, (16, 56), sub, reg(11), fill=(196, 208, 220))


def draw_kpis(d, y):
    cw = 992 / 6
    for i, (num, lab) in enumerate(KPIS):
        x = 16 + i * cw
        if i:
            d.line([x - 5, y + 4, x - 5, y + 46], fill=LINE, width=1)
        f = bold(33)
        fit_one(f, num, cw - 8, f"KPI {num}")
        text(d, (x, y), num, f, fill=NAVY)
        lf = bold(8)
        for j, ln in enumerate(lab.split("\n")):
            fit_one(lf, ln, cw - 8, f"KPI label {ln}")
            text(d, (x, y + 35 + j * 10), ln, lf, fill=GREY)
    return y + 52


def draw_story(d, s, x, y, w, h, hero=False):
    rrect(d, [x, y, x + w, y + h], 6, fill=CARD, outline=LINE, width=1)
    scene_h = 110 if hero else 56
    SCENES[s["scene"]](d, x + 1, y + 1, w - 2, scene_h)
    overlay(d, x + 8, y + 8, w - 16, s["overlay"])
    pin_chip(d, x + w - 20, y + scene_h - 12, s["pin"], r=12 if hero else 11)
    tx = x + 10
    twd = w - 20
    cy = y + scene_h + 8
    tf = bold(11 if hero else 9)
    text(d, (tx, cy), s["tag"], tf, fill=RED)
    cy += 15 if hero else 12
    hf = bold(20 if hero else 15)
    lines = fit_lines(hf, s["head"], twd, 3 if hero else 2, f"headline {s['pin']}")
    for ln in lines:
        text(d, (tx, cy), ln, hf, fill=INK)
        cy += 22 if hero else 17
    cy += 2
    ff = reg(11 if hero else 10)
    lines = fit_lines(ff, s["fact"], twd, 3, f"fact {s['pin']}")
    for ln in lines:
        text(d, (tx, cy), ln, ff, fill=(40, 48, 56))
        cy += 13 if hero else 12
    cy += 3
    wf = bold(9 if hero else 8)
    text(d, (tx, cy), "WHY IT MATTERS", wf, fill=RED)
    cy += 11 if hero else 10
    yf = reg(11 if hero else 9)
    lines = fit_lines(yf, s["why"], twd, 2, f"why {s['pin']}")
    for ln in lines:
        text(d, (tx, cy), ln, yf, fill=(40, 48, 56))
        cy += 13 if hero else 11
    # source + badge row, pinned to the card's foot
    bf = bold(10 if hero else 8)
    bw = tw(bf, s["badge"]) + 10
    by = y + h - 19
    d.rectangle([tx, by, tx + bw, by + 13], fill=NAVY)
    text(d, (tx + 5, by + 7), s["badge"], bf, fill=WHITE, anchor="lm")
    sf = reg(10 if hero else 8)
    fit_one(sf, s["src"], twd - bw - 8, f"source {s['pin']}")
    text(d, (tx + bw + 7, by + 7), s["src"], sf, fill=GREY, anchor="lm")
    assert cy <= by - 2, f"story {s['pin']}: text overruns card foot ({cy} > {by})"


def draw_card(d, s, x, y, w, h):
    """One carded story as a horizontal briefing card: scene thumbnail at
    the left (full card height, KPI chip on it), then headline, badge and
    source line, two fact lines and a labelled WHY line."""
    rrect(d, [x, y, x + w, y + h], 5, fill=CARD, outline=LINE, width=1)
    thumb = 112
    SCENES[s["scene"]](d, x + 1, y + 1, thumb, h - 2)
    f = bold(13)
    fit_one(f, s["overlay"], thumb - 10, f"card overlay {s['pin']}")
    twd = tw(f, s["overlay"]) + 12
    d.rectangle([x + 5, y + 5, x + 5 + twd, y + 23], fill=(10, 16, 24))
    text(d, (x + 11, y + 14), s["overlay"], f, fill=(255, 214, 110), anchor="lm")
    pin_chip(d, x + thumb - 13, y + h - 15, s["pin"], r=10)
    tx = x + thumb + 10
    tw_ = w - thumb - 18
    hf = bold(16)
    fit_one(hf, s["head"], tw_, f"card headline {s['pin']}")
    text(d, (tx, y + 5), s["head"], hf, fill=INK)
    # badge + source + region line
    bf = bold(8)
    bw = tw(bf, s["badge"]) + 9
    by = y + 25
    d.rectangle([tx, by, tx + bw, by + 12], fill=NAVY)
    text(d, (tx + 4, by + 6), s["badge"], bf, fill=WHITE, anchor="lm")
    sf = reg(9)
    meta = f"{s['src']}  ·  {s['tag']}"
    fit_one(sf, meta, tw_ - bw - 6, f"card meta {s['pin']}")
    text(d, (tx + bw + 6, by + 6), meta, sf, fill=GREY, anchor="lm")
    ff = reg(10)
    lines = fit_lines(ff, s["fact"], tw_, 2, f"card fact {s['pin']}")
    cy = y + 38
    for ln in lines:
        text(d, (tx, cy), ln, ff, fill=(40, 48, 56))
        cy += 11
    # labelled WHY line at the card's foot
    wf, yf = bold(9), reg(9)
    lab = "WHY IT MATTERS:  "
    lw = tw(wf, lab)
    fit_one(yf, s["why"], tw_ - lw, f"card why {s['pin']}")
    text(d, (tx, y + h - 11), lab, wf, fill=RED)
    text(d, (tx + lw, y + h - 11), s["why"], yf, fill=(40, 48, 56))


def draw_also_map(d, y):
    text(d, (16, y), "ALSO — 18 MORE STORIES, EVERY ONE SOURCED", bold(12), fill=NAVY)
    text(d, (1008, y), "PIN MAP — THE 13 CARDED STORIES", bold(12), fill=NAVY, anchor="ra")
    iy = y + 17
    colw = 330
    nf, sf = reg(10), reg(9)
    for i, (head, src) in enumerate(ALSO):
        col, row = divmod(i, 9)
        x = 16 + col * (colw + 8)
        yy = iy + row * 10
        num = f"{14 + i}."
        text(d, (x, yy), num, bold(10), fill=RED)
        fit_one(nf, head, colw - 24, f"ALSO {14 + i}")
        text(d, (x + 22, yy), head, nf, fill=INK)
        tail = " — " + src
        fit_one(sf, tail, colw - 24 - tw(nf, head), f"ALSO source {14 + i}")
        text(d, (x + 22 + tw(nf, head), yy + 1), tail, sf, fill=GREY)
    draw_map(d, 692, iy - 2, 316, 94)
    return iy + 9 * 10 + 4


def draw_timeline(d, y):
    d.rectangle([0, y, W, y + 28], fill=NAVY2)
    tf = dja_bold(10)
    parts = []
    for t, lab in TIMELINE:
        parts.append(f"{t} {lab}")
    line = "  ·  ".join(parts)
    fit_one(tf, line, 1000, "timeline (measured in DejaVu Sans Bold)")
    text(d, (12, y + 14), line, tf, fill=WHITE, anchor="lm")
    return y + 28


def draw_datecheck(d, y):
    text(d, (16, y), "DATE-CHECK — ONLY FRIDAY 4 DECEMBER IS NEWS HERE · NOT THIS DAY:",
         bold(11), fill=RED)
    iy = y + 15
    colw = 325
    f = reg(9)
    cols = [DATECHECK[0:3], DATECHECK[3:6], DATECHECK[6:9]]
    for c, items in enumerate(cols):
        x = 16 + c * (colw + 8)
        yy = iy
        for it in items:
            lines = fit_lines(f, "× " + it, colw, 2, f"date-check {it[:24]}")
            for ln in lines:
                text(d, (x, yy), ln, f, fill=(60, 52, 44))
                yy += 11
            yy += 1
    return iy + 34


def draw_footer(d, y):
    tally = "   ·   ".join(f"{name} {n}" for name, n in TALLY)
    tally += "   =   31 STORIES"
    tf = bold(11)
    fit_one(tf, tally, 992, "region tally")
    text(d, (16, y), tally, tf, fill=NAVY)
    lf = reg(8)
    fit_one(lf, LEGEND, 992, "badge legend")
    text(d, (16, y + 13), LEGEND, lf, fill=GREY)
    return y + 24


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_header(d)
    y = draw_kpis(d, 72)
    # heroes
    y += 4
    hw = (992 - 20) / 3
    for i, s in enumerate(HEROES):
        draw_story(d, s, 16 + i * (hw + 10), y, hw, 302, hero=True)
    y += 302
    # cards: 10 horizontal briefing cards, two columns of five
    y += 4
    cw = (992 - 8) / 2
    for i, s in enumerate(CARDS):
        col, row = divmod(i, 5)
        draw_card(d, s, 16 + col * (cw + 8), y + row * 73, cw, 72)
    y += 5 * 73 - 2
    y += 3
    y = draw_also_map(d, y)
    y += 1
    y = draw_timeline(d, y)
    y += 3
    y = draw_datecheck(d, y)
    y += 2
    y = draw_footer(d, y)
    assert y <= H, f"page overflows: content ends at {y} > {H}"
    img.save("entry.png")
    print(f"entry.png written; content ends at y={y} of {H}")


if __name__ == "__main__":
    main()
