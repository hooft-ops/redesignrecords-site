# redesignrecords.com

Static website for Redesign Records, served by GitHub Pages.

- `index.html`: the whole site (HTML, CSS and JS in one file)
- `covers/`: release covers (800 px, black and white)
- `assets/`: logo and the audio teaser

To feature a new release:
1. Add `covers/rrNNN.jpg` (800 px, black and white) and a short MP3 teaser in `assets/`. Also add a 128 px copy as `covers/thumbs/rrNNN.jpg` (used in the Places list and the now-playing row).
2. In `index.html`, update the Latest section, the menu link, the hero sound button (`curT`), the `<audio>` source, the ticker, the meta description, og/twitter image and the JSON-LD.
3. If the cover photo location is known, add a row to the Places list and a pin to the map (`#places`). Coastline data: IGN España via Who's On First, CC BY 4.0 (credit stays under the map).
4. Optional: a short black and white location loop as `assets/rrNNN-place.mp4` (480 px wide, about 2 MB) for the Places pin.

Island time: the stars and the moon follow the real sun and moon over Es Cubells. Everything is calculated in the browser.

Buy buttons: every Beatport button for a new release is driven by `REL` in `index.html` (search for `// release status`). Per release: `url` is the track page on Beatport (one link; Beatport itself switches between pre-order, exclusive and on sale), plus the dates as entered in AMPsuite: `out` (release date), `preorderFrom` and `exclusiveUntil`. Without a URL, or before the pre-order date, the button reads "Soon on Beatport" and can't be clicked. Then "Pre-order on Beatport", from the release date "Beatport exclusive" until `exclusiveUntil`, then "Buy on Beatport".

Label data (`data/catalogue.json`) is the single source for the release pages (`releases/`), the label facts page `/label/` (not in the menu, open to everyone), `/llms.txt`, `/llms-full.txt`, `/catalogue.json` and `sitemap.xml`. Edit the JSON and run `python3 tools/build.py`. A GitHub Action (`.github/workflows/build.yml`) also runs it on every push to `data/` or `tools/` and once a day, so release-day texts switch by themselves.

For a new release: add it at the top of `releases` in `data/catalogue.json` with `"page": true` (cover and teaser as above), drop `"page"` from the oldest of the three featured, and add the footer release links in `index.html`. Only enter facts you can source (Beatport for BPM, key and genre; plays only with a public tracklist). Never describe how a track sounds. The Beatport button on each page follows the same date rules as `REL`.

Release data in `RELEASES`: BPM, key (with Camelot) and length as Beatport lists them; `played` only from a public tracklist (DJ, show, tracklist URL). A `.ics` calendar file is written for unreleased releases.
