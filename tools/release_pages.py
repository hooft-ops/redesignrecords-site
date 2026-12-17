#!/usr/bin/env python3
"""Builds the release pages: releases/index.html and releases/<slug>/index.html.

Data comes from data/catalogue.json (releases with "page": true). Run:  python3 tools/build.py
Dates and Beatport links follow AMPsuite, the same data as REL in index.html.
"""
import html, json, os
from datetime import date

SITE = "https://www.redesignrecords.com"
ARTIST = "Sebastiaan Hooft"
ARTIST_URL = "https://www.sebastiaanhooft.com/"
LABEL_BP = "https://www.beatport.com/label/redesign-records/99354"
TMP_URL = "https://www.sebastiaanhooft.com/the-midnight-project/"

DATA = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "catalogue.json")))
PLAYS = DATA["support"]["plays"]
CAMELOT = {"Ab minor": "1A", "Eb minor": "2A", "Bb minor": "3A", "F minor": "4A", "C minor": "5A", "G minor": "6A", "D minor": "7A",
    "A minor": "8A", "E minor": "9A", "B minor": "10A", "F# minor": "11A", "Db minor": "12A", "B major": "1B", "F# major": "2B",
    "Db major": "3B", "Ab major": "4B", "Eb major": "5B", "Bb major": "6B", "F major": "7B", "C major": "8B", "G major": "9B",
    "D major": "10B", "A major": "11B", "E major": "12B"}
def key_s(k):
    return f"{k} ({CAMELOT[k]})" if k in CAMELOT else k

def _rel(r):
    t = r["tracks"][0]
    p = next((x for x in PLAYS if x["track"] == r["title"]), None)
    return dict(r, out=r["date"], bpm=t.get("bpm", ""), key=key_s(t["key"]) if t.get("key") else "", length=t.get("length", ""),
                genre=t.get("genre", ""), played=(p["dj"], p["context"], p["url"]) if p else None)

# Releases with their own page (newest first), from data/catalogue.json. Edit the data there, then run tools/build.py.
RELEASES = [_rel(r) for r in DATA["releases"] if r.get("page")]

MONTHS = "January February March April May June July August September October November December".split()
def nice(d):
    y, m, dd = map(int, d.split("-")); return f"{dd} {MONTHS[m-1]} {y}"
e = html.escape

