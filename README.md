# redesignrecords.com

Static website for Redesign Records, served by GitHub Pages.

- `index.html`: the whole site (HTML, CSS and JS in one file)
- `covers/`: release covers (800 px, black and white)
- `assets/`: logo and the audio teaser

To feature a new release:
1. Add `covers/rrNNN.jpg` (800 px, black and white) and a short MP3 teaser in `assets/`.
2. In `index.html`, update the Latest section, the hero sound button, the `<audio>` source and the ticker.
3. If the cover photo location is known, add a row to the Places list and a pin to the map (`#places`). Coastline data: IGN España via Who's On First, CC BY 4.0 (credit stays under the map).
4. Optional: a short black and white location loop as `assets/rrNNN-place.mp4` (480 px wide, about 2 MB) for the Places pin.

Island time: the stars, the moon and the footer clock follow the real sun and moon over Es Cubells. Everything is calculated in the browser.
