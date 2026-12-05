#!/usr/bin/env python3
"""Render the front page of THE WORLD TODAY for Saturday 5 December 2026.

One 1024x1024 newspaper page drawn with Pillow: masthead, a lead story on
the US F-16 lost near the Strait of Hormuz, and four more of the day's
world stories, each with a small flat illustration drawn from shapes.
No network, no external assets, fully deterministic.
"""
import math
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 232)
INK = (18, 18, 18)
RED = (164, 20, 28)
NAVY = (24, 54, 88)
TEAL = (38, 104, 118)
SEA = (52, 118, 134)
SKY = (208, 224, 230)
DUSK = (232, 196, 128)
GREY = (96, 94, 88)
FAINT = (206, 201, 188)
GOLD = (198, 148, 52)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(f"{FONT_DIR}/{name}", size)


def serif_b(s):
    return font("DejaVuSerif-Bold.ttf", s)


def serif(s):
    return font("DejaVuSerif.ttf", s)


def sans_b(s):
    return font("DejaVuSans-Bold.ttf", s)


def sans(s):
    return font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, width):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def para(draw, x, y, text, fnt, width, fill=INK, leading=None):
    step = leading or int(fnt.size * 1.32)
    for ln in wrap(draw, text, fnt, width):
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += step
    return y


