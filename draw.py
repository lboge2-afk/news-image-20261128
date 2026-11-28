#!/usr/bin/env python3
"""news-image-20261128 — one day's world news, Saturday 28 November 2026.

Draws a 1024x1024 news broadsheet entirely in code (Pillow, stdlib only):
masthead, region chips, UTC timeline, 13 pictured stories with flat
vector-style scenes, a numbers box, 28 more stories by region, a world map
with numbered pins, a date-check box and a SOURCE CHECK legend.

Deterministic: no network, no clock, no randomness. Running it twice
produces byte-identical output.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (246, 241, 231)
INK = (26, 26, 26)
NAVY = (28, 43, 74)
NAVY_DARK = (20, 32, 58)
RED = (178, 35, 42)
RED_DARK = (150, 28, 34)
GREY = (110, 108, 100)
LINE = (200, 194, 180)
WHITE = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF_TITLE = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SERIF = lambda s: font("DejaVuSerif.ttf", s)
F_SANS = lambda s: font("DejaVuSans.ttf", s)
F_BOLD = lambda s: font("DejaVuSans-Bold.ttf", s)

SURE_COLORS = {
    "OFFICIAL": (46, 107, 52),
    "CONFIRMED": (43, 76, 126),
    "REPORTED": (176, 134, 11),
    "CLAIM": (178, 35, 42),
}


def wrap(text, fnt, width):
    """Greedy word wrap; returns list of lines fitting `width` pixels."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            trial = cur + " " + w
            if fnt.getlength(trial) <= width:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def draw_wrapped(d, xy, text, fnt, width, fill, leading=None, max_lines=None):
    """Draw wrapped text; returns the y just below the last line."""
    x, y = xy
    leading = leading or int(fnt.size * 1.22)
    lines = wrap(text, fnt, width)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def text_w(text, fnt):
    return fnt.getlength(text)


def chip(d, xy, text, fnt, bg, fg=WHITE, pad_x=6, pad_y=3):
    """Small rounded label; returns its width."""
    x, y = xy
    w = int(text_w(text, fnt)) + 2 * pad_x
    h = fnt.size + 2 * pad_y
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    d.text((x + pad_x, y + pad_y - 1), text, font=fnt, fill=fg)
    return w


def burst(d, cx, cy, r1, r2, n, color):
    """Starburst: alternating outer/inner radius polygon."""
    import math

    pts = []
    for i in range(2 * n):
        r = r1 if i % 2 == 0 else r2
        a = math.pi * i / n - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=color)


def tag_chip(d, x, y, text):
    """Small dark tag at the top-right of a scene."""
    fnt = F_BOLD(8)
    w = int(text_w(text, fnt)) + 10
    d.rounded_rectangle([x - w, y, x, y + 13], radius=3, fill=(30, 30, 30))
    d.text((x - w + 5, y + 2), text, font=fnt, fill=(255, 220, 120))


# ---------------------------------------------------------------- scenes
# Each scene draws into (x, y, w, h) — flat vector-style, simple shapes.


def scene_kunar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(207, 227, 238))
    d.polygon([(x, y + h), (x + 34, y + 22), (x + 68, y + h)], fill=(150, 160, 165))
    d.polygon([(x + 52, y + h), (x + 96, y + 14), (x + 140, y + h)], fill=(130, 142, 148))
    d.rectangle([x, y + 46, x + w, y + h], fill=(196, 178, 140))
    # school: cream block, red roof, windows, door
    d.rectangle([x + 18, y + 26, x + 82, y + 56], fill=(244, 238, 220))
    d.polygon([(x + 14, y + 28), (x + 50, y + 12), (x + 86, y + 28)], fill=(150, 60, 48))
    for wx in (26, 42, 58):
        d.rectangle([x + wx, y + 34, x + wx + 9, y + 43], fill=(70, 110, 140))
    d.rectangle([x + 46, y + 44, x + 55, y + 56], fill=(90, 60, 40))
    # explosion starburst beside the school
    burst(d, x + 152, y + 30, 20, 9, 8, (240, 140, 30))
    burst(d, x + 152, y + 30, 12, 5, 8, (255, 205, 60))
    d.ellipse([x + 132, y + 8, x + 146, y + 20], fill=(120, 120, 120))
    d.ellipse([x + 158, y + 4, x + 170, y + 14], fill=(140, 140, 140))


