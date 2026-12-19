#!/usr/bin/env python3
"""Keeps the featured release on the homepage current.

The featured release is the newest release in data/catalogue.json that is out (date reached,
Ibiza time) and has a teaser and a cover on the site. This rewrites the static parts of
index.html that name it: meta/og/twitter tags, the menu link, the hero Play button, the
"latest" block, the teaser audio and the default track of the label radio.
The page's own script does the same switch in the browser at the release moment, so visitors
never wait for this daily rebuild; this script keeps the HTML right for crawlers and no-JS."""
import json, os, re
from datetime import datetime, timedelta, timezone

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


def released(r, now):
    tz = r.get("tz", "+01:00")
    sign = 1 if tz[0] == "+" else -1
    h, m = int(tz[1:3]), int(tz[4:6])
    start = datetime.fromisoformat(r["date"]).replace(
        tzinfo=timezone(sign * timedelta(hours=h, minutes=m)))
    return now >= start


def pick(releases, root, now):
    for r in releases:  # catalogue is newest first
        if not (r.get("page") and r.get("teaser") and r.get("date")):
            continue
        if not os.path.exists(os.path.join(root, "covers", r["cat"].lower() + ".jpg")):
            continue
        if released(r, now):
            return r
    return None


def sub1(pattern, repl, text, flags=0):
    new, n = re.subn(pattern, repl, text, count=1, flags=flags)
    if n != 1:
        raise SystemExit(f"featured.py: pattern not found: {pattern}")
    return new


def build(root, now=None):
    now = now or datetime.now(timezone.utc)
    data = json.load(open(os.path.join(root, "data", "catalogue.json"), encoding="utf-8"))
    r = pick(data["releases"], root, now)
    if not r:
        return
    cat, title, slug = r["cat"], r["title"], r["slug"]
    k = cat.lower()
    artist = " & ".join(r["artists"])
    d = datetime.fromisoformat(r["date"])
    nice = f"{d.day} {MONTHS[d.month - 1]} {d.year}"
    bp = r.get("beatport") or ""
    path = os.path.join(root, "index.html")
    html = open(path, encoding="utf-8").read()
    old = html

    desc = (f"Redesign Records is an underground techno label based on Ibiza, releasing music by "
            f"Sebastiaan Hooft. Out now: {title} ({cat}) on Beatport. Built for the underground.")
    html = sub1(r'<meta name="description" content="[^"]*">',
                f'<meta name="description" content="{desc}">', html)
    for p in ("og:description", "twitter:description"):
        attr = "property" if p.startswith("og") else "name"
        html = sub1(rf'<meta {attr}="{p}" content="[^"]*">',
                    f'<meta {attr}="{p}" content="Built for the underground. Out now: {title} by {artist}.">', html)
    for p in ("og:image", "twitter:image"):
        attr = "property" if p.startswith("og") else "name"
        html = sub1(rf'<meta {attr}="{p}" content="[^"]*">',
                    f'<meta {attr}="{p}" content="https://www.redesignrecords.com/covers/{k}.jpg">', html)
        html = sub1(rf'<meta {attr}="{p}:alt" content="[^"]*">',
                    f'<meta {attr}="{p}:alt" content="{cat} {artist}, {title} cover">', html)

    html = sub1(r'<a href="#latest"[^>]*>[^<]*</a>', f'<a href="#latest" id="navfeat">{title}</a>', html)
    html = sub1(r'aria-label="Play [^"]*">(<span class="pic")', rf'aria-label="Play {cat} {title}">\1', html)
    html = sub1(r'<b id="slabel">[^<]*</b>', f'<b id="slabel">Play {title}</b>', html)

    buy = (f'<a class="btn" data-buy="{k}" data-cls="btn" href="{bp}">Buy on Beatport</a>' if bp else
           f'<a class="btn" data-buy="{k}" data-cls="btn" href="https://www.beatport.com/label/redesign-records/99354">Redesign on Beatport</a>')
    block = (f'<!--feat-->\n'
             f'    <a class="kb cover rv" href="releases/{slug}/" aria-label="{cat} {title}, release page">'
             f'<img src="covers/{k}.jpg" alt="{cat} {artist}, {title} cover" width="800" height="800"></a>\n'
             f'    <div class="rv">\n'
             f'      <div class="cat">{cat}</div>\n'
             f'      <h2 class="ttl" style="--n:{len(title)}">{title}</h2>\n'
             f'      <p class="who">{artist}</p>\n'
             f'      <div class="date">Released {nice}</div>\n'
             f'      <div class="btns">\n'
             f'        {buy}\n'
             f'        <a class="btn ghost" href="releases/{slug}/">Release info</a>\n'
             f'      </div>\n'
             f'    </div>\n'
             f'    <!--/feat-->')
    html = sub1(r'<!--feat-->.*?<!--/feat-->', lambda m: block, html, flags=re.S)
    html = sub1(r'<audio id="aud" src="assets/[^"]*"', f'<audio id="aud" src="assets/{r["teaser"]}"', html)
    html = sub1(r"let curT='[a-z0-9-]+';", f"let curT='{slug}';", html)

    if html != old:
        open(path, "w", encoding="utf-8").write(html)


if __name__ == "__main__":
    build(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
