#!/usr/bin/env python3
"""Generate assets/print.png and assets/demo.gif with PIL.

Mirrors the real dark premium UI of this agent (accent #60a5fa, motif
arc). Deterministic: fixed fictional demo values, no randomness.
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
CFG = json.loads("""{"n": 1810, "name_en": "Flight Layover Planner", "motif": "arc", "palette": "#60a5fa", "bg": "#081120", "panel_rgb": [16, 34, 60], "line_rgb": [39, 74, 117], "text_rgb": [239, 246, 255], "muted_rgb": [174, 198, 228], "asset_subtitle": "Layover time, terminal changes and connection risk", "asset_stats": [["5", "Connections"], ["1", "Risky"], ["0", "Tight"], ["1h 39m", "Average buffer"]], "asset_cards": [["C1 · Lisbon LIS 08:10 → 10:40", "+70m buffer", "Layover 2h 30m · needed 1h 20m · international", 0.54, "acc"], ["C2 · Madrid MAD 12:05 → 13:00", "-10m buffer", "Layover 55m · needed 1h 05m · terminal change", 0.21, "red"], ["C3 · Frankfurt FRA 15:20 → 18:50", "+100m buffer", "Layover 3h 30m · separate ticket + bag recheck", 0.67, "green"], ["C5 · Paris CDG 23:40 → 06:20", "+300m buffer", "Overnight layover 6h 40m · terminal + immigration", 1.0, "green"]]}""")

def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

ACC = rgb(CFG["palette"])
BG = rgb(CFG["bg"])
PANEL = tuple(CFG["panel_rgb"])
LINE = tuple(CFG["line_rgb"])
TEXT = tuple(CFG["text_rgb"])
MUTED = tuple(CFG["muted_rgb"])
RED = (248, 113, 113)
YELLOW = (250, 204, 21)
GREEN = (74, 222, 128)

def font(size, bold=False):
    name = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
            else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    if Path(name).exists():
        return ImageFont.truetype(name, size)
    return ImageFont.load_default()

def rr(d, box, r, **kw):
    d.rounded_rectangle(box, radius=r, **kw)

def header(d, w):
    rr(d, [44, 36, 116, 108], 18, fill=BG, outline=ACC, width=3)
    cx, cy = 80, 72
    m = CFG["motif"]
    if m == "markers":
        d.rectangle([cx - 7, cy - 30, cx + 7, cy + 30], fill=(31, 41, 55))
        for y in range(cy - 26, cy + 28, 14):
            d.line([cx, y, cx, y + 7], fill=(249, 250, 251), width=3)
        rr(d, [cx - 26, cy - 12, cx + 26, cy + 12], 7, fill=ACC)
        d.text((cx, cy), "km", font=font(15, True), fill=BG, anchor="mm")
    elif m == "arc":
        d.arc([cx - 30, cy - 28, cx + 30, cy + 32], 180, 360, fill=ACC, width=6)
        d.ellipse([cx - 37, cy + 1, cx - 23, cy + 15], fill=ACC)
        d.ellipse([cx + 23, cy + 1, cx + 37, cy + 15], fill=(249, 250, 251))
        d.ellipse([cx - 6, cy - 34, cx + 6, cy - 22], fill=BG, outline=ACC, width=3)
    elif m == "lanes":
        for i in range(3):
            y = cy - 26 + i * 20
            rr(d, [cx - 30, y, cx + 30, y + 13], 6, fill=ACC if i == 0 else (31, 41, 55))
            for x in range(cx - 24, cx + 24, 12):
                d.line([x, y + 6, x + 6, y + 6], fill=(249, 250, 251), width=2)
    else:
        rr(d, [cx - 28, cy - 16, cx + 28, cy + 30], 10, outline=ACC, width=5)
        d.arc([cx - 14, cy - 34, cx + 14, cy - 8], 180, 360, fill=ACC, width=5)
        d.line([cx, cy - 16, cx, cy + 30], fill=ACC, width=3)
        d.line([cx - 28, cy + 7, cx + 28, cy + 7], fill=ACC, width=3)
        rr(d, [cx - 21, cy - 9, cx - 6, cy + 1], 4, fill=ACC)
    d.text((134, 40), "ARA %d \u00b7 %s" % (CFG["n"], CFG["name_en"]), font=font(38, True), fill=TEXT)
    d.text((136, 90), CFG["asset_subtitle"], font=font(18), fill=MUTED)
    x = w - 262
    rr(d, [x, 42, x + 206, 88], 23, fill=PANEL, outline=LINE, width=2)
    for i, lab in enumerate(["EN", "PT", "ES"]):
        bx = x + 8 + i * 66
        if i == 0:
            rr(d, [bx, 50, bx + 58, 80], 15, fill=ACC)
        d.text((bx + 29, 65), lab, font=font(17, True), fill=BG if i == 0 else MUTED, anchor="mm")

def stats_row(d, w, reveal=1.0):
    stats = CFG["asset_stats"]
    gap, x0, y0 = 16, 44, 140
    cw = (w - 88 - gap * (len(stats) - 1)) // len(stats)
    for i, (v, k) in enumerate(stats):
        if reveal * len(stats) <= i:
            continue
        x = x0 + i * (cw + gap)
        rr(d, [x, y0, x + cw, y0 + 104], 20, fill=PANEL, outline=LINE, width=2)
        d.text((x + 20, y0 + 16), v, font=font(36, True), fill=ACC)
        d.text((x + 20, y0 + 66), k, font=font(16), fill=MUTED)

def cards(d, w, h, reveal=1.0):
    items = CFG["asset_cards"]
    m = CFG["motif"]
    x0, y0, x1 = 44, 286, w - 44
    if m == "markers":
        d.rectangle([x0 + 52, y0, x0 + 76, h - 56], fill=(31, 41, 55))
        for y in range(y0 + 8, h - 70, 34):
            d.line([x0 + 64, y, x0 + 64, y + 17], fill=(249, 250, 251), width=4)
    n = len(items)
    ch = min(96, (h - 56 - y0 - (n - 1) * 14) // max(n, 1))
    for i, (label, value, sub, frac, tone) in enumerate(items):
        if reveal * n <= i:
            continue
        y = y0 + i * (ch + 14)
        col = {"acc": ACC, "red": RED, "yellow": YELLOW, "green": GREEN}[tone]
        if m == "markers":
            rr(d, [x0 + 8, y + 12, x0 + 120, y + 62], 12, fill=col)
            d.text((x0 + 64, y + 37), value, font=font(19, True), fill=BG, anchor="mm")
            bx = x0 + 150
        elif m == "suitcase":
            bx = x0
        else:
            bx = x0
        if m == "suitcase":
            cols = 3
            cw = (x1 - x0 - (cols - 1) * 14) // cols
            cx = x0 + (i % cols) * (cw + 14)
            cy = y0 + (i // cols) * 150
            rr(d, [cx, cy, cx + cw, cy + 136], 20, fill=PANEL, outline=col, width=3)
            d.text((cx + 18, cy + 14), label, font=font(19, True), fill=TEXT)
            d.text((cx + 18, cy + 46), value, font=font(30, True), fill=col)
            d.text((cx + 18, cy + 92), sub, font=font(15), fill=MUTED)
            continue
        rr(d, [bx, y, x1, y + ch], 18, fill=PANEL, outline=LINE, width=2)
        if m == "arc":
            d.arc([bx + 22, y + 14, bx + 118, y + ch + 34], 180, 360, fill=col, width=6)
            d.ellipse([bx + 16, y + ch // 2 - 4, bx + 28, y + ch // 2 + 8], fill=col)
            d.ellipse([bx + 112, y + ch // 2 - 4, bx + 124, y + ch // 2 + 8], fill=(249, 250, 251))
            tx = bx + 150
        elif m == "lanes":
            for xx in range(bx + 24, x1 - 30, 34):
                d.line([xx, y + ch - 18, xx + 17, y + ch - 18], fill=MUTED, width=3)
            px = bx + 24 + int(frac * (x1 - bx - 190))
            rr(d, [px, y + 12, px + 118, y + 44], 16, fill=col)
            d.text((px + 59, y + 28), value, font=font(17, True), fill=BG, anchor="mm")
            tx = bx + 24
        else:
            tx = bx + 22
        d.text((tx, y + 12), label, font=font(20, True), fill=TEXT)
        if m != "lanes":
            d.text((x1 - 22, y + 10), value, font=font(26, True), fill=col, anchor="ra")
        d.text((tx, y + 44), sub, font=font(16), fill=MUTED)
        bw = x1 - tx - 22
        rr(d, [tx, y + ch - 24, tx + bw, y + ch - 14], 5, fill=(255, 255, 255, 26))
        rr(d, [tx, y + ch - 24, tx + int(bw * max(0.0, min(1.0, frac))), y + ch - 14], 5, fill=col)

def draw_frame(w=1280, h=800, reveal=1.0):
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([w - 540, -280, w + 180, 320], fill=ACC + (36,))
    d.ellipse([-280, 320, 340, 780], fill=ACC + (26,))
    header(d, w)
    stats_row(d, w, reveal)
    cards(d, w, h, reveal)
    return img

def main():
    ASSETS.mkdir(exist_ok=True)
    draw_frame().save(ASSETS / "print.png")
    frames = []
    for i in range(14):
        f = draw_frame(960, 600, reveal=(i + 1) / 14)
        d = ImageDraw.Draw(f)
        d.rectangle([0, 592, int(960 * (i + 1) / 14), 600], fill=ACC)
        frames.append(f)
    frames += [frames[-1]] * 4
    frames[0].save(ASSETS / "demo.gif", save_all=True, append_images=frames[1:],
                   duration=140, loop=0)
    print("wrote", ASSETS / "print.png", "and", ASSETS / "demo.gif")

if __name__ == "__main__":
    main()