def scene_moebye(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 217, 192))
    d.ellipse([x + 150, y + 6, x + 172, y + 28], fill=(245, 200, 110))
    d.rectangle([x, y + 48, x + w, y + h], fill=(120, 150, 90))
    # wedding house: brown walls, pitched roof, lit windows
    d.rectangle([x + 58, y + 28, x + 128, y + 58], fill=(190, 140, 90))
    d.polygon([(x + 52, y + 30), (x + 93, y + 12), (x + 134, y + 30)], fill=(120, 60, 40))
    for wx in (66, 84, 102):
        d.rectangle([x + wx, y + 36, x + wx + 10, y + 46], fill=(255, 220, 120))
    # plane silhouette top-left
    d.polygon([(x + 8, y + 14), (x + 34, y + 10), (x + 44, y + 13), (x + 34, y + 17),
               (x + 12, y + 18), (x + 6, y + 16)], fill=(60, 60, 70))
    d.polygon([(x + 20, y + 10), (x + 26, y + 4), (x + 30, y + 10)], fill=(60, 60, 70))
    # smoke + burst over the house
    d.ellipse([x + 118, y + 4, x + 136, y + 18], fill=(150, 150, 150))
    burst(d, x + 96, y + 26, 12, 5, 8, (240, 120, 30))


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(28, 36, 64))
    for sx, sy in ((12, 8), (40, 14), (70, 6), (110, 12), (150, 8), (180, 16), (95, 4)):
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    # drone dots with red lights
    for dx, dy in ((30, 22), (60, 16), (90, 24), (130, 14), (160, 22)):
        d.ellipse([x + dx, y + dy, x + dx + 3, y + dy + 3], fill=(255, 255, 255))
        d.ellipse([x + dx + 1, y + dy + 1, x + dx + 2, y + dy + 2], fill=(255, 60, 60))
    # skyline with lit windows
    for bx, bw, bh in ((8, 26, 26), (38, 20, 34), (62, 30, 22), (96, 22, 30),
                       (122, 26, 20), (152, 24, 32), (180, 14, 24)):
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(12, 16, 30))
        for wy in range(y + h - bh + 4, y + h - 4, 7):
            d.rectangle([x + bx + 4, wy, x + bx + 8, wy + 3], fill=(255, 200, 90))
    burst(d, x + 140, y + 26, 14, 6, 8, (240, 140, 30))
    burst(d, x + 140, y + 26, 8, 3, 8, (255, 205, 60))


def scene_taipei(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 235, 245))
    # Taipei 101-style tapered tower
    for i, (tw, ty) in enumerate(((10, 8), (14, 16), (18, 24), (22, 32), (26, 40))):
        d.rectangle([x + 96 - tw // 2, y + ty, x + 96 + tw // 2, y + ty + 8],
                    fill=(70, 90, 120))
    d.rectangle([x + 88, y + 48, x + 104, y + h], fill=(70, 90, 120))
    for by, bh in ((48, 16), (34, 30), (20, 22)):
        d.rectangle([x + 8, y + h - bh, x + 8 + by, y + h], fill=(150, 165, 180))
    # ballot box with paper
    d.rectangle([x + 140, y + 34, x + 178, y + 58], fill=(255, 255, 255))
    d.rectangle([x + 140, y + 34, x + 178, y + 40], fill=(178, 35, 42))
    d.rectangle([x + 154, y + 22, x + 164, y + 36], fill=(255, 255, 255))
    d.rectangle([x + 154, y + 22, x + 164, y + 36], outline=(26, 26, 26))
    d.rectangle([x, y + 58, x + w, y + h], fill=(170, 190, 150))


def scene_melbourne(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(255, 233, 196))
    d.ellipse([x + 158, y + 4, x + 180, y + 26], fill=(245, 190, 80))
    # parliament: cream block, columns, dome
    d.rectangle([x + 34, y + 24, x + 130, y + 58], fill=(244, 236, 214))
    d.ellipse([x + 70, y + 12, x + 94, y + 28], fill=(180, 160, 120))
    for cx in (40, 54, 68, 96, 110, 122):
        d.rectangle([x + cx, y + 30, x + cx + 5, y + 54], fill=(200, 185, 150))
    d.rectangle([x + 34, y + 24, x + 130, y + 28], fill=(160, 140, 105))
    d.rectangle([x, y + 58, x + w, y + h], fill=(140, 170, 120))
    # ballot box
    d.rectangle([x + 146, y + 40, x + 176, y + 58], fill=(255, 255, 255))
    d.rectangle([x + 146, y + 40, x + 176, y + 45], fill=(43, 76, 126))


def scene_blackfriday(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(28, 43, 74))
    # awning stripes
    for i in range(8):
        col = (255, 255, 255) if i % 2 == 0 else (178, 35, 42)
        d.rectangle([x + i * 25, y, x + (i + 1) * 25, y + 12], fill=col)
    # shopping bags
    for bx, col in ((30, (220, 80, 60)), (70, (60, 140, 180)), (110, (240, 180, 60)),
                    (148, (120, 180, 90))):
        d.rectangle([x + bx, y + 26, x + bx + 26, y + 52], fill=col)
        d.arc([x + bx + 6, y + 18, x + bx + 20, y + 30], 180, 360, fill=(255, 255, 255), width=2)
    # big price tag
    d.polygon([(x + 168, y + 44), (x + 190, y + 44), (x + 190, y + 60),
               (x + 168, y + 60)], fill=(255, 220, 120))
    d.text((x + 171, y + 46), "$", font=F_BOLD(12), fill=(26, 26, 26))
    d.rectangle([x, y + 56, x + w, y + h], fill=(20, 32, 58))


def scene_riyadh(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(217, 232, 242))
    # skyline with tall arched tower
    for bx, bw, bh in ((6, 22, 30), (32, 18, 40), (120, 24, 34), (148, 20, 44),
                       (172, 16, 28)):
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(90, 110, 135))
    d.rectangle([x + 58, y + 6, x + 82, y + h], fill=(70, 90, 120))
    d.polygon([(x + 58, y + 6), (x + 70, y + 20), (x + 82, y + 6)], fill=(217, 232, 242))
    # missile streaks meeting in a burst
    d.line([x + 96, y + 4, x + 128, y + 26], fill=(240, 120, 30), width=3)
    d.line([x + 170, y + 8, x + 132, y + 26], fill=(240, 120, 30), width=3)
    burst(d, x + 130, y + 26, 12, 5, 8, (255, 180, 40))
    # shield outline bottom-left
    d.polygon([(x + 16, y + 44), (x + 30, y + 44), (x + 30, y + 54),
               (x + 23, y + 60), (x + 16, y + 54)], outline=(43, 76, 126), width=2)


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(229, 216, 200))
    # clinic: white block, red cross sign, windows
    d.rectangle([x + 52, y + 22, x + 132, y + 58], fill=(250, 248, 242))
    d.rectangle([x + 52, y + 22, x + 132, y + 28], fill=(120, 130, 140))
    d.rectangle([x + 86, y + 32, x + 98, y + 44], fill=(178, 35, 42))
    d.rectangle([x + 82, y + 36, x + 102, y + 40], fill=(178, 35, 42))
    for wx in (60, 112):
        d.rectangle([x + wx, y + 34, x + wx + 10, y + 44], fill=(70, 110, 140))
    # two candles bottom-left
    for cx in (16, 30):
        d.rectangle([x + cx, y + 44, x + cx + 5, y + 56], fill=(255, 255, 255))
        d.ellipse([x + cx + 1, y + 39, x + cx + 4, y + 44], fill=(255, 180, 40))
    # dark smoke top-right
    d.ellipse([x + 150, y + 6, x + 168, y + 20], fill=(110, 110, 110))
    d.ellipse([x + 164, y + 12, x + 180, y + 26], fill=(130, 130, 130))
    d.rectangle([x, y + 58, x + w, y + h], fill=(170, 160, 130))


