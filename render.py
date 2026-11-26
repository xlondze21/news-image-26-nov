"""Render the 26 November 2026 world-news summary as a 1024x1024 PNG.

Deterministic: fixed palette, fixed fonts, fixed layout, no time, no
randomness, no network. Stdlib + Pillow only.
"""

import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
MARGIN = 36
CONTENT_W = SIZE - 2 * MARGIN

# Palette
INK = (11, 18, 32)        # page background
PANEL = (22, 35, 58)      # card background
PANEL_LINE = (52, 71, 105)
GOLD = (242, 183, 5)
WHITE = (245, 247, 250)
MUTED = (168, 179, 197)
SOFT = (203, 213, 225)
RED = (229, 72, 77)
GREEN = (63, 185, 80)
HERO_BG = (30, 46, 74)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def _font(name, size):
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


BOLD = lambda s: _font("DejaVuSans-Bold.ttf", s)      # noqa: E731
PLAIN = lambda s: _font("DejaVuSans.ttf", s)          # noqa: E731


def _wrap(draw, text, font, width):
    """Greedy word wrap to the given pixel width."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for word in words:
            trial = (cur + " " + word).strip()
            if draw.textlength(trial, font=font) <= width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def _draw_lines(draw, lines, font, x, y, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def _rule(draw, y, color=GOLD, width=3):
    draw.line([(MARGIN, y), (SIZE - MARGIN, y)], fill=color, width=width)
    return y + width


def build(target):
    """Render the image and save it as PNG to ``target``."""
    img = Image.new("RGB", (SIZE, SIZE), INK)
    draw = ImageDraw.Draw(img)

    # ---- Header ------------------------------------------------------
    y = 30
    title_font = BOLD(37)
    date_font = BOLD(19)
    draw.text((MARGIN, y), "THE WORLD IN ONE DAY", font=title_font, fill=WHITE)
    date = "THURSDAY, 26 NOVEMBER 2026"
    dw = draw.textlength(date, font=date_font)
    draw.text((SIZE - MARGIN - dw, y + 10), date, font=date_font, fill=GOLD)
    y += 56
    y = _rule(draw, y)
    y += 14

    # ---- Hero --------------------------------------------------------
    hero_top = y
    hero_h = 236
    draw.rounded_rectangle(
        [MARGIN, hero_top, SIZE - MARGIN, hero_top + hero_h],
        radius=14, fill=HERO_BG, outline=PANEL_LINE, width=2,
    )
    hx = MARGIN + 24
    hy = hero_top + 16
    kicker = BOLD(17)
    draw.text((hx, hy), "TOP STORY  ·  TRADE & MARKETS", font=kicker, fill=GOLD)
    hy += 30
    headline = "US proposes new tariffs on 14 trading partners"
    for line in _wrap(draw, headline, BOLD(40), CONTENT_W - 48):
        draw.text((hx, hy), line, font=BOLD(40), fill=WHITE)
        hy += 48
    hy += 4
    hero_body = (
        "After a probe into factory overcapacity, Washington moved against "
        "China, the EU, Japan, India and 10 others — triggering a sharp "
        "morning sell-off in AI stocks."
    )
    hy = _draw_lines(
        draw, _wrap(draw, hero_body, PLAIN(20), CONTENT_W - 48),
        PLAIN(20), hx, hy, SOFT, 27,
    )
    y = hero_top + hero_h + 16

    # ---- Markets ticker ----------------------------------------------
    label_font = BOLD(18)
    draw.text((MARGIN, y), "US MARKETS — CLOSES WED 25 NOV",
              font=label_font, fill=GOLD)
    y += 28
    strip_h = 96
    draw.rounded_rectangle(
        [MARGIN, y, SIZE - MARGIN, y + strip_h],
        radius=12, fill=PANEL, outline=PANEL_LINE, width=2,
    )
    quotes = [
        ("S&P 500", "7,182.78", "-0.25%", RED),
        ("Nasdaq", "23,585.80", "-0.62%", RED),
        ("Dow", "50,182.95", "+0.33%", GREEN),
        ("NVDA", "$149.30", "-3.91%", RED),
        ("Russell 2000", "2,704.06", "+0.71%", GREEN),
    ]
    cell_w = CONTENT_W / 5
    for i, (name, value, change, color) in enumerate(quotes):
        cx = MARGIN + i * cell_w
        if i:
            draw.line([(cx, y + 14), (cx, y + strip_h - 14)],
                      fill=PANEL_LINE, width=2)
        draw.text((cx + 18, y + 12), name, font=BOLD(18), fill=MUTED)
        draw.text((cx + 18, y + 38), value, font=BOLD(24), fill=WHITE)
        draw.text((cx + 18, y + 68), change, font=BOLD(20), fill=color)
    y += strip_h + 8
    note = "US markets closed Thu 26 Nov (Thanksgiving) — closes shown are Wed 25 Nov."
    draw.text((MARGIN, y), note, font=PLAIN(15), fill=MUTED)
    y += 30

    # ---- Four cards ---------------------------------------------------
    cards = [
        ("CAIRO TANKER FIRE",
         "A fuel tanker overturned and burst into flames on Cairo's ring "
         "road — at least 31 people killed."),
        ("HOUTHI STRIKES ON SAUDI",
         "Houthis claim attacks on Saudi ports, the Ras Tanura refinery and "
         "Riyadh's finance district; two tankers hit mines near the Strait "
         "of Hormuz."),
        ("UKRAINE HITS RUSSIAN AIRBASE",
         "Ukraine struck Savasleyka air base, damaging 5 Russian planes, "
         "and hit 2 oil refineries in Samara."),
        ("SHENZHOU-24 DOCKS AT TIANGONG",
         "China's Shenzhou-24 docks at Tiangong — Pakistani astronaut "
         "Muhammad Zeeshan Ali, the first foreign national aboard China's "
         "space station."),
    ]
    gap = 16
    card_w = (CONTENT_W - gap) / 2
    card_h = 158
    for row in range(2):
        for col in range(2):
            idx = row * 2 + col
            title, body = cards[idx]
            x0 = MARGIN + col * (card_w + gap)
            y0 = y + row * (card_h + gap)
            draw.rounded_rectangle(
                [x0, y0, x0 + card_w, y0 + card_h],
                radius=12, fill=PANEL, outline=PANEL_LINE, width=2,
            )
            draw.line([(x0, y0), (x0, y0 + card_h)], fill=GOLD, width=5)
            tx = x0 + 20
            ty = y0 + 14
            draw.text((tx, ty), title, font=BOLD(19), fill=GOLD)
            ty += 30
            _draw_lines(
                draw, _wrap(draw, body, PLAIN(18), card_w - 40),
                PLAIN(18), tx, ty, SOFT, 24,
            )
    y += 2 * card_h + gap + 16

    # ---- Also-today strip ---------------------------------------------
    draw.text((MARGIN, y), "ALSO TODAY", font=BOLD(18), fill=GOLD)
    y += 28
    strip_items = [
        "COP31 collapsed — NO deal",
        "Gaza strikes continue",
        "Nearly 2,000 migrants reach the Canary Islands in a single day",
        "Miss Universe 2026",
    ]
    strip_text = "  ·  ".join(strip_items)
    y = _draw_lines(
        draw, _wrap(draw, strip_text, PLAIN(19), CONTENT_W),
        PLAIN(19), MARGIN, y, SOFT, 26,
    )
    y += 10
    y = _rule(draw, y, color=PANEL_LINE, width=2)
    y += 12

    # ---- Footer --------------------------------------------------------
    foot = "THURSDAY 26 NOVEMBER 2026  ·  Sources: Reuters, AP, Investopedia"
    draw.text((MARGIN, y), foot, font=BOLD(16), fill=MUTED)

    img.save(target, format="PNG")
    return target
