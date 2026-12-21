# Ski Difficulty

A web app that rates ski runs from terrain data and compares the result with each run's official color.

**Live:** https://ski-difficulty-production.up.railway.app/

## What it does

- Scores each run on maximum slope, average slope, elevation, and vertical drop, with weights you set.
- Predicts a normalized run color from real terrain and topographical data and compares it with the official color.
- Covers 27 large U.S. ski resorts.

## Architecture

```mermaid
flowchart TD
    Browser["Browser: tools/templates/index.html, weight sliders, client-side classification"] -->|"GET /api/resorts, GET /api/trails"| App[tools/app.py FastAPI app]
    Browser -->|POST /api/refresh| App
    App --> Mem[(in-memory cache)]
    App --> Cache[tools/cache.py]
    Cache --> Disk[("cache/resort_id.json, 27 committed files")]
    App -->|cache miss| Trails[tools/fetch_trails.py]
    Resorts[tools/resorts.py: bbox, terrain mix, zones, theme] --> App
    Resorts --> Trails
    Trails --> Overpass[OpenStreetMap Overpass API]
    Trails --> Elev[tools/fetch_elevations.py]
    Elev --> Topo[OpenTopoData SRTM30m API]
    Elev --> Score[tools/score_trails.py]
    Score --> App
    Populate[populate_caches.py] --> Trails
    Populate --> Cache
    Run[tools/run.py local dev] --> App
    Railway["Railway: Procfile, uvicorn tools.app:app"] --> App
```

## Stack

`Python` · `FastAPI` · `uv` · `OpenStreetMap Overpass API` · `OpenTopoData` · `Railway`

## Run locally

```bash
uv sync
uv run python tools/run.py   # serves on http://localhost:8000
```

## Notes

This was the first app I built with Claude Code.