def scene_crete(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + 22], fill=(234, 243, 248))
    d.rectangle([x, y + 22, x + w, y + h], fill=(127, 179, 213))
    # island with white houses
    d.polygon([(x + 130, y + 30), (x + 150, y + 10), (x + 185, y + 30)], fill=(140, 170, 110))
    d.rectangle([x + 140, y + 16, x + 150, y + 26], fill=(255, 255, 255))
    d.rectangle([x + 158, y + 18, x + 168, y + 26], fill=(255, 255, 255))
    # boat with sail and people
    d.polygon([(x + 44, y + 40), (x + 96, y + 40), (x + 88, y + 50), (x + 52, y + 50)],
              fill=(120, 70, 40))
    d.polygon([(x + 68, y + 14), (x + 68, y + 38), (x + 88, y + 38)], fill=(255, 255, 255))
    for px in (52, 62, 72, 82):
        d.ellipse([x + px, y + 32, x + px + 5, y + 37], fill=(60, 50, 40))
    # waves
    for wy in (54, 60):
        for wx in range(0, w, 24):
            d.arc([x + wx, y + wy, x + wx + 20, y + wy + 8], 0, 180, fill=(255, 255, 255), width=2)


def scene_macys(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(207, 224, 242))
    # buildings
    for bx, bw, bh in ((4, 24, 26), (32, 18, 36), (150, 22, 30), (176, 14, 22)):
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(120, 135, 155))
        for wy in range(y + h - bh + 4, y + h - 4, 7):
            d.rectangle([x + bx + 4, wy, x + bx + 8, wy + 3], fill=(255, 220, 120))
    # parade balloons
    d.ellipse([x + 62, y + 8, x + 96, y + 34], fill=(220, 60, 60))
    d.line([x + 79, y + 34, x + 79, y + 52], fill=(60, 60, 60), width=1)
    d.ellipse([x + 102, y + 14, x + 128, y + 36], fill=(60, 110, 200))
    d.line([x + 115, y + 36, x + 115, y + 52], fill=(60, 60, 60), width=1)
    # confetti
    for cx, cy, col in ((20, 12, (240, 180, 60)), (50, 6, (60, 180, 120)),
                        (140, 8, (240, 120, 180)), (170, 18, (240, 180, 60)),
                        (36, 26, (120, 140, 240)), (150, 30, (60, 180, 120))):
        d.rectangle([x + cx, y + cy, x + cx + 4, y + cy + 3], fill=col)
    d.rectangle([x, y + 56, x + w, y + h], fill=(100, 110, 120))


