#!/usr/bin/env python3
"""Build the Restore the Last "Regulate First in El Salvador" story site (story-site skill).

  python3 build.py  -> index.html, story.html, regulate.html, evidence.html, room.html, record.html

Each story page opens with a scroll story (pinned picture, short beats), then optional folds,
then one "Next" card. All copy lives in data.json. Figures come from the RTL El Salvador case study.
"""
import html
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
import argparse
_ap = argparse.ArgumentParser(); _ap.add_argument("--out", default=None)
OUT = Path(_ap.parse_args().out).resolve() if _ap.parse_args().out else HERE
D = json.loads((HERE / "data.json").read_text())
M, FR = D["meta"], D["front"]
CSS = "".join((HERE / f).read_text() for f in ("style.css", "pages.css", "rtl.css"))
JS = (HERE / "script.js").read_text() + (HERE / "reveal.js").read_text()


def e(s):
    return html.escape(str(s or ""), quote=True)


def em(t):
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", e(t))


def card(b, s="", cls=""):
    return f'<div class="rt-card {cls}"><b>{b}</b>' + (f"<span>{s}</span>" if s else "") + "</div>"


def ul(items, cls):
    return f'<ul class="{cls}">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


# ── the 23-day chart (fixed cohort of 19; S7 shows the 8 who reached it) ──────
VALS = [16.74, 8.53, 6.58, 4.26, 8.42, 3.68, 1.75]


def chart():
    X = [60 + i * 90 for i in range(7)]
    Y = [round(190 - v * 140 / 15, 1) for v in VALS]
    g = '<g fill="currentColor" opacity=".65" font-size="22">'
    for v, y in ((0, 190), (5, 143.3), (10, 96.7), (15, 50)):
        g += f'<line x1="40" x2="620" y1="{y}" y2="{y}" stroke="currentColor" opacity=".25"/><text x="30" y="{y + 4}" text-anchor="end">{v}</text>'
    g += "".join(f'<text x="{x}" y="216" text-anchor="middle">S{i + 1}</text>' for i, x in enumerate(X)) + "</g>"
    segs = "".join(f'<line class="seg" data-t="{i + 1}" x1="{X[i - 1]}" y1="{Y[i - 1]}" x2="{X[i]}" y2="{Y[i]}" stroke="var(--vi)" stroke-width="3.5" stroke-linecap="round"{" stroke-dasharray=\"6 7\"" if i == 6 else ""}/>' for i in range(1, 7))
    pts = "".join(f'<circle class="pt" data-t="{i + 1}" cx="{x}" cy="{y}" r="6" fill="{"var(--bg)" if i == 6 else "var(--vi)"}" stroke="var(--vi)" stroke-width="3"/>' for i, (x, y) in enumerate(zip(X, Y)))
    show = {0: "16.74", 1: "8.53", 3: "4.26", 4: "8.42", 6: "1.75"}
    # label position per point: (dx, dy, anchor), chosen so no label sits on the line
    pos = {0: (14, 6, "start"), 1: (12, -10, "start"), 3: (0, 32, "middle"), 4: (0, -14, "middle"), 6: (6, -16, "middle")}
    vls = "".join(f'<text class="vl" data-t="{i + 1}" x="{X[i] + pos[i][0]}" y="{round(Y[i] + pos[i][1], 1)}" text-anchor="{pos[i][2]}" font-size="26" font-weight="700" fill="currentColor">{t}</text>' for i, t in show.items())
    return (f'<div class="rt-chart" style="color:var(--fg)"><svg viewBox="0 0 640 225" role="img" aria-label="Average symptom score by session">{g}{segs}{pts}{vls}</svg>'
            '<p class="rt-cap" style="max-width:none">Average score, 0 to 50 · the 19 who came every time · dashed: the 8 who reached session 7</p></div>')


def bars(rows, unit, dim=()):
    return '<div class="rt-bars">' + "".join(f'<div><span>{a}</span><i style="width:{w}%{";opacity:.45" if a in dim else ""}"></i><em>{v}</em></div>' for a, w, v in rows) + f'</div><p class="rt-cap" style="max-width:none">{unit}</p>'


