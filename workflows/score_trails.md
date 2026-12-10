# score_trails — Strategy Plan

## Goal
Compute steepness metrics for each trail, normalize them, and produce a default
weighted composite score. The comparison against official ratings (classification
and verdict) is done in the browser, in `tools/templates/index.html`.

## Input
Trails with `points` (sampled lat/lon) and `elevations` (SRTM meters per point).

## Computed Metrics

### 1. Vertical Drop
`(max_elevation - min_elevation) * 3.28084` → feet

### 2. Average Elevation
Mean of the valid elevations `* 3.28084` → feet

### 3. Average Slope Angle
Mean of `arctan(|Δelev| / haversine_distance)` across all consecutive point pairs → degrees

### 4. Max Slope Angle
Maximum of the above across all consecutive point pairs → degrees

## Normalization
Min-max normalize each metric across all trails to a 0–1 scale.
Trails with no valid elevation, or with a vertical drop under 20 ft, are dropped first.

## Weighted Composite Score
```
score = 0.05 * norm(vertical_drop)
      + 0.10 * norm(avg_elevation)
      + 0.35 * norm(avg_slope)
      + 0.50 * norm(max_slope)
```

### NSAA Rationale
Weights derived from NSAA official trail rating guidelines:
- **Max slope (50%):** Primary criterion — NSAA rates trails by their steepest section
- **Avg slope (35%):** Secondary — sustained difficulty across the full run
- **Elevation (10%):** higher-altitude trails are more exposed and often icier
- **Vertical drop (5%):** Not a direct NSAA rating factor; proxy for fatigue/stamina only

Source: NSAA adopted Disney's 3-tier system (1968); green <25% grade (~15°),
blue 25–40% (~15–22°), black 40%+ (~22°+). Ratings are based on steepest section.

## Computed Classification Thresholds (client-side)
The browser recomputes the composite score from the normalized values with the
slider weights (and an optional 1.2x boost for ungroomed trails), sorts the
trails by score, and cuts them at percentiles taken from the resort's official
distribution (`official_distribution`): the lowest Green share is Green, the
next Blue share is Blue, the next Black share is Black, the rest Double Black.
There are no fixed score ranges.

## Verdict (client-side)
- **Accurate:** official == computed
- **Overestimated:** official harder than computed (trail easier than rated)
- **Underestimated:** official easier than computed (trail harder than rated)

## Output
List of result dicts sorted by default composite score descending:
```python
{
    "name": str,
    "official": str,
    "mountain": str,
    "grooming": str,
    "vertical_drop_ft": float,
    "avg_elevation_ft": float,
    "avg_slope_deg": float,
    "max_slope_deg": float,
    "norm_vertical_drop": float,   # 0–1
    "norm_avg_elevation": float,   # 0–1
    "norm_avg_slope": float,       # 0–1
    "norm_max_slope": float,       # 0–1
    "default_score": float,        # 0–1, with the default weights
}
```
`composite_score`, `computed` and `verdict` are added in the browser.