def scene_quake(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(242, 216, 176))
    # skyline, slightly tilted blocks
    for bx, bw, bh in ((8, 26, 34), (38, 20, 44), (62, 30, 28), (96, 22, 40),
                       (122, 26, 30), (152, 24, 38), (180, 14, 26)):
        d.rectangle([x + bx, y + h - 14 - bh, x + bx + bw, y + h - 14], fill=(110, 125, 145))
        for wy in range(y + h - 14 - bh + 4, y + h - 18, 7):
            d.rectangle([x + bx + 4, wy, x + bx + 8, wy + 3], fill=(255, 220, 120))
    # cracked ground
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(150, 130, 100))
    d.line([(x + 10, y + h - 14), (x + 30, y + h - 8), (x + 50, y + h - 13),
            (x + 80, y + h - 6), (x + 110, y + h - 12), (x + 140, y + h - 7),
            (x + 170, y + h - 12), (x + 190, y + h - 8)], fill=(60, 45, 30), width=2)
    # seismograph line
    d.line([(x + 100, y + 6), (x + 110, y + 6), (x + 114, y + 14), (x + 118, y + 2),
            (x + 122, y + 10), (x + 130, y + 6), (x + 150, y + 6)], fill=(178, 35, 42), width=2)


def scene_falklands(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + 24], fill=(220, 235, 245))
    d.rectangle([x, y + 24, x + w, y + h], fill=(111, 168, 200))
    # oil platform: legs, deck, derrick, flame
    d.line([x + 70, y + 30, x + 62, y + 58], fill=(50, 55, 65), width=4)
    d.line([x + 120, y + 30, x + 128, y + 58], fill=(50, 55, 65), width=4)
    d.rectangle([x + 62, y + 24, x + 128, y + 32], fill=(70, 75, 85))
    d.polygon([(x + 88, y + 24), (x + 96, y + 4), (x + 102, y + 24)], fill=(90, 95, 105))
    burst(d, x + 99, y + 6, 7, 3, 6, (255, 160, 40))
    d.rectangle([x + 150, y + 30, x + 172, y + 40], fill=(240, 240, 240))
    # waves
    for wy in (52, 59):
        for wx in range(0, w, 26):
            d.arc([x + wx, y + wy, x + wx + 20, y + wy + 8], 0, 180, fill=(255, 255, 255), width=2)


def scene_tirana(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 213, 192))
    # government building with columns
    d.rectangle([x + 56, y + 18, x + 138, y + 52], fill=(200, 190, 170))
    d.polygon([(x + 52, y + 20), (x + 97, y + 8), (x + 142, y + 20)], fill=(170, 155, 130))
    for cx in (64, 78, 92, 106, 120):
        d.rectangle([x + cx, y + 26, x + cx + 5, y + 50], fill=(230, 222, 200))
    # crowd: heads + shoulders
    for cx in range(8, w - 8, 18):
        d.ellipse([x + cx, y + 46, x + cx + 9, y + 55], fill=(50, 45, 40))
        d.pieslice([x + cx - 2, y + 54, x + cx + 11, y + 66], 180, 360, fill=(70, 60, 55))
    # tear-gas puffs
    d.ellipse([x + 150, y + 10, x + 172, y + 26], fill=(235, 235, 235))
    d.ellipse([x + 164, y + 18, x + 182, y + 32], fill=(220, 220, 220))
    d.ellipse([x + 14, y + 14, x + 30, y + 26], fill=(235, 235, 235))


SCENES = {
    "kunar": scene_kunar, "moebye": scene_moebye, "kyiv": scene_kyiv,
    "taipei": scene_taipei, "melbourne": scene_melbourne,
    "blackfriday": scene_blackfriday, "riyadh": scene_riyadh,
    "gaza": scene_gaza, "crete": scene_crete, "macys": scene_macys,
    "quake": scene_quake, "falklands": scene_falklands, "tirana": scene_tirana,
}


