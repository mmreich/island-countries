# Island countries quiz

A browser quiz for learning island countries and territories by outline and by location.

- `index.html`: the quiz page (Outline, Location and Study sheet modes)
- `maps.json`: location charts, one per island (Natural Earth data)
- `img/`: one outline PNG per island

## Run it locally

`fetch()` needs a web server, so open it through one:

    python3 -m http.server 8000
    # then visit http://localhost:8000

## Sources

- Outlines: cut from a set of silhouette sheets (`scripts/crop.py`).
  The 14 territories missing from the sheets are drawn from Natural Earth (`scripts/outline_ne.py`).
- Charts: Natural Earth admin-0 countries, 10m and 50m (`scripts/maps.py`), public domain.

The scripts are the one-off build steps. They expect the sheets and the Natural Earth
GeoJSON at hard-coded paths, so check the paths at the top of each before rerunning.
`scripts/template.html` is an early draft of the page; `index.html` is the current version.
