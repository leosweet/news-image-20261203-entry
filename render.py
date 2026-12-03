#!/usr/bin/env python3
"""Render the 3 December 2026 world-news front page as entry.png.

Local-only renderer (Pillow). The entry program, main.py, only copies the
rendered image; it never draws anything. All six stories below were first
reported on 3 December 2026 (any time zone), checked against Reuters, AP,
AFP and CNN reporting on the morning of 3 December 2026 (Beijing time):

  1. Kim Jong Un heads home after his state visit to China (Yonhap / AFP,
     reported early Thursday 3 Dec).
  2. US Senate unanimously passes the second Epstein files bill, sending
     it to President Trump (AP / CNN, passed Wed 2 Dec US, reported 3 Dec).
  3. Trump clears Syria to receive US military assistance; the decision
     was published in the Federal Register on Wed 2 Dec US (Reuters, 3 Dec).
  4. Nvidia's top lawyer faces Congress a day after CEO Jensen Huang's
     11-hour grilling on chips reaching China (AFP, Wed 2 Dec US / 3 Dec).
  5. US Supreme Court justices sound divided over state bans on
     AR-15-style rifles (arguments Tue 2 Dec US, reported 3 Dec).
  6. Germany plans a 6.7 billion euro space defence package, media report
     citing confidential papers (Reuters world summary, 3 Dec).
"""
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BG = (247, 243, 234)      # newsprint cream
INK = (17, 17, 17)        # near-black
RED = (178, 34, 34)       # masthead red
NAVY = (27, 58, 88)       # story-band navy
TEAL = (14, 92, 84)
GOLD = (176, 124, 18)
GREY = (90, 86, 78)
LINE = (120, 112, 96)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap measured with the real font."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, width, fill, spacing=4):
    lines = wrap(draw, text, fnt, width)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def icon_train(d, x, y, s, colour):
    # locomotive front: body, windows, headlight, wheels, rails
    d.rounded_rectangle([x, y, x + s, y + int(s * 0.72)], radius=6, fill=colour)
    d.rectangle([x + int(s * 0.12), y + int(s * 0.12), x + int(s * 0.42), y + int(s * 0.36)], fill=BG)
    d.rectangle([x + int(s * 0.58), y + int(s * 0.12), x + int(s * 0.88), y + int(s * 0.36)], fill=BG)
    d.ellipse([x + int(s * 0.42), y + int(s * 0.44), x + int(s * 0.58), y + int(s * 0.60)], fill=(255, 215, 90))
    d.ellipse([x + int(s * 0.10), y + int(s * 0.72), x + int(s * 0.30), y + int(s * 0.92)], fill=INK)
    d.ellipse([x + int(s * 0.70), y + int(s * 0.72), x + int(s * 0.90), y + int(s * 0.92)], fill=INK)
    d.line([x - 6, y + s, x + s + 6, y + s], fill=colour, width=4)


def icon_dome(d, x, y, s, colour):
    # capitol dome: dome arc, drum, columns, base
    d.pieslice([x + int(s * 0.22), y, x + int(s * 0.78), y + int(s * 0.55)], 180, 360, fill=colour)
    d.rectangle([x + int(s * 0.48), y - 4, x + int(s * 0.52), y + 4], fill=colour)
    d.rectangle([x + int(s * 0.18), y + int(s * 0.52), x + int(s * 0.82), y + int(s * 0.60)], fill=colour)
    for i in range(4):
        cx = x + int(s * (0.22 + i * 0.19))
        d.rectangle([cx, y + int(s * 0.60), cx + int(s * 0.08), y + int(s * 0.88)], fill=colour)
    d.rectangle([x, y + int(s * 0.88), x + s, y + s], fill=colour)


def icon_shield(d, x, y, s, colour):
    # shield with a star
    d.polygon([(x + s / 2, y), (x + s, y + int(s * 0.25)), (x + s, y + int(s * 0.60)),
               (x + s / 2, y + s), (x, y + int(s * 0.60)), (x, y + int(s * 0.25))], fill=colour)
    cx, cy, r = x + s / 2, y + int(s * 0.42), int(s * 0.20)
    d.regular_polygon((cx, cy, r), 5, rotation=90, fill=(255, 215, 90))


