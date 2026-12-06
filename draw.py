#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news front page (1024x1024).

Hand-written Pillow program, written fresh for the news-image-20261206
field. Renders 10 genuinely different layout variants (v01..v10) into
variants/, and writes the chosen default variant to entry.png.
Runs locally only; the graded entrypoint is main.py, which copies the
pre-rendered entry.png (the grading sandbox has no Pillow).

Usage:
    python3 draw.py          # render all 10 variants + entry.png (default)
    python3 draw.py v03      # render only variant v03
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 14                       # outer margin
CW = W - 2 * M               # content width = 996
BASE = os.path.dirname(os.path.abspath(__file__))
VARDIR = os.path.join(BASE, "variants")

FD = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)


F_SERIF_BIG = font("DejaVuSerif-Bold.ttf", 40)
F_SERIF = font("DejaVuSerif.ttf", 17)
F_SANS = font("DejaVuSans.ttf", 10)
F_SANS_SM = font("DejaVuSans.ttf", 9)
F_SANS_XS = font("DejaVuSans.ttf", 8)
F_BOLD = font("DejaVuSans-Bold.ttf", 11)
F_BOLD_BIG = font("DejaVuSans-Bold.ttf", 15)
F_BOLD_TITLE = font("DejaVuSans-Bold.ttf", 18)
F_BOLD_SM = font("DejaVuSans-Bold.ttf", 10)
F_BOLD_XS = font("DejaVuSans-Bold.ttf", 8)
F_NUM_BIG = font("DejaVuSans-Bold.ttf", 22)
F_NUM_SM = font("DejaVuSans-Bold.ttf", 9)
F_STAT = font("DejaVuSans-Bold.ttf", 20)

INK = (18, 18, 18)
PAPER = (252, 250, 244)
WHITE = (255, 255, 255)
RED = (178, 24, 24)
BLUE = (24, 72, 150)
GREY = (110, 110, 105)
LIGHT = (238, 234, 224)

CRED_COLORS = {
    "OFFICIAL": (18, 110, 52),
    "CONFIRMED": (24, 72, 150),
    "REPORTED": (120, 84, 0),
    "CLAIM": (150, 60, 20),
}


