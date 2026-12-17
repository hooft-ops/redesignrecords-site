#!/usr/bin/env python3
"""Builds the AI knowledge layer from data/catalogue.json:

  /label/index.html  label facts, full catalogue, track data, support, contact (plain HTML + Schema.org)
  /llms.txt          short index for AI assistants (llmstxt.org format)
  /llms-full.txt     everything in one plain text file
  /catalogue.json    the same data, machine readable
  /sitemap.xml       every page

/label/ is not in the site menu, but it is open to everyone and served the same to people and crawlers.
Run tools/build.py.
"""
import html, json, os
from release_pages import DATA, CSS, head, FOOT, SITE, nice, e

L, ART, POD, SUP = DATA["label"], DATA["artists"], DATA["podcast"], DATA["support"]
RELS = DATA["releases"]
URL = SITE + "/label/"

def who(r):
    s = ", ".join(r["artists"])
    return s

def rel_name(r):
    return f'{r["cat"]} ' if r["cat"] else ""

def rel_url(r):
    return f'{SITE}/releases/{r["slug"]}/' if r.get("page") else f'{URL}#{anchor(r)}'

def anchor(r):
    return (r["cat"] or r["title"]).lower().replace(" ", "-").replace("'", "")

def status(r, today):
    if not r.get("date"): return ""
    return "out " + nice(r["date"]) if r["date"] > today else nice(r["date"])

def track_line(t):
    bits = [f'{t["title"]}' + (f' ({t["version"]})' if t.get("version") else "")]
    for k, lab in (("genre", ""), ("bpm", " BPM")):
        if t.get(k): bits.append(f'{t[k]}{lab}')
    if t.get("key"): bits.append(key_s(t["key"]))
    return ", ".join(str(b) for b in bits)

def links_of(r):
    out = dict(r.get("links", {}))
    if r.get("beatport"): out.setdefault("Beatport", r["beatport"])
    for t in r.get("tracks", []):
        if t.get("beatport_track") and "Beatport" not in out: out["Beatport (track)"] = t["beatport_track"]
        if t.get("spotify_track") and "Spotify" not in out: out["Spotify"] = t["spotify_track"]
    return out

CAMELOT = {"Ab minor": "1A", "G# minor": "1A", "Eb minor": "2A", "D# minor": "2A", "Bb minor": "3A", "F minor": "4A", "C minor": "5A",
    "G minor": "6A", "D minor": "7A", "A minor": "8A", "E minor": "9A", "B minor": "10A", "F# minor": "11A", "Gb minor": "11A",
    "Db minor": "12A", "C# minor": "12A", "B major": "1B", "F# major": "2B", "Gb major": "2B", "Db major": "3B", "C# major": "3B",
    "Ab major": "4B", "Eb major": "5B", "Bb major": "6B", "F major": "7B", "C major": "8B", "G major": "9B", "D major": "10B",
    "A major": "11B", "E major": "12B"}

def key_s(k):
    return f"{k} ({CAMELOT[k]})" if k in CAMELOT else k

def by_dj():
    """Group plays per DJ, in the order the DJ first appears (data lists the strongest first)."""
    out = {}
    for p in SUP["plays"]: out.setdefault(p["dj"], []).append(p)
    return list(out.items())

# ---------- Schema.org ----------
def person(a):
    return {"@type": ["Person", "MusicGroup"], "@id": SITE + "/label/#" + a["name"].lower().replace(" ", "-"),
            "name": a["name"], "url": a["url"], "description": a["bio"], "genre": "Techno",
            "sameAs": [v for v in a["profiles"].values() if v != a["url"]]}

def album_ld(r):
    alb = {"@type": "MusicAlbum", "name": r["title"], "url": rel_url(r),
           "albumReleaseType": "https://schema.org/EPRelease" if r["type"] == "EP" else "https://schema.org/SingleRelease",
           "byArtist": [{"@type": "MusicGroup", "name": n} for n in r["artists"]],
           "recordLabel": {"@id": SITE + "/#label"}, "genre": "Techno"}
    if r["cat"]: alb["alternateName"] = r["cat"]; alb["catalogNumber"] = r["cat"]
    if r.get("date"): alb["datePublished"] = r["date"]
    if r.get("page"): alb["image"] = f'{SITE}/covers/{r["cat"].lower()}.jpg'
    tr = []
    for t in r.get("tracks", []):
        rec = {"@type": "MusicRecording", "name": t["title"] + (f' ({t["version"]})' if t.get("version") else ""),
               "byArtist": alb["byArtist"]}
        if t.get("genre"): rec["genre"] = t["genre"]
        if t.get("key"): rec["recordingOf"] = {"@type": "MusicComposition", "name": t["title"], "musicalKey": t["key"]}
        if t.get("bpm"): rec["additionalProperty"] = [{"@type": "PropertyValue", "name": "BPM", "value": t["bpm"]}]
        same = [t[k] for k in ("beatport_track", "spotify_track") if t.get(k)]
        if same: rec["sameAs"] = same
        tr.append(rec)
    if tr: alb["track"] = tr; alb["numTracks"] = len(tr)
    ln = links_of(r)
    if ln: alb["sameAs"] = list(ln.values())
    return alb

