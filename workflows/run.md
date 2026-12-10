# run — Strategy Plan

## Goal
Start the Ski Trail Analyzer FastAPI web server in development mode
with auto-reload enabled for easy debugging.

## Usage
```bash
uv run python tools/run.py
```

## What It Does
1. Launches uvicorn pointing at `tools.app:app`
2. Enables `--reload` so code changes restart the server automatically
3. Serves on `http://localhost:8000`

## Endpoints
| Route          | Description                          |
|----------------|--------------------------------------|
| `GET /`        | Serves the trail analyzer website    |
| `GET /api/resorts` | Returns the list of resorts (`id`, `name`, `location`) for the selector |
| `GET /api/trails?resort={id}` | Returns one resort's result: `trails`, `official_distribution`, `default_weights`, `resort` (default `sugarbush`, 404 for an unknown id) |
| `POST /api/refresh?resort={id}` | Clears the memory and disk cache for that resort |

## First-Load Behavior
- On a `GET /api/trails` request for a resort with no cache file, the full pipeline runs:
  1. `fetch_trails` — OSM query (~2s)
  2. `fetch_elevations` — elevation API (~1–3 min depending on trail count)
  3. `score_trails` — normalization and scoring (~instant)
- Results are cached in memory and in `cache/{resort_id}.json`; subsequent requests return instantly. All 27 resorts ship with a cache file, so the pipeline only runs after a refresh or for a new resort
- The website shows a spinner during first load

## Stopping the Server
Press `Ctrl+C` in the terminal where the server is running.

## Production
Railway runs `uvicorn tools.app:app --host 0.0.0.0 --port $PORT` from the `Procfile` (no reload).
