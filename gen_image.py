"""Build-time renderer for news-image-20261204 (Pillow; never shipped to grader).

Draws one 1024x1024 broadsheet: giant date masthead, numbers strip, UTC
timeline, region tabs, 12 numbered story cards with verification badges,
a world map with numbered pins, an ALSO-ON one-line brief list, a DATE
CHECK exclusion box, and a badge legend. Run locally to produce entry.png;
the graded entrypoint (main.py) only copies that PNG with the stdlib.
"""

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BG = (247, 244, 238)
INK = (24, 28, 36)
NAVY = (16, 32, 64)
NAVY2 = (27, 52, 96)
GOLD = (201, 162, 39)
CARD_BG = (255, 255, 255)
LINE = (205, 198, 184)
MUTED = (96, 102, 114)
BADGE = {
    "OFFICIAL": ((22, 110, 62), (255, 255, 255)),
    "REPORTED": ((31, 84, 160), (255, 255, 255)),
    "CLAIM": ((176, 116, 18), (255, 255, 255)),
}
REGION_COLOR = {
    "NORTH AMERICA": (31, 84, 160),
    "LATIN AMERICA": (14, 128, 92),
    "EUROPE": (96, 64, 160),
    "MIDDLE EAST": (176, 84, 18),
    "AFRICA": (150, 42, 42),
    "SOUTH ASIA": (190, 120, 20),
    "EAST ASIA": (178, 34, 60),
    "SOUTHEAST ASIA": (20, 140, 140),
    "OCEANIA": (60, 120, 180),
    "GLOBAL": (70, 76, 88),
}

BOLD_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]
REG_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
]


def font(size, bold=False):
    for path in BOLD_PATHS if bold else REG_PATHS:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def wrap(draw, text, fnt, max_w, max_lines):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
            if len(lines) >= max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(lines) == max_lines and draw.textlength(lines[-1], font=fnt) > max_w:
        lines[-1] = lines[-1].rstrip(".") + "…"
    return lines


def draw_badge(draw, x, y, label):
    bg, fg = BADGE[label]
    fnt = font(9, bold=True)
    tw = draw.textlength(label, font=fnt)
    draw.rounded_rectangle([x, y, x + tw + 12, y + 15], radius=3, fill=bg)
    draw.text((x + 6, y + 2), label, font=fnt, fill=fg)
    return tw + 12


