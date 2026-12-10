# fetch_trails — Strategy Plan

## Goal
Query OpenStreetMap via the Overpass API to fetch all downhill ski trail geometries
and official difficulty classifications for one resort (the `resort` dict from `tools/resorts.py`).

## Data Source
- **API:** Overpass API (`https://overpass-api.de/api/interpreter`)
- **Query tag:** `piste:type=downhill` within the resort's bounding box
- **Bounding box:** `resort["bbox"]` as `(lat_min, lon_min, lat_max, lon_max)`. Sugarbush, for example, is `44.12, -72.94, 44.19, -72.88`
  - Derived from OpenSkiMap resort polygon: `44.1276–44.1796°N, 72.886–72.928°W`
  - Covers both Lincoln Peak and Mt. Ellen with margin
- **Retries:** on 429, 502, 503 or 504, up to 4 attempts, waiting 5s, 10s, 15s, 20s
- **Response format:** `out geom` — includes full node geometry per way

## OSM Difficulty Tag Mapping
| OSM `piste:difficulty` | Display Color |
|------------------------|---------------|
| novice                 | Green         |
| easy                   | Green         |
| intermediate           | Blue          |
| advanced               | Black         |
| expert                 | Double Black  |
| extreme                | Double Black  |
| freeride               | Double Black  |

## Output
List of trail dicts:
```python
{
    "name": str,        # from tags["name"] or tags["piste:name"]
    "official": str,    # "Green" / "Blue" / "Black" / "Double Black"
    "mountain": str,    # zone name from resorts.assign_zone (average latitude)
    "grooming": str,    # piste:grooming tag, "" if absent; an ungroomed value wins when ways are merged
    "geometry": list,   # [{"lat": float, "lon": float}, ...]
}
```

## Filtering
- Skip trails with no name
- Skip trails with no recognized difficulty tag
- Skip trails with fewer than 2 geometry nodes
- Skip names containing "lift" and the names "no name" / "no_name"

## Merging
OSM often splits one trail into several ways. Ways with the same name and official color are stitched end to end into one polyline before the zone is assigned.