CSS = """@font-face{font-family:'Jost';font-weight:400;font-display:swap;src:url(/assets/fonts/jost-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'Jost';font-weight:700;font-display:swap;src:url(/assets/fonts/jost-latin-700-normal.woff2) format('woff2')}
@font-face{font-family:'Jost';font-weight:900;font-display:swap;src:url(/assets/fonts/jost-latin-900-normal.woff2) format('woff2')}
:root{color-scheme:dark;--g1:#9a9a9a;--g2:#cfcfcf;--line:#262626}
*{box-sizing:border-box}
html{background:#000;color:#fff;-webkit-text-size-adjust:100%}
body{margin:0;font:16px/1.55 Jost,"Futura","Century Gothic",system-ui,sans-serif;-webkit-font-smoothing:antialiased;overflow-x:clip}
a{color:inherit}
.grain{position:fixed;inset:-50%;z-index:50;pointer-events:none;opacity:.13;mix-blend-mode:overlay;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='240' height='240'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='1.1' numOctaves='3' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 1 0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");animation:grain .5s steps(1) infinite}
@keyframes grain{0%{transform:translate(0,0)}20%{transform:translate(-7%,4%)}40%{transform:translate(5%,-6%)}60%{transform:translate(-3%,8%)}80%{transform:translate(8%,2%)}}
header{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:18px max(5vw,20px);border-bottom:1px solid var(--line)}
header img{height:20px;width:auto;display:block}
header nav{display:flex;gap:22px;font-weight:700;font-size:14px;letter-spacing:.08em;text-transform:uppercase}
header nav a{text-decoration:none;color:var(--g2)}header nav a:hover,header nav a[aria-current]{color:#fff}
main{max-width:1180px;margin:0 auto;padding:clamp(32px,6vw,80px) max(5vw,20px)}
.crumb{font-size:14px;letter-spacing:.08em;font-weight:700;color:var(--g1);margin:0 0 28px;text-transform:uppercase}
.crumb a{text-decoration:none}.crumb a:hover{color:#fff}
.rel{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(28px,5vw,72px);align-items:start}
.rel>img{width:100%;height:auto;display:block;filter:grayscale(1)}
.cat{font-weight:700;letter-spacing:.08em;font-size:15px;color:var(--g1);margin:0 0 10px;text-transform:uppercase}
h1{font-weight:900;text-transform:uppercase;font-size:clamp(44px,8vw,96px);line-height:.92;margin:0 0 10px;letter-spacing:-.01em;overflow-wrap:anywhere}
.who{font-size:22px;margin:0 0 26px}
.who a{text-decoration:none}.who a:hover{text-decoration:underline}
dl{display:grid;grid-template-columns:max-content 1fr;gap:6px 22px;margin:0 0 30px;font-size:16px}
dt{color:var(--g1)}dd{margin:0}dd a{text-underline-offset:3px}dd a:hover{color:var(--g2)}
.btns{display:flex;flex-wrap:wrap;gap:12px;margin:0 0 30px}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 22px;background:#fff;color:#000;text-decoration:none;font:inherit;font-weight:700;letter-spacing:.05em;font-size:15px;border:1px solid #fff;border-radius:0;cursor:pointer}
.btn:hover{background:#000;color:#fff}
.btn.ghost{background:transparent;color:#fff}.btn.ghost:hover{background:#fff;color:#000}
.btn.soon{background:transparent;color:var(--g1);border-color:var(--line);cursor:default}
.note{color:var(--g2);font-size:16px;margin:0 0 14px;max-width:560px}
.note a{text-underline-offset:3px}
h2{font-weight:700;letter-spacing:.08em;font-size:15px;color:var(--g1);margin:0 0 18px;text-transform:uppercase}
.more{margin-top:clamp(56px,8vw,110px);border-top:1px solid var(--line);padding-top:32px}
.list{list-style:none;margin:0;padding:0;display:grid;gap:2px}
.list li{display:flex;flex-wrap:wrap;align-items:center;gap:12px 18px;border-bottom:1px solid var(--line);padding:12px 0}
.list a.ri{flex:1 1 280px;display:grid;grid-template-columns:64px 1fr;gap:18px;align-items:center;text-decoration:none}
.ra{display:flex;gap:10px;flex-wrap:wrap}
.btn.sm{min-height:40px;padding:0 16px;font-size:14px}
.list img{width:64px;height:64px;display:block;filter:grayscale(1)}
.list b{display:block;font-size:20px;text-transform:uppercase;letter-spacing:.02em}
.list span{color:var(--g1);font-size:15px}
.list a.ri:hover b{text-decoration:underline}
.big .list img{width:120px;height:120px}.big .list a.ri{grid-template-columns:120px 1fr}
footer{display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px 28px;padding:28px max(5vw,20px);border-top:1px solid var(--line);color:var(--g1);font-size:14px}
footer a{text-decoration:none}footer a:hover{color:#fff}
:focus-visible{outline:2px solid #fff;outline-offset:3px}
@media(max-width:760px){.rel{grid-template-columns:1fr}header nav{gap:14px;font-size:13px}header nav a+a{display:none}.list a.ri,.big .list a.ri{grid-template-columns:56px 1fr}.ra{padding-left:74px}.list img,.big .list img{width:56px;height:56px}}
@media(prefers-reduced-motion:reduce){.grain{animation:none}}"""