# ---------------------------------------------------------------- DATA ----
# Researched 4 Dec 2026 stories (see ../news-20261204-notes.md).
# card: (region, domain, headline, summary, source, badge, utc, lon, lat, icon)
CARDS = [
    ("EAST ASIA", "WAR", "China ships enter Kinmen waters; Taiwan drives them off",
     "Four coast-guard vessels entered restricted waters at dawn; patrol "
     "boats shadowed them for two hours until all left by 03:03 UTC.",
     "Taiwan CGA", "OFFICIAL", "00:00", 118.3, 24.4, "shield"),
    ("SOUTHEAST ASIA", "POLITICS", "Duterte testifies first time in impeachment trial",
     "Philippine VP denies 817.87m pesos in unexplained wealth on the "
     "trial's 49th day; defence rests, verdict could come 17 Dec.",
     "AFP/UNTV", "REPORTED", "02:16", 121.0, 14.6, "scales"),
    ("EAST ASIA", "POLITICS", "Court cuts ex-president Yoon's term to 23 years",
     "Seoul High Court reduces 30 years to 23 for covert drone flights "
     "over Pyongyang meant to justify martial law.",
     "Reuters", "OFFICIAL", "08:36", 127.0, 37.5, "vote"),
    ("LATIN AMERICA", "POLITICS", "Mercosur meets in Montevideo as Argentina takes chair",
     "Leaders debate bloc vs solo trade deals; Milei pushes EU deal, "
     "Lula warns Brazil may go alone. First Milei-Lula meeting.",
     "Reuters", "REPORTED", "10:04", -56.2, -34.9, "globe"),
    ("MIDDLE EAST", "POLITICS", "Netanyahu offers Oct 7 inquiry; Eisenkot says no",
     "Caretaker PM offers judge-led state commission and rotation deal; "
     "rival rejects it and eyes government next week.",
     "Times/AFP", "OFFICIAL", "12:53", 35.2, 31.8, "vote"),
    ("EUROPE", "WAR", "Ukraine says it hit Russian explosives plant",
     "Kyiv claims strikes on Sverdlov plant, arsenal and Temryuk port "
     "overnight; governor confirms damage to two sites.",
     "Reuters", "REPORTED", "13:07", 43.4, 56.2, "flame"),
    ("NORTH AMERICA", "ECONOMY", "US sheds 6,000 jobs; jobless rate falls to 4.0%",
     "November payrolls fall vs +90k expected; October revised to +144k. "
     "Last big reading before Fed meets 8-9 Dec.",
     "BLS/Reuters", "OFFICIAL", "13:30", -77.0, 38.9, "chart"),
    ("GLOBAL", "ECONOMY", "Bitcoin breaks $50,000 as AI rout hits Asia",
     "OpenAI run-rate ~$50bn, ~20% below outlook (WSJ); KOSPI -5%, "
     "Nikkei -2.7%. BTC first below $50k since Aug 2024.",
     "WSJ/Reuters", "REPORTED", "18:11", -74.0, 40.7, "chip"),
    ("EUROPE", "WAR", "EU sends 1.79bn euros to Ukraine",
     "Ninth payment under 90bn-euro support loan; about 70% buys EU-made "
     "kit including SAMP/T NG and Piorun systems.",
     "EU Commission", "OFFICIAL", "n/a", 4.4, 50.8, "shield"),
    ("SOUTHEAST ASIA", "DISASTER", "Papua riot toll rises to 62 dead, 11,111 evacuated",
     "Police say 39 died in Wamena after days of unrest from 1 Dec; toll "
     "announced Friday, not independently verified.",
     "Police/AFP", "CLAIM", "n/a", 138.9, -4.1, "flame"),
    ("OCEANIA", "CLIMATE", "Sydney bakes at 39C in first summer heatwave",
     "Total fire bans across Greater Sydney as severe El Nino builds; "
     "west expected above 40C, 8-12 degrees over average.",
     "BOM/Reuters", "OFFICIAL", "n/a", 151.2, -33.9, "sun"),
    ("AFRICA", "DISASTER", "Boat sinks off Tunisia: at least 23 dead",
     "Migrant boat goes down Friday; 15 rescued as search continues for "
     "the missing, state radio reports.",
     "Reuters", "REPORTED", "n/a", 10.2, 36.8, "wave"),
]
# brief: (region, text, source) — terse headlines, one line each.
BRIEFS = [
    ("NORTH AMERICA", "Canada +23.9k jobs; jobless 6.4%", "Reuters"),
    ("NORTH AMERICA", "Bolton gets 6 months for secrets case", "CNN"),
    ("NORTH AMERICA", "TSMC adds $100bn in Phoenix; US total $365bn", "Reuters"),
    ("EUROPE", "Russia 71 drones; 44 downed — Kyiv", "Ukr AF"),
    ("EUROPE", "40 nations in Paris target shadow fleet", "AP"),
    ("EUROPE", "OSCE Lugano ends with no chair deal", "OSCE"),
    ("EUROPE", "Italy general strike halts flights, trains", "Adnkronos"),
    ("EUROPE", "Paris/London call 'transcript' fake; envoys summoned", "CNN"),
    ("LATIN AMERICA", "Brazil Nov surplus $7.7bn, up 33%", "Reuters"),
    ("EAST ASIA", "Hualien recount starts; margin 357 votes", "Taiwan press"),
    ("EAST ASIA", "Wong appeals extra 10 years (filed 3 Dec)", "AP"),
    ("SOUTHEAST ASIA", "Manila sends flagship vs 3 China vessels", "Inquirer"),
    ("SOUTHEAST ASIA", "Yangon marches reject ICJ Rohingya ruling", "Al Jazeera"),
    ("OCEANIA", "Bus driver killed by rock near Melbourne", "Vic Police"),
    ("OCEANIA", "NZ recounts start; margins 81 and 173", "RNZ"),
    ("OCEANIA", "U15 Oceania: AUS v NZ finals set", "FIBA"),
    ("MIDDLE EAST", "IDF says it struck 6 suspects in S. Syria", "Reuters"),
    ("MIDDLE EAST", "Hezbollah protests spread across Lebanon", "Reuters"),
    ("MIDDLE EAST", "Gaza camps declared disaster areas", "WAFA"),
    ("MIDDLE EAST", "ECO summit opens in Tehran; 10 states", "IRNA"),
    ("MIDDLE EAST", "IRGC: 3 tankers hit mines in Hormuz", "IRNA"),
    ("MIDDLE EAST", "Qatar emir-Trump call on Gaza, shipping", "Reuters"),
    ("MIDDLE EAST", "Sadr mass prayer fills Baghdad square", "Reuters"),
    ("AFRICA", "Madagascar warrant for ex-president", "Reuters"),
    ("SOUTH ASIA", "Pakistan offers to host Iran-US talks", "Reuters"),
    ("SOUTH ASIA", "India rejects Bangladesh remarks", "MEA"),
    ("EAST ASIA", "China ships in Senkaku zone, 41st day", "Sankei"),
]
NUMBERS = [
    ("-6,000", "US jobs in Nov"),
    ("1.79bn", "euros EU to Ukraine"),
    ("62", "Papua riot toll"),
    ("$50k", "Bitcoin break"),
    ("39C", "Sydney heat"),
    ("23", "dead off Tunisia"),
]
DATE_CHECK = [
    "Sarov blast, 5 dead — Thu eve 3 Dec (disclosed 4 Dec)",
    "Trump 63 pardons — 3 Dec",
    "Kim Keon Hee term upheld — 3 Dec",
    "Ethiopia Abiy vote — 3 Dec",
]
REGION_COUNTS = [
    ("MIDDLE EAST", 8), ("EUROPE", 7), ("EAST ASIA", 5),
    ("NORTH AMERICA", 4), ("SOUTHEAST ASIA", 4), ("OCEANIA", 4),
    ("LATIN AMERICA", 2), ("AFRICA", 2), ("SOUTH ASIA", 2),
    ("GLOBAL", 1),
]
TOTAL_STORIES = 39
TOTAL_REGIONS = 10
# ---------------------------------------------------------------- /DATA ---


