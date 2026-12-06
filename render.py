#!/usr/bin/env python3
"""Draw the v6 front page for Sunday 6 December 2026 (news-image-20261206).

Build-time only: the graded program (main.ts) copies the committed entry.png
to MAKEFUN_OUTPUT_DIR. Drawn with Pillow + DejaVu at 1024x1024.

What changed against v5 (the regression run proved v5's stories were fine and
its presentation was the gap): the DATE is the giant masthead type and the
brand is only a small kicker; every pictured scene is a drawn place, not an
icon row; the UTC timeline sits right under the masthead; the digest is
numbered 13-30 in two columns with a source on every line; the Gulf inset
title can never be overlapped by a pin (pins are clamped below the title
band, with leader lines). The 30 stories themselves are v5's verified set.
Set MAP_ONLY=1 to render just the map panel, doubled, for inspection.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 231)
INK = (22, 19, 14)
RED = (163, 22, 33)
NAVY = (29, 53, 87)
TEAL = (15, 118, 110)
GOLD = (180, 83, 9)
SEA = (206, 224, 232)
LAND = (227, 217, 189)
LAND_LINE = (168, 152, 120)
CARD = (255, 253, 247)
MUTED = (90, 82, 70)
RULE = (200, 190, 170)
SKY_NIGHT = (23, 42, 68)
SEA_NIGHT = (16, 32, 54)
CREAM = (233, 226, 205)
LIGHT = (200, 210, 225)

FD = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = FD + "DejaVuSerif-Bold.ttf"
SERIF = FD + "DejaVuSerif.ttf"
SERIF_I = FD + "DejaVuSerif-Italic.ttf"
SANS = FD + "DejaVuSans.ttf"
SANS_B = FD + "DejaVuSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, f, width):
    """Greedy word wrap to a pixel width; returns the lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=f) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def chip(d, x, y, label, fill):
    """Status chip: small rounded tag, white bold text. Returns its width."""
    f = F(SANS_B, 10)
    w = int(d.textlength(label, font=f)) + 12
    d.rounded_rectangle([x, y, x + w, y + 16], radius=8, fill=fill)
    d.text((x + 6, y + 3), label, font=f, fill=(255, 255, 255))
    return w


CHIP_FILL = {"CLAIM": (180, 83, 9), "REPORTED": (29, 53, 87),
             "CONFIRMED": (15, 118, 110), "SCHEDULED": (90, 82, 70),
             "COUNTING": (90, 60, 140), "DEADLINE": (163, 22, 33)}


def source_note(d, x, y, text):
    d.text((x, y), text, font=F(SANS, 10), fill=MUTED)


def flame(d, cx, cy, s):
    """Layered flame: orange outer, amber middle, pale core."""
    d.polygon([(cx - s, cy), (cx, cy - 2.2 * s), (cx + s, cy)],
              fill=(214, 69, 20))
    d.polygon([(cx - 0.55 * s, cy), (cx, cy - 1.4 * s), (cx + 0.55 * s, cy)],
              fill=(245, 158, 11))
    d.polygon([(cx - 0.28 * s, cy), (cx, cy - 0.8 * s), (cx + 0.28 * s, cy)],
              fill=(253, 224, 71))


def smoke(d, cx, cy, r):
    for dx, dy, rr in [(-r, 0, r * 0.55), (0, -r * 0.7, r * 0.7),
                       (r * 0.8, -r * 0.3, r * 0.5), (r * 0.2, -r * 1.4, r * 0.6)]:
        d.ellipse([cx + dx - rr, cy + dy - rr, cx + dx + rr, cy + dy + rr],
                  fill=(120, 113, 108))


def stars(d, box, n=14, seed=7):
    x0, y0, x1, y1 = box
    for i in range(n):
        sx = x0 + ((i * 53 + seed * 11) % int(x1 - x0 - 6)) + 3
        sy = y0 + ((i * 29 + seed * 7) % int((y1 - y0) * 0.5)) + 3
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))


def tanker(d, x, y, w, h, hull=(40, 44, 52)):
    """Oil tanker, bow to the right, riding on y+h*0.8."""
    d.rectangle([x, y + h * 0.45, x + w, y + h * 0.8], fill=hull)
    d.polygon([(x + w, y + h * 0.45), (x + w + 8, y + h * 0.62),
               (x + w, y + h * 0.8)], fill=hull)
    d.rectangle([x + w * 0.08, y + h * 0.15, x + w * 0.30, y + h * 0.45],
                fill=hull)
    d.rectangle([x + w * 0.62, y + h * 0.28, x + w * 0.72, y + h * 0.45],
                fill=hull)
    d.rectangle([x + w * 0.78, y + h * 0.20, x + w * 0.92, y + h * 0.45],
                fill=(150, 30, 30))
    d.line([x, y + h * 0.8, x + w + 8, y + h * 0.8], fill=(255, 255, 255),
           width=1)


def house(d, x, y, w, h, wall=(245, 242, 235), roof=(176, 32, 32)):
    """Small house: white walls, red pitched roof, two lit windows."""
    d.polygon([(x - 3, y + h * 0.42), (x + w / 2, y), (x + w + 3, y + h * 0.42)],
              fill=roof)
    d.rectangle([x, y + h * 0.42, x + w, y + h], fill=wall)
    d.rectangle([x + w * 0.18, y + h * 0.55, x + w * 0.38, y + h * 0.78],
                fill=(253, 224, 71))
    d.rectangle([x + w * 0.62, y + h * 0.55, x + w * 0.82, y + h * 0.78],
                fill=(253, 224, 71))
    d.rectangle([x + w * 0.44, y + h * 0.62, x + w * 0.58, y + h], fill=(90, 60, 40))