# ---------------------------------------------------------------- data
PANELS = [
    dict(num=1, scene="kunar", loc="KUNAR · DISASTER", color=(150, 60, 48),
         head="Blast beside Afghan school kills 10",
         body="Depot blast beside Shagai Middle School, Asadabad; 10 dead, 110 hurt, most of them children.",
         src="AP · NPR", sure="OFFICIAL", tag="10 DEAD · 110 HURT"),
    dict(num=2, scene="moebye", loc="MOE BYE, MYANMAR · WAR", color=(120, 60, 40),
         head="Airstrike hits wedding, 21 killed",
         body="A military aircraft bombed a wedding house near Moe Bye; 21 dead incl. 5 children, 40+ hurt.",
         src="AFP · BBC", sure="REPORTED", tag="30+ DEAD"),
    dict(num=3, scene="kyiv", loc="KYIV / RUSSIA–UKRAINE · WAR", color=(43, 76, 126),
         head="Russia claims 1,246 drones downed",
         body="Moscow claims 1,246 drones downed overnight, unverified; Russian strikes killed at least 10.",
         src="AP · Reuters", sure="CLAIM", tag="1,246 DOWNED — CLAIM"),
    dict(num=4, scene="taipei", loc="TAIPEI, TAIWAN · ELECTION", color=(150, 60, 120),
         head="DPP doubles its haul; KMT keeps Taipei",
         body="DPP wins 10 of 22 mayor/county races, up from 5; KMT keeps Taipei and New Taipei.",
         src="Reuters · CNA", sure="CONFIRMED", tag="DPP 10 OF 22"),
    dict(num=5, scene="melbourne", loc="MELBOURNE, AUSTRALIA · ELECTION", color=(43, 110, 90),
         head="Labor swept out in Victoria after 12 years",
         body="Coalition landslide ends 12 years of Labor; Jess Wilson, 36, to be first woman premier.",
         src="ABC · Reuters", sure="CONFIRMED", tag="LABOR OUT · 12 YRS"),
    dict(num=6, scene="blackfriday", loc="NEW YORK, US · BUSINESS", color=(28, 43, 74),
         head="Black Friday online spend hits record $13.1bn",
         body="Adobe counts Friday's US online takings up 11.1%, beating its forecast.",
         src="Adobe · Reuters", sure="OFFICIAL", tag="$13.1BN"),
    dict(num=7, scene="riyadh", loc="RIYADH, SAUDI ARABIA · WAR", color=(140, 90, 43),
         head="Saudi intercepts Houthi missile aimed at Riyadh",
         body="Coalition says it downed a Houthi cruise missile aimed at Riyadh; four intercepted in all.",
         src="SPA · Reuters", sure="REPORTED", tag="MISSILE INTERCEPTED"),
    dict(num=8, scene="gaza", loc="GAZA CITY · WAR", color=(120, 60, 40),
         head="MSF condemns strike that killed two of its staff",
         body="Two clinic watchmen killed by a strike near an MSF clinic; MSF condemns it on Saturday.",
         src="AP · MSF", sure="REPORTED", tag="MSF CLINIC HIT"),
    dict(num=9, scene="crete", loc="CRETE, GREECE · MIGRATION", color=(43, 110, 140),
         head="1,200+ migrants reach Crete and Gavdos in two days",
         body="Greek coast guard brings about 1,000 ashore off Crete in a day; two dead found off Gavdos.",
         src="Reuters · AP", sure="REPORTED", tag="~1,000 RESCUED"),
    dict(num=10, scene="macys", loc="NEW YORK, US · CULTURE", color=(150, 60, 120),
         head="Macy's 100th parade marches, two days late",
         body="The 100th parade steps off after Thursday's storm delayed it; 100 balloons, 1,000 clowns.",
         src="AP", sure="CONFIRMED", tag="100TH PARADE"),
    dict(num=11, scene="quake", loc="LOS ANGELES, US · QUAKE", color=(150, 90, 30),
         head="M5.0 quake shakes Los Angeles",
         body="9:30 a.m. local, ~4 miles off Manhattan Beach; the biggest since 2014. No major damage.",
         src="USGS", sure="OFFICIAL", tag="M5.0"),
    dict(num=12, scene="falklands", loc="FALKLANDS · LAW", color=(43, 90, 120),
         head="Tribunal rejects Argentina bid to halt oil drilling",
         body="ITLOS votes 18–3: it cannot rule as the case turns on sovereignty. Sea Lion goes ahead.",
         src="UN News · Reuters", sure="OFFICIAL", tag="TRIBUNAL 18–3"),
    dict(num=13, scene="tirana", loc="TIRANA, ALBANIA · PROTEST", color=(120, 60, 40),
         head="Tirana protest turns violent",
         body="Crowds demand PM Rama quit; police fire tear gas and water cannon.",
         src="Reuters · AP", sure="REPORTED", tag="TEAR GAS"),
]

NUMBERS = [
    ("1,246", "drones Russia claims downed"),
    ("$13.1bn", "Black Friday online spend, record"),
    ("10", "killed in the Kunar blast"),
    ("110", "hurt in the Kunar blast"),
    ("21", "killed at the Myanmar wedding"),
    ("~1,200", "migrants reach Crete & Gavdos"),
    ("M5.0", "LA quake, biggest since 2014"),
]