def lonlat_to_xy(lon, lat, box):
    x0, y0, x1, y1 = box
    x = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
    y = y0 + (75.0 - lat) / 135.0 * (y1 - y0)
    return x, y


# Coarse continent outlines (lon, lat), hand-drawn for a pin map.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-78, 58), (-76, 50), (-70, 44), (-74, 40), (-76, 35),
     (-80, 32), (-81, 26), (-84, 30), (-89, 30), (-94, 29), (-97, 26),
     (-97, 22), (-94, 18), (-90, 15), (-83, 9), (-79, 9), (-83, 15),
     (-88, 16), (-92, 15), (-97, 16), (-102, 18), (-105, 20), (-110, 24),
     (-114, 29), (-117, 33), (-122, 37), (-124, 46), (-128, 51),
     (-133, 57), (-145, 60), (-152, 60), (-158, 58), (-165, 60)],
    [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3),
     (-35, -8), (-39, -13), (-40, -21), (-48, -26), (-52, -33),
     (-58, -39), (-62, -41), (-65, -45), (-67, -50), (-68, -54),
     (-71, -54), (-73, -50), (-73, -44), (-72, -37), (-70, -30),
     (-70, -23), (-70, -18), (-75, -15), (-77, -12), (-79, -8),
     (-81, -4), (-80, 1), (-77, 4), (-77, 7)],
    [(-17, 15), (-10, 29), (-6, 35), (10, 37), (11, 34), (20, 32),
     (30, 31), (34, 28), (35, 24), (38, 21), (40, 15), (43, 12),
     (48, 11), (51, 12), (48, 5), (42, -2), (40, -8), (39, -15),
     (36, -20), (33, -26), (27, -33), (20, -35), (17, -32), (15, -27),
     (12, -18), (13, -12), (9, -1), (9, 4), (4, 6), (-3, 5), (-8, 5),
     (-13, 8), (-17, 12)],
    [(-9, 43), (-2, 44), (0, 46), (-4, 48), (-1, 50), (2, 51), (5, 53),
     (8, 55), (8, 57), (10, 59), (5, 60), (5, 62), (10, 64), (14, 67),
     (18, 69), (25, 71), (31, 70), (40, 68), (50, 68), (60, 69),
     (70, 72), (80, 73), (90, 75), (100, 77), (110, 74), (120, 73),
     (130, 72), (140, 72), (150, 70), (160, 70), (170, 67), (178, 65),
     (178, 62), (170, 60), (162, 58), (158, 52), (156, 51), (150, 59),
     (142, 54), (141, 46), (135, 35), (129, 33), (122, 31), (120, 26),
     (114, 22), (108, 16), (106, 9), (103, 2), (100, 6), (98, 10),
     (97, 16), (92, 16), (92, 21), (89, 22), (86, 20), (80, 15),
     (77, 8), (72, 20), (66, 25), (61, 25), (57, 26), (52, 26),
     (50, 29), (48, 30), (50, 24), (55, 24), (58, 23), (59, 22),
     (55, 17), (52, 15), (48, 14), (43, 12), (40, 20), (39, 21),
     (36, 28), (36, 36), (33, 36), (30, 36), (27, 37), (23, 36),
     (19, 40), (15, 38), (16, 40), (12, 44), (8, 44), (7, 44),
     (3, 43), (3, 42), (0, 39), (-2, 37), (-6, 36), (-9, 37),
     (-9, 39), (-9, 43)],
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (150, -37), (153, -30), (153, -27), (151, -24),
     (149, -20), (146, -19), (143, -15), (142, -11), (141, -13),
     (136, -15), (135, -12), (132, -11), (130, -12), (126, -14),
     (122, -17), (117, -20), (113, -22)],
]


