# cache — Strategy Plan

## Goal
Persist processed trail results to disk so that server restarts and subsequent
page loads are instant — without re-hitting OSM or the elevation API.

## Cache Location
`cache/{resort_id}.json` relative to the project root.

## Behavior
- **Load**: if file exists, read and return parsed JSON immediately (`tools/app.py` also keeps an in-memory copy per resort, and replaces `official_distribution` with the resort's `terrain_mix` on load)
- **Save**: after fresh fetch+score, write result to disk as JSON
- **Clear**: delete the file for a specific resort (triggered by POST /api/refresh)

## Data Stored
The full API response object per resort:
```json
{
    "trails": [...],
    "official_distribution": {...},
    "default_weights": {...},
    "resort": {"id", "name", "location", "theme", "zones"}
}
```

## Why Disk (not just memory)
- Server restarts (deploys, crashes) lose in-memory state
- First fetch for any resort takes ~3–4 minutes; disk cache makes all
  subsequent loads instant regardless of how the server was started
- Safe for single-process deployment (no concurrency issues with simple file I/O)

## Invalidation
- Manual only: `POST /api/refresh?resort={id}` deletes the cache file
- No TTL — trail geometry and elevation data change rarely

## Pre-population
- `uv run python populate_caches.py` runs the fetch and score pipeline for every resort in `tools/resorts.py` that has no cache file, and skips the ones that do
- The cache files for all 27 resorts are committed, so a deploy serves them without calling OSM or the elevation API