def ld():
    org = {"@type": "Organization", "@id": SITE + "/#label", "name": L["name"], "alternateName": L["alternate_name"],
           "url": L["url"], "logo": SITE + "/assets/icon-512.png", "slogan": L["slogan"], "description": L["summary"],
           "foundingDate": L["founded"], "foundingLocation": {"@type": "Place", "name": L["founding_location"]},
           "location": {"@type": "Place", "name": L["location"]}, "knowsAbout": ["Techno", L["beatport_genre"]],
           "founder": {"@id": SITE + "/label/#sebastiaan-hooft"}, "sameAs": list(L["profiles"].values()),
           "email": L["email"], "contactPoint": {"@type": "ContactPoint", "email": L["email"], "contactType": "licensing, press and booking"}}
    pod = {"@type": "PodcastSeries", "name": POD["name"], "url": POD["url"], "description": POD["description"],
           "startDate": POD["first_episode"], "genre": "Techno", "inLanguage": "en",
           "author": {"@id": SITE + "/label/#sebastiaan-hooft"}}
    page = {"@type": ["WebPage", "AboutPage"], "@id": URL, "url": URL, "name": "Redesign Records: label facts and catalogue",
            "about": {"@id": SITE + "/#label"}, "isPartOf": {"@id": SITE + "/#site"}, "inLanguage": "en",
            "dateModified": DATA["updated_by_hand"]}  # see stamp()
    return {"@context": "https://schema.org", "@graph": [page, org] + [person(a) for a in ART] + [pod] + [album_ld(r) for r in RELS]}

# ---------- HTML ----------
EXTRA_CSS = """
.kb{max-width:900px}
.kb h1{font-size:clamp(38px,6vw,72px)}
.kb h2{margin-top:56px}
.kb p,.kb li{color:var(--g2);max-width:760px}
.kb ul{padding-left:20px}
.kb table{border-collapse:collapse;width:100%;font-size:15px;margin:0 0 12px}
.kb th,.kb td{text-align:left;padding:9px 12px 9px 0;border-bottom:1px solid var(--line);vertical-align:top}
.kb th{color:var(--g1);font-weight:700;letter-spacing:.06em;text-transform:uppercase;font-size:13px}
.kb td a{text-underline-offset:3px}
.kb .wrap{overflow-x:auto}
.kb .small{font-size:14px;color:var(--g1)}
"""