def icon_chip(d, x, y, s, colour):
    # microchip: body, pins, inner die
    for i in range(3):
        d.line([x + int(s * (0.20 + i * 0.30)), y - 6, x + int(s * (0.20 + i * 0.30)), y + 2], fill=colour, width=4)
        d.line([x + int(s * (0.20 + i * 0.30)), y + s - 2, x + int(s * (0.20 + i * 0.30)), y + s + 6], fill=colour, width=4)
        d.line([x - 6, y + int(s * (0.20 + i * 0.30)), x + 2, y + int(s * (0.20 + i * 0.30))], fill=colour, width=4)
        d.line([x + s - 2, y + int(s * (0.20 + i * 0.30)), x + s + 6, y + int(s * (0.20 + i * 0.30))], fill=colour, width=4)
    d.rounded_rectangle([x, y, x + s, y + s], radius=8, fill=colour)
    d.rounded_rectangle([x + int(s * 0.28), y + int(s * 0.28), x + int(s * 0.72), y + int(s * 0.72)],
                        radius=4, fill=BG)


def icon_scales(d, x, y, s, colour):
    # scales of justice: beam, post, two pans
    d.line([x + s / 2, y + 4, x + s / 2, y + s - 6], fill=colour, width=5)
    d.line([x + 4, y + int(s * 0.22), x + s - 4, y + int(s * 0.22)], fill=colour, width=5)
    d.ellipse([x + s / 2 - 5, y, x + s / 2 + 5, y + 10], fill=colour)
    for cx in (x + int(s * 0.14), x + int(s * 0.86)):
        d.line([cx, y + int(s * 0.22), cx, y + int(s * 0.55)], fill=colour, width=3)
        d.pieslice([cx - int(s * 0.16), y + int(s * 0.50), cx + int(s * 0.16), y + int(s * 0.82)],
                   0, 180, fill=colour)
    d.rectangle([x + int(s * 0.30), y + s - 6, x + int(s * 0.70), y + s], fill=colour)


def icon_satellite(d, x, y, s, colour):
    # satellite: body, solar panels, dish
    d.rectangle([x + int(s * 0.10), y + int(s * 0.30), x + int(s * 0.42), y + int(s * 0.62)], fill=colour)
    d.rectangle([x + int(s * 0.58), y + int(s * 0.30), x + int(s * 0.90), y + int(s * 0.62)], fill=colour)
    d.rectangle([x + int(s * 0.38), y + int(s * 0.22), x + int(s * 0.62), y + int(s * 0.78)], fill=colour)
    d.line([x + int(s * 0.50), y + int(s * 0.78), x + int(s * 0.72), y + s], fill=colour, width=4)
    d.ellipse([x + int(s * 0.62), y + int(s * 0.82), x + int(s * 0.90), y + s + 8], outline=colour, width=4)


