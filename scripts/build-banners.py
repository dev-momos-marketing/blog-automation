"""Builds a 2400x1254 banner for each alternatives post, in the style of the Momos blog banners:
cream background, hand-drawn red, pink and black arrows, a review bubble, a chat bubble, gears,
the competitor's name in a black pill and an icon for the post's industry.

Writes posts/images/banners/<slug>.html; scripts/render-banners.js turns them into PNGs.
Usage: python3 scripts/build-banners.py
"""
import glob
import html
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "posts", "images", "banners")

RED, PINK, INK, CREAM, BLUSH = "#D73E33", "#F57F80", "#15181E", "#FBF7F3", "#FFE7E6"

ICONS = {  # simple line icons, drawn in a 120x120 box
    "retail": '<path d="M28 44h64l-6 58H34z" /><path d="M44 44c0-16 6-24 16-24s16 8 16 24" />',
    "hotel": '<path d="M18 92V36" /><path d="M18 74h84v18" /><path d="M18 60h30a14 14 0 0 1 14 14" /><path d="M62 60h26a14 14 0 0 1 14 14" /><circle cx="36" cy="50" r="8" />',
    "health": '<path d="M48 22h24v26h26v24H72v26H48V72H22V48h26z" />',
    "dental": '<path d="M36 24c-14 0-20 12-18 26 2 12 8 18 10 30 2 14 4 22 12 22 8 0 6-20 20-20s12 20 20 20c8 0 10-8 12-22 2-12 8-18 10-30 2-14-4-26-18-26-10 0-14 6-24 6s-14-6-24-6z" />',
    "auto": '<path d="M16 76V62l12-24h64l12 24v14z" /><path d="M28 38l-4 24h72l-4-24" /><circle cx="36" cy="82" r="10" /><circle cx="84" cy="82" r="10" />',
    "franchise": '<path d="M18 50l8-26h68l8 26z" /><path d="M24 50v48h72V50" /><path d="M50 98V72h20v26" /><path d="M18 50c0 8 6 12 13 12s13-4 13-12c0 8 6 12 13 12s13-4 13-12c0 8 6 12 13 12s13-4 13-12" />',
    "home": '<path d="M18 58L60 22l42 36" /><path d="M30 50v48h60V50" /><path d="M52 98V74h16v24" />',
    "local": '<path d="M60 104s34-34 34-58a34 34 0 0 0-68 0c0 24 34 58 34 58z" /><circle cx="60" cy="46" r="12" />',
}


def vertical(slug, title):
    t = (slug + " " + title).lower()
    for key, words in (("dental", ["dental"]), ("health", ["healthcare", "medical", "swell", "repugen"]),
                       ("hotel", ["hotel", "trustyou", "reviewpro", "revinate"]), ("auto", ["auto", "dealer"]),
                       ("retail", ["retail", "yotpo", "bazaarvoice", "trustpilot"]), ("franchise", ["franchise"]),
                       ("home", ["home services", "local services", "nicejob", "broadly"])):
        if any(w in t for w in words):
            return key
    return "local"


def stars(x, y, size, gap, color):
    pts = []
    for k in range(5):
        cx = x + k * (size + gap) + size / 2
        cy = y + size / 2
        p = []
        for j in range(10):
            import math
            r = size / 2 if j % 2 == 0 else size / 4.6
            a = -math.pi / 2 + j * math.pi / 5
            p.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
        pts.append(f'<polygon points="{" ".join(p)}" fill="{color}" stroke="{color}" stroke-width="6" stroke-linejoin="round"/>')
    return "".join(pts)


def gear(cx, cy, r, fill, stroke):
    import math
    teeth, pts = 8, []
    for i in range(teeth * 4):
        a = i * math.pi * 2 / (teeth * 4)
        rr = r if (i % 4) in (0, 1) else r * 0.78
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    hole = f'<circle cx="{cx}" cy="{cy}" r="{r * 0.36:.1f}" fill="{CREAM if fill != "none" else "none"}" stroke="{stroke}" stroke-width="{0 if fill != "none" else 9}"/>'
    return f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{0 if fill != "none" else 9}" stroke-linejoin="round"/>{hole}'


