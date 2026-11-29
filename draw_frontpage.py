#!/usr/bin/env python3
"""Draw the front page for Sunday 29 November 2026's world news.

A newspaper front page, drawn programmatically with Pillow: masthead, six
news panels (one per verified story of the day), a footer ticker of the
day's other stories, and a sources line. Deterministic: same input, same
bytes, every run. No network, no fonts outside the system DejaVu set.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (248, 244, 236)
NAVY = (20, 33, 61)
NAVY_LIGHT = (31, 48, 84)
GOLD = (212, 175, 55)
INK = (24, 24, 24)
GREY = (74, 74, 74)
CARD = (255, 255, 255)
RULE = (203, 196, 182)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = "DejaVuSerif-Bold.ttf"
SANS_B = "DejaVuSans-Bold.ttf"
SANS = "DejaVuSans.ttf"


def wrap(draw, text, fnt, width):
    """Greedy word wrap of `text` to pixel `width`; returns list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, width, max_lines, min_size, name):
    """Wrap `text`; shrink the font until it fits `max_lines`, min `min_size`."""
    size = fnt.size
    while size > min_size:
        f = font(name, size)
        if len(wrap(draw, text, f, width)) <= max_lines:
            return f, wrap(draw, text, f, width)
        size -= 1
    f = font(name, min_size)
    return f, wrap(draw, text, f, width)[:max_lines]


# ---------------------------------------------------------------- motifs
def motif_ballot(d, x, y, s, c):
    d.rounded_rectangle([x, y + s * 0.45, x + s, y + s * 0.95], radius=6,
                        fill=c, outline=NAVY, width=3)
    d.rectangle([x + s * 0.08, y + s * 0.38, x + s * 0.92, y + s * 0.5],
                fill=NAVY)
    d.polygon([(x + s * 0.32, y), (x + s * 0.62, y), (x + s * 0.55, y + s * 0.42),
               (x + s * 0.25, y + s * 0.42)], fill=(255, 255, 255),
              outline=NAVY)
    d.line([(x + s * 0.28, y + s * 0.72), (x + s * 0.45, y + s * 0.88),
            (x + s * 0.75, y + s * 0.58)], fill=(255, 255, 255), width=6)


def motif_atom(d, x, y, s, c):
    cx, cy, r = x + s / 2, y + s / 2, s * 0.36
    for ang in (0, 60, 120):
        th = math.radians(ang)
        pts = []
        for k in range(37):
            a = 2 * math.pi * k / 36
            ex, ey = r * math.cos(a), r * 0.42 * math.sin(a)
            rx = ex * math.cos(th) - ey * math.sin(th)
            ry = ex * math.sin(th) + ey * math.cos(th)
            pts.append((cx + rx, cy + ry))
        d.line(pts, fill=c, width=4)
    d.ellipse([cx - r * 0.3, cy - r * 0.3, cx + r * 0.3, cy + r * 0.3],
              fill=c, outline=NAVY, width=2)


def motif_school(d, x, y, s, c):
    d.polygon([(x, y + s * 0.45), (x + s / 2, y + s * 0.08),
               (x + s, y + s * 0.45)], fill=c, outline=NAVY, width=3)
    d.rectangle([x + s * 0.12, y + s * 0.45, x + s * 0.88, y + s * 0.95],
                fill=(255, 255, 255), outline=NAVY, width=3)
    d.rectangle([x + s * 0.42, y + s * 0.66, x + s * 0.58, y + s * 0.95],
                fill=NAVY)
    d.rectangle([x + s * 0.2, y + s * 0.55, x + s * 0.34, y + s * 0.68],
                fill=c, outline=NAVY, width=2)
    d.rectangle([x + s * 0.66, y + s * 0.55, x + s * 0.8, y + s * 0.68],
                fill=c, outline=NAVY, width=2)