CAL = "".join(f'<i class="{"s" if d in (29, 6, 7, 13, 14, 20, 21) else ""}">{d}</i>' for d in [29, 30, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21])

SCENES = {
    # story
    "home": '<div class="rt-stack">' + card("La Casa de mi Padre", "A children’s home in El Salvador", "vi") + '<div class="rt-row3">' + card("3", "houses") + card("~8", "children each") + card("2–17", "years old") + "</div></div>",
    "need": '<p class="rt-big">57%</p><p class="rt-cap">of Salvadoran youth exposed to at least one traumatic event</p><p class="rt-cap" style="color:var(--fg)"><b>~60,000</b> children recently left without primary caregivers</p>',
    "adults": '<div class="rt-row3">' + card("Children", "placed by the courts") + card("House parents", "living alongside them") + card("Teachers", "at ONUVA School") + "</div>",
    "nights": '<div><div class="rt-nights" aria-hidden="true">' + "<i></i>" * 14 + '</div><p class="rt-cap">Each dot is one night<br>grey: a wet bed</p></div>',
    "dry": '<div><div class="rt-nights dry" aria-hidden="true">' + "".join(f'<i style="--i:{i}"></i>' for i in range(14)) + '</div><p class="rt-cap">Each dot is one night<br>violet: dry, after one session</p></div>',
    "tiffany": '<div class="rt-stack">' + card("Tiffany Lewis, LMFT", "Licensed marriage and family therapist", "vi") + card("La Casa de mi Padre", "children and house parents") + card("ONUVA School", "teachers and staff") + "</div>",
    "cal": '<div><div class="rt-cal" aria-hidden="true">' + CAL + '</div><p class="rt-cap">29 Sept – 21 Oct 2022<br>up to 7 sessions each</p></div>',
    # regulate
    "order": '<ol class="rt-seq">' + "".join(f'<li><i>{n}</i><b>{t}</b><span>{x}</span></li>' for n, t, x in [(1, "Talk therapy", "retell what happened"), (2, "Medication", "if talking isn’t enough"), (3, "Technology", "last, if at all")]) + "</ol>",
    "flip": '<ol class="rt-seq">' + '<li class="vi"><i>1</i><b>Regulate</b><span>calm the nervous system first</span></li>' + "".join(f'<li><i>{n}</i><b>{t}</b><span>{x}</span></li>' for n, t, x in [(2, "Talk therapy", "where it fits"), (3, "Medication", "where it fits")]) + '</ol><p class="sqa">“Insight is a product of regulation, not a prerequisite for it.” CalmWaves, <em>Regulate First</em></p>',
    "quote": '<blockquote class="sq">“Insight is a product of regulation, not a prerequisite for it.”</blockquote><p class="sqa">CalmWaves, <em>Regulate First</em> (2026)</p>',
    "swim": '<div class="rt-swim">' + "".join(f'<figure class="rt-water"><svg viewBox="0 0 160 130" aria-hidden="true"><rect x="0" y="62" width="160" height="68" fill="var(--viSoft)"/><path d="M0 62 q20 -10 40 0 t40 0 t40 0 t40 0" fill="none" stroke="var(--vi)" stroke-width="3"/><circle cx="80" cy="{cy}" r="16" fill="{fill}"/></svg><figcaption><b>{t}</b><span>{x}</span></figcaption></figure>' for cy, fill, t, x in [(92, "var(--dim)", "Under the water", "No lesson lands"), (40, "var(--vi)", "Head above water", "Now it can")]) + "</div>",
    "steps": '<ol class="rt-steps">' + "".join(f'<li data-t="{i}"><b>{i} · {t}</b><span>{s}</span></li>' for i, (t, s) in enumerate([("Regulate", "Direct neurofeedback, nothing to say"), ("Add support where it fits", "Counseling, school, relationships"), ("The person leads", "Their story, or simply sleep")], 1)) + "</ol>",
    "who": '<div class="rt-chips">' + "".join(f"<span>{t}</span>" for t in ["Toddlers", "Children who don’t speak", "Teenagers"]) + "".join(f'<span class="vi">{t}</span>' for t in ["House parents", "Teachers", "School staff"]) + "</div>",
    "base": '<div class="rt-base"><div class="rt-blocks">' + "".join(f"<span>{t}</span>" for t in ["Counseling", "School", "Relationships"]) + '</div><div class="rt-blocks">' + "".join(f"<span>{t}</span>" for t in ["Staff", "Trust", "Years of work"]) + '</div><div class="rt-found">A regulated nervous system</div></div>',
    # evidence
    "chart": chart(),
    "bars": bars([("Insomnia", 88.5, "−88%"), ("Anger", 79.2, "−79%"), ("Depression", 78.7, "−79%"), ("Migraine", 77.1, "−77%"), ("Anxiety", 72.3, "−72%")], "Drop in average rating, first session to last"),
    "hold": bars([("After S1", 28.6, "2 days"), ("After S2", 57.1, "4 days"), ("After S3", 50, "3.5 days"), ("After S4", 85.7, "6 days"), ("After S5", 100, "7 days")], "Median days the effect held · faded bar: the one dip", dim=("After S3",)),
    "dots": '<div><div class="rt-dots" aria-hidden="true">' + "".join(f'<i style="--i:{i}"></i>' for i in range(26)) + '<i class="same"></i><i class="worse"></i></div><p class="rt-legend"><span>● improved</span><span>● same</span><span>◌ worse</span></p></div>',
    # room
    "alone": '<div class="rt-room"><div class="rt-class">' + "<i></i>" * 15 + '</div><i class="rt-him"></i></div><p class="rt-cap">A classroom<br>one boy kept at a distance</p>',
    "joined": '<div class="rt-room"><div class="rt-class">' + "<i></i>" * 15 + '<i class="rt-him in"></i></div></div><p class="rt-cap">The next day<br>teased, and he laughed</p>',
    "teacher": '<p class="rt-big">2–3</p><p class="rt-cap">grand mal seizures a week, before her first session</p>',
    "halo": '<div><div class="rt-dots rt-halo" aria-hidden="true">' + "<i></i>" * 26 + '<i class="same"></i><i class="worse"></i></div><p class="rt-cap">The same 28 people · the glow is what may have gone unsaid</p></div>',
    "limits": ul(["No control group", "Symptoms were self-reported", "29 people, 23 days", "Sessions unevenly spaced", "One person finished worse"], "rt-list"),
    "tq": '<blockquote class="sq">“People I used to spend twelve months with, I can help in two months.”</blockquote><p class="sqa">Tiffany Lewis, LMFT, on pairing DNF with therapy</p>',
    "gov": '<div class="rt-stack">' + card("Foster care", "A system being built from the ground up", "vi") + card("Prisons", "Where trauma and access to care collide", "vi") + "</div>",
    "close": '<p class="rt-close"><span>The need is real.</span><span>The tools exist.</span><span>The gap is resources.</span></p>',
}


