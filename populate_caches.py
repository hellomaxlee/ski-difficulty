"""
One-time script to pre-populate all resort caches.
Run from project root: uv run python populate_caches.py
"""
import sys
import time
sys.path.insert(0, ".")

from collections import Counter
from tools.resorts import RESORTS
from tools.fetch_trails import fetch_trails
from tools.fetch_elevations import add_elevations_to_trails
from tools.score_trails import score_trails, WEIGHTS
import tools.cache as cache


def analyze_resort(resort_id):
    resort = RESORTS[resort_id]
    print(f"\n=== {resort['name']} ===", flush=True)

    start_time = time.time()
    trails = fetch_trails(resort)
    print(f"  {len(trails)} trails from OSM ({time.time()-start_time:.1f}s)", flush=True)

    if not trails:
        raise ValueError("No trails found — resort may lack OSM piste data")

    trails_with_elevations = add_elevations_to_trails(trails)
    print(f"  {len(trails_with_elevations)}/{len(trails)} trails with valid elevation data", flush=True)

    if not trails_with_elevations:
        raise ValueError("No trails survived elevation fetch")

    scored = score_trails(trails_with_elevations)
    counts = Counter(t["official"] for t in scored)
    total = len(scored)
    official_distribution = {k: round(v / total, 4) for k, v in counts.items()}
    print(f"  {total} scored trails: {dict(counts)}", flush=True)

    return {
        "trails": scored,
        "official_distribution": official_distribution,
        "default_weights": WEIGHTS,
        "resort": {
            "id": resort_id,
            "name": resort["name"],
            "location": resort["location"],
            "theme": resort["theme"],
            "zones": [z["name"] for z in resort["zones"]],
        },
    }


if __name__ == "__main__":
    skipped, fetched, failed = [], [], []

    for rid in RESORTS:
        if cache.load(rid) is not None:
            print(f"[skip] {rid} already cached", flush=True)
            skipped.append(rid)
            continue
        try:
            result = analyze_resort(rid)
            cache.save(rid, result)
            print(f"  -> cached {rid}", flush=True)
            fetched.append(rid)
        except Exception as e:
            print(f"  ERROR on {rid} ({type(e).__name__}): {e}", flush=True)
            failed.append(rid)

    print(f"\n{'='*40}")
    print(f"Done. Fetched: {fetched}")
    print(f"Skipped (already cached): {skipped}")
    print(f"Failed: {failed}", flush=True)
