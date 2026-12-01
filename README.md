# GE Extraplot

A daily guessing game: see an Old School RuneScape item's Grand Exchange price history up to a
random cutoff, then draw how the price moved from there to today.

- `index.html` – the whole game (no build step, no dependencies besides Google Fonts).
- `data.js` – generated price data (`window.GE_DATA`), ~350 items, 2-day resolution, base64 icons.
- `build_data.py` – regenerates `data.js` from the OSRS Wiki real-time prices API (item list, volumes)
  and the Weird Gloop GE history API (full daily history). Python 3 standard library only.
- `.github/workflows/update-data.yml` – rebuilds `data.js` every day at 00:05 UTC and commits it.

## Run locally

    python build_data.py      # optional, refreshes data.js (~5 minutes)
    python -m http.server 8000
    # open http://localhost:8000

## Deploy

Any static host works. Recommended: push to GitHub, then connect the repo to Cloudflare Pages
(build command: none, output directory: `/`). Each daily data commit redeploys automatically.
GitHub Pages also works (Settings -> Pages -> deploy from branch `main`, folder `/`).

Data: OSRS Wiki / Weird Gloop. Please keep the descriptive User-Agent in `build_data.py`.
Not affiliated with Jagex.
