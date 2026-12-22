# From GPS fixes to a trip timeline

My work on Kintrack covered location updates, trip playback, geofences and alerts. This public example reconstructs those events from fictional fixes. Replay a trip through a circular depot, inspect dwell time and see what happens after a signal gap.

The replay covers 667.2 meters of observed movement, including a 180-second stop and a break in coverage.

## Run the example

The example uses only the Python 3.11+ standard library. Run these commands from the repository root.

```sh
python replay.py
python replay.py example.json -o report.json
python -m unittest -v
```

[Sample input](example.json) · [Example output](result.json) · [Implementation](replay.py) · [Tests](test_replay.py)

## How it works

Each row is [elapsed seconds, latitude, longitude]. Haversine distance sums consecutive valid legs. A stop begins at a candidate anchor and lasts until a fix leaves the stop radius. The final in-radius observation closes the stop. Geofence events use the first observed change of state. A large gap ends the current segment and suppresses crossings and distance over that interval.

## Interpretation and limits

Timestamps describe observations, so a crossing may have occurred earlier. The method does not map-match roads and GPS drift can add distance. These are made-up equatorial points. Production tracking services, firmware, credentials and customer locations are excluded.

Author · Cedric Singa