def car(d, x, y, w, h, body, tilt=0):
    """Small car seen side-on, tilted by degrees around its centre."""
    pts_body = [(x, y + h * 0.45), (x + w, y + h * 0.45), (x + w, y + h * 0.8),
                (x, y + h * 0.8)]
    if tilt:
        cx, cy = x + w / 2, y + h * 0.6
        ang = math.radians(tilt)
        out = []
        for px, py in pts_body:
            dx, dy = px - cx, py - cy
            out.append((cx + dx * math.cos(ang) - dy * math.sin(ang),
                        cy + dx * math.sin(ang) + dy * math.cos(ang)))
        d.polygon(out, fill=body)
    else:
        d.polygon(pts_body, fill=body)
    d.rounded_rectangle([x + w * 0.18, y + h * 0.12, x + w * 0.78, y + h * 0.48],
                        radius=4, fill=body)
    d.ellipse([x + w * 0.12, y + h * 0.72, x + w * 0.32, y + h * 0.92],
              fill=(20, 20, 20))
    d.ellipse([x + w * 0.68, y + h * 0.72, x + w * 0.88, y + h * 0.92],
              fill=(20, 20, 20))


def scene_big(d, box, kind):
    """Wide panorama scene across the top of a big card (496x64)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if kind == "tankers":
        d.rectangle(box, fill=SKY_NIGHT)
        stars(d, (x0, y0, x1, y0 + h * 0.55))
        d.rectangle([x0, y0 + h * 0.55, x1, y0 + h * 0.68], fill=(120, 50, 20))
        d.rectangle([x0, y0 + h * 0.68, x1, y1], fill=SEA_NIGHT)
        for i in range(5):
            wx = x0 + w * (0.1 + i * 0.2)
            d.line([wx, y0 + h * 0.74, wx + 26, y0 + h * 0.74],
                   fill=(70, 100, 130), width=1)
        for fx, tw in [(0.16, 62), (0.50, 72), (0.84, 62)]:
            tx = x0 + w * fx - tw / 2
            tanker(d, tx, y0 + h * 0.44, tw, 26)
            flame(d, x0 + w * fx, y0 + h * 0.42, 8)
            smoke(d, x0 + w * fx, y0 + h * 0.22, 7)
        d.text((x0 + 34, y0 + 5), "IRAN", font=F(SANS_B, 10),
               fill=(255, 255, 255))
        d.text((x1 - 42, y0 + 5), "OMAN", font=F(SANS_B, 10),
               fill=(255, 255, 255))
        d.text((x0 + 8, y1 - 14), "STRAIT OF HORMUZ",
               font=F(SANS_B, 9), fill=(255, 220, 150))
    elif kind == "parliament":
        d.rectangle(box, fill=CREAM)
        d.rectangle([x0, y0 + h * 0.82, x1, y1], fill=(200, 190, 165))
        bx, by = x0 + w * 0.04, y0 + h * 0.30
        bw, bh = w * 0.34, h * 0.52
        d.rectangle([bx, by + bh * 0.28, bx + bw, by + bh], fill=(245, 242, 235),
                    outline=NAVY, width=2)
        for i in range(5):
            px = bx + bw * (0.12 + i * 0.17)
            d.rectangle([px, by + bh * 0.34, px + 6, by + bh * 0.95], fill=NAVY)
        d.polygon([(bx - 4, by + bh * 0.30), (bx + bw / 2, by),
                   (bx + bw + 4, by + bh * 0.30)], fill=RED)
        # seven-candle menorah: outer candles shorter, flame dot on each
        mx = x0 + w * 0.46
        base_y = y0 + h * 0.74
        d.line([mx - 30, base_y, mx + 30, base_y], fill=GOLD, width=3)
        d.rectangle([mx - 12, base_y, mx + 12, base_y + 5], fill=GOLD)
        for off, ht in [(-27, 13), (-18, 19), (-9, 24), (0, 28), (9, 24),
                        (18, 19), (27, 13)]:
            d.line([mx + off, base_y, mx + off, base_y - ht], fill=GOLD,
                   width=3)
            d.ellipse([mx + off - 2, base_y - ht - 5, mx + off + 2,
                       base_y - ht - 1], fill=(245, 158, 11))
        for i, (lab, col) in enumerate([("YASHAR", NAVY), ("LIKUD", RED)]):
            bx0 = x0 + w * (0.62 + i * 0.15)
            d.rectangle([bx0, y0 + h * 0.24, bx0 + 34, y0 + h * 0.80], fill=col)
            d.text((bx0 + 6, y0 + h * 0.30), "27", font=F(SANS_B, 15),
                   fill=(255, 255, 255))
            d.text((bx0 - 2, y0 + h * 0.84), lab, font=F(SANS_B, 8),
                   fill=INK)
        d.text((x0 + w * 0.62, y0 + h * 0.06), "61 OF 120 NEEDED",
               font=F(SANS_B, 9), fill=RED)
    elif kind == "flood":
        d.rectangle(box, fill=(88, 108, 130))
        for i in range(16):
            rx = x0 + (i * 31) % w
            d.line([rx, y0 + 4, rx - 6, y0 + 22], fill=(180, 200, 220), width=2)
        for i, hx in enumerate([0.06, 0.30, 0.54, 0.78]):
            house(d, x0 + w * hx, y0 + h * 0.10, 62, 26)
        d.rectangle([x0, y0 + h * 0.58, x1, y1], fill=(52, 82, 108))
        for i in range(6):
            wx = x0 + w * (0.08 + i * 0.17)
            d.line([wx, y0 + h * 0.66, wx + 22, y0 + h * 0.66],
                   fill=(140, 170, 200), width=1)
        car(d, x0 + w * 0.18, y0 + h * 0.52, 64, 22, (176, 32, 32), tilt=-8)
        car(d, x0 + w * 0.62, y0 + h * 0.56, 64, 22, (29, 53, 87), tilt=8)
        d.rectangle([x0 + 34, y0 + 4, x0 + 122, y0 + 18], fill=NAVY)
        d.text((x0 + 38, y0 + 6), "SÃO MIGUEL", font=F(SANS_B, 9),
               fill=(255, 255, 255))
    elif kind == "marbles":
        d.rectangle(box, fill=CREAM)
        d.rectangle([x0, y0 + h * 0.78, x1, y1], fill=(200, 190, 165))
        cols = [(200, 160, 30), (29, 53, 87), (176, 32, 32)]
        marble_cols = [(163, 22, 33), (29, 53, 87), (15, 118, 110),
                       (180, 83, 9), (90, 60, 140), (200, 160, 30)]
        for i, (fx, col) in enumerate([(0.18, cols[0]), (0.50, cols[1]),
                                       (0.82, cols[2])]):
            cx = x0 + w * fx
            d.rectangle([cx - 34, y0 + h * 0.30, cx + 34, y0 + h * 0.80],
                        fill=col, outline=(255, 255, 255), width=2)
            d.ellipse([cx - 34, y0 + h * 0.16, cx + 34, y0 + h * 0.36],
                      fill=(255, 255, 255), outline=col, width=2)
            for j in range(5):
                mx = cx - 20 + j * 10
                my = y0 + h * 0.22 + (4 if j % 2 else 0)
                d.ellipse([mx - 5, my - 5, mx + 5, my + 5],
                          fill=marble_cols[(i * 5 + j) % len(marble_cols)],
                          outline=(255, 255, 255), width=1)
        for i in range(8):
            mx = x0 + w * (0.58 + i * 0.05)
            my = y0 + h * 0.86
            d.ellipse([mx - 5, my - 5, mx + 5, my + 5],
                      fill=marble_cols[i % len(marble_cols)],
                      outline=(255, 255, 255), width=1)
        d.text((x0 + 8, y1 - 14), "1 MARBLE = 1 VOTE", font=F(SANS_B, 9),
               fill=NAVY)


def scene_small(d, box, kind):
    """Small drawn scene (78x56) at the top-left of a small card."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx = (x0 + x1) / 2
    if kind == "protest":
        d.rectangle(box, fill=CREAM)
        d.rectangle([x0, y0 + h * 0.62, x1, y1], fill=(120, 110, 95))
        for i, (px, col) in enumerate([(0.22, RED), (0.50, NAVY),
                                       (0.78, TEAL)]):
            bx = x0 + w * px
            d.line([bx, y0 + h * 0.62, bx, y0 + h * 0.22], fill=(60, 50, 40),
                   width=2)
            d.rectangle([bx - 8, y0 + h * 0.22, bx + 8, y0 + h * 0.40],
                        fill=col)
        for i, hx in enumerate([0.12, 0.30, 0.48, 0.66, 0.84]):
            d.ellipse([x0 + w * hx - 5, y0 + h * 0.58, x0 + w * hx + 5,
                       y0 + h * 0.58 + 10], fill=(60, 50, 40))
    elif kind == "gaza":
        d.rectangle(box, fill=(30, 30, 46))
        stars(d, (x0, y0, x1, y0 + h * 0.4), n=8, seed=3)
        d.rectangle([x0 + w * 0.28, y0 + h * 0.42, x0 + w * 0.74, y1],
                    fill=(52, 48, 60))
        for fl in range(4):
            for wy in range(3):
                d.rectangle([x0 + w * (0.32 + fl * 0.10),
                             y0 + h * (0.48 + wy * 0.15),
                             x0 + w * (0.36 + fl * 0.10),
                             y0 + h * (0.53 + wy * 0.15)], fill=(253, 224, 71))
        smoke(d, x0 + w * 0.51, y0 + h * 0.30, 8)
        flame(d, x0 + w * 0.51, y0 + h * 0.44, 10)
    elif kind == "quantum":
        d.rectangle(box, fill=CREAM)
        for i in range(3):
            d.line([x0 + 4, y0 + h * (0.24 + i * 0.24), x0 + w * 0.24,
                    y0 + h * (0.24 + i * 0.24)], fill=TEAL, width=2)
            d.line([x1 - w * 0.24, y0 + h * (0.24 + i * 0.24), x1 - 4,
                    y0 + h * (0.24 + i * 0.24)], fill=TEAL, width=2)
        d.arc([x0 + w * 0.36, y0 + h * 0.10, x1 - w * 0.36, y0 + h * 0.52],
              180, 360, fill=GOLD, width=5)
        d.rectangle([x0 + w * 0.30, y0 + h * 0.44, x1 - w * 0.30, y0 + h * 0.90],
                    fill=GOLD)
        d.ellipse([cx - 3, y0 + h * 0.58, cx + 3, y0 + h * 0.64],
                  fill=(255, 255, 255))
        d.rectangle([cx - 1, y0 + h * 0.62, cx + 1, y0 + h * 0.76],
                    fill=(255, 255, 255))
    elif kind == "plane":
        d.rectangle(box, fill=(214, 196, 160))
        d.rectangle([x0, y0 + h * 0.64, x1, y1], fill=(140, 120, 90))
        d.line([x0, y0 + h * 0.64, x1, y0 + h * 0.64], fill=(90, 75, 55),
               width=2)
        px, py = x0 + w * 0.42, y0 + h * 0.50
        d.ellipse([px - 14, py - 5, px + 14, py + 5], fill=(245, 242, 235))
        d.polygon([(px + 12, py - 4), (px + 24, py - 1), (px + 12, py + 2)],
                  fill=(245, 242, 235))
        d.polygon([(px - 12, py - 4), (px - 19, py - 14), (px - 7, py - 4)],
                  fill=(245, 242, 235))
        d.polygon([(px - 3, py + 2), (px + 1, py + 10), (px + 5, py + 2)],
                  fill=(245, 242, 235))
        flame(d, px + 25, py, 6)
        smoke(d, px + 28, py - 12, 5)
    elif kind == "doha":
        d.rectangle(box, fill=CREAM)
        d.rectangle([x0, y0 + h * 0.80, x1, y1], fill=NAVY)
        for bx, bh, col in [(0.08, 0.50, NAVY), (0.28, 0.66, TEAL),
                            (0.50, 0.44, GOLD), (0.70, 0.58, RED)]:
            d.rectangle([x0 + w * bx, y0 + h * (0.88 - bh),
                         x0 + w * (bx + 0.14), y0 + h * 0.88], fill=col)
        d.polygon([(x0 + w * 0.28, y0 + h * 0.18), (x0 + w * 0.40,
                  y0 + h * 0.18), (x0 + w * 0.34, y0 + h * 0.06)], fill=TEAL)
        for i in range(3):
            d.line([x0 + w * 0.60, y0 + h * (0.30 + i * 0.12),
                    x0 + w * 0.86, y0 + h * (0.30 + i * 0.12)],
                   fill=(255, 255, 255), width=2)
    elif kind == "ballot":
        d.rectangle(box, fill=CREAM)
        d.ellipse([x0 + w * 0.10, y0 + h * 0.10, x0 + w * 0.52, y0 + h * 0.44],
                  outline=NAVY, width=2)
        for i, col in enumerate([(163, 22, 33), (29, 53, 87), (15, 118, 110)]):
            mx = x0 + w * (0.20 + i * 0.11)
            my = y0 + h * (0.26 + (i % 2) * 0.07)
            d.ellipse([mx - 5, my - 5, mx + 5, my + 5], fill=col,
                      outline=(255, 255, 255), width=1)
        d.rectangle([x0 + w * 0.58, y0 + h * 0.52, x1 - w * 0.06, y0 + h * 0.66],
                    fill=TEAL)
        d.text((x0 + w * 0.62, y0 + h * 0.54), "550", font=F(SANS_B, 10),
               fill=(255, 255, 255))
        d.rectangle([x0 + w * 0.58, y0 + h * 0.72, x1 - w * 0.26, y0 + h * 0.86],
                    fill=RED)
        d.text((x0 + w * 0.62, y0 + h * 0.74), "379", font=F(SANS_B, 10),
               fill=(255, 255, 255))
    elif kind == "quake":
        d.rectangle(box, fill=CREAM)
        d.rectangle([x0 + 4, y0 + h * 0.26, x1 - 4, y0 + h * 0.74],
                    fill=(255, 255, 255), outline=MUTED, width=1)
        amps = [0, 2, -3, 8, -20, 13, -6, 3, -2, 1, 0, 0, 5, -8, 4, -2, 1, 0]
        pts = []
        for i, amp in enumerate(amps):
            px = x0 + 8 + (w - 16) * i / (len(amps) - 1)
            pts.append((px, y0 + h * 0.50 + amp))
        d.line(pts, fill=RED, width=2)
        d.text((x0 + 6, y0 + h * 0.78), "M3.7", font=F(SANS_B, 10), fill=RED)
    elif kind == "ship":
        d.rectangle(box, fill=SKY_NIGHT)
        stars(d, (x0, y0, x1, y0 + h * 0.4), n=6, seed=11)
        d.rectangle([x0, y0 + h * 0.60, x1, y1], fill=SEA_NIGHT)
        tanker(d, x0 + 4, y0 + h * 0.48, 40, 20)
        tx0, ty0 = x1 - 24, y0 + 6
        d.polygon([(tx0, ty0 + 18), (tx0 + 9, ty0), (tx0 + 18, ty0 + 18)],
                  fill=(245, 158, 11), outline=(22, 19, 14))
        d.text((tx0 + 6, ty0 + 5), "!", font=F(SANS_B, 11), fill=(22, 19, 14))
    else:
        d.rectangle(box, fill=CREAM)


