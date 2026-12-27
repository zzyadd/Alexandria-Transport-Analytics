
import csv
import json
from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).resolve().parent.parent

GTFS_DIR = BASE_DIR / "data/extracted/alex_gtfs/files"
GEO_DIR = BASE_DIR / "data/extracted"

# =====================================
# 1. Inspect GTFS files
# =====================================

print("\n" + "=" * 70)
print("GTFS INSPECTION")
print("=" * 70)

for file in sorted(GTFS_DIR.glob("*.txt")):

    print(f"\n{'-' * 60}")
    print(f"FILE: {file.name}")

    with open(file, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    columns = reader.fieldnames or []

    print("Rows:", len(rows))
    print("Columns:", columns)

    print("\nMissing Values:")

    for col in columns:
        missing = sum(
            1 for row in rows
            if row.get(col) is None or row[col].strip() == ""
        )
        if missing:
            print(f"  {col}: {missing}")

    print("\nSample:")
    for row in rows[:2]:
        print(row)


# =====================================
# 2. Inspect GeoJSON files
# =====================================

print("\n" + "=" * 70)
print("GEOJSON INSPECTION")
print("=" * 70)

for file in sorted(GEO_DIR.rglob("*.geojson")):

    print(f"\n{'-' * 60}")
    print(f"FILE: {file.name}")

    with open(file, encoding="utf-8") as f:
        data = json.load(f)

    features = data.get("features", [])

    print("Features:", len(features))
    print("CRS:", data.get("crs", "Not specified"))

    if not features:
        continue

    property_keys = set()

    for feature in features:
        property_keys.update(
            feature.get("properties", {}).keys()
        )

    print("Properties:", sorted(property_keys))

    print("\nGeometry types:")
    print(Counter(
        feature.get("geometry", {}).get("type")
        for feature in features
    ))

    print("\nSample properties:")
    print(json.dumps(
        features[0].get("properties", {}),
        indent=2,
        ensure_ascii=False
    ))

    print("\nSample geometry:")
    print(json.dumps(
        features[0].get("geometry", {}),
        ensure_ascii=False
    )[:500])

print("\nInspection completed!")
