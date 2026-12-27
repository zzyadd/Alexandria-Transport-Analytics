
import json
from pathlib import Path
from collections import Counter
from shapely.geometry import shape

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "extracted"

files = {
    "Alex_Stops.geojson": "Alex_Stops.geojson",
    "Alex_Bus_frequencies.geojson": "Alex_Bus_frequencies.geojson",
    "alex_processed_trips.geojson": "alex_processed_trips.geojson",
    "Alex_Bus_terminals.geojson": "Alex_Bus_terminals.geojson",
}

for label, filename in files.items():
    matches = list(DATA_DIR.rglob(filename))

    if len(matches) != 1:
        raise RuntimeError(
            f"Expected one file named {filename}, found {len(matches)}"
        )

    path = matches[0]

    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    features = data["features"]

    geometry_types = Counter()
    invalid = []
    empty = 0
    missing_geometry = 0

    for i, feature in enumerate(features):
        geom_data = feature.get("geometry")

        if not geom_data:
            missing_geometry += 1
            continue

        geom = shape(geom_data)
        geometry_types[geom.geom_type] += 1

        if geom.is_empty:
            empty += 1

        if not geom.is_valid:
            invalid.append(i)

    print("\n" + "=" * 55)
    print(filename)
    print("Features:", len(features))
    print("Geometry types:", dict(geometry_types))
    print("Invalid geometries:", len(invalid))
    print("Empty geometries:", empty)
    print("Missing geometries:", missing_geometry)

    if invalid:
        print("Invalid feature indexes:", invalid[:10])