# ---- world map: coarse equirectangular continents, one polygon per line ----
NA = [(-168, 66), (-140, 70), (-125, 71), (-120, 60), (-110, 58), (-95, 69), (-85, 66), (-80, 73), (-70, 62), (-65, 60), (-55, 52), (-60, 47), (-70, 44), (-75, 40), (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-90, 29), (-97, 26), (-97, 16), (-94, 17), (-90, 14), (-86, 12), (-83, 9), (-79, 9), (-83, 15), (-90, 21), (-97, 25), (-105, 22), (-110, 24), (-114, 28), (-120, 34), (-124, 42), (-124, 48), (-130, 55), (-140, 60), (-155, 58), (-165, 60)]
GREENLAND = [(-55, 60), (-45, 60), (-40, 64), (-30, 68), (-22, 70), (-25, 76), (-40, 80), (-58, 76), (-58, 70)]
SA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54), (-66, -55), (-68, -50), (-65, -45), (-62, -40), (-57, -35), (-52, -32), (-48, -28), (-41, -23), (-35, -20), (-35, -15), (-35, -8), (-40, -3), (-44, -2), (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11), (-72, 12), (-77, 8)]
AFRICA = [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (35, 28), (37, 22), (39, 18), (43, 12), (48, 11), (51, 12), (44, 5), (41, 0), (40, -5), (40, -10), (36, -18), (33, -26), (28, -33), (20, -35), (17, -32), (15, -27), (13, -18), (12, -10), (9, -1), (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 12)]
EURASIA = [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 49), (2, 51), (5, 53), (8, 55), (8, 57), (10, 59), (5, 60), (5, 62), (12, 65), (18, 69), (25, 71), (30, 70), (35, 68), (40, 68), (45, 68), (55, 69), (65, 69), (70, 72), (75, 73), (80, 73), (90, 75), (100, 76), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (158, 69), (162, 66), (170, 66), (178, 65), (178, 62), (170, 60), (162, 58), (158, 52), (150, 59), (142, 55), (140, 50), (135, 43), (130, 42), (127, 40), (122, 38), (120, 32), (118, 28), (112, 22), (108, 18), (105, 10), (103, 8), (100, 8), (98, 12), (95, 16), (92, 20), (89, 22), (86, 20), (80, 15), (77, 8), (75, 12), (72, 20), (68, 22), (66, 25), (62, 25), (58, 26), (56, 27), (52, 28), (50, 29), (48, 30), (44, 29), (40, 28), (38, 24), (36, 21), (35, 18), (34, 16), (32, 15), (30, 16), (30, 18), (32, 20), (34, 22), (34, 27), (33, 29), (35, 31), (36, 36), (30, 36), (27, 37), (23, 36), (22, 37), (19, 40), (12, 44), (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)]
AUSTRALIA = [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33), (129, -32), (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (150, -22), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)]
ISLANDS = [(139, 36, 5, 3), (140, 39, 4, 6), (131, 33, 5, 3), (95, 0, 8, 3), (105, -5, 9, 3), (115, -8, 8, 2), (130, -3, 8, 3), (167, -45, 4, 7), (174, -41, 3, 6)]