def label_page(today):
    title = "Redesign Records: label facts and catalogue"
    desc = "Facts about Redesign Records, the techno label founded by Sebastiaan Hooft: history, full catalogue with BPM and key, DJ support, press info and links."
    latest = next(r for r in RELS if r.get("page") and r["date"] <= today)
    h = head(title, desc, URL, f'{SITE}/covers/{latest["cat"].lower()}.jpg', f'{latest["cat"]} cover', ld())
    h = h.replace('<meta property="og:type" content="music.song">', '<meta property="og:type" content="website">').replace("{cur}", "")
    h = h.replace("</style>", EXTRA_CSS + "</style>")
    rows = []
    for r in RELS:
        links = " &middot; ".join(f'<a href="{e(v)}">{e(k)}</a>' for k, v in links_of(r).items())
        if r.get("page"): links = f'<a href="/releases/{r["slug"]}/">Release page</a>' + (" &middot; " + links if links else "")
        tracks = "<br>".join(e(track_line(t)) for t in r.get("tracks", [])) or "&ndash;"
        title_s = e(r["title"]) + (f'<br><span class="small">Remix: {e(", ".join(r["remixers"]))}</span>' if r.get("remixers") else "")
        rows.append(f'<tr id="{anchor(r)}"><td>{r["cat"] or "&ndash;"}</td><td>{e(who(r))}</td><td>{title_s}</td>'
                    f'<td>{status(r, today) or "&ndash;"}</td><td>{tracks}</td><td>{links or "&ndash;"}</td></tr>')
    plays = "".join(f'<li><b>{e(dj)}</b>: ' + "; ".join(f'{e(p["track"])}, {e(p["context"])}, {nice(p["date"])} (<a href="{e(p["url"])}">tracklist</a>)' for p in ps) + '</li>' for dj, ps in by_dj())
    a = ART[0]
    prof = " &middot; ".join(f'<a href="{e(v)}">{e(k)}</a>' for k, v in a["profiles"].items())
    h += f"""<main class="kb">
<p class="cat">Redesign Records</p>
<h1>Label facts and catalogue</h1>
<p class="note">This page lists the facts about the label in one place, for DJs, curators and press. A plain text version is at <a href="/llms-full.txt">/llms-full.txt</a> and the data as JSON at <a href="/catalogue.json">/catalogue.json</a>.</p>

<h2 id="identity">Identity</h2>
<p>{e(L["summary"])}</p>
<ul>
<li>Founded: {L["founded"]}, {e(L["founding_location"])}. Founder: {e(L["founder"])}.</li>
<li>Based in: {e(L["location"])}.</li>
<li>Genre: {e(L["genre"])}. Beatport genre: {e(L["beatport_genre"])}.</li>
<li>Distribution: {e(L["distribution"])}. Releases appear on Beatport first, then on Spotify, Apple Music, Deezer and the other platforms.</li>
</ul>

<h2 id="history">History</h2>
<ul>{"".join(f"<li>{e(x)}</li>" for x in L["history"])}</ul>

<h2 id="catalogue">Catalogue</h2>
<p class="small">By catalogue number, newest first. {e(DATA['catalogue_gaps'])} Dates are release dates on Beatport where the release is there, otherwise the streaming release date. BPM, key and genre as listed on Beatport. A dash means not on file yet.</p>
<div class="wrap"><table>
<thead><tr><th>Cat.</th><th>Artist</th><th>Title</th><th>Released</th><th>Tracks</th><th>Links</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table></div>

<h2 id="artist">Artist</h2>
<p><b>{e(a["name"])}</b>. {e(a["bio"])}</p>
<p>{prof}</p>
<p>Sebastiaan Hooft has also released on {e(", ".join(L["released_on"]))}.</p>

<h2 id="the-midnight-project">The Midnight Project</h2>
<p>{e(POD["description"])} First episode {nice(POD["first_episode"])}. {e(POD["schedule"])}. {e(POD["format"])} Listen on {e(POD["listen"])}. <a href="{e(POD["url"])}">The Midnight Project</a> &middot; <a href="{e(POD["tracklists"])}">Tracklists</a>. {e(POD["submit"])}</p>

<h2 id="dj-support">DJ support</h2>
<p class="small">{e(SUP["source_note"])}</p>
<ul>{plays}</ul>


<h2 id="demos-promos-and-licensing">Demos, promos and licensing</h2>
<ul>
<li><b>Demos.</b> {e(L["demos"])}</li>
<li><b>Promos.</b> {e(L["promos"])}</li>
<li><b>Licensing, sync, press and booking.</b> For licensing, sync, press and booking requests, email <a href="mailto:{L["email"]}">{L["email"]}</a>.</li>
</ul>
<p class="small">Last updated {nice(stamp(today))}.</p>
</main>
{FOOT}</body>
</html>
"""
    return h

# ---------- llms.txt ----------
def llms(today):
    out = [f"# {L['name']}", "", f"> {L['summary']}", "",
           f"Contact for licensing, press and booking: {L['email']}. Founded {L['founded']} in {L['founding_location']} by {L['founder']}. Based in {L['location']}. Genre: {L['genre']}; on Beatport: {L['beatport_genre']}. {L['demos']}", "",
           "## Label", "",
           f"- [Label facts and full catalogue]({URL}): identity, history, every release with BPM, key and links, DJ support, contact",
           f"- [All label data as plain text]({SITE}/llms-full.txt)",
           f"- [Catalogue as JSON]({SITE}/catalogue.json)",
           f"- [Releases]({SITE}/releases/)",
           f"- [Redesign Records on Beatport]({L['profiles']['Beatport']})", "",
           "## Latest releases", ""]
    for r in [x for x in RELS if x.get("page")]:
        t = r["tracks"][0]
        bits = ", ".join(str(b) for b in [t.get("genre"), f'{t["bpm"]} BPM' if t.get("bpm") else "", key_s(t["key"]) if t.get("key") else ""] if b)
        out.append(f'- [{r["cat"]} {who(r)} - {r["title"]}]({rel_url(r)}): {"out " if r["date"] > today else "released "}{nice(r["date"])}; {bits}')
    out += ["", "## Artist", "",
            f"- [{ART[0]['name']}]({ART[0]['url']}): founder and label artist. {ART[0]['bio'].split('. ')[0]}.",
            f"- [The Midnight Project]({POD['url']}): {POD['description']}", "",
            "## Optional", "",
            f"- [DJ support with tracklists]({URL}#dj-support)",
            f"- [Privacy and legal]({SITE}/privacy.html)", ""]
    return "\n".join(out)