# Same rules as REL/relState in index.html
STATUS_JS = """<script>
document.querySelectorAll('[data-out]').forEach(el=>{const d=el.dataset,now=Date.now(),on=x=>x&&now>=Date.parse(x);let t,href;
if(now<Date.parse(d.out)){if(d.url&&on(d.pre)){t='Pre-order on Beatport';href=d.url}else t='Soon on Beatport'}
else if(d.excl&&now<Date.parse(d.excl)){t='Beatport exclusive';href=d.url||d.label}else{t='Buy on Beatport';href=d.url||d.label}
const n=document.createElement(href?'a':'span');n.className=href?d.cls:d.cls+' soon';n.textContent=t;if(href)n.href=href;else n.setAttribute('aria-disabled','true');el.replaceWith(n)});
document.querySelectorAll('[data-when]').forEach(el=>{if(Date.now()>=Date.parse(el.dataset.when))el.textContent=el.dataset.after});
const a=new Audio();a.preload='none';let cur=null;const setB=(b,on)=>{b.innerHTML=on?'&#10074;&#10074; Pause':'&#9654; Listen';b.setAttribute('aria-pressed',on)};
document.querySelectorAll('[data-src]').forEach(b=>b.addEventListener('click',()=>{if(cur===b&&!a.paused){a.pause();return}if(cur&&cur!==b)setB(cur,false);if(cur!==b){a.src=b.dataset.src;cur=b}a.play().catch(()=>{})}));
a.addEventListener('play',()=>cur&&setB(cur,true));a.addEventListener('pause',()=>cur&&setB(cur,false));a.addEventListener('ended',()=>cur&&setB(cur,false));
document.querySelectorAll('[data-hide-from]').forEach(el=>{if(Date.now()>=Date.parse(el.dataset.hideFrom))el.remove()});
</script>"""