def page(name, kind):
    icon = ICONS[kind]
    svg = f"""<svg viewBox="0 0 2400 1254" width="2400" height="1254" xmlns="http://www.w3.org/2000/svg">
<defs><filter id="rough"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="3"/><feDisplacementMap in="SourceGraphic" scale="5"/></filter>
<marker id="ah-ink" viewBox="0 0 20 20" refX="10" refY="10" markerWidth="4" markerHeight="4" orient="auto"><path d="M2 2L12 10L2 18" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></marker>
<marker id="ah-red" viewBox="0 0 20 20" refX="10" refY="10" markerWidth="4" markerHeight="4" orient="auto"><path d="M2 2L12 10L2 18" fill="none" stroke="{RED}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></marker>
<marker id="ah-pink" viewBox="0 0 20 20" refX="10" refY="10" markerWidth="4" markerHeight="4" orient="auto"><path d="M2 2L12 10L2 18" fill="none" stroke="{PINK}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>
<rect width="2400" height="1254" fill="{CREAM}"/>
<g filter="url(#rough)" fill="none" stroke-width="22" stroke-linecap="round" stroke-linejoin="round">
<path d="M740 1254V300q0-70-70-70H330" stroke="{PINK}" marker-end="url(#ah-pink)"/>
<path d="M930 1254V770q0-70-70-70H230" stroke="{INK}" marker-end="url(#ah-ink)"/>
<path d="M1070 1254v-140q0-70 70-70h900" stroke="{RED}" marker-end="url(#ah-red)"/>
<path d="M1230 1254V990q0-70 70-70h220q70 0 70-70V640q0-70 70-70h500" stroke="{INK}" marker-end="url(#ah-ink)"/>
</g>
<g filter="url(#rough)">{gear(585, 380, 82, "none", INK)}{gear(345, 925, 84, RED, RED)}</g>
<g filter="url(#rough)"><rect x="1335" y="235" width="540" height="140" rx="34" fill="none" stroke="{INK}" stroke-width="12"/>
<path d="M1400 372l26 52 30-52" fill="{CREAM}" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>{stars(1385, 272, 64, 34, RED)}</g>
<g filter="url(#rough)"><rect x="1690" y="715" width="310" height="160" rx="30" fill="{INK}"/><path d="M1880 870l10 60 50-60z" fill="{INK}"/>
<circle cx="1770" cy="795" r="15" fill="#fff"/><circle cx="1845" cy="795" r="15" fill="#fff"/><circle cx="1920" cy="795" r="15" fill="#fff"/></g>
<g transform="translate(2070 150)"><rect x="-20" y="-20" width="200" height="200" rx="34" fill="{BLUSH}"/>
<g transform="translate(20 20)" fill="none" stroke="{RED}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round">{icon}</g></g>
</svg>"""
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@600;700&display=swap" rel="stylesheet">
<style>html,body{{margin:0;width:2400px;height:1254px;overflow:hidden;background:{CREAM}}}
.wrap{{position:relative;width:2400px;height:1254px}} svg{{position:absolute;inset:0}}
.pill{{position:absolute;left:1180px;top:620px;transform:translate(-50%,-50%);background:{INK};color:#fff;font:700 104px/1 Poppins,sans-serif;letter-spacing:-2px;
padding:70px 92px;border-radius:200px;white-space:nowrap;box-shadow:0 30px 60px -30px rgba(21,24,30,.45)}}</style></head>
<body><div class="wrap">{svg}<div class="pill">{html.escape(name)}</div></div></body></html>"""


def main():
    os.makedirs(OUT, exist_ok=True)
    for path in sorted(glob.glob(os.path.join(ROOT, "posts", "*-alternatives*.md"))):
        slug = os.path.basename(path)[:-3]
        title = re.search(r"^title:\s*(.+)$", open(path).read(), re.M).group(1)
        name = re.match(r"\d+ Best (.+?) Alternatives", title).group(1)
        open(os.path.join(OUT, slug + ".html"), "w").write(page(name, vertical(slug, title)))
        print(slug, name, vertical(slug, title))


main()