def reveal(beats):
    bs = "".join(
        f'<li class="rb{" on" if i == 0 else ""}" data-scene="{b["scene"]}" data-n="{e(b.get("n", ""))}" data-lbl="{e(b.get("lbl", ""))}" data-k="{e(b.get("k", ""))}"><div class="rbx">'
        f'<p class="lbl num">{i + 1} / {len(beats)}</p><h2>{e(b["h"])}</h2><p class="rbt">{em(b["t"])}</p></div></li>'
        for i, b in enumerate(beats))
    used = list(dict.fromkeys(b["scene"] for b in beats))
    sc = "".join(f'<div class="rv-scene sc-{s}{" on" if i == 0 else ""}" data-scene-id="{s}">{SCENES[s]}</div>' for i, s in enumerate(used))
    n0 = beats[0]
    nrow = f'<p class="rv-num"{"" if n0.get("n") else " hidden"}><span class="big num" data-rnum>{e(n0.get("n", ""))}</span><span class="lbl" data-rlbl>{e(n0.get("lbl", ""))}</span></p>'
    return f'<div class="rv" data-reveal><div class="rv-stage" aria-hidden="true" data-at="0" data-scene="{n0["scene"]}"><div class="rv-vis">{sc}</div>{nrow}</div><ol class="rv-beats">{bs}</ol></div>'