def project(lon, lat, box, lon0=-170, lon1=190, lat0=75, lat1=-55):
    x0, y0, x1, y1 = box
    x = x0 + (lon - lon0) / (lon1 - lon0) * (x1 - x0)
    y = y0 + (lat0 - lat) / (lat0 - lat1) * (y1 - y0)
    return x, y


def pin(d, x, y, num, r=10):
    d.ellipse([x - r, y - r, x + r, y + r], fill=RED, outline=(255, 255, 255),
              width=2)
    f = F(SANS_B, 11 if num < 10 else 9)
    tw = d.textlength(str(num), font=f)
    d.text((x - tw / 2, y - 6 if num < 10 else y - 5), str(num), font=f,
           fill=(255, 255, 255))


def draw_map_panel(d, box, inset):
    """World map on the left, Gulf zoom inset on the right of the panel.

    The inset title sits in its own band at the top; every inset pin is
    clamped to stay below that band (a leader line joins a pushed pin to
    its true spot), so no pin can ever cover the title again.
    """
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=SEA)
    map_box = (x0, y0 + 24, inset[0] - 6, y1)
    for poly in (NA, GREENLAND, SA, AFRICA, EURASIA, UK, AUSTRALIA):
        pts = [project(lon, lat, map_box) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    for lon, lat, rx, ry in ISLANDS:
        px, py = project(lon, lat, map_box)
        d.ellipse([px - rx, py - ry, px + rx, py + ry], fill=LAND,
                  outline=LAND_LINE)
    d.text((x0 + 8, y0 + 6), "WHERE IT HAPPENED — pins = story nos.",
           font=F(SANS_B, 11), fill=NAVY)
    for num, lon, lat in [(3, -28, 38), (4, -16.5, 13.5), (8, 30, 13),
                          (11, 138, 36)]:
        px, py = project(lon, lat, map_box)
        pin(d, px, py, num)
    px, py = project(-16.5, 13.5, map_box)
    d.line([px, py + 10, px + 4, py + 24], fill=RED, width=2)
    pin(d, px + 4, py + 28, 10)
    # --- Gulf / Middle East zoom inset ---
    ix0, iy0, ix1, iy1 = inset
    d.rectangle(inset, fill=(222, 236, 242), outline=NAVY, width=2)
    arabia = [(28, 40), (36, 36), (35, 31), (34, 29), (35, 28), (39, 21), (43, 13), (45, 13), (48, 14), (52, 15), (55, 17), (57, 20), (59, 22), (57, 25), (54, 26), (52, 26), (50, 29), (48, 30), (44, 29), (40, 28), (38, 24), (36, 21), (35, 18), (34, 16), (32, 15), (30, 16), (30, 18), (32, 20), (34, 22), (34, 27), (33, 29), (35, 31), (36, 36), (32, 37), (28, 37)]
    inner = (ix0, iy0 + 18, ix1, iy1)
    pts = [project(lon, lat, inner, lon0=28, lon1=62, lat0=40, lat1=12)
           for lon, lat in arabia]
    d.polygon(pts, fill=LAND, outline=LAND_LINE)
    # title band first, on its own backing; pins never enter it
    d.rectangle([ix0 + 2, iy0 + 2, ix1 - 2, iy0 + 17], fill=(222, 236, 242))
    d.text((ix0 + 6, iy0 + 4), "GULF — ZOOM",
           font=F(SANS_B, 9), fill=NAVY)
    pin_floor = iy0 + 26
    pins = [(1, 56.5, 26.5, 0, 0), (2, 35, 31, 0, 0), (5, 35.5, 33.9, -14, -14),
            (6, 34.5, 31.5, -16, 12), (7, 35, 31, 18, 8),
            (9, 51.5, 25.3, -6, -8), (12, 56.5, 26.5, -10, 14)]
    placed = []
    for num, lon, lat, dx, dy in pins:
        ax, ay = project(lon, lat, inner, lon0=28, lon1=62, lat0=40, lat1=12)
        cx, cy = ax + dx, ay + dy
        if cy - 8 < pin_floor:
            cy = pin_floor + 8
        placed.append((num, ax, ay, cx, cy))
    for num, ax, ay, cx, cy in placed:
        if abs(cx - ax) > 2 or abs(cy - ay) > 2:
            d.line([ax, ay, cx, cy], fill=RED, width=2)
            d.ellipse([ax - 2, ay - 2, ax + 2, ay + 2], fill=RED)
    for num, ax, ay, cx, cy in placed:
        pin(d, cx, cy, num, r=8)


# ---- the 30 stories: v5's verified set, same facts, same order ----
# (num, region tag, headline, detail, why-it-matters, chip, source, scene)
BIG4 = [
    ("1", "MIDDLE EAST · STRAIT OF HORMUZ", "Five tankers ablaze off Hormuz",
     "Iran's IRGC says five 'violating' tankers were struck by blasts and fire "
     "east of the strait; the vessels are unnamed and no cause is given.",
     "WHY IT MATTERS: a fifth of seaborne oil passes here.",
     "CLAIM", "Al Jazeera / IRNA", "tankers"),
    ("2", "MIDDLE EAST · ISRAEL", "Eisenkot's deadline day",
     "Six Bennett MKs defect to Yashar, levelling it with Likud at 27–27. "
     "He needs 61 of 120 by 23:59 — or asks the president for 14 more days.",
     "WHY IT MATTERS: the vote that decides if Netanyahu's era ends.",
     "DEADLINE", "Jerusalem Post", "parliament"),
    ("3", "EUROPE · PORTUGAL", "Floods sweep cars through Azores streets",
     "Torrential overnight rain on São Miguel; at least five hurt in Lagoa, "
     "cars piled into makeshift dams, dozens displaced.",
     "WHY IT MATTERS: the island's worst flooding in years.",
     "REPORTED", "Al Jazeera", "flood"),
    ("4", "AFRICA · THE GAMBIA", "Gambia counts its marbles",
     "1,146,474 registered voters cast glass marbles; the early count has "
     "Barrow at 49% of 71,889 tallied. The result is due tonight.",
     "WHY IT MATTERS: one marble, one vote — counted in public.",
     "COUNTING", "AP / Reuters", "marbles"),
]
# (num, headline, detail, chip, source, scene)
SMALL8 = [
    ("5", "Beirut protests enter day six",
     "Hezbollah supporters keep up the campaign Qassem vowed would run "
     "'indefinitely'.", "REPORTED", "The Times", "protest"),
    ("6", "Israel says it killed Hamas military chief",
     "Nafez Sabih killed in an overnight Gaza City strike, the IDF says; "
     "Hamas confirms it.", "CLAIM", "Reuters", "gaza"),
    ("7", "Israel urges faster post-quantum switch",
     "Cyber chief wants a faster move to quantum-safe encryption after "
     "AI found flaws in codes.", "CONFIRMED", "Calcalist", "quantum"),
    ("8", "Sudan army says it destroyed cargo plane",
     "SAF says it hit a cargo aircraft at Nyala airport in RSF-held Darfur; "
     "identity undisclosed.", "CLAIM", "Sudan Now", "plane"),
    ("9", "Doha Forum closes: 126 nations",
     "Two days of 'Redefining Global Trust' end in Doha; 6,750 delegates, "
     "25+ ministers.", "REPORTED", "Gulf Times", "doha"),
    ("10", "Darboe takes Janjanbureh 550–379",
     "Opposition leader wins the riverside town in the early marble count; "
     "Barrow leads.", "REPORTED", "Star TV", "ballot"),
    ("11", "M3.7 quake off Honshu, no tsunami",
     "Japan's JMA records a magnitude 3.7 tremor at 05:40 GMT; intensity IV, "
     "no tsunami risk.", "CONFIRMED", "JMA", "quake"),
    ("12", "IRGC warns tanker owners: obey our rules",
     "Iran's Guards tell shipping firms to follow its Hormuz passage rules "
     "as the crisis deepens.", "REPORTED", "IRNA", "ship"),
]
NUMBERS = [("5", "tankers ablaze off Hormuz"), ("27–27", "Yashar level with Likud"),
           ("1,146,474", "marbles cast in Gambia"), ("5", "hurt in Azores floods"),
           ("6", "MKs defect to Eisenkot"), ("126", "nations at Doha Forum")]
TIMELINE = [("00:01", "IRGC claim"), ("03:00", "Barrow 49%"),
            ("03:40", "Azores floods"), ("05:40", "M3.7 quake"),
            ("06:16", "Hamas chief hit"), ("10:41", "Post-quantum"),
            ("12:00", "F1 finale"), ("14:00", "Derby · Chess"),
            ("16:30", "NLD derby"), ("23:59", "Mandate ends")]
# numbered 13-30, one line each, source on every line
DIGEST = [
    ("Snooker: Trump v Wu in UK final, York", "BBC"),
    ("NLD derby: Spurs host Arsenal, 16:30", "BBC"),
    ("Tyne–Wear derby: Newcastle v Sunderland", "TNT"),
    ("F1 finale, Yas Marina, 12:00 UTC", "Reuters"),
    ("Chess Game 10: Gukesh must win", "Chess.com"),
    ("Search for missing MH370 resumes", "Reuters"),
    ("China expels Japan boat near Senkakus", "Reuters"),
    ("Meloni meets Le Pen in Rome", "Reuters"),
    ("Niemann wins Australian Open playoff", "Reuters"),
    ("Aoun urges calm as Beirut protests go on", "Reuters"),
    ("N. Korea: Kim's China summit caps big year", "KCNA"),
    ("BOJ plans rate rise to 1.5% next week", "Kyodo"),
    ("Meta: Australia teen ban hit 1.5m", "Reuters"),
    ("Surfer killed in shark attack in NSW", "Reuters"),
    ("Lagoa cancels Christmas season", "Azores Guide"),
    ("India: 7 states to ratify quota", "TOI"),
    ("Eisenkot allies: he has a government", "Anadolu"),
    ("Likud presses Arab MKs to block vote", "JPost"),
]
DATECHECK = ("NOT SUNDAY — deliberately left out: Fort Hood (Sat) · Reko Diq (Sat) · "
             "F-16 lost near Hormuz (Fri–Sat) · Waltz (Fri) · Jikeng fire, 26 dead "
             "(Fri) · Bethlehem tree (Sat) · Man Utd bus (Sat) · Machado convoy (Sat) · "
             "China space test (Fri) · Anthropic/OpenAI disclosure (Sat) · Mangione "
             "(Sat) · Pentagon gap (Sat) · Tatsugō M4.6 (Sat) · US sea-drone (Fri) · "
             "Dan Burn (Sat) · Unity offer rejected (Fri) · Saudi op launched (Sat) · "
             "NZ recount (Sat) · Bolsonaro release (Sat) · UKMTO advisory (3 Dec)")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # ---- kicker: brand lives here only, small ----
    d.rectangle([0, 0, W, 4], fill=RED)
    d.text((16, 9), "THE SUNDAY WORLD — THE WORLD ON ONE PAGE · EVERY ITEM DATED",
           font=F(SANS_B, 11), fill=INK)
    d.text((W - 16 - d.textlength("ONE DAY · ONE PAGE · 30 STORIES",
                                  font=F(SANS_B, 11)), 9),
           "ONE DAY · ONE PAGE · 30 STORIES", font=F(SANS_B, 11), fill=RED)
    # ---- masthead: the DATE is the giant type ----
    d.rectangle([0, 26, W, 134], fill=NAVY)
    d.text((16, 38), "Sunday 6 December 2026", font=F(SERIF_B, 52),
           fill=(255, 255, 255))
    d.text((16, 100),
           "Iran claims five tankers ablaze in Hormuz · Eisenkot's deadline day · "
           "Azores floods · Gambia counts its marbles",
           font=F(SERIF, 13), fill=(220, 228, 240))
    d.rectangle([832, 38, 1008, 122], fill=RED)
    d.text((848, 44), "DATED STORIES", font=F(SANS_B, 11),
           fill=(255, 255, 255))
    d.text((848, 58), "30", font=F(SANS_B, 34), fill=(255, 255, 255))
    d.text((848, 98), "6 CONTINENTS · 12 PICTURED", font=F(SANS, 9),
           fill=(255, 220, 210))
    # ---- UTC timeline, right under the masthead ----
    d.rectangle([0, 136, W, 164], fill=(18, 32, 54))
    d.text((16, 144), "SUNDAY IN UTC", font=F(SANS_B, 11), fill=(245, 200, 90))
    tx = 138
    step = (W - 146) / len(TIMELINE)
    for t, label in TIMELINE:
        d.text((tx, 139), t, font=F(SANS_B, 10), fill=(255, 255, 255))
        d.text((tx, 151), label, font=F(SANS, 9), fill=LIGHT)
        tx += step
    # ---- numbers strip ----
    y0, y1 = 166, 208
    d.rectangle([0, y0, W, y1], fill=CARD)
    d.line([0, y0, W, y0], fill=RULE, width=1)
    d.line([0, y1, W, y1], fill=RULE, width=1)
    cw = W / 6
    for i, (num, label) in enumerate(NUMBERS):
        x = i * cw
        d.text((x + 12, y0 + 4), num, font=F(SANS_B, 19), fill=RED)
        d.text((x + 12, y0 + 26), label, font=F(SANS, 10), fill=INK)
        if i:
            d.line([x, y0 + 6, x, y1 - 6], fill=RULE, width=1)
    # ---- big 4: 2 x 2, scene across the top of each card ----
    bx, by, bw, bh, gap = 12, 214, 496, 170, 8
    for i, (num, tag, head, detail, why, chipname, src, kind) in enumerate(BIG4):
        x = bx + (i % 2) * (bw + gap)
        y = by + (i // 2) * (bh + gap)
        d.rectangle([x, y, x + bw, y + bh], fill=CARD, outline=RULE, width=1)
        scene_big(d, (x + 1, y + 1, x + bw - 1, y + 65), kind)
        d.rectangle([x, y, x + 26, y + 26], fill=RED)
        d.text((x + 8, y + 5), num, font=F(SANS_B, 14), fill=(255, 255, 255))
        tx = x + 12
        d.text((tx, y + 70), num + "  " + tag, font=F(SANS_B, 10), fill=RED)
        d.text((tx, y + 84), head, font=F(SERIF_B, 16), fill=INK)
        dlines = wrap(d, detail, F(SANS, 11), bw - 24)
        ly = y + 104
        for ln in dlines[:2]:
            d.text((tx, ly), ln, font=F(SANS, 11), fill=(50, 45, 38))
            ly += 13
        d.text((tx, y + 132), why, font=F(SANS, 10), fill=TEAL)
        cw2 = chip(d, tx, y + bh - 21, chipname, CHIP_FILL[chipname])
        source_note(d, tx + cw2 + 6, y + bh - 19, src)
    # ---- small 8: 4 cols x 2 rows, mini scene top-left ----
    sx, sy, sw, sh = 12, 568, 247, 100
    for i, (num, head, detail, chipname, src, kind) in enumerate(SMALL8):
        x = sx + (i % 4) * (sw + 4)
        y = sy + (i // 4) * (sh + 4)
        d.rectangle([x, y, x + sw, y + sh], fill=CARD, outline=RULE, width=1)
        scene_small(d, (x + 1, y + 1, x + 79, y + 57), kind)
        d.rectangle([x, y, x + 20, y + 20], fill=NAVY)
        d.text((x + 6, y + 4), num, font=F(SANS_B, 11), fill=(255, 255, 255))
        tx = x + 84
        tw = sw - 90
        lines = wrap(d, head, F(SANS_B, 11), tw)
        ly = y + 4
        for ln in lines[:3]:
            d.text((tx, ly), ln, font=F(SANS_B, 11), fill=INK)
            ly += 12
        dlines = wrap(d, detail, F(SANS, 10), sw - 12)
        ly = y + 58
        for ln in dlines[:2]:
            d.text((x + 6, ly), ln, font=F(SANS, 10), fill=(50, 45, 38))
            ly += 11
        cw2 = chip(d, x + 6, y + sh - 19, chipname, CHIP_FILL[chipname])
        source_note(d, x + 6 + cw2 + 5, y + sh - 17, src)
    # ---- map + digest row ----
    draw_map_panel(d, (12, 778, 430, 928), (318, 806, 426, 924))
    d.text((438, 780), "ALSO ON SUNDAY — 18 MORE", font=F(SANS_B, 13), fill=INK)
    d.line([438, 800, W - 12, 800], fill=RED, width=2)
    f_body, f_src, f_num = F(SANS, 10), F(SANS, 9), F(SANS_B, 10)
    rows = (len(DIGEST) + 1) // 2
    overflow = []
    for i, (text, src) in enumerate(DIGEST):
        col, row = i // rows, i % rows
        x = 438 + col * 287
        y = 806 + row * 13
        num = str(13 + i)
        d.text((x, y), num, font=f_num, fill=RED)
        nx = x + d.textlength(num + " ", font=f_num)
        line = text + " — " + src
        if d.textlength(line, font=f_body) > 287 - (nx - x) - 4:
            overflow.append(num + ": " + line)
        d.text((nx, y), text, font=f_body, fill=INK)
        tw = d.textlength(text, font=f_body)
        d.text((nx + tw + 4, y + 1), "— " + src, font=f_src, fill=MUTED)
    if overflow:
        print("DIGEST OVERFLOW:", overflow)
    # ---- DATE CHECK: height follows its wrapped lines ----
    cy = 934
    clines = wrap(d, DATECHECK, F(SANS, 9), 880)
    cheight = 6 + len(clines) * 11 + 4
    d.rectangle([12, cy, 1012, cy + cheight], fill=(255, 243, 205),
                outline=GOLD, width=1)
    d.text((20, cy + 4), "DATE CHECK", font=F(SANS_B, 11), fill=GOLD)
    ly = cy + 4
    for ln in clines:
        d.text((118, ly), ln, font=F(SANS, 9), fill=(70, 55, 20))
        ly += 11
    # ---- footer: date rule, legend, sources ----
    fy = cy + cheight + 5
    d.line([12, fy, W - 12, fy], fill=RULE, width=1)
    d.text((16, fy + 2),
           "Every story above happened, was first reported, or is scheduled on "
           "Sunday 6 December 2026 (any time zone). Times are UTC.",
           font=F(SANS, 10), fill=MUTED)
    d.text((16, fy + 14),
           "CLAIM = as claimed, unverified  ·  REPORTED = reported Sunday 6 Dec  ·  "
           "CONFIRMED = verified  ·  SCHEDULED = happens today  ·  COUNTING = count "
           "under way  ·  DEADLINE = deadline today",
           font=F(SANS, 10), fill=MUTED)
    d.text((16, fy + 26),
           "Sources: Reuters · AP · Al Jazeera · IRNA · JMA · Gulf Times · "
           "Jerusalem Post · Calcalist · Sudan Now · BBC · Kyodo · Anadolu · "
           "Star TV · Times of India",
           font=F(SANS, 10), fill=MUTED)
    img.save("entry.png", optimize=True)
    print("saved entry.png", img.size, "footer ends", fy + 36)


if __name__ == "__main__":
    if os.environ.get("MAP_ONLY"):
        test = Image.new("RGB", (860, 300), PAPER)
        td = ImageDraw.Draw(test)
        draw_map_panel(td, (0, 0, 860, 300), (636, 28, 852, 292))
        test = test.resize((860, 300))
        test.save("/tmp/map-test.png", optimize=True)
        print("saved /tmp/map-test.png")
    else:
        main()
