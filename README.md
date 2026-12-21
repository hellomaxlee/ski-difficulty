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
    Browser["Browser:<br/>weight sliders"] -->|GET resorts, trails| App["FastAPI app"]
    Browser -->|POST refresh| App
    App --> Mem[("Memory<br/>cache")]
    App --> Cache["Disk cache"]
    Cache --> Disk[("27 resort<br/>JSON files")]
    App -->|cache miss| Trails["Trail<br/>fetcher"]
    Resorts["Resort<br/>definitions"] --> App
    Resorts --> Trails
    Trails --> Overpass["Overpass<br/>API"]
    Trails --> Elev["Elevation<br/>fetcher"]
    Elev --> Topo["OpenTopoData<br/>API"]
    Elev --> Score["Trail<br/>scorer"]
    Score --> App
    Populate["Cache<br/>populator"] --> Trails
    Populate --> Cache
    Railway["Railway"] --> App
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