CH = D["chain"]


def handoff(prev, nxt):
    nx = (f'<a class="ho next" href="{nxt["href"]}"><span class="lbl">Next{" · " + e(nxt["n"]) + " of " + str(len(CH)) if nxt.get("n") else ""}</span><b>{e(nxt["t"])}</b><span class="dim">{e(nxt["q"])}</span><span class="hgo" aria-hidden="true">→</span></a>') if nxt else ""
    pv = (f'<a class="hprev" href="{prev["href"]}"><span aria-hidden="true">←</span> Back: {e(prev["t"])}</a>') if prev else ""
    return f'<nav class="handoff" aria-label="The other pages">{nx}{pv}</nav>'


MOTIF = ('<svg class="rt-motif" viewBox="0 0 240 40" aria-hidden="true" focusable="false">'
         '<path class="m-jag" pathLength="1" d="M4 22 L14 8 L24 34 L34 6 L44 30 L54 14 L64 26 L74 18 L84 23 L94 21"/>'
         '<path class="m-calm" pathLength="1" d="M94 21 C120 17 140 18 160 22 S 206 26 236 21"/></svg>')


def hero(p):
    n = len(p["beats"])
    return f"""<section class="phero" id="top" aria-labelledby="h-top">
  <p class="lbl">{e(p['label'])}</p>
  <h1 id="h-top">{e(p['h1'])}</h1>
  {MOTIF}
  <a class="cue" href="#story">Scroll down <span aria-hidden="true">↓</span></a>
</section>"""


def folds(items, lead):
    fs = "".join(f'<details class="xp" id="{i}"><summary><span class="xt"><b>{e(t)}</b><span>{e(s)}</span></span><span class="sg-x" aria-hidden="true">+</span></summary><div class="xb">{body}</div></details>' for i, t, s, body in items)
    return f'<section class="xpl" id="explore" aria-labelledby="h-explore"><div class="xh"><p class="lbl">Optional · go deeper</p><h2 id="h-explore">Check it yourself</h2><p class="prose dim">{e(lead)}</p></div><div class="xps">{fs}</div></section>'


RECORD = {"href": "record.html", "n": "", "t": "The full record", "q": "Every number, the method, and the limits."}


def story_page(key, after=""):
    p = D[key]
    i = [c["href"] for c in CH].index(f"{key}.html")
    prev = CH[i - 1] if i else {"href": "index.html", "t": "The front page"}
    nxt = CH[i + 1] if i + 1 < len(CH) else {"href": M["partners"], "n": "", "t": "Partner with us", "q": "Talk to us about bringing this to the people you serve."}
    return hero(p) + f'<section class="story" id="story" aria-label="{e(p["h1"])} One step at a time.">{reveal(p["beats"])}</section>' + after + handoff(prev, nxt)


NAV = [(c["href"], c["n"], c["t"]) for c in CH]