def draw_icon(draw, kind, cx, cy, s, color):
    if kind == "chart":
        draw.line([cx - s, cy + s, cx + s, cy + s], fill=color, width=2)
        draw.line([cx - s, cy + s, cx - s, cy - s], fill=color, width=2)
        draw.line([cx - s + 3, cy + s - 4, cx - 2, cy - 2, cx + 3, cy + 2,
                   cx + s - 3, cy - s + 4], fill=color, width=3)
    elif kind == "flame":
        draw.polygon([(cx, cy - s), (cx + s * 0.7, cy + s * 0.4),
                      (cx + s * 0.3, cy + s), (cx - s * 0.3, cy + s),
                      (cx - s * 0.7, cy + s * 0.4)], outline=color, width=2)
        draw.ellipse([cx - 4, cy + 2, cx + 4, cy + s - 2], fill=color)
    elif kind == "globe":
        draw.ellipse([cx - s, cy - s, cx + s, cy + s], outline=color, width=2)
        draw.ellipse([cx - s * 0.45, cy - s, cx + s * 0.45, cy + s],
                     outline=color, width=1)
        draw.line([cx - s, cy, cx + s, cy], fill=color, width=1)
    elif kind == "scales":
        draw.line([cx, cy - s, cx, cy + s], fill=color, width=2)
        draw.line([cx - s, cy - s + 4, cx + s, cy - s + 4], fill=color, width=2)
        draw.polygon([(cx - s, cy - s + 4), (cx - s - 5, cy + 2),
                      (cx - s + 5, cy + 2)], outline=color, width=1)
        draw.polygon([(cx + s, cy - s + 4), (cx + s - 5, cy + 2),
                      (cx + s + 5, cy + 2)], outline=color, width=1)
        draw.line([cx - 6, cy + s, cx + 6, cy + s], fill=color, width=3)
    elif kind == "rocket":
        draw.polygon([(cx, cy - s), (cx + 6, cy + 4), (cx - 6, cy + 4)],
                     outline=color, width=2)
        draw.polygon([(cx - 6, cy + 4), (cx - 11, cy + s), (cx - 3, cy + s - 2)],
                     fill=color)
        draw.polygon([(cx + 6, cy + 4), (cx + 11, cy + s), (cx + 3, cy + s - 2)],
                     fill=color)
        draw.ellipse([cx - 3, cy - 6, cx + 3, cy], fill=color)
    elif kind == "ball":
        draw.ellipse([cx - s, cy - s, cx + s, cy + s], outline=color, width=2)
        draw.polygon([(cx, cy - 5), (cx + 5, cy - 1), (cx + 3, cy + 5),
                      (cx - 3, cy + 5), (cx - 5, cy - 1)], fill=color)
    elif kind == "wave":
        for k in range(3):
            yy = cy - 8 + k * 8
            draw.arc([cx - s, yy - 6, cx, yy + 6], 0, 180, fill=color, width=2)
            draw.arc([cx, yy - 6, cx + s, yy + 6], 180, 360, fill=color, width=2)
    elif kind == "shield":
        draw.polygon([(cx, cy - s), (cx + s, cy - s + 5), (cx + s, cy + 2),
                      (cx, cy + s), (cx - s, cy + 2), (cx - s, cy - s + 5)],
                     outline=color, width=2)
        draw.line([cx - 6, cy, cx - 1, cy + 6, cx + 8, cy - 6],
                  fill=color, width=3)
    elif kind == "vote":
        draw.rectangle([cx - s, cy - 2, cx + s, cy + s], outline=color, width=2)
        draw.rectangle([cx - 6, cy - s, cx + 6, cy - 2], fill=color)
        draw.line([cx - 4, cy - s + 6, cx - 1, cy - s + 10, cx + 5, cy - s + 3],
                  fill=(255, 255, 255), width=2)
    elif kind == "chip":
        draw.rectangle([cx - 9, cy - 9, cx + 9, cy + 9], outline=color, width=2)
        for t in (-6, 0, 6):
            draw.line([cx + t, cy - 9, cx + t, cy - s], fill=color, width=2)
            draw.line([cx + t, cy + 9, cx + t, cy + s], fill=color, width=2)
            draw.line([cx - 9, cy + t, cx - s, cy + t], fill=color, width=2)
            draw.line([cx + 9, cy + t, cx + s, cy + t], fill=color, width=2)
    else:  # sun / default
        draw.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=color)
        for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0), (-1, -1), (1, -1),
                       (-1, 1), (1, 1)]:
            draw.line([cx + dx * 10, cy + dy * 10, cx + dx * s, cy + dy * s],
                      fill=color, width=2)