def rule(draw, x0, y, x1, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def kicker(draw, x, y, text, fill=RED):
    draw.text((x, y), text, font=sans_b(17), fill=fill)
    return y + 24


# ------------------------------------------------------------- lead art
def draw_f16(draw, x, y, w, h):
    """Dusk sky over the Gulf: a falling jet, a parachute, a rescue boat."""
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    draw.rectangle([x, y, x + w, y + 34], fill=(236, 214, 160))
    draw.ellipse([x + w - 96, y + 8, x + w - 52, y + 52], fill=(240, 188, 96))
    # far shore
    draw.polygon([(x, y + 46), (x + 170, y + 36), (x + 380, y + 46),
                  (x + 560, y + 38), (x + w, y + 46), (x + w, y + 54),
                  (x, y + 54)], fill=(148, 164, 150))
    # sea
    draw.rectangle([x, y + 54, x + w, y + h], fill=SEA)
    for yy in range(y + 64, y + h - 6, 18):
        draw.line([(x + 12, yy), (x + w - 12, yy)], fill=(116, 172, 184), width=2)
    # jet diving, nose down left
    jx, jy = x + 110, y + 62
    draw.polygon([(jx, jy), (jx + 130, jy + 30), (jx + 114, jy + 38),
                  (jx + 18, jy + 22)], fill=(40, 46, 54))
    draw.polygon([(jx + 54, jy + 4), (jx + 84, jy + 18), (jx + 60, jy + 26)],
                 fill=(40, 46, 54))
    draw.polygon([(jx + 94, jy + 34), (jx + 130, jy + 30), (jx + 120, jy + 44),
                  (jx + 98, jy + 42)], fill=(40, 46, 54))
    draw.line([(jx + 130, jy + 30), (jx + 152, jy + 36)], fill=(40, 46, 54), width=4)
    # smoke trail
    for i in range(5):
        r = 5 + i * 2
        draw.ellipse([jx + 160 + i * 22 - r, jy + 38 + i * 4 - r,
                      jx + 160 + i * 22 + r, jy + 38 + i * 4 + r],
                     fill=(228, 226, 220))
    # parachute and pilot, right
    px, py = x + w - 190, y + 66
    draw.pieslice([px - 46, py - 32, px + 46, py + 32], 180, 360, fill=RED)
    draw.line([(px - 46, py), (px - 5, py + 38)], fill=INK, width=3)
    draw.line([(px + 46, py), (px + 5, py + 38)], fill=INK, width=3)
    draw.line([(px, py - 30), (px, py + 38)], fill=INK, width=3)
    draw.ellipse([px - 6, py + 38, px + 6, py + 50], fill=INK)
    draw.rectangle([px - 5, py + 50, px + 5, py + 66], fill=INK)
    # rescue drone boat
    bx, by = x + w - 300, y + h - 34
    draw.polygon([(bx, by), (bx + 130, by), (bx + 116, by + 20),
                  (bx + 12, by + 20)], fill=(244, 244, 240))
    draw.rectangle([bx + 40, by - 16, bx + 80, by - 2], fill=(244, 244, 240))
    draw.line([(bx + 60, by - 28), (bx + 60, by - 16)], fill=INK, width=4)
    draw.polygon([(bx + 60, by - 28), (bx + 78, by - 23), (bx + 60, by - 18)],
                 fill=RED)
    for i in range(2):
        draw.arc([bx - 24 - i * 10, by + 14 - i * 5, bx + 154 + i * 10,
                  by + 34 + i * 5], 0, 180, fill=(240, 244, 244), width=3)
    draw.text((x + 8, y + h - 18),
              "The pilot came down by parachute; a drone boat picked him up.",
              font=sans(14), fill=(238, 242, 242))


# ------------------------------------------------------------- small art
def draw_talks(draw, x, y, w, h):
    """Three banners over a table: Abu Dhabi talks, envoys move on."""
    draw.rectangle([x, y, x + w, y + h], fill=(232, 226, 208))
    # banners: US, Ukraine, Russia (abstract stripes)
    bw, bh = 62, 52
    bx = x + 22
    # US: stripes + blue corner
    for i in range(4):
        draw.rectangle([bx, y + 10 + i * 13, bx + bw, y + 10 + (i + 1) * 13],
                       fill=(255, 255, 255) if i % 2 == 0 else (178, 34, 52))
    draw.rectangle([bx, y + 10, bx + 30, y + 10 + 26], fill=NAVY)
    bx += 92
    # Ukraine: blue over yellow
    draw.rectangle([bx, y + 10, bx + bw, y + 10 + 26], fill=(0, 91, 172))
    draw.rectangle([bx, y + 10 + 26, bx + bw, y + 10 + 52], fill=(255, 213, 0))
    bx += 92
    # Russia: white, blue, red
    for i, c in enumerate([(255, 255, 255), (0, 57, 166), (213, 0, 50)]):
        draw.rectangle([bx, y + 10 + i * 17, bx + bw, y + 10 + (i + 1) * 17],
                       fill=c)
    # table
    draw.rectangle([x + 10, y + h - 26, x + w - 10, y + h - 14], fill=(122, 84, 52))
    draw.rectangle([x + 26, y + h - 14, x + 40, y + h - 4], fill=(96, 64, 40))
    draw.rectangle([x + w - 40, y + h - 14, x + w - 26, y + h - 4], fill=(96, 64, 40))
    draw.ellipse([x + w // 2 - 40, y + h - 40, x + w // 2 + 40, y + h - 26],
                 fill=(250, 250, 246))


def draw_court(draw, x, y, w, h):
    """Courthouse columns and a gavel."""
    draw.rectangle([x, y, x + w, y + h], fill=(226, 220, 204))
    # pediment
    draw.polygon([(x + 20, y + 34), (x + w // 2, y + 8), (x + w - 20, y + 34)],
                 fill=(190, 182, 164))
    for i in range(4):
        cx = x + 44 + i * 68
        draw.rectangle([cx, y + 40, cx + 26, y + h - 30], fill=(244, 240, 228))
        draw.rectangle([cx - 6, y + 36, cx + 32, y + 44], fill=(190, 182, 164))
        draw.rectangle([cx - 6, y + h - 36, cx + 32, y + h - 28], fill=(190, 182, 164))
    draw.rectangle([x + 14, y + h - 28, x + w - 14, y + h - 16], fill=(150, 142, 122))
    # gavel, bottom right
    gx, gy = x + w - 78, y + h - 34
    draw.line([(gx, gy + 18), (gx + 40, gy - 4)], fill=(96, 64, 40), width=6)
    draw.rectangle([gx + 6, gy - 10, gx + 34, gy + 2], fill=(122, 84, 52))
    draw.ellipse([gx + 4, gy + 16, gx + 38, gy + 24], fill=(122, 84, 52))


def draw_papua(draw, x, y, w, h):
    """Island hills under smoke columns."""
    draw.rectangle([x, y, x + w, y + h], fill=(222, 210, 188))
    draw.ellipse([x + w - 64, y + 10, x + w - 24, y + 50], fill=(240, 200, 110))
    # hills
    draw.polygon([(x, y + h - 26), (x + 90, y + 78), (x + 190, y + h - 26)],
                 fill=(74, 110, 74))
    draw.polygon([(x + 130, y + h - 26), (x + 220, y + 66), (x + w, y + h - 26)],
                 fill=(52, 88, 60))
    draw.rectangle([x, y + h - 26, x + w, y + h], fill=(46, 78, 52))
    # smoke columns
    for sx in (x + 70, x + 200):
        for i in range(4):
            r = 10 + i * 3
            draw.ellipse([sx - r, y + 26 + i * 14 - r, sx + r,
                          y + 26 + i * 14 + r], fill=(120, 116, 110))
    # small houses
    for hx in (x + 30, x + 120, x + 230):
        draw.rectangle([hx, y + h - 52, hx + 34, y + h - 26], fill=(164, 20, 28))
        draw.polygon([(hx - 4, y + h - 52), (hx + 17, y + h - 66),
                      (hx + 38, y + h - 52)], fill=(40, 40, 40))


def draw_ai(draw, x, y, w, h):
    """A crown above a chip: AI safety principles from a king and tech chiefs."""
    draw.rectangle([x, y, x + w, y + h], fill=(214, 226, 232))
    # crown
    cx, cy = x + w // 2, y + 12
    draw.polygon([(cx - 72, cy + 30), (cx - 72, cy - 4), (cx - 36, cy + 14),
                  (cx, cy - 16), (cx + 36, cy + 14), (cx + 72, cy - 4),
                  (cx + 72, cy + 30)], fill=GOLD)
    draw.rectangle([cx - 72, cy + 30, cx + 72, cy + 40], fill=(176, 126, 38))
    for dx in (-48, 0, 48):
        draw.ellipse([cx + dx - 6, cy + 6, cx + dx + 6, cy + 18], fill=RED)
    # chip
    chx, chy = x + w // 2 - 44, y + h - 44
    draw.rectangle([chx, chy, chx + 88, chy + 34], fill=NAVY)
    draw.rectangle([chx + 20, chy + 8, chx + 68, chy + 26], fill=(120, 180, 200))
    for i in range(4):
        draw.line([(chx + 10 + i * 22, chy), (chx + 10 + i * 22, chy - 8)],
                  fill=INK, width=3)
        draw.line([(chx + 10 + i * 22, chy + 34), (chx + 10 + i * 22, chy + 42)],
                  fill=INK, width=3)


# ------------------------------------------------------------- the page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 44  # margin
    inner = W - 2 * M

    # masthead
    d.text((M, 20), "THE WORLD TODAY", font=serif_b(64), fill=INK)
    rule(d, M, 100, W - M, width=4)
    rule(d, M, 108, W - M, width=1)
    d.text((M, 116), "SATURDAY 5 DECEMBER 2026", font=sans_b(22), fill=RED)
    d.text((W - M - d.textlength("ONE DAY · FIVE STORIES", font=sans_b(19)),
            120), "ONE DAY · FIVE STORIES", font=sans_b(19), fill=GREY)
    rule(d, M, 150, W - M, width=1)

    # ---- lead story
    y = 162
    kicker(d, M, y, "MIDDLE EAST · LEAD")
    y += 28
    y = para(d, M, y, "US fighter jet down near the Strait of Hormuz; pilot rescued",
             serif_b(42), inner, leading=48)
    y += 4
    y = para(d, M, y,
             "An American F-16 went down in the Gulf on Friday and its pilot was "
             "picked up by a US drone boat, President Trump said, in good shape. "
             "The crash came as Washington's blockade of Iran held and Tehran "
             "vowed to break it.",
             serif(20), inner, leading=26)
    y += 8
    art_h = 150
    draw_f16(d, M, y, inner, art_h)
    y += art_h + 10
    rule(d, M, y, W - M, width=2)

    # ---- three stories in a row
    y += 10
    cols = [
        ("UKRAINE · DIPLOMACY", "Abu Dhabi talks end; envoys head to Moscow and Dublin",
         "US, Russian and Ukrainian envoys finished three-way talks in Abu Dhabi "
         "with no breakthrough. American mediators now travel to meet Putin and "
         "Zelensky.",
         draw_talks),
        ("UNITED STATES · JUSTICE", "Bolton jailed for six months over classified material",
         "Former national security adviser John Bolton was sentenced to six "
         "months in prison for unlawfully keeping classified information.",
         draw_court),
        ("ASIA-PACIFIC · UNREST", "Deadly riots sweep Papua as death toll climbs",
         "Two days of riots tied to the Papua independence movement killed "
         "dozens and displaced thousands across Indonesian cities, police said.",
         draw_papua),
    ]
    col_w = (inner - 2 * 24) // 3
    top = y
    bottom = top
    for i, (kick, head, deck, art) in enumerate(cols):
        cx = M + i * (col_w + 24)
        cy = top
        cy = kicker(d, cx, cy, kick)
        cy = para(d, cx, cy, head, serif_b(23), col_w, leading=27)
        cy += 4
        cy = para(d, cx, cy, deck, serif(16), col_w, leading=21)
        cy += 6
        art_h2 = 90
        art(d, cx, cy, col_w, art_h2)
        cy += art_h2
        bottom = max(bottom, cy)
        if i < 2:
            d.line([(cx + col_w + 12, top), (cx + col_w + 12, cy)],
                   fill=FAINT, width=1)
    y = bottom + 10
    rule(d, M, y, W - M, width=2)

    # ---- also today strip
    y += 10
    kicker(d, M, y, "ALSO TODAY")
    y += 26
    items = [
        ("AI SAFETY", "King Charles III and tech leaders set out principles on AI risks."),
        ("INDIA", "The central bank raises its key rate by half a point to 6%."),
        ("CHINA", "A fire in a traffic tunnel kills 26 people."),
    ]
    strip_w = (inner - 2 * 24) // 3
    for i, (tag, txt) in enumerate(items):
        sx = M + i * (strip_w + 24)
        d.text((sx, y), tag, font=sans_b(15), fill=RED)
        para(d, sx, y + 20, txt, serif(16), strip_w, leading=20)
    y += 62
    rule(d, M, y, W - M, width=1)
    d.text((M, y + 8), "THE WORLD TODAY · 5 DECEMBER 2026",
           font=sans_b(15), fill=GREY)
    d.text((W - M - d.textlength("Drawn from the day's reporting", font=sans(15)),
            y + 8), "Drawn from the day's reporting", font=sans(15), fill=GREY)
    assert y + 30 <= H, f"page overflow: footer ends at {y + 30}"

    out = Path(__file__).resolve().parent / "entry.png"
    img.save(out, format="PNG", optimize=True)
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
