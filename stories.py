# stories.py — all story data for "The World in One Day", Friday 4 December 2026.
# Plain literals only. Every story carries: number, place tag, region, field,
# headline, fact, badge, source, figure chip. Heroes also carry a WHY line.

KPIS = [
    # (figure, superscript card number, label)
    ("62", "2", "Papua toll, police say"),
    ("23", "3", "dead off Tunisia"),
    ("13", "1", "Kyiv mourned"),
    ("-6,000", "4", "US payrolls, Nov"),
    ("6.00%", "5", "India repo rate"),
    ("41.7°", "13", "Sydney Airport"),
]

TIMELINE = [
    "01:04 Saudi intercept",
    "04:44 RBI hike",
    "06:00 Kyiv mourning",
    "13:30 US payrolls",
    "14:00 Chess Game 9",
    "20:05 TSMC $100bn",
]

HEROES = [
    {
        "n": 1,
        "tag": "KYIV · UKRAINE",
        "region": "Europe",
        "field": "War",
        "headline": "Kyiv mourns 13, then missiles return",
        "fact": "Flags at half-mast Friday for 13 killed in the 2-3 Dec "
                "strikes; ballistic missiles hit the capital again Friday evening.",
        "why": "The mourning was citywide - and the war did not pause for it.",
        "badge": "OFFICIAL",
        "source": "Kyiv City Military Administration · Reuters",
        "chip": "13",
        "scene": "kyiv",
    },
    {
        "n": 2,
        "tag": "WAMENA · INDONESIA",
        "region": "Asia-Pacific",
        "field": "Disaster",
        "headline": "Papua toll rises to 62",
        "fact": "Police said Friday 62 dead (39 in Wamena), 69 injured, "
                "11,111 displaced after days of unrest.",
        "why": "The deadliest unrest in Papua in years, sparked by a hoax.",
        "badge": "OFFICIAL",
        "source": "AP · Polri",
        "chip": "62 DEAD",
        "scene": "papua",
    },
    {
        "n": 3,
        "tag": "MAHDIA · TUNISIA",
        "region": "Africa",
        "field": "Disaster",
        "headline": "23 dead as migrant boat sinks",
        "fact": "At least 23 migrants, four of them children, died when "
                "their boat sank off Mahdia; 14 were rescued.",
        "why": "The Tunisia-Italy crossing is among the deadliest routes to Europe.",
        "badge": "CONFIRMED",
        "source": "Reuters · AFP",
        "chip": "23 DEAD",
        "scene": "tunisia",
    },
]