def motif_tanker(d, x, y, s, c):
    d.polygon([(x, y + s * 0.55), (x + s * 0.08, y + s * 0.55),
               (x + s * 0.2, y + s * 0.82), (x + s * 0.85, y + s * 0.82),
               (x + s, y + s * 0.55)], fill=c, outline=NAVY, width=3)
    d.rectangle([x + s * 0.15, y + s * 0.3, x + s * 0.32, y + s * 0.55],
                fill=(255, 255, 255), outline=NAVY, width=2)
    d.rectangle([x + s * 0.36, y + s * 0.38, x + s * 0.55, y + s * 0.55],
                fill=(255, 255, 255), outline=NAVY, width=2)
    d.polygon([(x + s * 0.62, y + s * 0.32), (x + s * 0.72, y + s * 0.05),
               (x + s * 0.76, y + s * 0.32)], fill=(232, 90, 30))
    d.polygon([(x + s * 0.74, y + s * 0.38), (x + s * 0.84, y + s * 0.14),
               (x + s * 0.86, y + s * 0.38)], fill=(245, 158, 11))
    for i, wy in enumerate((0.88, 0.93)):
        d.line([(x, y + s * wy), (x + s, y + s * wy)], fill=NAVY, width=3)


def motif_quake(d, x, y, s, c):
    pts = [(x, y + s * 0.55), (x + s * 0.18, y + s * 0.55),
           (x + s * 0.28, y + s * 0.3), (x + s * 0.4, y + s * 0.78),
           (x + s * 0.52, y + s * 0.42), (x + s * 0.62, y + s * 0.62),
           (x + s * 0.72, y + s * 0.2), (x + s * 0.82, y + s * 0.55),
           (x + s, y + s * 0.55)]
    d.line(pts, fill=c, width=6, joint="curve")
    d.line([(x, y + s * 0.9), (x + s, y + s * 0.9)], fill=NAVY, width=3)


def motif_candle(d, x, y, s, c):
    d.polygon([(x + s * 0.48, y + s * 0.06), (x + s * 0.6, y + s * 0.26),
               (x + s * 0.52, y + s * 0.34), (x + s * 0.44, y + s * 0.34),
               (x + s * 0.36, y + s * 0.26)], fill=(245, 158, 11))
    d.rectangle([x + s * 0.38, y + s * 0.36, x + s * 0.58, y + s * 0.9],
                fill=(255, 255, 255), outline=NAVY, width=3)
    d.line([(x + s * 0.3, y + s * 0.92), (x + s * 0.66, y + s * 0.92)],
           fill=NAVY, width=4)


def motif_tennis(d, x, y, s, c):
    cx, cy, r = x + s / 2, y + s / 2, s * 0.42
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c, outline=NAVY, width=3)
    d.arc([cx - r * 1.9, cy - r * 0.9, cx - r * 0.1, cy + r * 0.9],
          start=300, end=60, fill=(255, 255, 255), width=5)
    d.arc([cx + r * 0.1, cy - r * 0.9, cx + r * 1.9, cy + r * 0.9],
          start=120, end=240, fill=(255, 255, 255), width=5)


MOTIFS = {
    "ballot": motif_ballot,
    "atom": motif_atom,
    "school": motif_school,
    "tanker": motif_tanker,
    "quake": motif_quake,
    "tennis": motif_tennis,
    "candle": motif_candle,
}

PANELS = [
    ("SPAIN \u00b7 ELECTION DAY", "Spain votes today in snap election",
     ["38.7m voters choose 350 Congress seats",
      "Polls 09:00\u201320:00 CET; 176 seats for a majority"],
     (185, 28, 28), "ballot"),
    ("TAIWAN \u00b7 ELECTIONS", "KMT wins local polls; nuclear vote passes",
     ["KMT takes 11 of 22 mayor & county posts",
      "Referendum: 62% yes \u2014 7.43m to 4.56m"],
     (29, 78, 216), "atom"),
    ("AFGHANISTAN \u00b7 KUNAR", "Blast at school kills 10, wounds 110",
     ["Mining-explosives depot explodes in Asadabad",
      "Most of the victims are children"],
     (124, 58, 237), "school"),
    ("STRAIT OF HORMUZ \u00b7 SHIPPING", "Two more tankers explode on mines",
     ["IRGC Navy says vessels hit mines near Khasab",
      "Claims unverified; US calls account a fabrication"],
     (15, 118, 110), "tanker"),
    ("CALIFORNIA \u00b7 EARTHQUAKE", "5.0 quake rattles Los Angeles",
     ["Offshore tremor felt across the LA area",
      "Smoke seen at Chevron El Segundo refinery"],
     (180, 83, 9), "quake"),
    ("GAZA \u00b7 MSF AID WORKERS", "Funerals held for two MSF watchmen",
     ["Israeli drone strike killed pair at Gaza City clinic",
      "17th MSF staffer killed in Gaza"],
     (159, 18, 57), "candle"),
]