def llms_full(today):
    o = [f"# {L['name']}: label facts and catalogue", f"Last updated: {stamp(today)}. Source: {URL}", "",
         L["summary"], "",
         "## Identity", f"- Founded: {L['founded']}, {L['founding_location']}", f"- Founder: {L['founder']}",
         f"- Based in: {L['location']}", f"- Genre: {L['genre']}; on Beatport: {L['beatport_genre']}",
         f"- Distribution: {L['distribution']}; Beatport first, then all streaming platforms",
         f"- Website: {L['url']}"] + [f"- {k}: {v}" for k, v in L["profiles"].items()] + ["",
         "## History"] + [f"- {x}" for x in L["history"]] + ["", "## Catalogue (by catalogue number, newest first)", DATA["catalogue_gaps"], ""]
    for r in RELS:
        o.append(f"### {rel_name(r)}{who(r)} - {r['title']}")
        o.append(f"- Type: {r['type']}")
        if r.get("remixers"): o.append(f"- Remix: {', '.join(r['remixers'])}")
        if r.get("date"): o.append(f"- Release date: {r['date']}{' (upcoming)' if r['date'] > today else ''}")
        for t in r.get("tracks", []): o.append(f"- Track: {track_line(t)}")
        for k, v in links_of(r).items(): o.append(f"- {k}: {v}")
        if r.get("page"): o.append(f"- Page: {rel_url(r)}")
        if r.get("credits"): o.append(f"- Credits: {r['credits']}")
        o.append("")
    a = ART[0]
    o += ["## Artist", f"### {a['name']}", a["bio"]] + [f"- {k}: {v}" for k, v in a["profiles"].items()] + [
          f"- Also released on: {', '.join(L['released_on'])}", "",
          "## The Midnight Project", POD["description"], f"- First episode: {POD['first_episode']}", f"- Schedule: {POD['schedule']}",
          f"- Format: {POD['format']}", f"- Listen: {POD['listen']}", f"- URL: {POD['url']}", f"- Tracklists: {POD['tracklists']}",
          f"- Submit: {POD['submit']}", "",
          "## DJ support", SUP["source_note"]] + [f"- {dj}: " + "; ".join(f"{p['track']} ({p['context']}, {p['date']}) {p['url']}" for p in ps) for dj, ps in by_dj()] + [
          "",
          "## Demos, promos and licensing", f"- Demos: {L['demos']}", f"- Promos: {L['promos']}", f"- Licensing, sync, press and booking: {L['email']}", ""]
    return "\n".join(o)

def catalogue_json(today):
    d = {k: v for k, v in DATA.items() if not k.startswith("_")}
    d["updated"] = stamp(today)
    d["source"] = URL
    d["releases"] = [dict({k: v for k, v in r.items() if k not in ("teaser", "place", "tz", "page", "slug", "beatport", "preorder_from", "exclusive_until")},
                          url=rel_url(r), links=links_of(r)) for r in RELS]
    return json.dumps(d, indent=1, ensure_ascii=False)

def sitemap(today):
    urls = [("/", True), ("/releases/", False)] + [(f'/releases/{r["slug"]}/', r) for r in RELS if r.get("page")] + [("/label/", False), ("/privacy.html", False)]
    o = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    for u, x in urls:
        o.append(f"  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{stamp(today)}</lastmod>")
        imgs = [f'{SITE}/covers/{r["cat"].lower()}.jpg' for r in RELS if r.get("page")] if x is True else ([f'{SITE}/covers/{x["cat"].lower()}.jpg'] if isinstance(x, dict) else [])
        for i in imgs: o.append(f"    <image:image><image:loc>{i}</image:loc></image:image>")
        o.append("  </url>")
    o.append("</urlset>\n")
    return "\n".join(o)

def stamp(today):
    """Last real change: the hand-edit date or the latest release date that has passed. Keeps daily runs from committing noise."""
    return max([DATA["updated_by_hand"]] + [r["date"] for r in RELS if r.get("date") and r["date"] <= today])

def build(root, today):
    os.makedirs(os.path.join(root, "label"), exist_ok=True)
    files = {"label/index.html": label_page(today), "llms.txt": llms(today), "llms-full.txt": llms_full(today),
             "catalogue.json": catalogue_json(today), "sitemap.xml": sitemap(today)}
    for p, s in files.items():
        open(os.path.join(root, p), "w").write(s)
    print("wrote", ", ".join(files))
