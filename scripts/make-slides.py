#!/usr/bin/env python3
"""Render static video frames (1920x1080 PNG) for docs/DEMO.md scenes 1 and 6.
No third-party logos; DejaVu fonts only. Usage: python3 scripts/make-slides.py"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "video", "slides")
FD = "/usr/share/fonts/truetype/dejavu/"
BG, INK, MUTED, ACCENT, CARD, LINE = "#0B1F3A", "#FFFFFF", "#A9B8CF", "#4C9AFF", "#13305A", "#5E7AA3"

def font(size, bold=False):
    return ImageFont.truetype(FD + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), size)

def canvas():
    im = Image.new("RGB", (W, H), BG)
    return im, ImageDraw.Draw(im)

def center(d, y, text, f, fill=INK):
    w = d.textbbox((0, 0), text, font=f)[2]
    d.text(((W - w) // 2, y), text, font=f, fill=fill)

def box(d, x, y, w, h, title, sub="", fill=CARD, outline=ACCENT):
    d.rounded_rectangle((x, y, x + w, y + h), 18, fill=fill, outline=outline, width=3)
    tf, sf = font(30, True), font(21)
    tw = d.textbbox((0, 0), title, font=tf)[2]
    ty = y + (h // 2 - (30 if sub else 18))
    d.text((x + (w - tw) // 2, ty), title, font=tf, fill=INK)
    if sub:
        sw = d.textbbox((0, 0), sub, font=sf)[2]
        d.text((x + (w - sw) // 2, ty + 42), sub, font=sf, fill=MUTED)

def arrow(d, x1, y1, x2, y2, color=LINE):
    d.line((x1, y1, x2, y2), fill=color, width=5)
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    for s in (-0.45, 0.45):
        d.line((x2, y2, x2 - 22 * math.cos(a + s), y2 - 22 * math.sin(a + s)), fill=color, width=5)

def title_card(name, sub):
    im, d = canvas()
    center(d, 400, "Precedent", font(130, True))
    center(d, 570, sub, font(52), MUTED)
    d.rectangle((W // 2 - 120, 680, W // 2 + 120, 686), fill=ACCENT)
    im.save(os.path.join(OUT, name))

def thread():
    im, d = canvas()
    msgs = [("Dev", "Can we add Redis for search?"),
            ("Lead", "Didn't we decide no new datastores?"),
            ("Dev", "Did we? Who decided?")]
    y = 280
    for i, (who, text) in enumerate(msgs):
        x = 360 if i % 2 == 0 else 760
        d.rounded_rectangle((x, y, x + 860, y + 130), 26, fill=CARD, outline=LINE, width=2)
        d.text((x + 36, y + 18), who, font=font(26, True), fill=ACCENT)
        d.text((x + 36, y + 60), text, font=font(40), fill=INK)
        y += 180
    im.save(os.path.join(OUT, "scene1-thread.png"))

def architecture():
    im, d = canvas()
    center(d, 50, "Precedent architecture: one Forge app on Jira + Confluence", font(46, True))
    box(d, 80, 300, 380, 150, "Confluence", "Decision record macro")
    box(d, 80, 520, 380, 150, "Triggers", "page + issue events")
    box(d, 600, 390, 400, 190, "Forge Custom", "Entity Store (decisions)", fill="#1B3F73")
    box(d, 1110, 390, 300, 190, "Services", "match · record · supersede")
    outs = [("Jira issue panel", 190), ("Decision log page", 380), ("Rovo agent + skill", 570), ("Forge MCP server", 760)]
    for t, y in outs:
        box(d, 1520, y, 340, 130, t)
        arrow(d, 1410, 485, 1515, y + 65)
    arrow(d, 460, 375, 595, 455); arrow(d, 460, 595, 595, 520)
    arrow(d, 1000, 485, 1105, 485)
    box(d, 600, 720, 400, 130, "Teamwork Graph", "read side (context)", fill=BG, outline=LINE)
    arrow(d, 800, 720, 800, 585)
    d.rounded_rectangle((80, 930, 520, 1010), 40, fill="#00875A")
    bf = font(36, True); t = "Runs on Atlassian"
    tw = d.textbbox((0, 0), t, font=bf)[2]
    d.text((80 + (440 - tw) // 2, 948), t, font=bf, fill=INK)
    d.text((580, 950), "No external AI services. No data leaves Atlassian.", font=font(32), fill=MUTED)
    im.save(os.path.join(OUT, "scene6-architecture.png"))

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    title_card("scene1-title.png", "decision memory for Jira")
    thread()
    architecture()
    title_card("scene6-end.png", "decision memory for Jira")
    print("\n".join(sorted(os.listdir(OUT))))
