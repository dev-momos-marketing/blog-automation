"""Builds the Framer embeds for the alternatives posts.

For each posts/<slug>.md it writes posts/embeds/<slug>.json with:
  - embeds: the value for the Blog item's Embeds field (<template data-embed="..."> blocks)
  - tools: the tools in section order, with the homepage screenshot to show under each heading

The blocks follow the Momos blog style (Poppins, #D73E33 red, #15181E text, cream panels):
  keyTakeaways  the takeaways box at the top of the post
  compare       an interactive comparison table (CSS-only tabs, so it renders without scripts)
  agents        the Alfie and Rockie card after the Momos section
  demo          a demo banner before "How to choose"

Usage: python3 scripts/build-embeds.py
"""
import glob
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = "https://raw.githubusercontent.com/dev-momos-marketing/blog-automation/main/posts/images/homepages/"

# Tool name (as in the "## N. Tool" heading) -> screenshot file. None = no usable screenshot.
SHOTS = {
    "Birdeye": "birdeye", "Yext": "yext", "Reputation": "reputation",
    "Alchemer Reputation Management": "alchemer", "Alchemer Reputation Management (formerly Chatmeter)": "alchemer",
    "Podium": "podium", "GatherUp": "gatherup", "ReviewTrackers": "reviewtrackers", "Uberall": "uberall",
    "Trustpilot": "trustpilot", "BrightLocal": "brightlocal", "rater8": "rater8", "Weave": "weave",
    "GuestRevu": "guestrevu", "Customer Alliance": "customer-alliance", "NiceJob": "nicejob", "Rio SEO": "rioseo",
    "Synup": "synup", "Swell": "swell", "TrustYou": "trustyou", "Shiji ReviewPro": "reviewpro", "Revinate": "revinate",
    "MARA": "mara", "PowerReviews": "powerreviews", "Widewail": "widewail", "RepuGen": "repugen",
    "Bazaarvoice": "bazaarvoice", "Vendasta": "vendasta", "ServiceTitan Marketing Pro Reputation": "servicetitan",
    "Jobber": "jobber", "Yotpo Reviews": "yotpo", "Kenect": "kenect", "Digital Air Strike": "digitalairstrike",
    "Press Ganey": "pressganey", "DemandHub": "demandhub", "InMoment": "inmoment", "REVIEWS.io": "reviewsio",
    "Grade.us": "gradeus", "Broadly": "broadly", "Housecall Pro": "housecallpro", "Feefo": "feefo",
}

ALFIE = "https://framerusercontent.com/images/t2exhITLWS76cM33xUI5e0tmZA.png?scale-down-to=512"
ROCKIE = "https://framerusercontent.com/images/yJ600agNKzLxNZar8q5bPtRhu0.png?scale-down-to=512"

e = lambda s: html.escape(s, quote=True)
strip_md = lambda s: re.sub(r"\*\*([^*]+)\*\*", r"\1", re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)).strip()


def labels(section, heading):
    """Bold labels of the bullets under **heading** in a tool section."""
    m = re.search(r"\*\*" + heading + r"\*\*\s*\n((?:\s*- .*\n?)+)", section)
    if not m:
        return []
    return [re.match(r"\s*- \*\*(.+?):?\*\*", l).group(1).rstrip(":") for l in m.group(1).strip().splitlines() if re.match(r"\s*- \*\*", l)]


def parse(md):
    body = md.split("\n---\n", 1)[1]
    intro = body.split("\n## 1. ", 1)[0]
    picks = re.findall(r"^- \*\*(.+?)\*\*:\s*(.+)$", intro, re.M)
    parts = re.split(r"^## (\d+)\. (.+)$", body, flags=re.M)
    tools = []
    for i in range(1, len(parts), 3):
        name, section = parts[i + 1].strip(), parts[i + 2]
        notable = re.search(r"<!--\s*notable:\s*(.+?)\s*-->", section)
        tools.append({"name": name, "notable": notable.group(1) if notable else "",
                      "features": labels(section, "Key features"), "cons": labels(section, "Cons")})
    for t, (_, best) in zip(tools, picks):
        best = re.sub(r"^best (for|if)\s+", "", strip_md(best), flags=re.I)
        t["best"] = best[:1].upper() + best[1:]
    # The blog template gives each H2 in the post an id "th-<index>", counting from 0.
    h2s = [h for h in re.findall(r"^## (.+)$", body, re.M) if h.strip() != "Key takeaways"]
    for t in tools:
        idx = next((k for k, h in enumerate(h2s) if re.match(r"\d+\. " + re.escape(t["name"]) + r"$", h.strip())), None)
        t["anchor"] = f"#th-{idx}" if idx is not None else ""
    take = re.search(r"^## Key takeaways\s*\n((?:- .*\n?)+)", body, re.M)
    takeaways = [strip_md(l[2:]) for l in take.group(1).strip().splitlines()] if take else []
    return tools, takeaways