def story_card(d, box, tag, tag_colour, headline, body, icon_fn, icon_colour):
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0, x1, y1], outline=LINE, width=2, fill=(255, 255, 255))
    d.rectangle([x0, y0, x1, y0 + 4], fill=tag_colour)
    pad = 16
    ix, iy, isize = x0 + pad, y0 + 18, 46
    icon_fn(d, ix, iy, isize, icon_colour)
    tx = x0 + pad + isize + 14
    tw = x1 - pad - tx
    f_tag = font(SANS_B, 15)
    d.text((tx, y0 + 16), tag, font=f_tag, fill=tag_colour)
    y = draw_wrapped(d, tx, y0 + 40, headline, font(SERIF, 25), tw, INK, spacing=2)
    draw_wrapped(d, tx, y + 4, body, font(SANS, 17), tw, (52, 48, 42), spacing=3)


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    m = 28  # outer margin

    # ---- masthead ----
    d.text((m, 18), "THE WORLD TODAY", font=font(SERIF, 64), fill=INK)
    d.line([m, 96, W - m, 96], fill=RED, width=5)
    d.line([m, 104, W - m, 104], fill=INK, width=2)
    d.text((m, 114), "THURSDAY, 3 DECEMBER 2026", font=font(SERIF, 44), fill=RED)
    d.text((m, 168), "The day's most consequential news from around the globe, as reported this morning.",
           font=font(SANS, 19), fill=GREY)

    # ---- lead story: Kim / China ----
    lx0, ly0, lx1, ly1 = m, 202, W - m, 392
    d.rectangle([lx0, ly0, lx1, ly1], fill=NAVY)
    d.rectangle([lx0, ly0, lx1, ly1], outline=NAVY, width=2)
    icon_train(d, lx0 + 22, ly0 + 34, 92, (255, 215, 90))
    tx = lx0 + 140
    d.text((tx, ly0 + 16), "ASIA  •  DIPLOMACY", font=font(SANS_B, 17), fill=(255, 215, 90))
    y = draw_wrapped(d, tx, ly0 + 42, "KIM HEADS HOME AFTER BEIJING STATE VISIT",
                     font(SERIF, 37), lx1 - 24 - tx, (255, 255, 255), spacing=2)
    draw_wrapped(d, tx, y + 6,
                 "North Korea's Kim Jong Un leaves China after a lavish state visit and "
                 "talks with Xi Jinping, as the two sides pledge closer ties.",
                 font(SANS, 20), lx1 - 24 - tx, (226, 232, 240), spacing=3)

    # ---- 2 x 2 grid ----
    gw = (W - 2 * m - 16) // 2
    gh = 200
    gy = 404
    cards = [
        ("UNITED STATES  •  POLITICS", RED,
         "SENATE SENDS EPSTEIN FILES BILL TO TRUMP",
         "Senators pass a second transparency bill unanimously, letting victims "
         "and states sue for files still withheld.", icon_dome, RED),
        ("MIDDLE EAST  •  SYRIA", TEAL,
         "TRUMP CLEARS SYRIA FOR U.S. MILITARY AID",
         "A published decision makes Syria eligible for U.S. defence aid, a "
         "further step towards normalising ties.", icon_shield, TEAL),
        ("TECHNOLOGY  •  CHIPS", NAVY,
         "NVIDIA'S TOP LAWYER FACES CONGRESS",
         "A day after CEO Jensen Huang's 11-hour grilling on chips reaching "
         "China, lawmakers question the firm's top lawyer.", icon_chip, NAVY),
        ("UNITED STATES  •  LAW", GOLD,
         "COURT SPLIT ON ASSAULT-WEAPONS BAN",
         "Supreme Court justices sound divided as they hear a challenge to "
         "state bans on AR-15-style rifles.", icon_scales, GOLD),
    ]
    for i, (tag, tc, head, body, icon_fn, ic) in enumerate(cards):
        cx = m + (i % 2) * (gw + 16)
        cy = gy + (i // 2) * (gh + 16)
        story_card(d, (cx, cy, cx + gw, cy + gh), tag, tc, head, body, icon_fn, ic)

    # ---- bottom strip: Germany ----
    bx0, by0, bx1, by1 = m, gy + 2 * gh + 28, W - m, gy + 2 * gh + 28 + 112
    d.rectangle([bx0, by0, bx1, by1], outline=LINE, width=2, fill=(255, 255, 255))
    d.rectangle([bx0, by0, bx1, by0 + 4], fill=NAVY)
    icon_satellite(d, bx0 + 18, by0 + 26, 62, NAVY)
    tx = bx0 + 100
    d.text((tx, by0 + 14), "EUROPE  •  DEFENCE", font=font(SANS_B, 15), fill=NAVY)
    y = draw_wrapped(d, tx, by0 + 38, "GERMANY PLANS €6.7BN SPACE DEFENCE PACKAGE",
                     font(SERIF, 26), bx1 - 20 - tx, INK, spacing=2)
    draw_wrapped(d, tx, y + 4,
                 "Berlin moves to boost its armed forces in space, media report, citing confidential papers.",
                 font(SANS, 17), bx1 - 20 - tx, (52, 48, 42), spacing=3)

    # ---- footer ----
    fy = by1 + 14
    d.line([m, fy, W - m, fy], fill=LINE, width=2)
    d.text((m, fy + 10), "All six stories happened or were first reported on 3 December 2026.",
           font=font(SANS_B, 16), fill=INK)
    d.text((m, fy + 34), "Sources: Reuters, AP, AFP, CNN  •  The World Today, 3 December 2026",
           font=font(SANS, 15), fill=GREY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG", optimize=True)
    print(f"wrote {out} {img.size[0]}x{img.size[1]} {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