ALSO = [
    (14, "ALGERIA", "Local council polls; turnout 21.9%", "AFP"),
    (15, "SPAIN", "Pauses on eve of Sunday's vote", "Reuters"),
    (16, "ISRAEL", "Netanyahu offers Eisenkot PM turn", "Euronews"),
    (17, "ISRAEL", "Cabinet takes up Gaza plan Sunday", "Reuters"),
    (18, "M. EAST", "Eight states urge Palestine vote 2027", "Reuters"),
    (19, "IRAN", "Adviser warns Iraq over shut crossings", "Reuters"),
    (20, "UKRAINE", "Says it hit a Russian oil refinery", "Reuters"),
    (21, "UKRAINE", "Stopped 141 of 162 drones", "Ukr. Air Force"),
    (22, "CHINA", "Flies 33 sorties before Taiwan vote", "Reuters"),
    (23, "GEORGIA", "Two years of nightly protests marked", "Reuters"),
    (24, "N. ZEALAND", "All Blacks beat England 26–8 in London", "AP"),
    (25, "GULF OF ADEN", "Pirates board ship, then leave", "UKMTO · AFP"),
    (26, "GULF OF OMAN", "US hits ship at Iran blockade", "J. Times · PBS"),
    (27, "SPAIN", "Davis Cup: Spain beats Britain, into final", "AP"),
    (28, "QATAR", "GP: Russell takes pole", "Formula 1"),
    (29, "JAPAN", "Skating: Malinin wins in Tokyo", "ISU"),
    (30, "S. KOREA", "Shin Jia wins women's skating title", "ISU"),
    (31, "WORLD", "Chess: Uzbekistan–Kazakhstan 2–2", "Sportstar"),
    (32, "S. KOREA", "Breaks ground on AI data centre", "Yonhap"),
    (33, "JAPAN", "Births rise first time in 11 years", "Japan Times"),
    (34, "FRANCE", "S&P cuts outlook to negative", "Reuters"),
    (35, "US", "Storms leave 700,000 without power", "BBC"),
    (36, "UKRAINE", "Kerch bridge attacked", "Reuters"),
    (37, "MEXICO", "Albanese lands in Mexico City", "Reuters"),
    (38, "PERU", "Military helicopter crashes, 8 dead", "BBC"),
    (39, "S. AFRICA", "Mourns ex-deputy president", "Reuters"),
    (40, "NIGERIA", "Tests voter checks for 2027 polls", "Reuters"),
    (41, "COLOMBIA", "Raids drone-bomb workshop", "Reuters"),
]

CHIPS = [
    ("EUROPE 10", (43, 76, 126)), ("MIDDLE EAST 8", (138, 90, 43)),
    ("E. ASIA 6", (179, 84, 30)), ("N. AMERICA 5", (46, 125, 107)),
    ("S. AMERICA 3", (106, 138, 47)), ("AFRICA 4", (201, 138, 27)),
    ("OCEANIA 2", (63, 127, 184)), ("S. ASIA 1", (122, 74, 138)),
    ("SE ASIA 1", (163, 58, 107)), ("WORLD 1", (85, 85, 85)),
]

TIMELINE = ("SATURDAY IN UTC — 05:30 Kunar blast · 07:30 Moe Bye strike "
            "(reported) · 08:00 Taiwan polls close · 13:30 Macy's steps off "
            "· 17:30 LA quake")

DATE_CHECK = [
    "DATE CHECK — NOT ON THIS PAGE: Uganda Ebola trial Fri 27 Nov · Nizhyn strike Fri 27 Nov · MSF Gaza deaths late Fri 27 Nov · Jazan strike Thu 27 Nov",
    "Spain votes Sun 29 Nov · Estonia closes Russia crossings 1 Dec · Thailand mining-chemical ban Mon 30 Nov · Thanksgiving Thu 26 Nov",
]

FOOTER = ("SOURCE CHECK — OFFICIAL: an authority's own word · CONFIRMED: wire or two sources · "
          "REPORTED: one named outlet · CLAIM: one side's word, unverified. "
          "Every scene here is a drawing.")