def key_takeaways(items):
    lis = "\n".join(f"<li>{e(i)}</li>" for i in items)
    return f"""<div id="key-takeaways">
<style>
#key-takeaways,#key-takeaways *{{box-sizing:border-box;margin:0;padding:0}}
#key-takeaways{{font-family:'Poppins',sans-serif;background:#FDF7F6;border:1px solid #F4DEDB;border-left:4px solid #D73E33;border-radius:12px;padding:24px 28px;max-width:860px}}
#key-takeaways .t{{font-size:13px;font-weight:600;color:#D73E33;text-transform:uppercase;letter-spacing:1.2px;margin-bottom:14px}}
#key-takeaways ul{{list-style:none;display:grid;gap:12px}}
#key-takeaways li{{position:relative;padding-left:30px;font-size:17px;line-height:1.6;color:#15181E}}
#key-takeaways li::before{{content:"";position:absolute;left:0;top:5px;width:18px;height:18px;border-radius:50%;background:#D73E33}}
#key-takeaways li::after{{content:"";position:absolute;left:6px;top:9px;width:5px;height:8px;border:solid #fff;border-width:0 2px 2px 0;transform:rotate(45deg)}}
@media (max-width:600px){{#key-takeaways{{padding:20px}}#key-takeaways li{{font-size:16px}}}}
</style>
<div class="t">Key takeaways</div>
<ul>
{lis}
</ul>
</div>"""


def compare(tools, subject):
    """Comparison table in the style of the blog's best-restaurant-feedback-management-software post,
    with CSS-only tabs to switch the third column."""
    rows = []
    for i, t in enumerate(tools):
        momos = t["name"] == "Momos"
        bg = "#FEF2F2" if momos else ("#fff" if i % 2 else "#FAFAFA")
        line = "#FECACA" if momos else "#F3F4F6"
        name = e(t["name"])
        link = f'<a href="{t["anchor"]}">{name}</a>' if t.get("anchor") else name
        badge = '<span class="badge">Best Pick</span>' if momos else ""
        dots = lambda xs: " · ".join(e(x) for x in xs)
        rows.append(f"""<tr style="background:{bg};border-bottom:1px solid {line}"{' class="pick"' if momos else ''}>
<td class="n">{i + 1:02d}</td>
<td class="p">{link}{badge}</td>
<td class="c"><span class="v-not">{e(t.get('notable') or t.get('best', ''))}</span><span class="v-feat">{dots(t['features'])}</span><span class="v-cons">{dots(t['cons'])}</span></td>
</tr>""")
    return f"""<div id="cmp">
<style>
#cmp,#cmp *{{box-sizing:border-box;margin:0;padding:0}}
#cmp{{font-family:'Poppins',sans-serif;color:#15181E;width:100%}}
#cmp input{{position:absolute;opacity:0;pointer-events:none}}
#cmp .tabs{{display:inline-flex;flex-wrap:wrap;gap:4px;background:#F5EFEC;border:1px solid #E3DCDA;border-radius:999px;padding:4px;margin-bottom:12px}}
#cmp .tabs label{{cursor:pointer;font-size:13px;font-weight:500;padding:7px 14px;border-radius:999px;color:#353D4D;transition:background .15s,color .15s}}
#t-not:checked~.tabs label[for=t-not],#t-feat:checked~.tabs label[for=t-feat],#t-cons:checked~.tabs label[for=t-cons]{{background:#D73E33;color:#fff}}
#t-not:focus-visible~.tabs label[for=t-not],#t-feat:focus-visible~.tabs label[for=t-feat],#t-cons:focus-visible~.tabs label[for=t-cons]{{outline:2px solid #15181E;outline-offset:2px}}
#cmp .wrap{{border:1px solid #E5E7EB;border-radius:12px;overflow:hidden}}
#cmp table{{width:100%;border-collapse:collapse;font-size:16px}}
#cmp thead tr{{background:#D73E33}}
#cmp th{{text-align:left;padding:14px 20px;font-size:13px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:#fff}}
#cmp th:first-child{{width:56px}}
#cmp td{{padding:16px 20px;vertical-align:middle}}
#cmp td.n{{font-size:15px;font-weight:600;color:#D73E33}}
#cmp tr.pick td.n{{font-weight:700}}
#cmp td.p a{{color:#15181E;font-weight:500;text-decoration:underline;text-underline-offset:2px}}
#cmp tr.pick td.p a{{font-weight:600}}
#cmp td.p{{white-space:nowrap}}
#cmp .badge{{background:#D73E33;color:#fff;font-size:10px;font-weight:600;padding:2px 8px;border-radius:20px;text-transform:uppercase;letter-spacing:.05em;margin-left:8px;vertical-align:middle}}
#cmp td.c{{font-size:16px;line-height:1.6;color:#15181E}}
#cmp .v-not,#cmp .v-feat,#cmp .v-cons,#cmp .h-not,#cmp .h-feat,#cmp .h-cons{{display:none}}
#t-not:checked~.wrap .v-not,#t-feat:checked~.wrap .v-feat,#t-cons:checked~.wrap .v-cons,#t-not:checked~.wrap .h-not,#t-feat:checked~.wrap .h-feat,#t-cons:checked~.wrap .h-cons{{display:inline}}
@media (max-width:640px){{#cmp .tabs{{border-radius:14px}}#cmp .tabs label{{padding:6px 10px;font-size:12px}}#cmp th,#cmp td{{padding:12px 12px}}#cmp th:first-child{{width:40px}}#cmp td.p{{white-space:normal}}#cmp .badge{{display:inline-block;margin:4px 0 0}}#cmp td.c{{font-size:15px}}}}
</style>
<input type="radio" name="cmp-tab" id="t-not" checked>
<input type="radio" name="cmp-tab" id="t-feat">
<input type="radio" name="cmp-tab" id="t-cons">
<div class="tabs" role="tablist" aria-label="Compare {e(subject)} alternatives"><label for="t-not">Notable for</label><label for="t-feat">Key features</label><label for="t-cons">Watch out for</label></div>
<div class="wrap">
<table>
<thead><tr><th>#</th><th>Platform</th><th><span class="h-not">Notable For</span><span class="h-feat">Key Features</span><span class="h-cons">Watch Out For</span></th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody>
</table>
</div>
</div>"""