TICKER = ("ALSO TODAY \u2014 DAVIS CUP: Spain into final after 2\u20130 win over "
          "Britain \u00b7 CLOUD ONE: Hackers breach US Air Force cloud "
          "\u00b7 ISRAEL: Netanyahu offers Eisenkot first turn as PM "
          "\u00b7 NZ: Election ends in deadlock \u00b7 UK: Net migration "
          "lowest since 1997 \u00b7 MACY\u2019S: 100th parade steps off "
          "after storm delay")


def draw_panel(d, x, y, w, h, kicker, headline, subs, accent, motif):
    d.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=CARD,
                        outline=RULE, width=2)
    d.rectangle([x + 2, y + 8, x + 10, y + h - 8], fill=accent)
    tx = x + 22
    text_w = w - 22 - 118  # leave room for the motif at top right
    kf = font(SANS_B, 16)
    d.text((tx, y + 14), kicker, font=kf, fill=accent)
    hf, hlines = fit_lines(d, headline, font(SANS_B, 30), text_w, 2, 23, SANS_B)
    hy = y + 40
    for line in hlines:
        d.text((tx, hy), line, font=hf, fill=INK)
        hy += hf.size + 6
    sy = y + 40 + 2 * (30 + 6) + 8
    sf = font(SANS, 19)
    for sub in subs:
        for line in wrap(d, sub, sf, w - 44):
            d.text((tx, sy), line, font=sf, fill=GREY)
            sy += 24
    MOTIFS[motif](d, x + w - 108, y + 14, 92, accent)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # Outer frame.
    d.rectangle([6, 6, W - 7, H - 7], outline=NAVY, width=4)
    # Masthead.
    d.rectangle([12, 12, W - 13, 150], fill=NAVY)
    tf = font(SERIF_B, 56)
    title = "THE WORLD IN ONE PICTURE"
    d.text(((W - d.textlength(title, font=tf)) / 2, 26), title,
           font=tf, fill=(255, 255, 255))
    df = font(SANS_B, 30)
    date = "SUNDAY 29 NOVEMBER 2026"
    d.text(((W - d.textlength(date, font=df)) / 2, 92), date,
           font=df, fill=GOLD)
    sf = font(SANS, 19)
    tag = "The day\u2019s world news \u2014 in one image"
    d.text(((W - d.textlength(tag, font=sf)) / 2, 126), tag,
           font=sf, fill=(200, 205, 220))
    # Panels: 2 columns x 3 rows.
    px, py, pw, ph, gap = 12, 160, 496, 234, 8
    for i, (kicker, headline, subs, accent, motif) in enumerate(PANELS):
        col, row = i % 2, i // 2
        draw_panel(d, px + col * (pw + gap), py + row * (ph + gap),
                   pw, ph, kicker, headline, subs, accent, motif)
    # Footer ticker.
    d.rectangle([12, 886, W - 13, 962], fill=NAVY_LIGHT)
    tf2 = font(SANS, 18)
    tlines = wrap(d, TICKER, tf2, W - 48)
    ty = 894
    for line in tlines[:3]:
        d.text((24, ty), line, font=tf2, fill=(235, 238, 245))
        ty += 23
    # Sources line.
    sf2 = font(SANS, 15)
    src = ("Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 The Hindu \u00b7 NYT \u00b7 "
           "UKMTO \u2014 reported 28\u201329 Nov 2026")
    d.text(((W - d.textlength(src, font=sf2)) / 2, 972), src,
           font=sf2, fill=GREY)
    img.save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT} {os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    main()