# ---------------------------------------------------------------- panels
def draw_panel(d, x, y, w, h, p):
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=LINE, width=1)
    SCENES[p["scene"]](d, x + 1, y + 1, w - 2, 64)
    # number badge
    d.ellipse([x + 5, y + 5, x + 27, y + 27], fill=RED)
    num = str(p["num"])
    nf = F_BOLD(13)
    d.text((x + 16 - text_w(num, nf) / 2, y + 8), num, font=nf, fill=WHITE)
    tag_chip(d, x + w - 4, y + 5, p["tag"])
    # location + category (auto-fit: shrink until it fits the panel)
    lf = F_BOLD(10)
    for sz in (10, 9, 8):
        lf = F_BOLD(sz)
        if text_w(p["loc"], lf) <= w - 12:
            break
    d.text((x + 6, y + 69), p["loc"], font=lf, fill=p["color"])
    # headline, up to 3 lines
    hf = F_BOLD(13)
    draw_wrapped(d, (x + 6, y + 84), p["head"], hf, w - 12, INK,
                 leading=15, max_lines=3)
    # body, up to 3 lines
    bf = F_SANS(10)
    draw_wrapped(d, (x + 6, y + 130), p["body"], bf, w - 12, (60, 58, 52),
                 leading=12, max_lines=3)
    # source + SOURCE CHECK chip
    sf = F_SANS(8)
    d.text((x + 6, y + h - 13), p["src"], font=sf, fill=GREY)
    cf = F_BOLD(8)
    cw = int(text_w(p["sure"], cf)) + 10
    d.rounded_rectangle([x + w - 6 - cw, y + h - 16, x + w - 6, y + h - 3],
                        radius=3, fill=SURE_COLORS[p["sure"]])
    d.text((x + w - 6 - cw + 5, y + h - 14), p["sure"], font=cf, fill=WHITE)


def draw_numbers(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY, outline=LINE, width=1)
    tf = F_BOLD(12)
    d.text((x + 10, y + 8), "SATURDAY IN NUMBERS", font=tf, fill=(255, 220, 120))
    nf = F_BOLD(16)
    lf = F_SANS(10)
    yy = y + 30
    for big, lab in NUMBERS:
        d.text((x + 10, yy), big, font=nf, fill=WHITE)
        d.text((x + 108, yy + 3), lab, font=lf, fill=(210, 215, 225))
        yy += 21


def draw_masthead(d):
    # top strip
    d.rectangle([0, 0, W, 24], fill=NAVY_DARK)
    tf = F_BOLD(12)
    s = ("41 STORIES · 10 REGIONS · 13 DRAWN SCENES · 21 SOURCES — "
         "EVERY ONE FROM SATURDAY 28 NOVEMBER 2026")
    d.text(((W - text_w(s, tf)) / 2, 5), s, font=tf, fill=WHITE)
    # kicker
    kf = F_BOLD(14)
    k = "O N E   D A Y   ·   E V E R Y W H E R E"
    d.text(((W - text_w(k, kf)) / 2, 32), k, font=kf, fill=RED)
    # title
    title = "Saturday 28 November 2026"
    tf2 = F_SERIF_TITLE(46)
    d.text(((W - text_w(title, tf2)) / 2, 50), title, font=tf2, fill=INK)
    # subtitle
    sub = ("Blast beside Afghan school kills 10 · Taiwan and Victoria vote · "
           "Black Friday spend hits record $13.1bn")
    sf = F_SERIF(15)
    d.text(((W - text_w(sub, sf)) / 2, 100), sub, font=sf, fill=RED_DARK)
    # chips
    cf = F_BOLD(10)
    widths = [int(text_w(t, cf)) + 16 for t, _ in CHIPS]
    total = sum(widths) + 6 * (len(CHIPS) - 1)
    cx = (W - total) / 2
    for (t, col), wd in zip(CHIPS, widths):
        d.rounded_rectangle([cx, 122, cx + wd, 142], radius=10, fill=col)
        d.text((cx + 8, 127), t, font=cf, fill=WHITE)
        cx += wd + 6
    # timeline strip
    d.rectangle([14, 146, W - 14, 166], fill=NAVY)
    tlf = F_BOLD(11)
    d.text(((W - text_w(TIMELINE, tlf)) / 2, 150), TIMELINE, font=tlf, fill=WHITE)


# ---------------------------------------------------------------- map
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-60, 62),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-145, 60), (-165, 60)],
    # Greenland
    [(-45, 60), (-30, 68), (-20, 70), (-35, 76), (-55, 74)],
    # South America
    [(-78, 7), (-60, 10), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -45), (-70, -52), (-73, -40), (-80, -20), (-81, -5)],
    # Europe
    [(-10, 36), (-9, 43), (0, 48), (-2, 50), (5, 53), (8, 57), (12, 55),
     (18, 56), (21, 59), (25, 60), (30, 62), (30, 70), (20, 70), (12, 65),
     (5, 60), (0, 55), (-5, 50), (-10, 44)],
    # Africa
    [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12), (51, 11),
     (48, 0), (40, -12), (35, -20), (32, -29), (25, -34), (18, -35),
     (12, -18), (8, 4), (-8, 5), (-16, 12), (-17, 20), (-15, 27)],
    # Asia
    [(30, 36), (35, 42), (40, 45), (45, 48), (50, 52), (60, 55), (70, 60),
     (80, 68), (100, 72), (120, 73), (140, 72), (160, 70), (178, 66),
     (170, 60), (162, 55), (158, 50), (142, 45), (140, 40), (130, 35),
     (127, 33), (120, 30), (110, 20), (108, 10), (103, 5), (100, 8),
     (95, 15), (90, 22), (85, 20), (80, 15), (75, 8), (70, 20), (65, 25),
     (60, 25), (55, 26), (50, 28), (48, 30), (43, 32), (40, 36), (35, 36)],
    # Australia
    [(113, -22), (114, -30), (120, -34), (130, -32), (137, -35), (140, -38),
     (147, -39), (150, -37), (153, -32), (146, -19), (142, -11), (136, -12),
     (132, -12), (126, -14), (122, -17), (118, -20)],
]