AGENTS = f"""<div id="bn-agents">
<style>
#bn-agents,#bn-agents *{{box-sizing:border-box;margin:0;padding:0}}
#bn-agents{{container-type:inline-size;font-family:'Poppins',sans-serif;color:#15181E;max-width:860px;line-height:1.5}}
#bn-agents a{{text-decoration:none}}
#bn-agents img{{display:block;height:auto;max-width:100%}}
#bn-agents .card{{display:grid;border-radius:20px;overflow:hidden;background:#fff;border:1px solid #E3DCDA}}
#bn-agents .top{{padding:18px 24px 0;font-size:13px;font-weight:500;color:#353D4D}}
#bn-agents .halves{{display:grid;grid-template-columns:1fr 1fr}}
#bn-agents .half{{display:grid;grid-template-columns:110px minmax(0,1fr);gap:14px;align-items:end;padding:16px 24px 0}}
#bn-agents .half+.half{{border-left:1px dashed #E3DCDA}}
#bn-agents .half img{{width:110px;transition:transform .2s}}
#bn-agents .half:hover img{{transform:translateY(-4px)}}
#bn-agents .t{{display:grid;gap:8px;padding-bottom:22px}}
#bn-agents .t b{{font-size:18px;font-weight:600;line-height:1.3}}
#bn-agents .t span{{font-size:14px;color:#353D4D;line-height:1.55}}
#bn-agents .lnk{{font-size:15px;font-weight:600;color:#D73E33;width:max-content}}
#bn-agents .lnk:hover{{text-decoration:underline}}
#bn-agents .al{{background:linear-gradient(0deg,#FBF3E6,transparent 70%)}}
#bn-agents .ro{{background:linear-gradient(0deg,#EFF2E4,transparent 70%)}}
@media (prefers-reduced-motion:reduce){{#bn-agents .half img{{transition:none}}}}
@container (max-width:600px){{#bn-agents .halves{{grid-template-columns:1fr}}#bn-agents .half+.half{{border-left:0;border-top:1px dashed #E3DCDA}}#bn-agents .half{{grid-template-columns:84px minmax(0,1fr)}}#bn-agents .half img{{width:84px}}}}
</style>
<div class="card">
<p class="top">Two AI agents for review management at every location</p>
<div class="halves">
<div class="half al"><img src="{ALFIE}" alt="Alfie" width="487" height="512" loading="lazy"><div class="t"><b>Alfie replies to your reviews</b><span>Answers reviews and messages in your brand voice, around the clock.</span><a class="lnk" href="https://www.momos.com/alfie">Meet Alfie →</a></div></div>
<div class="half ro"><img src="{ROCKIE}" alt="Rockie" width="479" height="512" loading="lazy"><div class="t"><b>Rockie tells you what they say</b><span>Spots the issue at each location and what to do about it.</span><a class="lnk" href="https://www.momos.com/rockie">Meet Rockie →</a></div></div>
</div>
</div>
</div>"""

