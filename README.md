# CCCC Campus Map

Interactive campus map for Central Carolina Community College — all locations across Lee, Harnett, and Chatham counties.

## Features

- **2D Interactive Map** — Leaflet.js map with building markers, campus filter chips, and satellite/street toggle
- **Floor Plan Overlays** — SVG building floor plans overlaid on the map at zoom level 17+
- **Floor Plan Viewer** — Dedicated SVG viewer with building sidebar, zoom controls, and pin editing
- **People Lookup** — Search faculty/staff by building, department, campus, or name
- **Office Pins** — Room-level markers on floor plans showing who's in each office
- **3D Earth** — Link to Google Earth 3D view of all campuses

## Architecture

Standalone Flask app running on port 4300 alongside the work-notes app (port 4200).

- People search proxies to `work-notes /api/map/people` and `/api/map/floor-people`
- Static data (SVGs, campus_geo.json, campus_pins.json, office_pins.json) is self-contained
- Work-notes `/campus-map` redirects here

## Local Development

```bash
pip install -r requirements.txt
python app.py
# Open http://127.0.0.1:4300
```

Set `WORK_NOTES_URL` env var if work-notes is not on `http://127.0.0.1:4200`.

## Deployment (Jetson)

```bash
# As systemd user service
systemctl --user restart campus-map-web

# Or manually
gunicorn -c gunicorn.conf.py app:app
```

## Data Files

| File | Purpose |
|------|---------|
| `static/data/campus_geo.json` | Building locations, bounds, floor plan overlay configs |
| `static/data/campus_pins.json` | Building pins for SVG floor plan viewer |
| `static/data/office_pins.json` | Room-level coordinates for people pins |
| `static/data/floor-plans/*.svg` | 20 SVG floor plans extracted from campus PDFs |
