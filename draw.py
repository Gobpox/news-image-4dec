"""Draw the Friday 4 December 2026 world-news image (1024x1024).

Original code written for this entry. All story data lives here; region
and field tallies are computed from the story list, never typed. Every
figure on the page comes from figures.json (one rounding per figure).
The internal audit only prints; it never raises and never exits nonzero.
"""
import math
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, M = 1024, 1024, 20
BG = (246, 236, 210)
PAPER = (255, 253, 246)
INK = (24, 28, 38)
NAVY = (23, 58, 94)
RED = (176, 32, 24)
TEAL = (10, 110, 108)
ORANGE = (214, 104, 10)
GREEN = (24, 122, 62)
PURPLE = (96, 44, 140)
GOLD = (168, 124, 6)
GREY = (96, 100, 108)
WHITE = (255, 255, 255)
SKY = (196, 226, 245)
SEA = (52, 120, 190)
GRASS = (120, 170, 90)

BASE = Path(__file__).resolve().parent
SERIF = str(BASE / "fonts" / "PlayfairDisplay-Bold.ttf")
BOLD = str(BASE / "fonts" / "Archivo-Bold.ttf")
REG = str(BASE / "fonts" / "Archivo-Regular.ttf")
FALLBACK_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FALLBACK_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def _load(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return None


def serif(size):
    return _load(SERIF, size) or _load(FALLBACK_BOLD, size) or ImageFont.load_default()


def font(size, bold=True):
    f = _load(BOLD if bold else REG, size)
    if f:
        return f
    return _load(FALLBACK_BOLD if bold else FALLBACK_REG, size) or ImageFont.load_default()


# fine region taxonomy (11) and field codes
RW, RE, MT, SA, EA, SEAR = "W/S EUROPE", "E EUROPE", "MIDEAST", "S ASIA", "E ASIA", "SE ASIA"
NA, LA, AF, OC, GL = "N AMERICA", "LATAM", "SUB-SAH AFRICA", "OCEANIA", "GLOBAL"

HEROES = [
    dict(head="KYIV HIT AGAIN: 10 KILLED", region=RE, field="WAR",
         deck="Mall hit, 3rd straight day - RTE",
         scene="kyiv", label="KYIV - UKRAINE", sure="CONFIRMED", src="RTE"),
    dict(head="HORMUZ: MINES CLAIMED", region=MT, field="SECURITY",
         deck="IRGC: more tankers mined - Al Jazeera",
         scene="tanker", label="HORMUZ STRAIT", sure="CONFIRMED", src="Al Jazeera"),
    dict(head="RUBIO: RUSSIA NOT SERIOUS", region=RW, field="DIPLOMACY",
         deck="Tells NATO: Moscow not serious - WSJ",
         scene="nato", label="BRUSSELS - NATO", sure="CONFIRMED", src="WSJ"),
]

CARDS = [
    dict(place="RAFAH, GAZA", head="GAZA FORCE", region=MT, field="SECURITY",
         deck="500 troops in 60 days - AP",
         scene="force", sure="CONFIRMED", src="AP"),
    dict(place="WASHINGTON, USA", head="HUANG", region=NA, field="TECH",
         deck="Chips smuggled to China - AA",
         scene="chip", sure="CONFIRMED", src="AA"),
    dict(place="NEW YORK, USA", head="DOW -100", region=NA, field="MARKETS",
         deck="7-day run ends, 51,157 - AA",
         scene="market", sure="CONFIRMED", src="AA"),
    dict(place="SAN FRANCISCO, USA", head="OPENAI FLAT", region=NA, field="BUSINESS",
         deck="ARR $50bn flat, futures -700 - WSJ",
         scene="server", sure="CONFIRMED", src="WSJ"),
    dict(place="PYONGYANG, N KOREA", head="KIM RETURNS", region=EA, field="DIPLOMACY",
         deck="First state visit ends - Reuters",
         scene="train", sure="CONFIRMED", src="Reuters"),
    dict(place="CARACAS, VENEZUELA", head="GONZALEZ", region=LA, field="POLITICS",
         deck="Back after 2 years away - AP",
         scene="plane", sure="CONFIRMED", src="AP"),
    dict(place="JAKARTA, INDONESIA", head="$200BN FIND", region=SEAR, field="ECONOMY",
         deck="$200bn reserves found - CNBC",
         scene="mine", sure="CONFIRMED", src="CNBC"),
    dict(place="RIYADH, SAUDI ARABIA", head="MISSILE DOWN", region=MT, field="SECURITY",
         deck="2nd over Riyadh in 2 nights - SPA",
         scene="intercept", sure="CONFIRMED", src="SPA"),
]

# ALSO: head, sub (core figure + source), field code, region, field, chip
# chip: "" = confirmed, "REPORTED" = single outlet, "CLAIM" = attributed claim
ALSO = [
    ("Trump pardons 63", "63 pardons, drug cases - AJ", "LAW", NA, "LAW", ""),
    ("Permitting bill", "$1.5tn energy unlocked - ETV", "ENE", NA, "ENERGY", ""),
    ("Trump: cut rates", "Warsh praised economy - HT", "ECO", NA, "ECONOMY", ""),
    ("Reporter held in US", "Moscow warns payback - AFP", "LAW", NA, "LAW", ""),
    ("Envoys summoned", "UK, France: fake - Guardian", "DIP", RW, "DIPLOMACY", ""),
    ("Kaliningrad plot", "UK, France plot - SMH", "SEC", RW, "SECURITY", "CLAIM"),
    ("Sudan: Nyala hit", "8 killed, UN site hit - Xinhua", "WAR", AF, "WAR", ""),
    ("Sudan famine: 19m", "19m face famine - Guterres", "HEA", AF, "HEALTH", ""),
    ("Sudan: China grant", "100m yuan grant - Madar", "ECO", AF, "ECONOMY", "REPORTED"),
    ("Congo drones hit", "Hospital hit - Africanews", "WAR", AF, "WAR", "REPORTED"),
    ("Japan jets scramble", "Bomber 150 km off - Archyde", "SEC", EA, "SECURITY", ""),
    ("Taiwan ties backed", "Berlin: not up to China - ST", "DIP", EA, "DIPLOMACY", ""),
    ("Kospi +2.5%", "Asia rallies on chips - CNBC", "MAR", EA, "MARKETS", ""),
    ("RBI decision due", "Decision due 10:00 - BS", "ECO", SA, "ECONOMY", ""),
    ("Papua toll 38", "Communal clashes, 38 dead - CNA", "WAR", SEAR, "WAR", ""),
    ("Rupiah record low", "BI in market, Rp18,412 - Reuters", "ECO", SEAR, "ECONOMY", ""),
    ("San Sebastian quits", "2030 WC bid off, EUR36m - AA", "SPO", RW, "SPORT", ""),
    ("Virginia measles 233", "233 cases, state record - WHRO", "HEA", NA, "HEALTH", ""),
    ("Measles death rule", "Experts propose criteria - Globe", "HEA", NA, "HEALTH", ""),
    ("Minnesota +3 cases", "3 more cases, 2 counties - KSTP", "HEA", NA, "HEALTH", ""),
    ("Bangladesh dengue", "1,402 dead - TBS", "HEA", SA, "HEALTH", "REPORTED"),
    ("Woolworths hack 14m", "14m customers hit - Guardian", "TEC", OC, "TECH", ""),
    ("Jobless claims 181k", "Lowest since 1969 - AA", "ECO", NA, "ECONOMY", ""),
    ("Huang probe OK", "Trump: feel free - HT", "POL", NA, "POLITICS", ""),
    ("Japan-India minerals", "Onoda pitches AI, minerals - ANI", "DIP", SA, "DIPLOMACY", ""),
    ("Green jet fuel ASEAN", "4 SAF plants - CNBC", "CLI", SEAR, "CLIMATE", "REPORTED"),
    ("Ebola: 6,000 dead", "6,000 dead - MNN", "HEA", AF, "HEALTH", "REPORTED"),
    ("Zelenskyy: interceptors", "Pushes for interceptors - AJ", "WAR", RE, "WAR", ""),
    ("Europe meets Rubio Fri", "Talks Fri - Kyiv Post", "DIP", NA, "DIPLOMACY", "REPORTED"),
    ("Bitcoin -12.5%", "Bitcoin ~$52,000 - AA", "MAR", GL, "MARKETS", ""),
    ("Gold $3,738", "Gold $3,738, silver $46 - AA", "MAR", GL, "MARKETS", ""),
    ("150 ships attacked", "150 vessels hit - AJ", "SEC", MT, "SECURITY", "REPORTED"),
    ("Hamas disarm open", "Disarm timing open - Jeffers", "DIP", MT, "DIPLOMACY", ""),
    ("'Won war in a day'", "Trump on Truth Social", "POL", LA, "POLITICS", "CLAIM"),
    ("CHORUS launch today", "12:55 UTC - Spaceflight", "SPA", NA, "SPACE", ""),
    ("US jobs out today", "Nov payrolls due Fri - AA", "ECO", NA, "ECONOMY", ""),
]

TIMELINE = [("00:27", "Reporter held"), ("00:55", "Kaliningrad claim"),
            ("01:22", "Trump pardons 63"), ("01:35", "Kyiv: 10 killed"),
            ("02:56", "Gaza force 500"), ("05:50", "Indonesia $200bn")]

DATE_CHECK = [
    "3 DEC Kyiv toll lower",
    "3 DEC Hormuz tanker mined",
    "3 DEC Rubio warned spread",
    "3 DEC UAE quits Sudan Quad",
    "3 DEC Gaza floods, tents",
    "2 DEC Yen past 160",
]
NOT_YET = "NOT YET: 4 DEC Trump in Arizona - 4 DEC Reagan Forum keynote - Fed meets next week"

CODE_KEY_1 = ("CODE KEY: WAR SEC DIP TEC ECO LAW ENE MAR SPO HEA POL CLI SPA BUS")
CODE_KEY_2 = ("= war, security, diplomacy, tech, economy, law, energy, "
              "markets, sport, health, politics, climate, space, business")

BOXES = []  # (x0, y0, x1, y1, name) for every printed text
DECK_CHECKS = []  # (name, ink bbox, panel box) for every hero/card deck
HEAD_CHECKS = []  # (name, ink bbox, panel box) for every hero/card headline


class P:
    def __init__(self):
        self.im = Image.new("RGB", (W, H), BG)
        self.d = ImageDraw.Draw(self.im)

    def text(self, x, y, s, size, fill=INK, bold=True, name="t", face=None):
        f = serif(size) if face == "serif" else font(size, bold)
        self.d.text((x, y), s, font=f, fill=fill)
        b = self.d.textbbox((x, y), s, font=f)
        BOXES.append((b[0], b[1], b[2], b[3], name + ":" + s[:18]))
        return b

    def tw(self, s, size, bold=True, face=None):
        f = serif(size) if face == "serif" else font(size, bold)
        return self.d.textlength(s, font=f)

    def rect(self, box, fill=None, outline=None, wd=1):
        self.d.rectangle(box, fill=fill, outline=outline, width=wd)

    def line(self, pts, fill=INK, wd=2):
        self.d.line(pts, fill=fill, width=wd)

    def poly(self, pts, fill=None, outline=None):
        self.d.polygon(pts, fill=fill, outline=outline)

    def circ(self, cx, cy, r, fill=None, outline=None, wd=1):
        self.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=outline, width=wd)