PINS = [
    (1, 71.15, 34.87), (2, 97.1, 19.75), (3, 30.52, 50.45),
    (4, 121.56, 25.03), (5, 144.96, -37.81), (6, -74.4, 40.5),
    (7, 46.67, 24.71), (8, 34.47, 31.5), (9, 24.0, 34.0),
    (10, -73.7, 41.0), (11, -118.4, 33.9), (12, -57.8, -51.7),
    (13, 17.5, 42.5),
]

MAP_LEGEND = [
    "1 Asadabad · 2 Moe Bye · 3 Kyiv · 4 Taipei · 5 Melbourne · 6 New York · 7 Riyadh",
    "8 Gaza City · 9 Crete · 10 New York · 11 Los Angeles · 12 Falklands · 13 Tirana",
]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 232, 238), outline=LINE, width=1)

    def proj(lon, lat):
        px = x + (lon + 170) / 360 * w
        py = y + h - (lat + 55) / 140 * h
        return (px, py)

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly],
                  fill=(185, 196, 166), outline=(138, 154, 118))
    nf = F_BOLD(7)
    for num, lon, lat in PINS:
        px, py = proj(lon, lat)
        if num == 10:
            # second New York pin sits exactly under pin 6; nudge it so
            # both numbers read (still inside the New York area)
            px += 10
            py -= 10
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED, outline=WHITE, width=1)
        s = str(num)
        d.text((px - text_w(s, nf) / 2, py - 5), s, font=nf, fill=WHITE)


def draw_also(d):
    tf = F_BOLD(12)
    d.text((14, 734), "ALSO ON SATURDAY 28 NOVEMBER — 28 MORE STORIES, BY REGION",
           font=tf, fill=INK)
    d.text((648, 734), "ON THE MAP — pins = pictured stories", font=tf, fill=INK)
    nf = F_BOLD(9)
    rf = F_BOLD(9)
    bf = F_SANS(9)
    for i, (num, region, text, src) in enumerate(ALSO):
        col = 0 if i < 14 else 1
        lx = 14 if col == 0 else 330
        ly = 754 + (i % 14) * 14
        d.text((lx, ly), str(num), font=nf, fill=RED)
        rx = lx + 20
        d.text((rx, ly), region, font=rf, fill=INK)
        tx = rx + text_w(region, rf) + 4
        d.text((tx, ly), "— " + text, font=bf, fill=(60, 58, 52))
        sx = tx + text_w("— " + text, bf) + 3
        d.text((sx, ly), "(" + src + ")", font=bf, fill=GREY)
    draw_map(d, 648, 752, 362, 150)
    lf = F_SANS(8)
    ly = 908
    for line in MAP_LEGEND:
        d.text((648, ly), line, font=lf, fill=(60, 58, 52))
        ly += 12


def draw_bottom(d):
    # date check box
    d.rectangle([14, 966, W - 14, 998], outline=RED, width=2)
    df = F_SANS(9)
    d.text((22, 970), DATE_CHECK[0], font=df, fill=INK)
    d.text((22, 984), DATE_CHECK[1], font=df, fill=INK)
    # footer
    ff = F_SANS(9)
    d.text(((W - text_w(FOOTER, ff)) / 2, 1004), FOOTER, font=ff, fill=GREY)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    # row 1: panels 1-3 + numbers box spanning cols 4-5
    xs = [14, 214, 414, 614, 814]
    ys = [172, 359, 546]
    for i in range(3):
        draw_panel(d, xs[i], ys[0], 194, 182, PANELS[i])
    draw_numbers(d, xs[3], ys[0], 394, 182)
    # rows 2 and 3: panels 4-13
    for i in range(5):
        draw_panel(d, xs[i], ys[1], 194, 182, PANELS[3 + i])
        draw_panel(d, xs[i], ys[2], 194, 182, PANELS[8 + i])
    draw_also(d)
    draw_bottom(d)
    return img


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "out"
    os.makedirs(outdir, exist_ok=True)
    img = build()
    path = os.path.join(outdir, "entry.png")
    img.save(path, format="PNG", optimize=True)
    size = os.path.getsize(path)
    print(f"wrote {path}: {img.size[0]}x{img.size[1]}, {size} bytes")
    if size > 1048576:
        raise SystemExit("entry.png exceeds 1 MiB")


if __name__ == "__main__":
    main()