def head(title, desc, url, img, img_alt, ld):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="music.song">
<meta property="og:site_name" content="Redesign Records">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="800">
<meta property="og:image:height" content="800">
<meta property="og:image:alt" content="{e(img_alt)}">
<meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{img}">
<meta name="theme-color" content="#000000">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/jost-latin-900-normal.woff2" as="font" type="font/woff2" crossorigin>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>
{CSS}
</style>
</head>
<body>
<div class="grain" aria-hidden="true"></div>
<header><a href="/" aria-label="Redesign Records, home"><img src="/assets/redesign-logo-white.png" alt="Redesign" width="1400" height="286"></a>
<nav aria-label="Main"><a href="/releases/"{{cur}}>Releases</a><a href="/#midnight">The Midnight Project</a></nav></header>
"""

FOOT = f"""<footer><span>Redesign Records &middot; Built for the underground. &middot; Es Cubells, Ibiza</span><span><a href="{LABEL_BP}">Beatport</a> &middot; <a href="https://www.instagram.com/redesignrecords/">Instagram</a> &middot; <a href="/privacy.html">Privacy &amp; legal</a> &middot; No cookies. No trackers.</span></footer>
"""

LABEL_LD = {"@type": "Organization", "@id": SITE + "/#label", "name": "Redesign Records", "url": SITE + "/"}
ARTIST_LD = {"@type": "Person", "name": ARTIST, "url": ARTIST_URL}

def status_span(r, today, cls="btn ghost"):
    data = (f'data-out="{r["out"]}T00:00:00{r["tz"]}" data-url="{e(r["beatport"])}" '
            f'data-pre="{r["preorder_from"]}" data-excl="{r["exclusive_until"]}" data-label="{LABEL_BP}"')
    if r["beatport"] and r["out"] <= today:  # works without JS too
        return f'<a class="{cls}" href="{e(r["beatport"])}" data-cls="{cls}" {data}>Buy on Beatport</a>'
    return f'<span class="{cls} soon" data-cls="{cls}" {data}>Soon on Beatport</span>'

def row(r, today, acts=True):
    out = r["out"] <= today
    link = (f'<a class="ri" href="/releases/{r["slug"]}/"><img src="/covers/thumbs/{r["cat"].lower()}.jpg" alt="" width="128" height="128" loading="lazy">'
            f'<div><b>{e(r["title"])}</b><span>{r["cat"]} &middot; {ARTIST} &middot; {"Released" if out else "Out"} {nice(r["out"])}</span></div></a>')
    if not acts:
        return f'<li>{link}</li>'
    return (f'<li>{link}<div class="ra"><button class="btn ghost sm" data-src="/assets/{r["teaser"]}" aria-pressed="false" '
            f'aria-label="Listen to {e(r["title"])}">&#9654; Listen</button>{status_span(r, today, "btn ghost sm")}</div></li>')

def ics(r):
    d0 = r["out"].replace("-", ""); y, m, d = map(int, r["out"].split("-"))
    from datetime import date as D, timedelta
    d1 = (D(y, m, d) + timedelta(days=1)).strftime("%Y%m%d")
    return ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Redesign Records//redesignrecords.com//EN\r\nCALSCALE:GREGORIAN\r\n"
            f"BEGIN:VEVENT\r\nUID:{r['cat'].lower()}@redesignrecords.com\r\nDTSTAMP:20261216T000000Z\r\n"
            f"DTSTART;VALUE=DATE:{d0}\r\nDTEND;VALUE=DATE:{d1}\r\n"
            f"SUMMARY:{ARTIST} - {r['title']} ({r['cat']}) out on Beatport\r\nURL:{SITE}/releases/{r['slug']}/\r\n"
            "DESCRIPTION:Redesign Records. Built for the underground.\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n")

def facts(r):
    rows = [("Genre", r["genre"]), ("BPM", str(r["bpm"]) if r["bpm"] else ""), ("Key", r["key"]), ("Length", r["length"])]
    out = "".join(f"<dt>{k}</dt><dd>{e(v)}</dd>\n" for k, v in rows if v)
    if r.get("played"):
        dj, show, url = r["played"]
        out += f'<dt>Played by</dt><dd>{e(dj)}, <a href="{e(url)}">{e(show)}</a></dd>\n'
    return out

def cal(r, today):
    if r["out"] <= today:
        return ""
    return (f'<a class="btn ghost" href="/releases/{r["slug"]}/{r["slug"]}.ics" download data-hide-from="{r["out"]}T00:00:00{r["tz"]}">+ Calendar</a>')

def recording_ld(t):
    name = f'{t["title"]} ({t["version"]})' if t.get("version") else t["title"]
    rec = {"@type": "MusicRecording", "name": name, "byArtist": ARTIST_LD, "genre": t.get("genre") or "Techno",
           "recordingOf": {"@type": "MusicComposition", "name": t["title"], "composer": ARTIST_LD}}
    if t.get("key"): rec["recordingOf"]["musicalKey"] = t["key"]
    if t.get("bpm"): rec["additionalProperty"] = [{"@type": "PropertyValue", "name": "BPM", "value": t["bpm"]}]
    same = [t[k] for k in ("beatport_track", "spotify_track") if t.get(k)]
    if same: rec["sameAs"] = same
    return rec

def listen_links(r):
    links = [(k, v) for k, v in r.get("links", {}).items() if k != "Beatport"]
    if not links: return ""
    return '<p class="note">Also on ' + " &middot; ".join(f'<a href="{e(v)}">{e(k)}</a>' for k, v in links) + "</p>\n"

def release_page(i, r, today):
    url = f'{SITE}/releases/{r["slug"]}/'
    img = f'{SITE}/covers/{r["cat"].lower()}.jpg'
    out = r["out"] <= today
    when = nice(r["out"])
    desc = f'{r["title"]} by {ARTIST}, {r["cat"]} on Redesign Records. Techno single, {"released" if out else "out"} {when}.'
    title = f'{r["title"]} by {ARTIST} ({r["cat"]}) | Redesign Records'
    alb = {"@type": "MusicAlbum", "@id": url + "#release", "name": r["title"], "alternateName": r["cat"],
           "albumReleaseType": "https://schema.org/SingleRelease", "byArtist": ARTIST_LD, "recordLabel": LABEL_LD,
           "datePublished": r["out"], "image": img, "genre": "Techno", "url": url, "numTracks": 1,
           "track": [recording_ld(t) for t in r["tracks"]]}
    if r.get("links"): alb["sameAs"] = list(r["links"].values())
    ld = {"@context": "https://schema.org", "@graph": [alb, {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Redesign Records", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Releases", "item": SITE + "/releases/"},
        {"@type": "ListItem", "position": 3, "name": f'{r["cat"]} {r["title"]}', "item": url}]}]}
    others = [x for x in RELEASES if x is not r]
    state = "Out now" if out else f"Out {when}"
    h = head(title, desc, url, img, f'{r["cat"]} {ARTIST}, {r["title"]} cover', ld).replace("{cur}", "")
    h += f"""<main>