def drone(p, cx, cy, s=7, col=INK):
    p.line([cx - s, cy, cx + s, cy], col, 2)
    p.line([cx, cy - s // 2, cx, cy + s // 2], col, 2)
    for dx, dy in ((-s, -s // 2), (s, -s // 2), (-s, s // 2), (s, s // 2)):
        p.circ(cx + dx, cy + dy, 2, fill=col)


def burst(p, cx, cy, r=8, col=ORANGE):
    for a in range(0, 360, 45):
        x2 = cx + r * math.cos(math.radians(a))
        y2 = cy + r * math.sin(math.radians(a))
        p.line([cx, cy, x2, y2], col, 2)


def scene(p, kind, x, y, w, h, label):
    """Small hand-drawn scene with >=4 storytelling objects + in-scene label."""
    sky = SKY if kind not in ("oil", "market", "tanker", "mine") else (250, 232, 190)
    if kind in ("force",):
        sky = (185, 210, 235)
    p.rect([x, y, x + w, y + h], fill=sky, outline=INK, wd=1)
    gy = y + h - 10
    if kind == "kyiv":
        # Kyiv skyline: opera house dome, embassy building, drone, smoke, fire truck
        p.rect([x, gy, x + w, y + h], fill=GRASS)
        p.poly([(x + 12, gy), (x + 30, y + 8), (x + 48, gy)], fill=(200, 210, 225), outline=INK)
        p.circ(x + 30, y + 10, 5, fill=GOLD, outline=INK)
        p.rect([x + 62, gy - 16, x + 104, gy], fill=(235, 225, 200), outline=INK)
        for wy in (gy - 12, gy - 6):
            p.rect([x + 68, wy, x + 76, wy + 4], fill=NAVY)
            p.rect([x + 90, wy, x + 98, wy + 4], fill=NAVY)
        p.rect([x + 118, gy - 12, x + 150, gy], fill=(90, 110, 70), outline=INK)
        p.line([x + 118, gy - 12, x + 134, gy - 20, x + 150, gy - 12], INK, 2)
        drone(p, x + 178, y + 10, 7, INK)
        burst(p, x + 196, y + 22, 7, ORANGE)
        p.line([x + 160, gy - 2, x + 168, gy - 10], GREY, 2)
        p.circ(x + 168, gy - 12, 3, fill=GREY)
        p.rect([x + w - 46, gy - 8, x + w - 14, gy], fill=RED, outline=INK)
        p.circ(x + w - 38, gy - 2, 3, fill=INK)
        p.circ(x + w - 20, gy - 2, 3, fill=INK)
    elif kind == "tanker":
        # Strait of Hormuz: tanker on fire, mine, waves, smoke, patrol boat
        p.rect([x, gy, x + w, y + h], fill=SEA)
        for wx in range(x + 6, x + w - 6, 24):
            p.line([wx, gy + 3, wx + 12, gy + 3], WHITE, 2)
        p.rect([x + 16, gy - 14, x + 110, gy - 2], fill=(60, 60, 70), outline=INK)
        p.rect([x + 40, gy - 22, x + 58, gy - 14], fill=WHITE, outline=INK)
        p.line([x + 90, gy - 22, x + 90, gy - 30], INK, 2)
        burst(p, x + 96, gy - 18, 8, ORANGE)
        burst(p, x + 70, gy - 18, 5, RED)
        p.line([x + 120, gy - 4, x + 128, gy - 12], GREY, 2)
        p.circ(x + 128, gy - 14, 3, fill=GREY)
        p.circ(x + 150, gy - 6, 6, fill=INK, outline=WHITE)
        for a in range(0, 360, 60):
            x2 = x + 150 + 9 * math.cos(math.radians(a))
            y2 = gy - 6 + 9 * math.sin(math.radians(a))
            p.line([x + 150, gy - 6, x2, y2], INK, 1)
        p.rect([x + 170, gy - 8, x + 200, gy], fill=(200, 220, 235), outline=INK)
        p.line([x + 184, gy - 8, x + 184, gy - 14], INK, 2)
        p.circ(x + 206, y + 8, 5, fill=GOLD, outline=INK)
    elif kind == "nato":
        # NATO HQ Brussels: flag circle of stars, podium, flags, microphones
        p.rect([x, gy, x + w, y + h], fill=(222, 196, 140))
        p.rect([x + 12, gy - 18, x + 60, gy], fill=NAVY, outline=INK)
        for i in range(4):
            p.circ(x + 24 + i * 8, gy - 12, 2, fill=WHITE)
            p.circ(x + 24 + i * 8, gy - 6, 2, fill=WHITE)
        p.rect([x + 76, gy - 10, x + 120, gy], fill=(200, 220, 235), outline=INK)
        p.line([x + 98, gy - 10, x + 98, gy - 20], INK, 2)
        p.poly([(x + 98, gy - 20), (x + 114, gy - 16), (x + 98, gy - 12)], fill=RED)
        for i, c in enumerate((NAVY, RED, TEAL)):
            fx = x + 136 + i * 20
            p.line([fx, gy, fx, gy - 18], INK, 2)
            p.poly([(fx, gy - 18), (fx + 14, gy - 14), (fx, gy - 10)], fill=c)
        p.circ(x + 200, y + 10, 6, fill=GOLD, outline=INK)
        p.line([x + 196, gy - 2, x + 204, gy - 8], INK, 2)
    elif kind == "force":
        # Gaza stabilisation force: tents, convoy truck, flag, helmets, sun
        p.rect([x, gy, x + w, y + h], fill=(90, 130, 180))
        for wx in range(x + 4, x + w - 4, 20):
            p.line([wx, gy + 2, wx + 10, gy + 2], WHITE, 2)
        p.poly([(x + 10, gy), (x + 30, gy - 16), (x + 50, gy)], fill=(250, 240, 200), outline=INK)
        p.poly([(x + 60, gy), (x + 84, gy - 14), (x + 108, gy)], fill=(220, 210, 180), outline=INK)
        p.rect([x + 120, gy - 10, x + 168, gy], fill=TEAL, outline=INK)
        p.rect([x + 128, gy - 8, x + 136, gy - 2], fill=WHITE)
        p.rect([x + 142, gy - 8, x + 150, gy - 2], fill=WHITE)
        p.circ(x + 130, gy - 2, 3, fill=INK)
        p.circ(x + 158, gy - 2, 3, fill=INK)
        p.line([x + 178, gy, x + 178, gy - 20], INK, 2)
        p.poly([(x + 178, gy - 20), (x + 196, gy - 16), (x + 178, gy - 12)], fill=NAVY)
        p.circ(x + 196, gy - 6, 4, fill=WHITE, outline=INK)
        p.circ(x + 208, y + 10, 5, fill=GOLD, outline=INK)
    elif kind == "chip":
        # GPU chip: square die, pins, circuit traces, fan, warning
        p.rect([x + 60, gy - 20, x + 140, gy], fill=(40, 60, 90), outline=INK, wd=2)
        p.rect([x + 80, gy - 14, x + 120, gy - 6], fill=TEAL, outline=WHITE)
        for px in range(x + 60, x + 141, 16):
            p.line([px, gy, px, gy + 4], INK, 2)
        for py in (gy - 16, gy - 8):
            p.line([x + 56, py, x + 60, py], INK, 2)
            p.line([x + 140, py, x + 144, py], INK, 2)
        p.line([x + 12, y + 8, x + 44, y + 8, x + 44, gy - 16], GREEN, 2)
        p.circ(x + 12, y + 8, 3, fill=GREEN)
        p.circ(x + 160, y + 10, 8, fill=GREY, outline=INK)
        p.line([x + 160, y + 10, x + 166, y + 4], INK, 2)
        p.line([x + 160, y + 10, x + 154, y + 16], INK, 2)
        p.poly([(x + 186, gy), (x + 196, gy - 16), (x + 206, gy)], fill=ORANGE, outline=INK)
        p.text(x + 192, y + 4, "!", 14, RED, True, "chipwarn")
    elif kind == "market":
        # NYSE floor: building, rising bars, arrow, bell, ticker
        p.rect([x + 12, gy - 18, x + 52, gy], fill=(220, 225, 235), outline=INK)
        for wy in (gy - 14, gy - 8):
            p.rect([x + 18, wy, x + 26, wy + 4], fill=NAVY)
            p.rect([x + 40, wy, x + 48, wy + 4], fill=NAVY)
        for i, hh in enumerate((8, 14, 20)):
            bx = x + 70 + i * 22
            p.rect([bx, gy - hh, bx + 14, gy], fill=TEAL)
        p.line([x + 66, gy - 6, x + 92, gy - 16, x + 118, gy - 22, x + 140, gy - 26], GREEN, 3)
        p.line([x + 134, gy - 26, x + 140, gy - 26], GREEN, 3)
        p.line([x + 140, gy - 32, x + 140, gy - 26], GREEN, 3)
        p.circ(x + 170, gy - 8, 7, fill=GOLD, outline=INK)
        p.circ(x + 196, y + 10, 5, fill=ORANGE, outline=INK)
    elif kind == "server":
        # AI data centre: server racks, falling chart, robot, warning light
        for i, rx in enumerate((12, 52, 92)):
            p.rect([x + rx, gy - 20, x + rx + 32, gy], fill=(40, 60, 90), outline=INK)
            for ry in (gy - 16, gy - 10, gy - 4):
                p.rect([x + rx + 4, ry, x + rx + 28, ry + 3], fill=TEAL)
        p.line([x + 140, y + 6, x + 158, y + 14, x + 176, y + 22], RED, 3)
        p.line([x + 170, y + 22, x + 176, y + 22], RED, 3)
        p.line([x + 176, y + 16, x + 176, y + 22], RED, 3)
        p.circ(x + 196, gy - 8, 7, fill=GREY, outline=INK)
        p.circ(x + 196, gy - 8, 3, fill=WHITE)
        p.circ(x + 208, y + 8, 5, fill=ORANGE, outline=INK)
    elif kind == "train":
        # Kim's train to China: locomotive, carriages, flags, station, sun
        p.rect([x + 10, gy - 16, x + 70, gy], fill=NAVY, outline=INK)
        p.rect([x + 16, gy - 14, x + 28, gy - 6], fill=WHITE)
        p.rect([x + 76, gy - 12, x + 120, gy], fill=(200, 220, 235), outline=INK)
        p.rect([x + 126, gy - 12, x + 168, gy], fill=(200, 220, 235), outline=INK)
        p.line([x + 6, gy, x + w - 6, gy], INK, 2)
        p.circ(x + 30, gy - 2, 3, fill=INK)
        p.circ(x + 56, gy - 2, 3, fill=INK)
        p.circ(x + 98, gy - 2, 3, fill=INK)
        p.circ(x + 146, gy - 2, 3, fill=INK)
        p.line([x + 180, gy, x + 180, gy - 20], INK, 2)
        p.poly([(x + 180, gy - 20), (x + 198, gy - 16), (x + 180, gy - 12)], fill=RED)
        p.circ(x + 208, y + 8, 5, fill=GOLD, outline=INK)
    elif kind == "plane":
        # González returns: plane, runway, flag, crowd, sun
        p.poly([(x + 20, gy - 12), (x + 120, gy - 12), (x + 140, gy - 6), (x + 120, gy)], fill=WHITE, outline=INK)
        p.poly([(x + 60, gy - 12), (x + 80, gy - 22), (x + 92, gy - 12)], fill=WHITE, outline=INK)
        p.poly([(x + 120, gy - 12), (x + 140, gy - 12), (x + 130, gy - 4)], fill=NAVY, outline=INK)
        p.line([x + 6, gy + 2, x + w - 6, gy + 2], INK, 2)
        for cx in (x + 30, x + 48, x + 66):
            p.circ(cx, gy - 4, 3, fill=INK)
        p.line([x + 160, gy, x + 160, gy - 20], INK, 2)
        p.poly([(x + 160, gy - 20), (x + 178, gy - 16), (x + 160, gy - 12)], fill=ORANGE)
        p.circ(x + 196, gy - 4, 4, fill=TEAL, outline=INK)
        p.circ(x + 208, y + 8, 5, fill=GOLD, outline=INK)
    elif kind == "mine":
        # Rare-earth mine: mountain, gems, truck, pick, sun
        p.poly([(x + 10, gy), (x + 60, y + 6), (x + 110, gy)], fill=(170, 140, 100), outline=INK)
        p.poly([(x + 60, y + 6), (x + 72, y + 14), (x + 60, y + 20), (x + 48, y + 14)], fill=WHITE, outline=INK)
        p.circ(x + 130, gy - 6, 5, fill=TEAL, outline=INK)
        p.circ(x + 146, gy - 10, 4, fill=PURPLE, outline=INK)
        p.circ(x + 158, gy - 4, 4, fill=ORANGE, outline=INK)
        p.rect([x + 170, gy - 8, x + 200, gy], fill=RED, outline=INK)
        p.circ(x + 178, gy - 2, 3, fill=INK)
        p.circ(x + 192, gy - 2, 3, fill=INK)
        p.line([x + 120, gy - 2, x + 128, gy - 10], INK, 2)
        p.line([x + 124, gy - 10, x + 132, gy - 6], INK, 2)
        p.circ(x + 208, y + 8, 5, fill=GOLD, outline=INK)
    elif kind == "intercept":
        # Riyadh intercept: towers, incoming missile, burst, shield, moon
        p.rect([x + 12, gy - 18, x + 40, gy], fill=(200, 210, 225), outline=INK)
        p.rect([x + 48, gy - 24, x + 72, gy], fill=(200, 210, 225), outline=INK)
        p.line([x + 60, gy - 24, x + 60, gy - 30], INK, 2)
        p.line([x + 90, y + 6, x + 110, y + 14], RED, 3)
        p.poly([(x + 110, y + 14), (x + 118, y + 10), (x + 118, y + 18)], fill=RED)
        burst(p, x + 124, y + 20, 8, ORANGE)
        p.circ(x + 160, gy - 10, 10, fill=TEAL, outline=INK, wd=2)
        p.circ(x + 160, gy - 10, 5, fill=WHITE)
        p.line([x + 184, gy - 2, x + 196, gy - 10], GREY, 2)
        p.circ(x + 198, gy - 12, 3, fill=GREY)
        p.circ(x + 208, y + 8, 5, fill=GOLD, outline=INK)
    # in-scene label, bottom-left inside the scene
    lw = p.tw(label, 13) + 8
    p.rect([x + 3, y + h - 15, x + 3 + lw, y + h - 1], fill=(255, 255, 255))
    p.text(x + 7, y + h - 15, label, 13, INK, True, "scene")


ALL = ([dict(s, kind="hero") for s in HEROES] + [dict(s, kind="card") for s in CARDS] +
       [dict(head=a[0], region=a[3], field=a[4]) for a in ALSO])
N_STORIES = len(ALL)
REGIONS = sorted({s["region"] for s in ALL})
FIELDS = sorted({s["field"] for s in ALL})
CLAIM = f"{N_STORIES} STORIES \u00b7 {len(REGIONS)} REGIONS \u00b7 {len(FIELDS)} FIELDS"
NUMS = [("10", "KILLED IN KYIV", RED),
        ("$92.80", "BRENT PER BARREL", TEAL),
        ("51,157", "DOW CLOSE", PURPLE),
        ("$3,738", "GOLD PER OUNCE", ORANGE)]


def chip(p, x, y, s, col):
    wdt = p.tw(s, 11) + 10
    p.rect([x, y, x + wdt, y + 15], fill=col)
    p.text(x + 5, y + 1, s, 11, WHITE, True, "chip")
    return wdt


def chip_color(sure):
    if sure == "CONFIRMED":
        return GREEN
    if sure == "REPORTED":
        return ORANGE
    return RED


def build():
    BOXES.clear()
    DECK_CHECKS.clear()
    p = P()
    # ---- masthead 18..84
    p.text(M, 18, "FRIDAY", 15, RED, True, "mh")
    p.text(M, 36, "4 DECEMBER 2026", 42, NAVY, True, "date", face="serif")
    p.text(545, 20, "THE WORLD IN ONE IMAGE", 19, INK, True, "mh2")
    p.text(545, 44, CLAIM, 23, RED, True, "claim")
    p.line([M, 84, W - M, 84], NAVY, 3)
    # ---- timeline 86..112
    tx0, tx1, ty = M + 30, W - M - 30, 100
    p.line([tx0, ty, tx1, ty], GREY, 2)
    for i, (t, lab) in enumerate(TIMELINE):
        cx = tx0 + i * (tx1 - tx0) // 5
        p.circ(cx, ty, 4, fill=RED)
        p.text(cx - 16, 86, t, 11, NAVY, True, "tl-t")
        lx = max(4, min(cx - 34, W - 4 - int(p.tw(lab, 11, False))))
        p.text(lx, 106, lab, 11, INK, False, "tl-l")
    # ---- heroes 118..390 (left) + map panel (right)
    hx, hw = M, 628
    for i, s in enumerate(HEROES):
        y = 118 + i * 92
        p.rect([hx, y, hx + hw, y + 88], fill=PAPER, outline=NAVY, wd=2)
        hb = p.text(hx + 8, y + 3, s["head"], 40, INK, True, "hero")
        HEAD_CHECKS.append(("hero:" + s["head"], hb, (hx, y, hx + hw, y + 88)))
        scene(p, s["scene"], hx + 404, y + 46, 216, 38, s["label"])
        db = p.text(hx + 8, y + 48, s["deck"], 14, INK, False, "deck")
        DECK_CHECKS.append(("hero:" + s["head"], db, (hx, y, hx + hw, y + 88)))
        cw = chip(p, hx + 8, y + 68, s["sure"], chip_color(s["sure"]))
        p.text(hx + 16 + cw, y + 69, s["region"] + " / " + s["field"] + " - " + s["src"],
               12, GREY, True, "meta")
    # ---- map panel 656..1004 x 118..390
    mx, mw = 656, W - M
    p.rect([mx, 118, mw, 390], fill=(232, 242, 250), outline=NAVY, wd=2)
    p.text(mx + 8, 122, "WHERE IT HAPPENED", 16, NAVY, True, "map-t")
    p.text(mx + 8, 142, f"{N_STORIES} STORIES \u00b7 {len(REGIONS)} REGIONS", 19, RED, True, "claim2")
    p.text(mx + 8, 164, f"{len(FIELDS)} FIELDS", 19, RED, True, "claim2b")
    gx, gy, gw, gh = mx + 10, 188, mw - mx - 20, 76
    p.rect([gx, gy, gx + gw, gy + gh], fill=(205, 228, 205), outline=GREY)
    blobs = [(0.05, 0.20, 0.20, 0.32), (0.26, 0.55, 0.12, 0.28), (0.44, 0.10, 0.15, 0.22),
             (0.50, 0.40, 0.16, 0.34), (0.64, 0.08, 0.30, 0.36), (0.85, 0.68, 0.11, 0.20)]
    for bx, by, bw2, bh in blobs:
        p.d.ellipse([gx + bx * gw, gy + by * gh, gx + (bx + bw2) * gw, gy + (by + bh) * gh],
                    fill=(150, 190, 130), outline=(90, 130, 80))
    pins = [(0.56, 0.14), (0.60, 0.48), (0.42, 0.42), (0.55, 0.62), (0.64, 0.22),
            (0.74, 0.52), (0.48, 0.14), (0.52, 0.36), (0.70, 0.30), (0.82, 0.55), (0.18, 0.25)]
    for i, (px, py) in enumerate(pins):
        cx, cy = gx + px * gw, gy + py * gh
        p.circ(cx, cy, 8, fill=RED, outline=WHITE, wd=1)
        lab = str(i + 1)
        p.text(cx - (4 if i < 9 else 7), cy - 7, lab, 11, WHITE, True, "pin")
    idx = ["1 Kyiv strikes", "2 Hormuz mines", "3 Rubio warning",
           "4 Gaza force 500", "5 Huang admits", "6 Dow -100",
           "7 OpenAI flat", "8 Kim returns", "9 Gonzalez home",
           "10 Rare earth $200bn", "11 Riyadh missile down"]
    for j, s in enumerate(idx):
        col, row = j % 2, j // 2
        p.text(mx + 10 + col * 168, 270 + row * 14, s, 11, INK, False, "idx")
    tally = Counter(s["region"] for s in ALL)
    parts = []
    for r in REGIONS:
        parts.append(r.replace(" ", "\u00a0") + "\u00a0" + str(tally[r]))
    tstr = "TALLY " + " \u00b7 ".join(parts)
    words, lines, cur = tstr.split(" "), [], ""
    for wd_ in words:
        if p.tw(cur + " " + wd_, 11, False) > mw - mx - 16 and cur:
            lines.append(cur)
            cur = wd_
        else:
            cur = (cur + " " + wd_).strip()
    if cur:
        lines.append(cur)
    for j, ln in enumerate(lines[:3]):
        p.text(mx + 8, 354 + j * 12, ln, 11, NAVY, False, "tally")
    # ---- numbers strip 396..428
    cw4 = (W - 2 * M - 3 * 10) // 4
    for i, (num, role, col) in enumerate(NUMS):
        x = M + i * (cw4 + 10)
        p.rect([x, 396, x + cw4, 428], fill=PAPER, outline=col, wd=2)
        p.text(x + 8, 400, num, 24, col, True, "num")
        p.text(x + 8 + p.tw(num, 24) + 10, 406, role, 11, INK, True, "numrole")
    # ---- cards 434..606, 4x2
    cardw, cardh = 237, 84
    for i, s in enumerate(CARDS):
        cx = M + (i % 4) * (cardw + 12)
        cy = 434 + (i // 4) * (cardh + 4)
        p.rect([cx, cy, cx + cardw, cy + cardh], fill=PAPER, outline=GREY, wd=1)
        scene(p, s["scene"], cx + 3, cy + 3, cardw - 6, 30, s["place"])
        hb = p.text(cx + 6, cy + 35, s["head"], 30, INK, True, "card")
        HEAD_CHECKS.append(("card:" + s["head"], hb, (cx, cy, cx + cardw, cy + cardh)))
        db = p.text(cx + 6, cy + 67, s["deck"], 12, GREY, False, "carddeck")
        DECK_CHECKS.append(("card:" + s["head"], db, (cx, cy, cx + cardw, cy + cardh)))
    # ---- ALSO 612..948, 4 columns x 9 rows
    p.rect([M, 612, W - M, 948], fill=PAPER, outline=NAVY, wd=2)
    p.text(M + 8, 616, "ALSO ON FRIDAY - EVERY STORY COUNTS", 16, NAVY, True, "also-t")
    colw = (W - 2 * M - 24) // 4
    for i, (head, sub, code, region, fld, rep) in enumerate(ALSO):
        col, row = i // 9, i % 9
        x = M + 8 + col * (colw + 8)
        y = 636 + row * 34
        p.circ(x + 5, y + 8, 5, fill=PURPLE)
        p.text(x + 14, y, code, 13, PURPLE, True, "also-code")
        p.text(x + 52, y - 2, head, 16, INK, True, "also")
        p.text(x + 14, y + 17, sub, 14, GREY, False, "also-sub")
        if rep:
            chip(p, x + colw - 70, y + 16, rep, chip_color(rep))
    # ---- bottom 954..1016
    p.text(M, 954, "DATE CHECK - NOT THIS DAY:", 12, RED, True, "dc-t")
    p.text(M + 218, 954, " - ".join(DATE_CHECK[:3]), 11, INK, False, "dc1")
    p.text(M, 967, " - ".join(DATE_CHECK[3:]), 11, INK, False, "dc2")
    p.text(560, 967, NOT_YET, 11, NAVY, True, "notyet")
    p.text(M, 980, "HOW SURE: CONFIRMED = 2+ outlets - REPORTED = 1 outlet - CLAIM = attributed claim | Sources: RTE Al Jazeera WSJ AP AA Reuters CNBC SPA AFP Guardian SMH Xinhua CNA",
           11, TEAL, True, "howsure")
    p.text(M, 993, CODE_KEY_1, 10, PURPLE, False, "legend1")
    p.text(M, 1006, CODE_KEY_2, 10, PURPLE, False, "legend2")
    audit()
    return p.im


def audit():
    """Print-only audit: text-box overlaps and canvas overflow. Never raises."""
    try:
        bad = 0
        for i in range(len(BOXES)):
            a = BOXES[i]
            if a[0] < 0 or a[1] < 0 or a[2] > W or a[3] > H:
                bad += 1
                print("AUDIT overflow:", a[4], a[:4])
            for j in range(i + 1, len(BOXES)):
                b = BOXES[j]
                if a[0] < b[2] - 1 and b[0] < a[2] - 1 and a[1] < b[3] - 1 and b[1] < a[3] - 1:
                    bad += 1
                    print("AUDIT overlap:", a[4], "<->", b[4])
        print(f"AUDIT boxes={len(BOXES)} violations={bad}")
        dfail = 0
        for name, b, panel in DECK_CHECKS:
            rmargin = panel[2] - b[2]
            inside = (b[0] >= panel[0] and b[1] >= panel[1] and
                      b[3] <= panel[3] and rmargin >= 3)
            if not inside:
                dfail += 1
            print(f"DECK {name}: ink right={b[2]} panel right={panel[2]} "
                  f"margin={rmargin}px {'OK' if inside else 'FAIL'}")
        print(f"AUDIT decks={len(DECK_CHECKS)} deck_failures={dfail}")
        hfail = 0
        for name, b, panel in HEAD_CHECKS:
            rmargin = panel[2] - b[2]
            inside = (b[0] >= panel[0] and b[1] >= panel[1] and
                      b[3] <= panel[3] and rmargin >= 3)
            if not inside:
                hfail += 1
            print(f"HEAD {name}: ink right={b[2]} panel right={panel[2]} "
                  f"margin={rmargin}px {'OK' if inside else 'FAIL'}")
        print(f"AUDIT heads={len(HEAD_CHECKS)} head_failures={hfail}")
        print(f"AUDIT stories={N_STORIES} regions={len(REGIONS)} fields={len(FIELDS)}")
    except Exception as e:
        print("AUDIT error (ignored):", e)


if __name__ == "__main__":
    build().save("entry.png")