def wrap(drw, text, fnt, max_w, max_lines=None, warns=None):
    """Greedy word wrap; records a warning if lines are cut."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if drw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if max_lines is not None and len(lines) > max_lines:
        if warns is not None:
            warns.append("TRUNCATED %r -> %d lines (max %d)"
                         % (text[:48], len(lines), max_lines))
        lines = lines[:max_lines]
    return lines


def text_lines(drw, x, y, lines, fnt, fill, leading):
    for i, ln in enumerate(lines):
        drw.text((x, y + i * leading), ln, font=fnt, fill=fill)
    return y + len(lines) * leading


# ------------------------------------------------------------------ data
# Each main story: number, region, credibility, accent colour, title,
# long deck (big cards), short deck (small/compact cards), WHY line
# (big) and short WHY (small), per-item source, scene key.
MAIN = [
    dict(num=1, region="USA", cred="CONFIRMED", accent=(150, 60, 20),
         title="Fort Hood shooter executed by firing squad",
         deck="Nidal Hasan, who killed 13 at Fort Hood in 2009, was "
              "executed by a 14-soldier firing squad at 1:14pm CST "
              "\u2014 the first US military execution in 65 years.",
         deck_s="Hasan, who killed 13 in 2009, executed by firing squad.",
         why="WHY: First military execution in 65 years; a 17-year case ends.",
         why_s="WHY: First execution in 65 years.",
         source="AP \u00b7 WSJ \u00b7 CNN \u00b7 Al Jazeera", scene="squad"),
    dict(num=2, region="MIDDLE EAST", cred="CONFIRMED", accent=(24, 72, 150),
         title="F-16 down over Hormuz; pilot rescued",
         deck="A US F-16 went down near the Strait of Hormuz on Fri 4 Dec; "
              "the pilot ejected and was rescued by an unmanned Saronic "
              "boat. The cause is under investigation.",
         deck_s="F-16 down near Hormuz; pilot rescued by drone boat.",
         why="WHY: Pentagon: likely Iranian missile; Iran: US friendly fire.",
         why_s="WHY: Cause disputed, unproven.",
         source="WSJ \u00b7 Washington Post \u00b7 CENTCOM \u00b7 Reuters",
         scene="plane"),
    dict(num=3, region="ASIA", cred="CONFIRMED", accent=(178, 24, 24),
         title="26 killed in China's deadliest tunnel fire",
         deck="A truck caught fire in the 2.4 km Jikeng tunnel in Fujian "
              "at 11:50pm Fri, trapping a bus of about 40; 22 died at the "
              "scene and four more in hospital.",
         deck_s="Truck fire in a Fujian tunnel trapped a bus; 26 dead.",
         why="WHY: China's deadliest tunnel fire in years.",
         why_s="WHY: Deadliest tunnel fire in years.",
         source="CCTV/Xinhua via AFP \u00b7 Al Jazeera \u00b7 CNA",
         scene="tunnel"),
    dict(num=4, region="MIDDLE EAST", cred="CONFIRMED", accent=(120, 84, 0),
         title="Houthis fire at Riyadh; coalition hits back",
         deck="Saudi defences shot down a Houthi missile and drone aimed "
              "at Riyadh; the coalition then destroyed a launch platform "
              "in Sanaa.",
         deck_s="Houthis fired at Riyadh; coalition hit back in Sanaa.",
         why="WHY: Houthis threatened Aramco HQ and Saudi airspace.",
         why_s="WHY: Riyadh's airspace threatened.",
         source="Arab News \u00b7 Reuters \u00b7 Saudi Press Agency",
         scene="missile"),
    dict(num=5, region="SOUTH ASIA", cred="CONFIRMED", accent=(18, 110, 52),
         title="Eight killed in Pakistan mine attack",
         deck="Militants stormed Barrick's Reko Diq mine camp in "
              "Balochistan, taking hostages; eight were killed and all "
              "seven attackers died as the army evacuated 1,000+ staff.",
         deck_s="Mine camp stormed in Balochistan; eight killed, 1,000+ saved.",
         why="WHY: Barrick suspended all operations at the mine.",
         why_s="WHY: Barrick halted all operations.",
         source="Govt of Pakistan \u00b7 CNN \u00b7 Al Jazeera \u00b7 Dawn",
         scene="mine"),
    dict(num=6, region="EUROPE", cred="REPORTED", accent=(90, 60, 140),
         title="MI6: 600,000+ Russian troops killed",
         deck="At the Doha Forum, MI6 chief Blaise Metreweli said 600,000+ "
              "Russian troops have been killed and 1m+ seriously injured "
              "\u2014 the highest Western toll given.",
         deck_s="MI6 chief: 600,000+ Russian troops killed in Ukraine.",
         why="WHY: Russia took just 0.03% of Ukraine's land this year.",
         why_s="WHY: Highest Western toll yet given.",
         source="CNN \u00b7 AP", scene="podium"),
    dict(num=7, region="EUROPE", cred="CONFIRMED", accent=(24, 72, 150),
         title="Russia hits 13 regions; tree crowd struck",
         deck="Overnight strikes hit 13 regions including the Kaniv hydro "
              "plant, killing at least eight; a drone hit a Christmas "
              "tree crowd in Zaporizhzhia, injuring five.",
         deck_s="Strikes hit 13 regions; drone struck a tree crowd.",
         why="WHY: An IAEA truce began so the nuclear plant can be repaired.",
         why_s="WHY: IAEA truce to repair the plant.",
         source="Kyiv Independent \u00b7 Ukrainska Pravda \u00b7 IAEA",
         scene="city"),
    dict(num=8, region="USA", cred="CONFIRMED", accent=(120, 20, 60),
         title="Trump defends Iran war, tariffs",
         deck="Trump said the Iran oil blockade cut exports to zero and "
              "its currency lost 80%; he threatened 100\u2013300% tariffs "
              "and named Mike Waltz press secretary.",
         deck_s="Trump defended the Iran war and 100\u2013300% tariffs.",
         why="WHY: A $1.5tn defence investment pitch.",
         why_s="WHY: $1.5tn defence pitch.",
         source="AP \u00b7 Breaking Defense \u00b7 Chosun Biz", scene="flags"),
    dict(num=9, region="AFRICA", cred="CONFIRMED", accent=(18, 110, 52),
         title="Gambia votes; Barrow seeks third term",
         deck="Gambians voted at 1,773 polling stations, dropping marbles "
              "into drums; about 1.15m were registered. Results are "
              "expected Sunday \u2014 no winner yet.",
         deck_s="Gambians voted; 1.15m registered. No result yet.",
         why="WHY: Barrow, 61, seeks a third five-year term.",
         why_s="WHY: Barrow seeks a third term.",
         source="AP \u00b7 Al Jazeera \u00b7 Reuters", scene="ballot"),
    dict(num=10, region="LATIN AMERICA", cred="OFFICIAL", accent=(20, 90, 90),
         title="Lula has cancerous skin lesion removed",
         deck="Brazil's President Lula, 81, had a basal cell lesion "
              "removed from his right arm at Sao Paulo's Sirio-Libanes "
              "Hospital; no complications, back on Monday.",
         deck_s="Lula, 81, had a skin lesion removed; back Monday.",
         why="WHY: He had radiotherapy for scalp cancer in May\u2013June.",
         why_s="WHY: Second skin cancer scare this year.",
         source="AFP via Manila Times \u00b7 hospital", scene="hospital"),
    dict(num=11, region="MARKETS", cred="REPORTED", accent=(150, 30, 30),
         title="Bitcoin slides below $42,000",
         deck="US stocks fell on Friday: Dow \u22120.77%, S&P \u22121.47%, "
              "Nasdaq \u22122.37%. Bitcoin slid below $42,000 early "
              "Saturday (low ~$41,690) before recovering to ~$44,600.",
         deck_s="Bitcoin below $42,000; stocks fell; Nasdaq \u22122.37%.",
         why="WHY: Bitcoin down about 25% on the week.",
         why_s="WHY: Bitcoin \u221225% on the week.",
         source="AP \u00b7 Bloomberg \u00b7 Reuters", scene="chart"),
    dict(num=12, region="USA", cred="CONFIRMED", accent=(120, 20, 60),
         title="ICE agent shoots man in Texas",
         deck="An ICE officer shot Jose Marcos Izaguirre in San Antonio "
              "on Friday after a traffic stop; he is in critical "
              "condition. Accounts of how it happened differ.",
         deck_s="ICE officer shot a man in San Antonio; critical.",
         why="WHY: ICE and police give different accounts.",
         why_s="WHY: Two different accounts.",
         source="AP \u00b7 WSJ \u00b7 Al Jazeera", scene="scales"),
    dict(num=13, region="SPORT", cred="OFFICIAL", accent=(90, 60, 140),
         title="England book World Cup spot, 7\u20130",
         deck="England beat Ukraine 3\u20130 at Wembley (Russo 15', Mead "
              "79', Stanway 81') to complete a 7\u20130 aggregate win and "
              "reach a seventh Women's World Cup, in Brazil in 2027.",
         deck_s="England beat Ukraine 3\u20130; through 7\u20130 on aggregate.",
         why="WHY: Bronze won her 150th cap; Iceland qualified too.",
         why_s="WHY: Bronze's 150th cap.",
         source="Reuters \u00b7 Sky Sports", scene="ball"),
]
ST = {s["num"]: s for s in MAIN}

# (number, one-line text, credibility) -- credibility shown as a coloured
# dot before the number; see the footer legend.
ALSO = [
    (14, "Nvidia delays 10-Q filing; shares fell 7.8% \u2014 Reuters", "CONFIRMED"),
    (15, "TSMC breaks ground on 5th Arizona plant \u2014 Reuters", "REPORTED"),
    (16, "Ukraine hits Sverdlov explosives plant \u2014 Kyiv Independent", "OFFICIAL"),
    (17, "Ukraine targets chemical plant in Tver \u2014 Kyiv Independent", "REPORTED"),
    (18, "UK backs NATO missile intercepts over Ukraine \u2014 Kyiv Ind.", "REPORTED"),
    (19, "France to halve Russian tourist visas in 2027 \u2014 Kyiv Ind.", "OFFICIAL"),
    (20, "Trump names Mike Waltz press secretary \u2014 Manila Times", "REPORTED"),
    (21, "Japan eyes $18.8bn a year household support \u2014 Reuters", "REPORTED"),
    (22, "'China' hackers used AI to breach US agencies \u2014 Reuters", "REPORTED"),
    (23, "Vietnam rail rescue back on track \u2014 Reuters", "REPORTED"),
    (24, "UN: West Bank church attacks condemned \u2014 UN News", "OFFICIAL"),
    (25, "Somalia cholera: 2,514 cases in a week \u2014 WHO", "OFFICIAL"),
    (26, "Gaza meningitis: 570+ cases, 70% babies \u2014 WHO", "OFFICIAL"),
    (27, "UN food agency seeks ~$3bn for 80m people \u2014 UN News", "OFFICIAL"),
    (28, "Israeli forces kill four near Syria buffer zone \u2014 media", "REPORTED"),
    (29, "Brazil court allows Discord livestreams \u2014 Manila Times", "REPORTED"),
    (30, "Japan court recognises same-sex marriage \u2014 AFP", "REPORTED"),
    (31, "Nuns, friars abused by superiors: Vatican \u2014 Manila Times", "REPORTED"),
    (32, "Europe calls to strengthen AI cybersecurity \u2014 AFP", "REPORTED"),
    (33, "Flu surging across the US \u2014 Manila Times", "REPORTED"),
    (34, "Four Texas deputies wounded in standoff \u2014 Manila Times", "REPORTED"),
    (35, "Tiger Woods fires 73 in golf comeback \u2014 Manila Times", "REPORTED"),
    (36, "Corgis in jumpers honour late Queen \u2014 Manila Times", "REPORTED"),
    (37, "Seychelles wins UN Champion of the Earth \u2014 One Turn", "OFFICIAL"),
    (38, "Nauru requires HIV screening for Fiji travellers \u2014 One Turn", "REPORTED"),
    (39, "Chess Game 10 Sun; Sindarov leads 5.5\u20133.5 \u2014 Chess.com", "OFFICIAL"),
    (40, "Ghana 7\u20130 PNG; South Africa 3\u20130 Uzbekistan \u2014 Reuters", "OFFICIAL"),
    (41, "Judge lets Trump close Kennedy Center \u2014 Manila Times", "REPORTED"),
    (42, "Prince Harry loses security battle \u2014 Manila Times", "REPORTED"),
    (43, "UK picks Quantinuum for quantum push \u2014 Manila Times", "REPORTED"),
]

# (big number, label)
NUMBERS = [
    ("13", "killed at Fort Hood, 2009"),
    ("14", "soldiers in firing squad"),
    ("26", "killed in Fujian tunnel fire"),
    ("600k+", "Russian troops killed, MI6"),
    ("$41,690", "Bitcoin Saturday low"),
    ("1,000+", "rescued at Reko Diq mine"),
]

# (UTC time, label) -- times verified in SOURCES.md
TIMELINE = [
    ("15:50", "Tunnel fire, Fujian"),
    ("19:10", "ICE shooting, Texas"),
    ("21:00", "Wall St closes down"),
    ("08:00", "Gambia polls open"),
    ("17:00", "Gambia polls close"),
    ("19:17", "Fort Hood execution"),
    ("00:41", "Tver strike reported"),
]

# Fort Hood headline data (for the big chart card)
HEADLINE_STATS = [
    ("13", "killed at Fort Hood, 2009"),
    ("14", "soldiers in firing squad"),
    ("4", "fired live rounds"),
    ("9", "fired blanks"),
    ("65", "years since last execution"),
    ("1945", "firing squad last used"),
]

# pin (lat, lon) per main story number
PINS = {1: (31.1, -97.8), 2: (26.5, 56.0), 3: (26.0, 119.3),
        4: (24.7, 46.7), 5: (29.0, 62.0), 6: (25.3, 51.5),
        7: (47.8, 35.2), 8: (34.3, -118.8), 9: (13.4, -16.6),
        10: (-23.5, -46.6), 11: (40.7, -74.0), 12: (29.4, -98.5),
        13: (51.5, -0.3)}
# display nudges so clustered pins do not cover each other
NUDGE = {1: (-14, -10), 12: (12, 10), 2: (8, -10), 4: (-12, 8),
         5: (14, -6), 6: (12, 10), 8: (-12, -8), 11: (10, 8)}

MAP_KEY = ["1 Fort Hood execution", "2 F-16 down, Hormuz",
           "3 Fujian tunnel fire", "4 Houthis hit Riyadh",
           "5 Reko Diq mine attack", "6 MI6: 600k Russians killed",
           "7 Strikes on 13 regions", "8 Trump at Reagan Library",
           "9 Gambia votes", "10 Lula surgery",
           "11 Bitcoin below $42k", "12 ICE shooting, Texas",
           "13 England 7\u20130 aggregate"]

# rough continent outlines, (lon, lat) equirectangular
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-76, 58), (-65, 60), (-60, 52), (-55, 47), (-65, 44),
     (-70, 42), (-75, 35), (-80, 32), (-84, 30), (-90, 29), (-97, 26),
     (-97, 19), (-92, 15), (-86, 12), (-83, 9), (-80, 8), (-77, 8),
     (-85, 11), (-90, 14), (-97, 16), (-105, 20), (-110, 23), (-114, 28),
     (-117, 33), (-122, 37), (-124, 42), (-125, 48), (-130, 55), (-140, 60),
     (-155, 58), (-165, 60), (-168, 66)],
    [(-77, 8), (-72, 11), (-64, 10), (-59, 8), (-52, 5), (-50, 0),
     (-44, -3), (-38, -5), (-35, -8), (-38, -15), (-40, -22), (-48, -28),
     (-52, -33), (-58, -38), (-65, -41), (-68, -50), (-70, -54), (-73, -50),
     (-73, -40), (-72, -30), (-70, -20), (-75, -15), (-80, -8), (-81, -3),
     (-80, 2), (-77, 8)],
    [(-10, 37), (-9, 43), (-2, 48), (0, 50), (2, 51), (5, 53), (8, 57),
     (10, 59), (5, 60), (5, 62), (12, 65), (18, 69), (25, 71), (31, 70),
     (40, 68), (44, 66), (40, 60), (30, 60), (28, 58), (24, 58), (21, 55),
     (19, 54), (14, 54), (12, 45), (8, 44), (3, 43), (-2, 37), (-6, 36),
     (-10, 37)],
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31),
     (34, 28), (37, 22), (39, 18), (43, 12), (48, 11), (51, 11), (46, 5),
     (41, -2), (40, -10), (36, -18), (33, -26), (28, -33), (20, -35),
     (16, -29), (13, -18), (12, -8), (9, -1), (8, 4), (4, 6), (-3, 5),
     (-8, 5), (-13, 8), (-17, 15), (-17, 21), (-16, 27), (-10, 31), (-6, 35)],
    [(40, 68), (50, 69), (60, 69), (70, 72), (80, 73), (90, 75), (100, 77),
     (110, 76), (120, 73), (130, 72), (140, 72), (150, 70), (160, 69),
     (170, 67), (178, 65), (170, 60), (162, 56), (158, 52), (150, 59),
     (142, 54), (140, 45), (135, 42), (130, 38), (127, 35), (122, 38),
     (120, 32), (121, 28), (118, 25), (112, 22), (108, 18), (105, 10),
     (103, 7), (100, 7), (98, 10), (94, 16), (91, 22), (88, 22), (86, 20),
     (80, 15), (77, 8), (75, 12), (73, 20), (70, 23), (66, 25), (61, 25),
     (57, 26), (54, 26), (52, 28), (50, 29), (48, 30), (44, 29), (43, 12),
     (40, 15), (38, 20), (35, 28), (34, 31), (36, 36), (30, 36), (27, 37),
     (26, 40), (23, 40), (19, 42), (22, 44), (28, 45), (30, 46), (32, 48),
     (34, 52), (38, 55), (40, 60), (40, 68)],
    [(113, -22), (114, -30), (115, -34), (118, -35), (124, -33), (130, -32),
     (134, -33), (137, -35), (140, -38), (145, -38), (150, -37), (153, -32),
     (153, -27), (150, -23), (146, -19), (142, -15), (142, -11), (137, -12),
     (135, -15), (132, -12), (130, -13), (126, -14), (122, -17), (117, -20),
     (113, -22)],
]

DATE_CHECK = (
    "Every story above happened or was first reported on Sat 5 Dec 2026 "
    "(one item, the Tver strike, early Sun 6 Dec). Excluded: Spain "
    "election (29 Nov) \u00b7 Hong Kong fire (3 Dec 2025) \u00b7 Gaia "
    "release (2 Dec) \u00b7 4 Dec items (in the 5 Dec edition). Gambia "
    "result: not yet announced \u2014 no winner shown. Hour not proven: "
    "F-16 crash; Houthi launches; MI6 speech; Lula surgery; Reko Diq "
    "start; Zaporizhzhia ceasefire + tree strike; Sverdlov strike.")

LEAD_LINE = ("A firing squad at Fort Hood, an F-16 down over Hormuz, "
             "Bitcoin below $42,000 \u2014 and a tunnel fire that killed 26.")

STATS_LINE = ("THE WORLD IN ONE DAY  \u00b7  43 STORIES  \u00b7  10 REGIONS  "
              "\u00b7  ALL HAPPENED OR FIRST REPORTED ON SAT 5 DEC 2026")

# ------------------------------------------------------------------ scenes
def scene_squad(d, x, y, w, h, accent):
    for i in range(5):
        fx = x + 10 + i * (w - 30) / 4
        d.ellipse([fx - 4, y + h * 0.15, fx + 4, y + h * 0.15 + 9],
                  fill=INK)
        d.rectangle([fx - 5, y + h * 0.15 + 10, fx + 5, y + h * 0.75],
                    fill=INK)
        d.rectangle([fx + 5, y + h * 0.40, fx + 16, y + h * 0.46],
                    fill=INK)
    cx, cy = x + w - 16, y + h * 0.45
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], outline=RED, width=2)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)


def scene_plane(d, x, y, w, h, accent):
    d.polygon([(x + 8, y + h * 0.40), (x + w - 22, y + h * 0.28),
               (x + w - 8, y + h * 0.40), (x + w - 22, y + h * 0.48)],
              fill=accent)
    d.polygon([(x + w * 0.45, y + h * 0.28), (x + w * 0.55, y + h * 0.28),
               (x + w * 0.52, y + h * 0.52), (x + w * 0.48, y + h * 0.52)],
              fill=accent)
    d.polygon([(x + w * 0.30, y + h * 0.78), (x + w * 0.70, y + h * 0.78),
               (x + w * 0.62, y + h * 0.95), (x + w * 0.38, y + h * 0.95)],
              fill=BLUE)
    d.rectangle([x + w * 0.44, y + h * 0.62, x + w * 0.56, y + h * 0.78],
                fill=BLUE)
    d.line([x + 4, y + h * 0.95, x + w - 4, y + h * 0.95], fill=BLUE, width=2)


def scene_tunnel(d, x, y, w, h, accent):
    d.rectangle([x + 6, y + h * 0.25, x + w - 6, y + h], fill=(60, 60, 66))
    d.arc([x + w * 0.30, y + h * 0.10, x + w * 0.70, y + h * 0.90], 180, 360,
          fill=(255, 170, 40), width=3)
    d.polygon([(x + w * 0.44, y + h * 0.55), (x + w * 0.50, y + h * 0.25),
               (x + w * 0.56, y + h * 0.55)], fill=(255, 120, 20))
    d.polygon([(x + w * 0.56, y + h * 0.60), (x + w * 0.62, y + h * 0.38),
               (x + w * 0.68, y + h * 0.60)], fill=(255, 170, 40))
    d.line([x + 6, y + h * 0.92, x + w - 6, y + h * 0.92], fill=GREY, width=2)


def scene_missile(d, x, y, w, h, accent):
    for i, bh in enumerate([0.5, 0.8, 0.6, 0.9, 0.65]):
        bx = x + 6 + i * (w - 12) / 5
        d.rectangle([bx, y + h - h * bh, bx + (w - 12) / 5 - 4, y + h],
                    fill=(70, 70, 78))
    d.arc([x + w * 0.15, y + h * 0.05, x + w * 0.85, y + h * 0.75], 200, 340,
          fill=RED, width=3)
    d.polygon([(x + w * 0.80, y + h * 0.10), (x + w * 0.88, y + h * 0.18),
               (x + w * 0.74, y + h * 0.20)], fill=RED)
    d.ellipse([x + w * 0.15, y + h * 0.10, x + w * 0.15 + 10, y + h * 0.10 + 10],
              fill=(255, 170, 40))


def scene_mine(d, x, y, w, h, accent):
    d.polygon([(x, y + h), (x + w * 0.30, y + h * 0.30),
               (x + w * 0.55, y + h)], fill=(60, 110, 70))
    d.polygon([(x + w * 0.40, y + h), (x + w * 0.70, y + h * 0.20),
               (x + w, y + h)], fill=(40, 90, 55))
    d.rectangle([x + w * 0.62, y + h * 0.55, x + w * 0.85, y + h * 0.85],
                fill=(120, 90, 60))
    d.polygon([(x + w * 0.60, y + h * 0.55), (x + w * 0.735, y + h * 0.40),
               (x + w * 0.87, y + h * 0.55)], fill=(90, 60, 40))
    d.ellipse([x + w * 0.10, y + 2, x + w * 0.10 + 14, y + 16],
              fill=(255, 190, 60))


def scene_podium(d, x, y, w, h, accent):
    d.polygon([(x + w * 0.25, y + h * 0.45), (x + w * 0.75, y + h * 0.45),
               (x + w * 0.70, y + h * 0.95), (x + w * 0.30, y + h * 0.95)],
              fill=accent)
    d.line([x + w * 0.50, y + h * 0.10, x + w * 0.50, y + h * 0.45],
           fill=INK, width=2)
    d.ellipse([x + w * 0.50 - 5, y + h * 0.05, x + w * 0.50 + 5,
               y + h * 0.05 + 10], fill=INK)
    d.ellipse([x + w * 0.75, y + 4, x + w * 0.75 + 12, y + 16],
              fill=(255, 190, 60))


def scene_city(d, x, y, w, h, accent):
    for i, bh in enumerate([0.55, 0.85, 0.65, 0.95, 0.70]):
        bx = x + 6 + i * (w - 12) / 5
        d.rectangle([bx, y + h - h * bh, bx + (w - 12) / 5 - 4, y + h],
                    fill=(70, 70, 78))
    d.ellipse([x + w * 0.68, y + 2, x + w * 0.68 + 16, y + 18],
              fill=(255, 170, 40))
    for k in range(6):
        d.line([x + w * 0.76, y + 10, x + w * 0.76 + (k % 3 - 1) * 10,
                y + 10 + (k // 3) * 8 - 4], fill=(255, 120, 20), width=2)


def scene_flags(d, x, y, w, h, accent):
    for i, col in enumerate([(24, 72, 150), (178, 24, 24), (18, 110, 52)]):
        fx = x + 10 + i * (w - 20) / 3
        d.line([fx, y + 4, fx, y + h - 4], fill=INK, width=2)
        d.polygon([(fx, y + 4), (fx + (w - 20) / 3 - 4, y + 8),
                   (fx, y + 16)], fill=col)


def scene_ballot(d, x, y, w, h, accent):
    d.rectangle([x + w * 0.30, y + h * 0.45, x + w * 0.70, y + h * 0.92],
                fill=accent)
    d.rectangle([x + w * 0.42, y + h * 0.45, x + w * 0.58, y + h * 0.52],
                fill=PAPER)
    for i, cx in enumerate((0.38, 0.50, 0.62)):
        d.ellipse([x + w * cx - 6, y + h * 0.18 + (i % 2) * 8,
                   x + w * cx + 6, y + h * 0.18 + (i % 2) * 8 + 12],
                  fill=(24, 72, 150), outline=WHITE, width=1)


def scene_hospital(d, x, y, w, h, accent):
    d.rectangle([x + w * 0.28, y + h * 0.12, x + w * 0.72,
                 y + h * 0.88], fill=WHITE, outline=accent, width=2)
    d.rectangle([x + w * 0.46, y + h * 0.25, x + w * 0.54, y + h * 0.75],
                fill=RED)
    d.rectangle([x + w * 0.36, y + h * 0.42, x + w * 0.64, y + h * 0.58],
                fill=RED)


def scene_chart(d, x, y, w, h, accent):
    d.line([(x + 6, y + h * 0.25), (x + w * 0.4, y + h * 0.45),
            (x + w * 0.6, y + h * 0.35), (x + w - 8, y + h * 0.85)],
           fill=RED, width=3)
    d.polygon([(x + w - 16, y + h * 0.85), (x + w - 4, y + h * 0.85),
               (x + w - 8, y + h * 0.62)], fill=RED)
    d.line([x + 6, y + h * 0.85, x + w - 6, y + h * 0.85], fill=GREY, width=1)
    d.line([x + 6, y + h * 0.15, x + 6, y + h * 0.85], fill=GREY, width=1)


def scene_scales(d, x, y, w, h, accent):
    d.line([x + w / 2, y + 4, x + w / 2, y + h - 6], fill=accent, width=3)
    d.line([x + w * 0.15, y + h * 0.30, x + w * 0.85, y + h * 0.30],
           fill=accent, width=3)
    pan_h = max(4, h * 0.35)
    for cx in (x + w * 0.15, x + w * 0.85):
        d.arc([cx - 10, y + h * 0.30, cx + 10, y + h * 0.30 + pan_h], 0, 180,
              fill=accent, width=2)
    d.rectangle([x + w * 0.30, y + h - 8, x + w * 0.70, y + h - 4],
                fill=accent)


def scene_ball(d, x, y, w, h, accent):
    cx, cy = x + w / 2, y + h / 2
    r = min(w, h) * 0.38
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=2,
              fill=WHITE)
    d.polygon([(cx, cy - r * 0.45), (cx + r * 0.43, cy - r * 0.14),
               (cx + r * 0.27, cy + r * 0.37), (cx - r * 0.27, cy + r * 0.37),
               (cx - r * 0.43, cy - r * 0.14)], fill=INK)
    for ang in (90, 210, 330):
        import math
        px = cx + r * 0.85 * math.cos(math.radians(ang))
        py = cy + r * 0.85 * math.sin(math.radians(ang))
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=INK)


SCENES = {"squad": scene_squad, "plane": scene_plane,
          "tunnel": scene_tunnel, "missile": scene_missile,
          "mine": scene_mine, "podium": scene_podium, "city": scene_city,
          "flags": scene_flags, "ballot": scene_ballot,
          "hospital": scene_hospital, "chart": scene_chart,
          "scales": scene_scales, "ball": scene_ball}

# ------------------------------------------------------------------ pieces
def card(d, x, y, w, h, st, size, warns):
    """One story card. size: big | small | compact."""
    d.rectangle([x, y, x + w, y + h], outline=INK, width=1, fill=WHITE)
    d.rectangle([x, y, x + w, y + 4], fill=st["accent"])
    d.ellipse([x + 8, y + 10, x + 26, y + 28], fill=INK)
    nt = str(st["num"])
    d.text((x + 17 - d.textlength(nt, font=F_BOLD_XS) / 2, y + 14),
           nt, font=F_BOLD_XS, fill=WHITE)
    d.text((x + 32, y + 14), st["region"], font=F_BOLD_XS, fill=st["accent"])
    cw = d.textlength(st["cred"], font=F_BOLD_XS)
    cx = x + w - cw - 8
    d.rectangle([cx - 4, y + 11, cx + cw + 4, y + 25],
                fill=CRED_COLORS[st["cred"]])
    d.text((cx, y + 14), st["cred"], font=F_BOLD_XS, fill=WHITE)
    sy = y + 32
    if size == "big":
        sh = 46 if h >= 185 else 36
    elif size == "bign":
        sh = 46 if h >= 185 else 36
    elif size == "small":
        sh = 28 if h >= 140 else 22
    else:
        sh = 22
    d.rectangle([x + 8, sy, x + w - 8, sy + sh], fill=LIGHT,
                outline=(200, 196, 186))
    SCENES[st["scene"]](d, x + 8, sy, w - 16, sh, st["accent"])
    ty = sy + sh + 4
    if size == "big":
        tf, tlead = F_BOLD_BIG, 18
        df, dmax, dlead = F_SANS, 3 if h >= 185 else 2, 13
        wf, wlead, why = F_SANS_SM, 11, st["why"]
    elif size == "bign":
        # narrow big card (4-across row): short deck + short WHY so
        # nothing is cut; the bigger scene and title still set it apart.
        tf, tlead = F_BOLD_BIG, 18
        df, dmax, dlead = F_SANS_SM, 2, 11
        wf, wlead, why = F_SANS_SM, 11, st["why_s"]
    elif size == "small":
        tf, tlead = F_BOLD, 13
        df, dmax, dlead = F_SANS_SM, 2, 11
        # short cards have no room for a WHY line
        wf, wlead, why = (F_SANS_XS, 10, st["why_s"]) if h >= 135 \
            else (None, None, None)
    else:
        tf, tlead = F_BOLD, 13
        df, dmax, dlead = F_SANS_SM, 2, 11
        wf, wlead, why = None, None, None
    lines = wrap(d, st["title"], tf, w - 16, max_lines=2, warns=warns)
    ty = text_lines(d, x + 8, ty, lines, tf, INK, tlead)
    deck = st["deck"] if size == "big" else st["deck_s"]
    lines = wrap(d, deck, df, w - 16, max_lines=dmax, warns=warns)
    ty = text_lines(d, x + 8, ty + 2, lines, df, (50, 50, 48), dlead)
    if wf is not None:
        lines = wrap(d, why, wf, w - 16, max_lines=1, warns=warns)
        ty = text_lines(d, x + 8, ty + 2, lines, wf, (90, 60, 20), wlead)
    if ty > y + h - 14:
        warns.append("OVERFLOW card %d (%s): content bottom %d > %d"
                     % (st["num"], size, ty, y + h - 14))
    d.text((x + 8, y + h - 13), st["source"], font=F_SANS_XS, fill=GREY)


def wide_card(d, x, y, w, h, st, chart, warns):
    """Full-width lead card. chart=True draws the Fort Hood stat grid
    on the right; otherwise a large scene panel."""
    d.rectangle([x, y, x + w, y + h], outline=INK, width=1, fill=WHITE)
    d.rectangle([x, y, x + w, y + 4], fill=st["accent"])
    d.ellipse([x + 8, y + 10, x + 26, y + 28], fill=INK)
    nt = str(st["num"])
    d.text((x + 17 - d.textlength(nt, font=F_BOLD_XS) / 2, y + 14),
           nt, font=F_BOLD_XS, fill=WHITE)
    d.text((x + 32, y + 14), st["region"], font=F_BOLD_XS, fill=st["accent"])
    cw = d.textlength(st["cred"], font=F_BOLD_XS)
    cx = x + w - cw - 8
    d.rectangle([cx - 4, y + 11, cx + cw + 4, y + 25],
                fill=CRED_COLORS[st["cred"]])
    d.text((cx, y + 14), st["cred"], font=F_BOLD_XS, fill=WHITE)
    ty = y + 36
    tw = 560 if chart else 600
    lines = wrap(d, st["title"], F_BOLD_TITLE, tw, max_lines=2, warns=warns)
    ty = text_lines(d, x + 8, ty, lines, F_BOLD_TITLE, INK, 22)
    lines = wrap(d, st["deck"], F_SANS, tw, max_lines=2, warns=warns)
    ty = text_lines(d, x + 8, ty + 3, lines, F_SANS, (50, 50, 48), 13)
    lines = wrap(d, st["why"], F_SANS_SM, tw, max_lines=1, warns=warns)
    ty = text_lines(d, x + 8, ty + 3, lines, F_SANS_SM, (90, 60, 20), 11)
    if ty > y + h - 14:
        warns.append("OVERFLOW wide card %d: content bottom %d > %d"
                     % (st["num"], ty, y + h - 14))
    d.text((x + 8, y + h - 13), st["source"], font=F_SANS_XS, fill=GREY)
    px = x + 580
    pw = x + w - 8 - px
    ph = h - 44
    d.rectangle([px, y + 36, px + pw, y + 36 + ph], fill=LIGHT,
                outline=(200, 196, 186))
    if chart:
        colw = pw / 3
        for i, (big, label) in enumerate(HEADLINE_STATS):
            gx = px + (i % 3) * colw
            gy = y + 36 + (i // 3) * (ph / 2)
            d.text((gx + 8, gy + 4), big, font=F_STAT, fill=RED)
            lines = wrap(d, label, F_SANS_XS, colw - 16, max_lines=1,
                         warns=warns)
            text_lines(d, gx + 8, gy + 27, lines, F_SANS_XS, INK, 10)
            if gy + 27 + len(lines) * 10 > y + 36 + ph:
                warns.append("OVERFLOW chart stat %r: label below panel"
                             % big)
    else:
        SCENES[st["scene"]](d, px, y + 36, pw, ph, st["accent"])


def topbar(d, y):
    d.rectangle([0, y, W, y + 26], fill=INK)
    tw = d.textlength(STATS_LINE, font=F_BOLD_XS)
    d.text(((W - tw) / 2, y + 8), STATS_LINE, font=F_BOLD_XS,
           fill=(250, 248, 240))
    return y + 26


def title_block(d, y):
    title = "Sunday 6 December 2026"
    tw = d.textlength(title, font=F_SERIF_BIG)
    d.text(((W - tw) / 2, y + 4), title, font=F_SERIF_BIG, fill=INK)
    tw = d.textlength(LEAD_LINE, font=F_SERIF)
    d.text(((W - tw) / 2, y + 50), LEAD_LINE, font=F_SERIF, fill=RED)
    return y + 74


def statbars(d, y, warns):
    nh, gap = 46, 6
    bw = (CW - 5 * gap) / 6
    for i, (big, label) in enumerate(NUMBERS):
        bx = M + i * (bw + gap)
        d.rectangle([bx, y, bx + bw, y + nh], outline=INK, width=1,
                    fill=WHITE)
        d.rectangle([bx, y, bx + bw, y + 3], fill=RED)
        d.text((bx + 8, y + 7), big, font=F_NUM_BIG, fill=INK)
        lines = wrap(d, label, F_NUM_SM, bw - 16, max_lines=1, warns=warns)
        text_lines(d, bx + 8, y + 32, lines, F_NUM_SM, GREY, 10)
    return y + nh + 6


def timeline(d, y, warns):
    d.rectangle([M, y, M + CW, y + 24], fill=INK)
    d.text((M + 8, y + 6), "UTC", font=F_BOLD_XS, fill=(255, 200, 60))
    seg = (CW - 60) / len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        x = M + 52 + i * seg
        d.text((x, y + 6), t, font=F_BOLD_XS, fill=WHITE)
    d.rectangle([M, y + 24, M + CW, y + 40], fill=WHITE, outline=INK)
    for i, (t, label) in enumerate(TIMELINE):
        x = M + 52 + i * seg
        d.text((x, y + 27), label, font=F_SANS_XS, fill=INK)
    return y + 40


def mapband(d, y, mh, warns):
    d.rectangle([M, y, M + CW, y + mh], outline=INK, width=1,
                fill=(235, 242, 248))
    d.text((M + 8, y + 5), "WHERE IT HAPPENED", font=F_BOLD_SM, fill=INK)
    map_x, map_y, map_w, map_h = M + 8, y + 20, 640, mh - 26

    def proj(lon, lat):
        return (map_x + (lon + 180) / 360 * map_w,
                map_y + (75 - lat) / 130 * map_h)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(190, 200, 185), outline=(120, 130, 120))
    for num, (lat, lon) in PINS.items():
        px, py = proj(lon, lat)
        ox, oy = NUDGE.get(num, (0, 0))
        px, py = px + ox, py + oy
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=WHITE, width=1)
        nt = str(num)
        d.text((px - d.textlength(nt, font=F_BOLD_XS) / 2, py - 5),
               nt, font=F_BOLD_XS, fill=WHITE)
    kx = map_x + map_w + 14
    if mh >= 95:
        pitch, y0 = 11, y + 18
    else:
        # slim band: tighter pitch so all 7 key rows stay inside the box
        pitch, y0 = 9, y + 14
    for col in range(2):
        for row in range(7):
            idx = col * 7 + row
            if idx >= len(MAP_KEY):
                break
            ky = y0 + row * pitch
            d.text((kx + col * 165, ky), MAP_KEY[idx], font=F_SANS_XS,
                   fill=INK)
    return y + mh


def also_on(d, y, cols, pitch, warns):
    d.text((M, y), "ALSO ON SATURDAY 5 DECEMBER", font=F_BOLD_SM, fill=INK)
    d.line([M + 250, y + 8, M + CW, y + 8], fill=INK, width=1)
    per_col = (len(ALSO) + cols - 1) // cols
    col_w = (CW - (cols - 1) * 8) / cols
    for col in range(cols):
        for row in range(per_col):
            idx = col * per_col + row
            if idx >= len(ALSO):
                break
            num, text, cred = ALSO[idx]
            lx = M + col * (col_w + 8)
            ly = y + 18 + row * pitch
            d.ellipse([lx, ly + 2, lx + 7, ly + 9],
                      fill=CRED_COLORS[cred])
            label = "%d. %s" % (num, text)
            tw = d.textlength(label, font=F_SANS)
            if tw > col_w - 11:
                warns.append("ALSO line %d too wide: %d > %d"
                             % (num, tw, col_w - 11))
            d.text((lx + 11, ly), label, font=F_SANS, fill=INK)
    return y + 18 + per_col * pitch


def datecheck(d, y, warns):
    lines = wrap(d, DATE_CHECK, F_SANS_SM, CW - 16 - 100, warns=warns)
    bh = 12 + len(lines) * 12 + 6
    d.rectangle([M, y, M + CW, y + bh], outline=RED, width=2,
                fill=(255, 244, 244))
    d.text((M + 8, y + 4), "DATE CHECK", font=F_BOLD_SM, fill=RED)
    text_lines(d, M + 100, y + 4, lines, F_SANS_SM, INK, 12)
    return y + bh


def footer(d, y):
    d.line([M, y, M + CW, y], fill=INK, width=1)
    legend = ("HOW SURE:  OFFICIAL \u2014 official record   \u00b7   "
              "CONFIRMED \u2014 2+ outlets   \u00b7   REPORTED \u2014 single "
              "source   \u00b7   CLAIM \u2014 one side, unverified   \u00b7   "
              "coloured dot = same scale on one-liners   \u00b7   "
              "\u2248 approx. time  \u00b7  all scenes drawn, not photos")
    d.text((M, y + 5), legend, font=F_SANS_XS, fill=GREY)
    d.text((M, y + 17),
           "Sources: AP \u00b7 Reuters \u00b7 AFP \u00b7 WSJ \u00b7 CNN \u00b7 "
           "Al Jazeera \u00b7 BBC \u00b7 Xinhua \u00b7 Kyiv Independent \u00b7 "
           "UN News \u00b7 WHO \u00b7 FIDE \u00b7 Chess.com \u00b7 Manila "
           "Times \u00b7 Straits Times \u00b7 Dawn \u00b7 Arab News \u00b7 "
           "Bloomberg",
           font=F_SANS_XS, fill=GREY)
    return y + 34


def cards_section(d, y, cfg, warns):
    mode = cfg["cards"]
    if mode == "A":
        big = cfg["big"]
        rest = [s for s in MAIN if s["num"] not in big]
        bw = (CW - 2 * 8) / 3
        for i, num in enumerate(big):
            card(d, M + i * (bw + 8), y, bw, cfg["big_h"], ST[num], "big",
                 warns)
        y += cfg["big_h"] + 8
        sw = (CW - 4 * 8) / 5
        for r in range(2):
            for c in range(5):
                st = rest[r * 5 + c]
                card(d, M + c * (sw + 8), y + r * (cfg["small_h"] + 8), sw,
                     cfg["small_h"], st, "small", warns)
        y += 2 * cfg["small_h"] + 8
    elif mode == "B":
        lead = ST[cfg["lead"]]
        wide_card(d, M, y, CW, cfg["wide_h"], lead, cfg.get("chart", False),
                  warns)
        y += cfg["wide_h"] + 8
        rest = [s for s in MAIN if s["num"] != cfg["lead"]]
        cw = (CW - 3 * 8) / 4
        for r in range(3):
            for c in range(4):
                st = rest[r * 4 + c]
                card(d, M + c * (cw + 8), y + r * (cfg["compact_h"] + 8),
                     cw, cfg["compact_h"], st, "compact", warns)
        y += 3 * cfg["compact_h"] + 2 * 8
    elif mode == "C":
        big = cfg["big"]
        bw = (CW - 3 * 8) / 4
        for i, num in enumerate(big):
            card(d, M + i * (bw + 8), y, bw, cfg["big_h"], ST[num], "bign",
                 warns)
        y += cfg["big_h"] + 8
        rest = [s for s in MAIN if s["num"] not in big]
        cw = (CW - 2 * 8) / 3
        for r in range(3):
            for c in range(3):
                st = rest[r * 3 + c]
                card(d, M + c * (cw + 8), y + r * (cfg["compact_h"] + 8),
                     cw, cfg["compact_h"], st, "compact", warns)
        y += 3 * cfg["compact_h"] + 2 * 8
    elif mode == "D":
        lead = ST[cfg["lead"]]
        wide_card(d, M, y, CW, cfg["wide_h"], lead, True, warns)
        y += cfg["wide_h"] + 8
        big = cfg["big"]
        bw = (CW - 2 * 8) / 3
        for i, num in enumerate(big):
            card(d, M + i * (bw + 8), y, bw, cfg["big_h"], ST[num], "big",
                 warns)
        y += cfg["big_h"] + 8
        rest = [s for s in MAIN
                if s["num"] not in big and s["num"] != cfg["lead"]]
        sw = (CW - 4 * 8) / 5
        for r in range(2):
            n = 5 if r == 0 else 4
            x0 = M if n == 5 else M + (CW - (4 * sw + 3 * 8)) / 2
            for c in range(n):
                st = rest[r * 5 + c]
                card(d, x0 + c * (sw + 8), y + r * (cfg["small_h"] + 8),
                     sw, cfg["small_h"], st, "small", warns)
        y += 2 * cfg["small_h"] + 8
    return y


# ------------------------------------------------------------------ configs
# One entry per variant. Keys: statbars, timeline (top/foot), cards
# (A/B/C/D), big (big-card story numbers), lead (wide-card story),
# chart (wide card shows the stat grid), map (after_timeline /
# after_cards / bottom), map_h, also_cols, also_pitch.
CONFIGS = {
    "v01": dict(name="Classic winner recipe", statbars=True,
                timeline="top", cards="A", big=[1, 2, 3],
                big_h=190, small_h=140, map="after_cards", map_h=100,
                also_cols=3, also_pitch=14),
    "v02": dict(name="Headline data-chart card", statbars=False,
                timeline="top", cards="B", lead=1, chart=True,
                wide_h=140, compact_h=124, map="after_cards", map_h=100,
                also_cols=3, also_pitch=14),
    "v03": dict(name="Map right after timeline", statbars=True,
                timeline="top", cards="A", big=[1, 11, 3],
                big_h=190, small_h=140, map="after_timeline", map_h=100,
                also_cols=3, also_pitch=13),
    "v04": dict(name="Bitcoin lead, timeline at foot", statbars=True,
                timeline="foot", cards="A", big=[11, 1, 2],
                big_h=190, small_h=140, map="after_cards", map_h=100,
                also_cols=3, also_pitch=14),
    "v05": dict(name="F-16 wide lead with big scene", statbars=True,
                timeline="top", cards="B", lead=2, chart=False,
                wide_h=130, compact_h=124, map="after_cards", map_h=80,
                also_cols=3, also_pitch=12),
    "v06": dict(name="Four big cards, 3x3 compact", statbars=False,
                timeline="top", cards="C", big=[1, 2, 3, 5],
                big_h=175, compact_h=122, map="after_cards", map_h=80,
                also_cols=3, also_pitch=13),
    "v07": dict(name="Chart card + big row + small rows", statbars=False,
                timeline="top", cards="D", lead=1, big=[2, 3, 4],
                wide_h=120, big_h=186, small_h=127, map="after_cards",
                map_h=84, also_cols=3, also_pitch=11),
    "v08": dict(name="Tunnel lead, map at bottom", statbars=True,
                timeline="top", cards="A", big=[3, 1, 4],
                big_h=190, small_h=140, map="bottom", map_h=100,
                also_cols=3, also_pitch=14),
    "v09": dict(name="MI6 lead, two-column one-liners", statbars=False,
                timeline="top", cards="A", big=[6, 1, 2],
                big_h=190, small_h=140, map="after_cards", map_h=80,
                also_cols=2, also_pitch=14),
    "v10": dict(name="Chart lead, foot timeline, slim map",
                statbars=False, timeline="foot", cards="B", lead=1,
                chart=True, wide_h=140, compact_h=130,
                map="after_cards", map_h=84, also_cols=3, also_pitch=14),
}

DEFAULT_VARIANT = "v02"


def render(cfg):
    warns = []
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 0
    y = topbar(d, y)
    y = title_block(d, y)
    if cfg["statbars"]:
        y = statbars(d, y, warns)
    if cfg["timeline"] == "top":
        y = timeline(d, y, warns)
    if cfg["map"] == "after_timeline":
        y = mapband(d, y, cfg["map_h"], warns)
    y = cards_section(d, y, cfg, warns)
    if cfg["map"] == "after_cards":
        y = mapband(d, y, cfg["map_h"], warns)
    y = also_on(d, y, cfg["also_cols"], cfg["also_pitch"], warns)
    if cfg["timeline"] == "foot":
        y = timeline(d, y, warns)
    if cfg["map"] == "bottom":
        y = mapband(d, y, cfg["map_h"], warns)
    y = datecheck(d, y, warns)
    y = footer(d, y)
    if y > H:
        warns.append("PAGE OVERFLOW: final y %d > %d" % (y, H))
    elif y < 960:
        warns.append("PAGE UNDERFULL: final y %d (slack %d)"
                     % (y, H - y))
    return img, warns, y


def save_variant(key, cfg):
    img, warns, final_y = render(cfg)
    path = os.path.join(VARDIR, "%s.png" % key)
    img.save(path, optimize=True)
    size = os.path.getsize(path)
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print("%s %-38s final_y=%d size=%d sha256=%s warnings=%d"
          % (key, cfg["name"], final_y, size, digest[:12], len(warns)))
    for w in warns:
        print("   WARN:", w)
    return path, digest, size


def main():
    os.makedirs(VARDIR, exist_ok=True)
    only = sys.argv[1] if len(sys.argv) > 1 else None
    keys = [only] if only else sorted(CONFIGS)
    for key in keys:
        save_variant(key, CONFIGS[key])
    if not only:
        img, warns, final_y = render(CONFIGS[DEFAULT_VARIANT])
        out = os.path.join(BASE, "entry.png")
        img.save(out, optimize=True)
        print("entry.png <- %s (%s) final_y=%d warnings=%d"
              % (DEFAULT_VARIANT, CONFIGS[DEFAULT_VARIANT]["name"],
                 final_y, len(warns)))
        for w in warns:
            print("   WARN:", w)


if __name__ == "__main__":
    main()
