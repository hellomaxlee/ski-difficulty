"""
Compute steepness metrics per trail, normalize across all trails, apply
NSAA-derived composite scoring, and compare against official difficulty ratings.
"""

import math
import numpy as np

from tools.fetch_elevations import haversine_distance

DIFFICULTY_ORDER = ["Green", "Blue", "Black", "Double Black"]

# Weights derived from NSAA official trail rating guidelines:
# - Max slope (50%): primary criterion — NSAA rates trails by their steepest section
# - Avg slope (35%): secondary — sustained difficulty across the full run
# - Elevation (10%): higher-altitude trails are more exposed and often icier
# - Vertical drop (5%): fatigue proxy; depends heavily on conditions, kept minimal
WEIGHTS = {"vertical_drop": 0.05, "avg_slope": 0.35, "max_slope": 0.50, "elevation": 0.10}


def compute_metrics(points, elevations):
    """
    Compute vertical drop (ft), average slope (deg), and max slope (deg) for one trail.
    Returns None if no valid elevation data is available.
    """
    valid = [e for e in elevations if e is not None]
    if not valid:
        return None

    vertical_drop_ft = (max(valid) - min(valid)) * 3.28084
    avg_elevation_ft = (sum(valid) / len(valid)) * 3.28084

    slopes = []
    for i in range(1, len(points)):
        if elevations[i] is None or elevations[i - 1] is None:
            continue
        horizontal_m = haversine_distance(
            points[i - 1][0], points[i - 1][1],
            points[i][0], points[i][1]
        )
        vertical_m = abs(elevations[i] - elevations[i - 1])
        if horizontal_m > 0:
            slopes.append(math.degrees(math.atan(vertical_m / horizontal_m)))

    return {
        "vertical_drop_ft": round(vertical_drop_ft, 1),
        "avg_elevation_ft": round(avg_elevation_ft, 1),
        "avg_slope_deg": round(float(np.mean(slopes)), 2) if slopes else 0.0,
        "max_slope_deg": round(float(np.max(slopes)), 2) if slopes else 0.0,
    }


def score_trails(trails_with_elevations):
    """
    Compute metrics for each trail, normalize across all trails, and return
    results with normalized values included so the frontend can recompute
    composite scores dynamically (e.g. when weight sliders change).

    Classification and verdict are computed client-side using percentile
    thresholds derived from the official rating distribution.

    Returns a list of result dicts sorted by default composite score descending.
    """
    computed = []
    for trail in trails_with_elevations:
        metrics = compute_metrics(trail["points"], trail["elevations"])
        if not metrics:
            continue
        # Drop ghost segments with negligible vertical drop
        if metrics["vertical_drop_ft"] < 20:
            continue
        computed.append({
            "name": trail["name"],
            "official": trail["official"],
            "mountain": trail.get("mountain", ""),
            "grooming": trail.get("grooming", ""),
            **metrics,
        })

    if not computed:
        return []

    vertical_drops = np.array([r["vertical_drop_ft"] for r in computed])
    avg_elevations = np.array([r["avg_elevation_ft"] for r in computed])
    avg_slopes = np.array([r["avg_slope_deg"] for r in computed])
    max_slopes = np.array([r["max_slope_deg"] for r in computed])

    def norm(arr):
        value_range = arr.max() - arr.min()
        return (arr - arr.min()) / value_range if value_range > 0 else np.zeros_like(arr)

    norm_vertical_drops, norm_avg_elevations, norm_avg_slopes, norm_max_slopes = (
        norm(vertical_drops), norm(avg_elevations), norm(avg_slopes), norm(max_slopes)
    )

    # Default composite score using NSAA-derived weights (for initial sort)
    default_composite = (
        WEIGHTS["vertical_drop"] * norm_vertical_drops
        + WEIGHTS["elevation"]    * norm_avg_elevations
        + WEIGHTS["avg_slope"]    * norm_avg_slopes
        + WEIGHTS["max_slope"]    * norm_max_slopes
    )

    for i, result in enumerate(computed):
        # Include normalized values so the client can recompute with custom weights
        result["norm_vertical_drop"] = round(float(norm_vertical_drops[i]), 4)
        result["norm_avg_elevation"] = round(float(norm_avg_elevations[i]), 4)
        result["norm_avg_slope"]     = round(float(norm_avg_slopes[i]), 4)
        result["norm_max_slope"]     = round(float(norm_max_slopes[i]), 4)
        result["default_score"]      = round(float(default_composite[i]), 4)

    computed.sort(key=lambda r: r["default_score"], reverse=True)
    return computed
