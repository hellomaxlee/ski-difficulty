# Ski Difficulty
### **App is at: https://ski-difficulty-production.up.railway.app/**

- Ski Difficulty rates ski runs based on max slope, average slope, elevation, and vertical drop with customizable weights.
- The app computes a normalized predicted run color based on real world terrain and topographical data, and compares a predicted run color to the official color based on user's prioritized criteria.
- The app currently supports 27 large U.S. ski resorts.
- This was my first time using Claude Code to build an app!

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

Run locally: `uv sync`, then `uv run python tools/run.py` (serves on http://localhost:8000).