<p class="crumb"><a href="/releases/">Releases</a> / {r["cat"]}</p>
<article class="rel">
<img src="/covers/{r["cat"].lower()}.jpg" alt="{r["cat"]} {ARTIST}, {e(r["title"])} cover" width="800" height="800">
<div>
<p class="cat" data-when="{r["out"]}T00:00:00{r["tz"]}" data-after="{r["cat"]} &middot; Out now">{r["cat"]} &middot; {state}</p>
<h1>{e(r["title"])}</h1>
<p class="who"><a href="{ARTIST_URL}">{ARTIST}</a></p>
<dl>
<dt>Track</dt><dd>{e(r["title"])} (Original Mix)</dd>
{facts(r)}<dt>Release date</dt><dd>{when}</dd>
<dt>Label</dt><dd>Redesign Records</dd>
<dt>Cover</dt><dd>Shot on Ibiza, {r["place"]}</dd>
</dl>
<div class="btns"><button class="btn ghost" data-src="/assets/{r["teaser"]}" aria-pressed="false">&#9654; Listen</button>{status_span(r, today)}{cal(r, today)}</div>
{listen_links(r)}<p class="note">Sebastiaan Hooft hosts <a href="{TMP_URL}">The Midnight Project</a>, a weekly techno discovery podcast. New episode every Wednesday, 6:00 CET.</p>
</div>
</article>
<section class="more" aria-labelledby="more"><h2 id="more">Also on Redesign</h2>
<ul class="list">{"".join(row(x, today, False) for x in others)}</ul>
<p class="note" style="margin-top:22px"><a href="{LABEL_BP}">The full catalogue on Beatport &nearr;</a></p>
</section>
</main>
{FOOT}{STATUS_JS}
</body>
</html>
"""
    return h

def hub(today):
    url = SITE + "/releases/"
    desc = "All releases on Redesign Records, the techno label founded by Sebastiaan Hooft in 2015. Built for the underground."
    title = "Releases | Redesign Records"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url, "name": title, "url": url, "isPartOf": {"@id": SITE + "/#site"},
         "about": LABEL_LD},
        {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": f'{SITE}/releases/{r["slug"]}/', "name": f'{r["cat"]} {r["title"]}'}
            for i, r in enumerate(RELEASES)]}]}
    h = head(title, desc, url, f'{SITE}/covers/{RELEASES[0]["cat"].lower()}.jpg', "Redesign Records release cover", ld)
    h = h.replace('<meta property="og:type" content="music.song">', '<meta property="og:type" content="website">').replace("{cur}", ' aria-current="page"')
    h += f"""<main class="big">
<p class="cat">Redesign Records</p>
<h1>Releases</h1>
<p class="note" style="margin-bottom:36px">Built for the underground.</p>
<ul class="list">{"".join(row(r, today) for r in RELEASES)}</ul>
<p class="note" style="margin-top:28px"><a href="{LABEL_BP}">Earlier releases: the full catalogue on Beatport &nearr;</a></p>
</main>
{FOOT}{STATUS_JS}
</body>
</html>
"""
    return h

def build(root, today):
    os.makedirs(os.path.join(root, "releases"), exist_ok=True)
    open(os.path.join(root, "releases", "index.html"), "w").write(hub(today))
    for i, r in enumerate(RELEASES):
        d = os.path.join(root, "releases", r["slug"]); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w").write(release_page(i, r, today))
        if r["out"] > today:
            open(os.path.join(d, r["slug"] + ".ics"), "w", newline="").write(ics(r))
    print("wrote", 1 + len(RELEASES), "release pages")

if __name__ == "__main__":
    build(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."), date.today().isoformat())