def frame(fname, title, desc, main):
    nav = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == fname else ""}><span class="num">{n}</span><span class="cl">{e(t)}</span></a>' for h, n, t in NAV)
    body = f"""
<a class="skip" href="#main">Skip to content</a>
<header class="top slim"><div class="bar">
  <a class="brand rt-wordmark" href="index.html" aria-label="Restore the Last, home"><span class="rt-full">RESTORE THE <span>LAST</span></span><span class="rt-short">RT<span>L</span></span></a>
  <nav class="chainnav" aria-label="Regulate First in El Salvador">{nav}</nav>
  <button class="theme" type="button" data-theme-toggle aria-label="Switch between dark and light"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 0 16Z" class="fill"/></svg></button>
</div><i class="rt-prog" aria-hidden="true"></i></header>
<main id="main" class="wrap">
{main}
</main>
<footer class="wrap foot">
  <p class="small dim">{e(M['brand'])} · Healing for the forgotten. · Study figures from the practitioner’s session records, 29 Sept–21 Oct 2022 · <a href="{M['home']}">restorethelast.org</a> · Regulate First is the CalmWaves approach.</p>
</footer>
"""
    head = f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="claude:search" content="A short story website from Restore the Last on a regulate-first approach to trauma care in El Salvador: scroll stories with a pinned picture, big numbers and short steps across a front page, four story pages and a record. Soft violet design, dark and light. Also a nonprofit impact story, case study or explainer.">
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta name="twitter:card" content="summary">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,500;0,600;0,700;1,400&display=swap">
<script>try{{var t=localStorage.getItem('theme');if(t==='light'||t==='dark')document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<style>{CSS}</style>"""
    return f'<!DOCTYPE html>\n<html lang="en">\n<head>\n{head}\n</head>\n<body class="pg pg-{fname.split(".")[0]}">{body}<script>{JS}</script>\n</body>\n</html>\n'


# ── front page ────────────────────────────────────────────────────────────────
moments = "".join(f'<li class="{"now" if x.get("now") else ""}"><span class="mw">{e(x["when"])}</span><span class="mx">{em(x["what"])}</span>' + (f'<span class="mtag">{e(x["tag"])}</span>' if x.get("tag") else "") + "</li>" for x in FR["moments"])
stakes = "".join(f'<li class="fc"><p class="fcap">{e(x["k"])}</p><p class="ftx">{e(x["t"])}</p></li>' for x in FR["stakes"])
# one small line drawing per path, in the hero's style: grey for what was, violet for what changed
def _ico(inner):
    return f'<svg class="fp-ico" viewBox="0 0 64 64" aria-hidden="true" focusable="false">{inner}</svg>'


ICONS = {
    "story.html": _ico('<path class="g" d="M10 30 L32 12 L54 30"/><path class="g" d="M16 26 V52 H48 V26"/><path class="v" d="M32 46 C24 40 25 33 29 33 C31 33 32 35 32 36 C32 35 33 33 35 33 C39 33 40 40 32 46 Z"/>'),
    "regulate.html": _ico('<path class="g" d="M6 36 L11 22 L16 48 L21 18 L26 42 L31 28 L35 36"/><path class="v" d="M35 36 C42 32 48 33 52 36 S 57 38 59 36"/>'),
    "evidence.html": _ico('<path class="g" d="M10 10 V54 H56"/><path class="v" d="M18 18 L28 34 L38 40 L47 36 L55 48"/><circle class="vd" cx="18" cy="18" r="3"/><circle class="vd" cx="55" cy="48" r="3"/>'),
    "room.html": _ico('<path class="g" d="M10 14 H54 V42 H30 L20 52 V42 H10 Z"/><path class="v" d="M22 28 C26 23 30 33 34 28 S 40 24 44 28"/>'),
}
paths = "".join(f'<li><a class="fc fp{" go" if x.get("go") else ""}" href="{x["href"]}">{ICONS.get(x["href"], "")}<b>{e(x["t"])}</b><span class="ftx">{e(x["s"])}</span><span class="arr" aria-hidden="true">→</span></a></li>' for x in FR["paths"] if not x.get("small"))
small = " · ".join(f'<a href="{x["href"]}">{e(x["t"])}</a>' for x in FR["paths"] if x.get("small"))
front = f"""<section class="fh" id="top" aria-labelledby="h-top">
  <p class="by">{e(M['brand'])} · Impact story · El Salvador</p>
  <h1 id="h-top">{e(FR['h1'])}</h1>
  <div class="rt-ans"><p><b>26 of 28</b><span>people improved</span></p><p><b>−74%</b><span>symptoms in 23 days</span></p></div>
  <div class="fcta"><a class="sbtn" href="story.html">{e(FR['cta'])} <span aria-hidden="true">→</span></a></div>
  <figure class="fh-art" aria-hidden="true"><svg viewBox="0 0 400 400" role="presentation" focusable="false">
    <circle class="a-bg" cx="200" cy="210" r="172"/>
    <path class="a-jag" pathLength="1" d="M44 250 L60 196 L76 304 L93 186 L110 292 L127 214 L144 278 L161 232 L178 264 L196 246"/>
    <path class="a-calm" pathLength="1" d="M196 246 C222 238 244 240 266 250 S 318 262 356 250"/>
    <path class="a-stem" pathLength="1" d="M300 256 C299 228 301 200 300 168"/>
    <path class="a-leaf" d="M300 214 C274 210 258 192 260 170 C284 174 298 192 300 214 Z"/>
    <path class="a-leaf a-leaf2" d="M300 188 C324 180 340 160 338 138 C314 142 300 162 300 188 Z"/>
  </svg></figure>
</section>
<img class="rt-hero" src="img/onuva-1.jpg" alt="Tiffany Lewis talks with a young woman during a session at ONUVA">
<section class="fsec" aria-labelledby="h-stakes"><h2 id="h-stakes">{e(FR['stakesHead'])}</h2><ol class="fg3">{stakes}</ol></section>
<section class="fsec" aria-labelledby="h-paths"><h2 id="h-paths">{e(FR['pathsHead'])}</h2><ol class="fg2">{paths}</ol><p class="fsm">Also: {small}</p></section>"""

# ── after-story sections ──────────────────────────────────────────────────────
S = D["story"]
story_after = f'<section class="after"><div class="isbox"><p class="lbl">What this is, and what it isn’t</p><p>{e(S["scope"])}</p></div></section>' + folds([
    ("s-full", "The story in full", "The boy whose anger went up, and why that was good news",
     '<div class="prose flow"><p>After his first session the bedwetting stopped. Three weeks later, at session four, the same boy rated his anger at eight out of ten, higher than when he started.</p><p>On a spreadsheet that looks like a treatment going backwards. The clinician read it differently. Numbness isn’t calm. It’s what a nervous system does when feeling anything is more than it can survive. His anger score didn’t go up because he got worse. It went up because he came back.</p></div>'),
    ("s-who", "Who’s who", "The places and people in this story",
     '<div class="prose flow"><p><b>La Casa de mi Padre:</b> a children’s home in El Salvador. Courts place children there after abuse, neglect or abandonment. Executive director: Gary Powell.</p><p><b>ONUVA School:</b> the partner school, where teachers and staff also took part.</p><p><b>Tiffany Lewis, LMFT:</b> the licensed marriage and family therapist who delivers direct neurofeedback there.</p><p><b>Restore the Last:</b> the Arizona nonprofit that funds the equipment and training for organizations like these.</p></div>'),
    ("s-quote", "In their words", "From the home’s executive director",
     '<blockquote class="sq" style="font-size:22px">“By incorporating Direct Neurofeedback into our toolkit, we effectively address the trauma these children carry, helping them heal and build futures free from the burdens of their past experiences.”</blockquote><p class="sqa">Gary Powell, Executive Director, La Casa de mi Padre</p>'),
], "The longer version of the story, and who the people are.")

R = D["regulate"]
reg_after = ('<section class="after"><div class="isbox"><p class="lbl">The short version</p><h2 style="margin:0">Why regulate first?</h2><ol class="rt-list" style="width:100%">'
             + "".join(f'<li>{i}. {e(x["t"])} <a href="{x["href"]}">{e(x["go"])} →</a></li>' for i, x in enumerate(R["short"], 1)) + "</ol></div></section>"
             + folds([
                 ("r-src", "Where the idea comes from", "The CalmWaves white paper, Regulate First (2026)",
                  '<div class="prose flow"><p><em>Regulate First</em> is a CalmWaves white paper. It argues that for people whose nervous systems were disrupted by trauma, injury or chronic stress, care should lead with regulation, then add therapy where it fits, and let the person choose what comes next.</p><p>Its three moves: regulate first, add therapy where it fits, let the person choose. The El Salvador deployment is one of its proof points: on the order of 40 sessions a day, with talk therapy available but not required.</p></div>'),
                 ("r-what", "What direct neurofeedback is", "In plain words",
                  '<div class="prose flow"><p>A very small signal is delivered through sensors on the scalp. It’s painless and usually not even noticeable. The brain detects it and self-corrects, releasing patterns it has been stuck in. Sessions run about thirty minutes.</p><p>It has been used in research settings, professional sports and clinics for two decades. It isn’t in most therapists’ offices because it isn’t in the curriculum.</p></div>'),
             ], "The source of the idea, and what the technology does."))

EV_ITEMS = [
    ("e-numbers", "The numbers, session by session", "All attendees and the fixed group of 19",
     '<div class="rt-scroll" tabindex="0" role="region" aria-label="Table"><table class="rt-tbl"><thead><tr><th>Session</th><th>People</th><th>Average, all</th><th>Average, fixed 19</th></tr></thead><tbody>'
     + "".join(f"<tr><td>{s}</td><td>{n}</td><td>{a}</td><td>{f}</td></tr>" for s, n, a, f in [("1", 29, "14.66", "16.74"), ("2", 29, "7.66", "8.53"), ("3", 28, "6.61", "6.58"), ("4", 26, "5.62", "4.26"), ("5", 25, "7.2", "8.42"), ("6", 20, "3.5", "3.68"), ("7", 8, "1.75", "1.75")])
     + '</tbody></table></div><p class="rt-fine">Composite score: five symptoms rated 0–10 and summed (0–50), before each session. Across all 29, the average fell 49% after one session and 74% by each person’s final session; the median drop was 87%.</p>'),
    ("e-sym", "By symptom", "First session to final session",
     '<div class="rt-scroll" tabindex="0" role="region" aria-label="Table"><table class="rt-tbl"><thead><tr><th>Symptom</th><th>People</th><th>First</th><th>Final</th><th>Change</th></tr></thead><tbody>'
     + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td><td>{f}</td></tr>" for a, b, c, d, f in [("Insomnia", 19, "5.05", "0.58", "−88.5%"), ("Anger", 11, "4.82", "1.0", "−79.2%"), ("Depression", 14, "4.36", "0.93", "−78.7%"), ("Migraine / other", 8, "4.38", "1.0", "−77.1%"), ("Anxiety", 24, "5.71", "1.58", "−72.3%")])
     + '</tbody></table></div><p class="rt-fine">Symptom-level ratings exist for 25 of the 29 participants. Only people who reported a symptom at intake are counted in its row.</p>'),
    ("e-gap", "Why the line rises at session five", "The gap between visits",
     '<div class="prose flow"><p>Sessions were scheduled around a working school. Sessions two, four and seven were rated the day after the previous session; three, five and six about a week after. Scores rose at 44% of the week-gap measurements and only 14% of the next-day ones.</p><p>One participant wrote at session six: “had increased anxiety at night after NF wore off.” The protocol wasn’t failing. The benefit was wearing off between visits, until later sessions made it last.</p></div>'),
    ("e-lasts", "How long the effect held", "And what that does and doesn’t prove",
     '<div class="prose flow"><p>Median days the effect held: 2 after session one (7 people), 4 after session two (11), 3.5 after session three (8), 6 after session four (8), 7 after session five (6).</p><p>One caution: you can’t observe an effect lasting longer than the gap before the next rating, and those gaps grew. The direction is real; it isn’t a clean dose-response curve. Proving durability needs a follow-up study with fixed intervals.</p></div>'),
    ("e-side", "Side effects", "About one session in ten",
     '<div class="prose flow"><p>Roughly fifteen reports across 149 recorded sessions: tingling in the hands, a mild headache of ten to twenty minutes, next-day headache, tiredness, or pressure at the sensor sites. All resolved on their own.</p><p>One was more than mild: a participant had a migraine and vomited after her sixth session. It didn’t recur, and her symptoms fell from 34 to 2 over the protocol.</p></div>'),
]
ev_after = folds(EV_ITEMS, "Every figure on this page, with how it was counted.")

room_after = (folds([
    ("in-the-room", "Who took part", "Children, house parents and teachers",
     '<div class="prose flow"><p>Twenty-nine people enrolled: children at La Casa de mi Padre (ages two to seventeen), their house parents, and teachers and staff at ONUVA School. Because direct neurofeedback asks nothing of the person, it reached toddlers and children who don’t speak, as well as adults who had run out of willingness to tell their story again.</p></div>'),
    ("r-teacher", "About the teacher’s story", "Why we include it, and what we don’t claim",
     '<div class="prose flow"><p>A single case proves nothing, and we make no claim that direct neurofeedback treats epilepsy. We include it because of what her silence implies: people under-report symptoms that carry stigma, so measured improvement is likely conservative.</p></div>'),
    ("r-p28", "The participant who finished worse", "We kept him on the chart",
     '<div class="prose flow"><p>Participant 28 went from seventeen to four to zero, then to twenty at session four. We don’t know why. It could be a life event, or the same returning feeling seen in the twelve-year-old. We won’t guess, and we won’t remove him.</p></div>'),
    ("r-gov", "What’s next in El Salvador", "Government interest and the gap",
     '<div class="prose flow"><p>The government of El Salvador is examining direct neurofeedback for its developing foster care and prison systems. Staff at ONUVA and La Casa de mi Padre also reported fewer migraines, better sleep and steadier emotions, and teachers saw calmer classrooms.</p></div>'),
], "The fair caveats behind each story.")
    + '<p class="fsm" style="margin-top:var(--s6)">Want to check every number? <a href="record.html">See the full record →</a></p>')

# ── record page ───────────────────────────────────────────────────────────────
record = ('<section class="phero" id="top" aria-labelledby="h-top"><p class="lbl">The record</p><h1 id="h-top">Every number, the method, and the limits.</h1>' + MOTIF +
          f'<p class="hook">{e(M["frame"])}</p></section>'
          + folds([
              ("m-method", "How it was measured", "Method",
               '<div class="prose flow"><p>Twenty-nine participants (children, house parents and teachers at La Casa de mi Padre and ONUVA) received up to seven sessions of direct neurofeedback between 29 September and 21 October 2022, delivered by Tiffany Lewis, LMFT.</p><p>Before each session they rated anxiety, insomnia, anger, depression and migraine/other from 0 to 10. Absent sessions are excluded rather than scored as zero. Improvement is each person’s final attended session against their first. One participant reported zero symptoms at every session and can’t be expressed as a change, so 26 of 28 is out of 28.</p></div>'),
              ("m-limits", "Limitations", "Read the numbers through these",
               '<div class="prose flow"><p>No control group. Self-reported symptoms, some from children, asked by people they live with. A small sample and a short window; only 8 reached a seventh session. Unevenly spaced sessions. And a composite score that under-reads improvement in people whose baseline was suppressed by emotional numbing.</p></div>'),
          ] + EV_ITEMS, "The method, the limits, and every figure on this site.")
          + '<section class="after"><div class="isbox"><p class="lbl">Sources</p><ul class="rt-list" style="width:100%">'
          + "<li>Restore the Last, <em>El Salvador case study</em> (practitioner’s session records, autumn 2022)</li>"
          + "<li>CalmWaves, <em>Regulate First</em> white paper and funder brief (April 2026)</li>"
          + '<li><a href="https://researchers.mq.edu.au/en/publications/child-trauma-exposure-and-subsequent-emotional-functioning-in-el-/">Johnco et al. (2020)</a>, child trauma exposure in El Salvador (57% figure)</li>'
          + "<li>Better Care Network, “Violence Against Children in El Salvador” (2019)</li></ul></div></section>"
          + handoff({"href": "room.html", "t": "In the room"}, {"href": M["partners"], "n": "", "t": "Talk to us", "q": "Partner with Restore the Last."}))

PAGES = {
    "index.html": (M["title"], " ".join(FR["short"]), front),
    "story.html": ("The story · Regulate First in El Salvador", "A children’s home in El Salvador, a twelve-year-old boy, and 23 days of tracked direct neurofeedback.", story_page("story", story_after)),
    "regulate.html": ("Regulate first · What it means", "The CalmWaves Regulate First approach: calm the nervous system first, add support where it fits, let the person lead.", story_page("regulate", reg_after)),
    "evidence.html": ("The evidence · 29 people, 23 days", "Average symptoms fell 49% after one session and 74% by the last. Session by session, symptom by symptom.", story_page("evidence", ev_after)),
    "room.html": ("In the room · What the numbers can’t show", "The boy who laughed, the teacher who didn’t mention it, the study’s limits, and what comes next.", story_page("room", room_after)),
    "record.html": ("The full record · Regulate First in El Salvador", "Every number, the method, the limits and the sources behind the El Salvador story.", record),
}
for fn, (title, desc, main) in PAGES.items():
    (OUT / fn).write_text(frame(fn, title, desc, main))
    print(fn)
