# Island countries quiz

A browser quiz for learning island countries and territories by outline and by location.

- `index.html`: the quiz page (Outline, Location and Study sheet modes)
- `maps.json`: location charts, one per island (Natural Earth data)
- `img/`: one outline PNG per island
- `data.js`: `maps.json` and `img/` bundled for the page (generated, see below)
- `manifest.webmanifest`, `sw.js`, `icons/`, `fonts/`: make it an installable, offline web app

## Run it locally

Open `index.html` in a browser; no server needed. The page reads its outlines and
charts from `data.js`, because browsers block `fetch()` and CSS mask images on `file://` pages.
After changing `maps.json` or anything in `img/`, rebuild it:

    python3 scripts/bundle.py

## Install on iPhone

Host the folder on any HTTPS address, open it in Safari, then Share > Add to Home Screen.
It opens full screen with its own icon, and after the first visit `sw.js` keeps every file
on the phone, so it works offline. When online it fetches updates in the background, and
they appear the next time the app opens. Add any new file the page needs to `FILES` in `sw.js`.

## Sources

- Outlines: cut from a set of silhouette sheets (`scripts/crop.py`).
  The 14 territories missing from the sheets are drawn from Natural Earth (`scripts/outline_ne.py`).
- Charts: Natural Earth admin-0 countries, 10m and 50m (`scripts/maps.py`), public domain.

The scripts are the one-off build steps; `scripts/icons.py` draws the app icons. They expect the sheets and the Natural Earth
GeoJSON at hard-coded paths, so check the paths at the top of each before rerunning.
`scripts/template.html` is an early draft of the page; `index.html` is the current version.