DEMO = f"""<div id="bn-demo">
<style>
#bn-demo,#bn-demo *{{box-sizing:border-box;margin:0;padding:0}}
#bn-demo{{container-type:inline-size;font-family:'Poppins',sans-serif;color:#15181E;max-width:860px}}
#bn-demo .card{{display:grid;grid-template-columns:minmax(0,1fr) 150px;align-items:end;gap:16px;background:#FBF8F4;border:1px solid #ECE6DE;border-radius:20px;overflow:hidden;padding:28px 0 0 28px}}
#bn-demo .copy{{display:grid;gap:12px;padding-bottom:28px}}
#bn-demo .tag{{display:inline-block;width:max-content;background:#FFEBEB;color:#D73E33;font-size:12px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;padding:4px 10px;border-radius:6px}}
#bn-demo .h{{font-size:22px;font-weight:700;line-height:1.25;letter-spacing:-.01em}}
#bn-demo .p{{font-size:15px;line-height:1.6;color:#353D4D;max-width:520px}}
#bn-demo .btn{{display:inline-flex;align-items:center;gap:10px;background:#D73E33;color:#fff;font-weight:600;font-size:15px;padding:10px 10px 10px 18px;border-radius:12px;box-shadow:0 6px 18px -6px rgba(215,62,51,.55);width:max-content;text-decoration:none;transition:transform .15s,background .15s}}
#bn-demo .btn i{{display:grid;place-items:center;width:26px;height:26px;border-radius:50%;background:#fff;color:#D73E33;font-style:normal;font-size:14px}}
#bn-demo .btn:hover{{transform:translateY(-1px);background:#b83029}}
#bn-demo img{{display:block;width:150px;height:auto;transform:scaleX(-1)}}
@media (prefers-reduced-motion:reduce){{#bn-demo .btn{{transition:none}}}}
@container (max-width:560px){{#bn-demo .card{{grid-template-columns:1fr;padding:24px 24px 0}}#bn-demo img{{width:110px;justify-self:end}}}}
</style>
<div class="card">
<div class="copy">
<span class="tag">See it on your data</span>
<p class="h">Reply to every review at every location, without adding headcount</p>
<p class="p">Book a demo to see AI review replies, real-time alerts and location dashboards on your own reviews.</p>
<a class="btn" href="https://www.momos.com/book-a-demo">Book a demo <i>→</i></a>
</div>
<img src="{ALFIE}" alt="Alfie by Momos" width="487" height="512" loading="lazy">
</div>
</div>"""


def subject_of(md):
    title = re.search(r"^title:\s*(.+)$", md, re.M).group(1)
    m = re.match(r"\d+ Best (.+?) Alternatives", title)
    return m.group(1) if m else "Top"


def main():
    out_dir = os.path.join(ROOT, "posts", "embeds")
    os.makedirs(out_dir, exist_ok=True)
    have = {os.path.splitext(f)[0] for f in os.listdir(os.path.join(ROOT, "posts", "images", "homepages"))}
    for path in sorted(glob.glob(os.path.join(ROOT, "posts", "*-alternatives*.md"))):
        slug = os.path.basename(path)[:-3]
        md = open(path).read()
        tools, takeaways = parse(md)
        for t in tools:
            if t["name"] == "Momos":
                t["image"] = "momos"
            else:
                if t["name"] not in SHOTS:
                    raise SystemExit(f"{slug}: no screenshot mapping for {t['name']}")
                key = SHOTS[t["name"]]
                t["image"] = RAW + key + ".jpg" if key and key in have else None
        blocks = {
            "keyTakeaways": key_takeaways(takeaways),
            "compare": compare(tools, subject_of(md)),
            "agents": AGENTS,
            "demo": DEMO,
        }
        embeds = "\n".join(f'<template data-embed="{k}">\n{v}\n</template>' for k, v in blocks.items())
        json.dump({"embeds": embeds, "tools": tools}, open(os.path.join(out_dir, slug + ".json"), "w"), indent=1)
        print(f"{slug}: {len(tools)} tools, {len(takeaways)} takeaways, {sum(1 for t in tools if not t['image'])} without screenshot")


main()
