#!/usr/bin/env python3
"""Render the news-image-20261205 front page.

Draws one 1024x1024 newspaper front page for Saturday 5 December 2026
with Pillow only: masthead, a lead story, two mid stories, a fourth
story row and a ticker bar at the foot. All four story panels are flat
vector-style illustrations drawn here in code (sky, sea, skyline,
courthouse, crown) — no external images. Writes entry.png next to
this script. Standard library plus Pillow; no network.
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

W, H = 1024, 1024
PAPER = (247, 244, 236)
INK = (17, 17, 17)
RULE_C = (118, 112, 98)
MUTED = (92, 88, 78)
RED = (148, 28, 28)
SKY = (178, 205, 225)
SEA = (46, 92, 128)
SAND = (214, 186, 138)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def load_font(name, size):
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except OSError:
        return ImageFont.load_default()


F_TITLE = load_font("DejaVuSerif-Bold.ttf", 54)
F_DATE = load_font("DejaVuSans.ttf", 21)
F_KICK = load_font("DejaVuSans-Bold.ttf", 17)
F_HEAD = load_font("DejaVuSerif-Bold.ttf", 29)
F_HEAD_S = load_font("DejaVuSerif-Bold.ttf", 22)
F_DECK = load_font("DejaVuSerif.ttf", 18)
F_TICK = load_font("DejaVuSans-Bold.ttf", 17)


def wrap_text(d, text, fnt, width):
    """Greedy word wrap of text to lines fitting width pixels."""
    out, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if d.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def put_lines(d, lines, fnt, x, y, fill=INK, step=6):
    for line in lines:
        d.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + step
    return y


def hline(d, y, x0=24, x1=1000, w=2):
    d.line([(x0, y), (x1, y)], fill=RULE_C, width=w)


def sky_bands(img, d, box, top, bottom):
    """Vertical colour bands from top to bottom inside box."""
    x0, y0, x1, y1 = box
    n = y1 - y0
    for i in range(n):
        t = i / max(n - 1, 1)
        r = int(top[0] + (bottom[0] - top[0]) * t)
        g = int(top[1] + (bottom[1] - top[1]) * t)
        b = int(top[2] + (bottom[2] - top[2]) * t)
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=(r, g, b))


def panel_hormuz():
    """Strait of Hormuz: dusk sky, sea, tanker, jet overhead."""
    img = Image.new("RGB", (620, 330), SKY)
    d = ImageDraw.Draw(img)
    sky_bands(img, d, (0, 0, 620, 210), (232, 178, 120), (178, 205, 225))
    d.ellipse([(480, 26), (556, 102)], fill=(245, 214, 140))  # low sun
    d.rectangle([(0, 210), (620, 330)], fill=SEA)
    for y in (232, 258, 288):
        d.line([(0, y), (620, y)], fill=(110, 160, 195), width=3)
    # tanker: dark hull, red waterline, container stacks
    d.rectangle([(90, 236), (530, 268)], fill=(32, 32, 36))
    d.rectangle([(90, 264), (530, 272)], fill=(150, 40, 40))
    for i, c in enumerate([(200, 90, 60), (60, 120, 170), (200, 90, 60),
                           (90, 140, 90), (60, 120, 170)]):
        d.rectangle([(110 + i * 82, 196), (182 + i * 82, 236)], fill=c)
    d.rectangle([(500, 200), (528, 236)], fill=(220, 220, 220))  # bridge
    # jet silhouette crossing the sky
    d.polygon([(150, 70), (260, 84), (300, 92), (260, 98), (150, 96),
               (120, 88)], fill=(40, 40, 44))
    d.polygon([(205, 84), (225, 58), (245, 84)], fill=(40, 40, 44))
    d.polygon([(205, 98), (225, 122), (245, 98)], fill=(40, 40, 44))
    return img


def panel_talks():
    """Abu Dhabi: desert dusk, skyline, three flagpoles."""
    img = Image.new("RGB", (476, 165), (226, 196, 150))
    d = ImageDraw.Draw(img)
    sky_bands(img, d, (0, 0, 476, 110), (240, 200, 140), (226, 196, 150))
    d.rectangle([(0, 110), (476, 165)], fill=(198, 164, 110))
    # skyline silhouettes
    for x, w, h in [(20, 46, 62), (78, 30, 88), (120, 58, 48), (190, 34, 96),
                    (236, 52, 58), (300, 30, 84), (342, 60, 44), (414, 40, 70)]:
        d.rectangle([(x, 110 - h), (x + w, 110)], fill=(96, 78, 58))
    d.polygon([(190, 14), (207, 14), (207, 14)], fill=(96, 78, 58))
    d.rectangle([(200, 8), (204, 14)], fill=(96, 78, 58))  # tower tip
    # three flags on poles
    for i, c in enumerate([(178, 34, 34), (34, 80, 160), (240, 220, 120)]):
        x = 60 + i * 150
        d.line([(x, 118), (x, 60)], fill=(60, 50, 40), width=3)
        d.polygon([(x, 60), (x + 34, 68), (x, 78)], fill=c)
    return img


def panel_court():
    """Courthouse: columns, pediment, scales of justice."""
    img = Image.new("RGB", (476, 165), (228, 226, 220))
    d = ImageDraw.Draw(img)
    d.polygon([(88, 18), (388, 18), (448, 62), (28, 62)], fill=(150, 142, 126))
    d.rectangle([(28, 62), (448, 74)], fill=(120, 112, 98))
    for i in range(5):
        x = 52 + i * 84
        d.rectangle([(x, 74), (x + 26, 150)], fill=(196, 190, 176))
        d.rectangle([(x - 4, 74), (x + 30, 80)], fill=(150, 142, 126))
        d.rectangle([(x - 4, 146), (x + 30, 152)], fill=(150, 142, 126))
    d.rectangle([(20, 150), (456, 165)], fill=(120, 112, 98))
    # small scales emblem in the pediment
    d.ellipse([(228, 26), (248, 46)], fill=(90, 84, 72))
    return img


def panel_crown():
    """Crown above circuit nodes: monarchy meets AI."""
    img = Image.new("RGB", (300, 96), (232, 228, 214))
    d = ImageDraw.Draw(img)
    d.polygon([(110, 62), (120, 18), (150, 44), (180, 18), (190, 62)],
              fill=(196, 158, 52))
    d.rectangle([(110, 62), (190, 74)], fill=(160, 122, 32))
    for x in (120, 150, 180):
        d.ellipse([(x - 5, 12), (x + 5, 22)], fill=(196, 158, 52))
    for x in (40, 260):
        d.ellipse([(x - 6, 42), (x + 6, 54)], fill=(70, 110, 160))
        d.line([(x, 48), (112 if x < 150 else 188, 48)],
               fill=(70, 110, 160), width=2)
    d.ellipse([(144, 42), (156, 54)], fill=(70, 110, 160))
    return img


def masthead(d):
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=F_TITLE)
    d.text(((W - tw) / 2, 20), title, font=F_TITLE, fill=INK)
    date = "SATURDAY  ·  5 DECEMBER 2026"
    dw = d.textlength(date, font=F_DATE)
    d.text(((W - dw) / 2, 86), date, font=F_DATE, fill=MUTED)
    hline(d, 116, w=3)
    hline(d, 122, w=1)


def lead_story(d, page):
    page.paste(panel_hormuz(), (24, 138))
    x = 668
    d.text((x, 148), "STRAIT OF HORMUZ", font=F_KICK, fill=RED)
    y = put_lines(d, wrap_text(d, "US fighter jet crashes in the Strait of "
                               "Hormuz; pilot rescued", F_HEAD, 332),
                  F_HEAD, x, 180)
    put_lines(d, wrap_text(d, "An F-16 went down in the Gulf and its pilot "
                           "was picked up by a drone boat, as tensions "
                           "around the strait run high.", F_DECK, 332),
              F_DECK, x, y + 8)


def mid_row(d, page, y0):
    for x0, pic, kicker, head, deck in [
            (24, panel_talks(), "DIPLOMACY",
             "Abu Dhabi talks end with no breakthrough",
             "US envoys head to Moscow and Dublin as the two sides stay apart."),
            (524, panel_court(), "WASHINGTON",
             "Bolton sentenced to six months",
             "The former national security adviser is jailed over classified papers.")]:
        page.paste(pic, (x0, y0))
        d.text((x0, y0 + 175), kicker, font=F_KICK, fill=RED)
        y = put_lines(d, wrap_text(d, head, F_HEAD_S, 476), F_HEAD_S,
                      x0, y0 + 202)
        put_lines(d, wrap_text(d, deck, F_DECK, 476), F_DECK, x0, y + 4)


def fourth_row(d, page, y0):
    page.paste(panel_crown(), (24, y0))
    x = 348
    d.text((x, y0), "LONDON  ·  AI", font=F_KICK, fill=RED)
    y = put_lines(d, wrap_text(d, "King Charles and tech leaders set out "
                               "principles on AI risks", F_HEAD_S, 652),
                  F_HEAD_S, x, y0 + 28)
    put_lines(d, wrap_text(d, "Palace and tech chiefs warn of AI's "
                           "existential risks.", F_DECK, 652),
              F_DECK, x, y)


def ticker(d, y0):
    d.rectangle([(0, y0), (W, y0 + 78)], fill=INK)
    items = ("TESLA FSD LAUNCHES IN CHINA   •   PAPUA UNREST TOLL "
             "RISES TO 62   •   UN SEEKS $2.8BN FOR HORN OF AFRICA   •   "
             "OPENAI REVENUE NEARS $50BN   •   INDIA RAISES KEY RATE TO 6%")
    lines = wrap_text(d, items, F_TICK, W - 48)
    put_lines(d, lines, F_TICK, 24, y0 + 12, fill=(245, 245, 245), step=4)


def main():
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)
    masthead(d)
    lead_story(d, page)
    hline(d, 492)
    mid_row(d, page, 508)
    hline(d, 826)
    fourth_row(d, page, 838)
    ticker(d, 946)
    out = os.path.join(HERE, "entry.png")
    page.save(out, "PNG", optimize=True)
    size = os.path.getsize(out)
    print("wrote %s (%d bytes, %dx%d)" % (out, size, W, H))
    assert size <= 1048576, "entry.png over the 1 MiB gate"
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