CARDS = [
    {
        "n": 4,
        "tag": "WASHINGTON · USA",
        "region": "North America",
        "field": "Economy",
        "headline": "US payrolls shrink by 6,000",
        "fact": "November payrolls fell 6,000 against +90,000 expected; "
                "jobless rate dipped to 4.0%.",
        "badge": "OFFICIAL",
        "source": "BLS · Reuters",
        "chip": "-6,000",
        "scene": "payrolls",
    },
    {
        "n": 5,
        "tag": "MUMBAI · INDIA",
        "region": "Asia-Pacific",
        "field": "Economy",
        "headline": "India hikes repo rate to 6.00%",
        "fact": "RBI's +50bp surprise: inflation 6.1%, growth forecast "
                "lifted to 7.5%.",
        "badge": "OFFICIAL",
        "source": "RBI · Reuters",
        "chip": "6.00%",
        "scene": "india",
    },
    {
        "n": 6,
        "tag": "MARKETS · TECH",
        "region": "Global",
        "field": "Markets",
        "headline": "AI-stock rout: KOSPI drops 5%",
        "fact": "A WSJ report that OpenAI's sales trail target hit chip "
                "stocks on three continents; Nasdaq -2.4%, Nikkei -2.7%.",
        "badge": "CONFIRMED",
        "source": "WSJ · Reuters",
        "chip": "-5.0%",
        "scene": "markets",
    },
    {
        "n": 7,
        "tag": "STRAIT OF HORMUZ · IRAN",
        "region": "Middle East",
        "field": "War",
        "headline": "Iran claims 3 tankers hit mines",
        "fact": "IRGC said Friday three tankers exploded on mines since "
                "Thursday night; no ship named, not independently verified.",
        "badge": "CLAIM",
        "source": "Reuters · IRGC",
        "chip": "CLAIM",
        "scene": "hormuz",
    },
    {
        "n": 8,
        "tag": "PYONGYANG · NORTH KOREA",
        "region": "Asia-Pacific",
        "field": "Politics",
        "headline": "Kim back home by train at dawn",
        "fact": "Kim Jong Un returned from his first state visit to China, "
                "the first by a North Korean leader in over four decades.",
        "badge": "OFFICIAL",
        "source": "KCNA · Reuters",
        "chip": "44 YRS",
        "scene": "kim",
    },
    {
        "n": 9,
        "tag": "ROME · ITALY",
        "region": "Europe",
        "field": "Politics",
        "headline": "24-hour general strike",
        "fact": "Grassroots unions halt trains, flights and schools on "
                "Friday in a cost-of-living revolt.",
        "badge": "CONFIRMED",
        "source": "Gruppo FS · US Embassy",
        "chip": "24H",
        "scene": "rome",
    },
    {
        "n": 10,
        "tag": "MARYLAND · USA",
        "region": "North America",
        "field": "Justice",
        "headline": "Bolton gets 6 months prison",
        "fact": "Trump's ex-security adviser was sentenced Friday in "
                "Maryland over classified notes; also fined $2.25 million.",
        "badge": "CONFIRMED",
        "source": "AP · Reuters",
        "chip": "6 MONTHS",
        "scene": "bolton",
    },
    {
        "n": 11,
        "tag": "SEOUL · SOUTH KOREA",
        "region": "Asia-Pacific",
        "field": "Justice",
        "headline": "Yoon's drone term cut to 23 years",
        "fact": "Appeals court cut the ex-president's sentence from 30 to "
                "23 years in the drone case.",
        "badge": "OFFICIAL",
        "source": "Yonhap",
        "chip": "23 YRS",
        "scene": "yoon",
    },
    {
        "n": 12,
        "tag": "LONDON · ENGLAND",
        "region": "Europe",
        "field": "Health",
        "headline": "Flu fills a record 3,834 beds a day",
        "fact": "Most ever for early December; 139 patients in critical care.",
        "badge": "OFFICIAL",
        "source": "NHS England",
        "chip": "3,834",
        "scene": "flu",
    },
    {
        "n": 13,
        "tag": "SYDNEY · AUSTRALIA",
        "region": "Asia-Pacific",
        "field": "Climate",
        "headline": "Sydney bakes at 41.7°C",
        "fact": "Heatwave conditions reached every mainland state on "
                "Friday; total fire bans in force.",
        "badge": "CONFIRMED",
        "source": "BoM · Reuters",
        "chip": "41.7°",
        "scene": "sydney",
    },
    {
        "n": 14,
        "tag": "BRUSSELS · EU",
        "region": "Europe",
        "field": "Climate",
        "headline": "Extreme weather to cost EU €112bn",
        "fact": "Record-hot summer cuts EU output by €112bn in 2026; "
                "€304bn by 2030.",
        "badge": "REPORTED",
        "source": "Commun. Earth & Environ.",
        "chip": "€112BN",
        "scene": "eu",
    },
    {
        "n": 15,
        "tag": "GENEVA · SWITZERLAND",
        "region": "Europe",
        "field": "Sport",
        "headline": "Sindarov leads 5½-3½",
        "fact": "Game 9 drawn Friday in Geneva; Gukesh still winless in "
                "the title match.",
        "badge": "CONFIRMED",
        "source": "FIDE",
        "chip": "5½-3½",
        "scene": "chess",
    },
]