def render():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    M = 16

    # Masthead
    d.rectangle([0, 0, W, 94], fill=NAVY)
    d.rectangle([0, 94, W, 98], fill=GOLD)
    d.text((M, 8), "FRIDAY 4 DECEMBER 2026", font=font(46, bold=True),
           fill=(255, 255, 255))
    sub = (f"THE WORLD IN ONE DAY  •  {TOTAL_STORIES} dated stories  •  "
           f"{TOTAL_REGIONS} regions  •  all times UTC  •  badges: see legend")
    d.text((M + 2, 66), sub, font=font(15, bold=True), fill=(214, 224, 242))

    # Numbers strip
    y0, y1 = 104, 150
    n = len(NUMBERS)
    bw = (W - 2 * M - (n - 1) * 8) / n
    for i, (big, small) in enumerate(NUMBERS):
        x0 = M + i * (bw + 8)
        d.rounded_rectangle([x0, y0, x0 + bw, y1], radius=6, fill=NAVY2)
        d.text((x0 + bw / 2, y0 + 4), big, font=font(24, bold=True),
               fill=(255, 255, 255), anchor="ma")
        d.text((x0 + bw / 2, y0 + 30), small, font=font(10),
               fill=(196, 208, 230), anchor="ma")

    # UTC timeline strip
    ty0, ty1 = 156, 196
    d.rounded_rectangle([M, ty0, W - M, ty1], radius=6, fill=(255, 255, 255),
                        outline=LINE)
    d.text((M + 8, ty0 + 3), "UTC TIMELINE — 4 DEC", font=font(10, bold=True),
           fill=NAVY)
    ax0, ax1, ay = M + 12, W - M - 12, ty0 + 26
    d.line([ax0, ay, ax1, ay], fill=NAVY, width=2)
    for hh in range(0, 25, 3):
        x = ax0 + hh / 24.0 * (ax1 - ax0)
        d.line([x, ay - 4, x, ay + 4], fill=NAVY, width=1)
        d.text((x, ay + 5), f"{hh:02d}:00", font=font(8), fill=MUTED,
               anchor="ma")
    placed = []
    for idx, card in enumerate(CARDS, start=1):
        try:
            hh, mm = (int(p) for p in card[6].split(":"))
        except Exception:
            continue
        x = ax0 + (hh + mm / 60.0) / 24.0 * (ax1 - ax0)
        x = max(ax0 + 9, min(ax1 - 9, x))
        lift = 0
        if any(abs(x - px) < 18 for px in placed):
            lift = -11
        placed.append(x)
        d.ellipse([x - 8, ay - 8 + lift, x + 8, ay + 8 + lift], fill=GOLD,
                  outline=NAVY)
        d.text((x, ay + lift), str(idx), font=font(9, bold=True), fill=NAVY,
               anchor="mm")

    # Region tabs
    ry = 202
    x = M
    for name, count in REGION_COUNTS:
        label = f"{name} {count}"
        fnt = font(10, bold=True)
        tw = d.textlength(label, font=fnt) + 16
        if x + tw > W - M:
            break
        d.rounded_rectangle([x, ry, x + tw, ry + 20], radius=4,
                            fill=REGION_COLOR.get(name, NAVY))
        d.text((x + 8, ry + 4), label, font=fnt, fill=(255, 255, 255))
        x += tw + 6

    # Story cards (left, 2 columns)
    cards_x0, cards_y0 = M, 230
    card_w, card_h, gap = 318, 121, 8
    for i, card in enumerate(CARDS):
        region, domain, head, summ, src, badge, utc, lon, lat, icon = card
        col, row = i % 2, i // 2
        x0 = cards_x0 + col * (card_w + gap)
        yy0 = cards_y0 + row * (card_h + gap)
        x1, yy1 = x0 + card_w, yy0 + card_h
        rc = REGION_COLOR.get(region, NAVY)
        d.rounded_rectangle([x0, yy0, x1, yy1], radius=7, fill=CARD_BG,
                            outline=LINE)
        d.rounded_rectangle([x0, yy0, x0 + 8, yy1], radius=3, fill=rc)
        d.ellipse([x0 + 13, yy0 + 8, x0 + 35, yy0 + 30], fill=NAVY)
        d.text((x0 + 24, yy0 + 19), str(i + 1), font=font(13, bold=True),
               fill=(255, 255, 255), anchor="mm")
        d.text((x0 + 41, yy0 + 9), f"{region} • {domain}",
               font=font(9, bold=True), fill=rc)
        draw_icon(d, icon, x1 - 24, yy0 + 22, 13, rc)
        ty = yy0 + 29
        for line in wrap(d, head, font(13, bold=True), card_w - 92, 2):
            d.text((x0 + 14, ty), line, font=font(13, bold=True), fill=INK)
            ty += 16
        for line in wrap(d, summ, font(10), card_w - 26, 3):
            d.text((x0 + 14, ty), line, font=font(10), fill=(52, 58, 70))
            ty += 12
        fy = yy1 - 21
        d.line([x0 + 12, fy - 3, x1 - 12, fy - 3], fill=LINE)
        stamp = f"{utc} UTC" if utc != "n/a" else "4 DEC"
        d.text((x0 + 14, fy), f"{stamp} • {src}", font=font(9), fill=MUTED)
        bw2 = d.textlength(badge, font=font(9, bold=True)) + 12
        draw_badge(d, x1 - 12 - bw2, fy - 1, badge)

    # Right rail: map
    rx0, rx1 = 668, W - M
    my0, my1 = 230, 412
    d.rounded_rectangle([rx0, my0, rx1, my1], radius=7, fill=(228, 236, 246),
                        outline=LINE)
    d.text((rx0 + 10, my0 + 6), "WHERE IT HAPPENED — pins = cards 1–12",
           font=font(10, bold=True), fill=NAVY)
    map_box = (rx0 + 8, my0 + 26, rx1 - 8, my1 - 8)
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat, map_box) for lon, lat in poly]
        d.polygon(pts, fill=(176, 198, 168), outline=(120, 150, 118))
    for i, card in enumerate(CARDS, start=1):
        px, py = lonlat_to_xy(card[7], card[8], map_box)
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=GOLD, outline=NAVY,
                  width=1)
        d.text((px, py), str(i), font=font(9, bold=True), fill=NAVY,
               anchor="mm")

    # Right rail: ALSO ON briefs
    by0 = 420
    d.text((rx0, by0), "ALSO ON 4 DEC — one-line briefs",
           font=font(11, bold=True), fill=NAVY)
    yy = by0 + 20
    num = len(CARDS) + 1
    for region, text, src in BRIEFS:
        rc = REGION_COLOR.get(region, NAVY)
        d.text((rx0, yy), f"{num}.", font=font(8, bold=True), fill=NAVY)
        lines = wrap(d, f"{text} [{src}]", font(8), rx1 - rx0 - 26, 2)
        for j, line in enumerate(lines):
            d.text((rx0 + 24, yy + j * 10), line, font=font(8),
                   fill=INK if j == 0 else MUTED)
        yy += max(12, len(lines) * 10 + 2)
        num += 1
        if yy > 838:
            break

    # DATE CHECK + legend
    dy0, dy1 = 846, 946
    d.rounded_rectangle([rx0, dy0, rx1, dy1], radius=7, fill=(255, 248, 230),
                        outline=GOLD)
    d.text((rx0 + 10, dy0 + 6), "DATE CHECK — left out (not 4 Dec)",
           font=font(10, bold=True), fill=(120, 88, 10))
    yy = dy0 + 24
    for item in DATE_CHECK:
        for line in wrap(d, "• " + item, font(9), rx1 - rx0 - 20, 2):
            d.text((rx0 + 10, yy), line, font=font(9), fill=(90, 70, 20))
            yy += 11
        yy += 2
    ly = 952
    d.text((rx0, ly), "BADGES:", font=font(9, bold=True), fill=NAVY)
    lx = rx0 + 52
    for label in ("OFFICIAL", "REPORTED", "CLAIM"):
        lx += draw_badge(d, lx, ly - 1, label) + 6
    d.text((rx0, ly + 20),
           "OFFICIAL = on-record  •  REPORTED = multi-outlet  •  CLAIM = one side",
           font=font(8), fill=MUTED)

    # Footer
    d.rectangle([0, 1000, W, H], fill=NAVY)
    d.text((M, 1006),
           "Every story dated 4 Dec 2026 (event or first report, any timezone). "
           "Sources named per story. Image sums up the day; it does not rank importance.",
           font=font(9), fill=(214, 224, 242))
    return img


if __name__ == "__main__":
    out = render()
    out.save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png", out.size)