# ALSO briefs: (number, region, field, text, source). Numbered 16-42.
ALSO = [
    (16, "Asia-Pacific", "Justice", "Woolworths discounts misled: court", "Federal Court · ACCC"),
    (17, "Africa", "War", "UN condemns drone hit on aid house, Darfur", "UN OCHA · ReliefWeb"),
    (18, "South America", "Politics", "González home after 27-month exile", "AP · AFP"),
    (19, "Europe", "Politics", "Paris: 40 nations target Russia shadow fleet", "Euronews"),
    (20, "North America", "Economy", "Canada adds 23,900 jobs; jobless 6.4%", "StatCan"),
    (21, "Asia-Pacific", "Tech", "Taiwan: TSMC adds $100bn US investment", "Reuters"),
    (22, "Middle East", "War", "Riyadh: Saudis down Houthi cruise missile late Fri", "SPA"),
    (23, "Middle East", "Disaster", "Gaza floods swamp 20,000 tents; boy drowns", "Al Jazeera · BBC"),
    (24, "Africa", "Disaster", "Mauritania boat: no toll yet, 224 feared", "IOM"),
    (25, "Asia-Pacific", "Politics", "Sara Duterte faces Senate impeachment", "GMA News"),
    (26, "Europe", "Justice", "Duterte ICC trial resumes, witness due", "ICC"),
    (27, "Middle East", "War", "US plans 500-strong force for Gaza", "US officials"),
    (28, "Middle East", "Economy", "US blockade cost Iran $33bn in oil", "Washington Post"),
    (29, "Middle East", "War", "Hormuz traffic below 2025 baseline", "JMIC"),
    (30, "North America", "Science", "Clipper's first pictures arrive post-flyby", "NASA"),
    (31, "Europe", "Politics", "Germany summons Russian envoy on Kyiv", "German govt"),
    (32, "Global", "Climate", "November first month past +2°C: 2.05°C", "Copernicus"),
    (33, "North America", "Economy", "US services hit 9-month high, ISM 55.8", "ISM"),
    (34, "North America", "Economy", "US layoff notices rise to 75,320", "Challenger"),
    (35, "Europe", "War", "Russia claims 918 drones downed in a day", "Russian MoD"),
    (36, "Asia-Pacific", "Climate", "Sydney heat cuts 1,500 homes' power", "The Age"),
    (37, "Europe", "Health", "Masks back at 15-plus NHS trusts", "NHS trusts"),
    (38, "South America", "Politics", "Machado joins González pilgrimage", "Machado office"),
    (39, "Europe", "War", "Kyiv National Opera dark after damage", "Suspilne"),
    (40, "Asia-Pacific", "Climate", "Heat alerts span almost all Australia", "Bureau of Meteorology"),
    (41, "Global", "Faith", "Faith: Hanukkah's first candle lit at sundown", "Hebcal"),
    (42, "Global", "Tech", "Tech: Bitcoin tests $50,000", "CoinDesk"),
]

# Date-check: every exclusion from the brief's list, phrasing compressed so
# the band holds two lines at 9.5px (the brief's verbatim text measures
# three lines at that size - the two constraints conflict; all ten
# exclusions and both Kyiv/Papua nuances are kept).
DATECHECK = (
    "DATE CHECK - not 4 Dec, left out: Kyiv strikes (2-3 Dec; Fri = "
    "mourning + new evening strikes) · Papua unrest began Wed (Fri: "
    "toll 62) · González landed Caracas (3 Dec) · England flu figs "
    "(3 Dec) · Huang hearing (3 Dec) · Nepal dead declaration (3 Dec) · "
    "Estonia border closure (1 Dec) · Türkiye quake (3 Dec) · "
    "Kim Keon Hee verdict (3 Dec) · G20 Miami opens 14 Dec - not yet."
)

STRAPLINE = ("Kyiv mourns, then missiles return · Papua toll rises to 62 · "
             "23 dead off Tunisia")

LEGEND = ("OFFICIAL authority's own word · CONFIRMED 2+ outlets · "
          "REPORTED single source · CLAIM one side, unverified")


def all_stories():
    """Every story (heroes + cards) as dicts, in printed order."""
    return list(HEROES) + list(CARDS)


def counts():
    """Return (total_stories, region_tally_dict, distinct_field_count),
    computed from the data above."""
    regions = {}
    fields = set()
    for story in all_stories():
        regions[story["region"]] = regions.get(story["region"], 0) + 1
        fields.add(story["field"])
    for _n, region, field, _text, _source in ALSO:
        regions[region] = regions.get(region, 0) + 1
        fields.add(field)
    total = len(HEROES) + len(CARDS) + len(ALSO)
    return total, regions, len(fields)
