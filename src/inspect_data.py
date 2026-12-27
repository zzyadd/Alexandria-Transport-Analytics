
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "extracted"

for file in DATA_DIR.rglob("*.geojson"):

    print("\n" + "=" * 60)
    print(f"FILE: {file.name}")

    with open(file, "r", encoding="utf-8") as f:
        data = json.load(f)

    print("Type:", data.get("type"))

    features = data.get("features", [])

    print("Features:", len(features))

    if features:
        print("Geometry:", features[0].get("geometry", {}).get("type"))
        print("Properties:")
        print(json.dumps(
            features[0].get("properties", {}),
            indent=2,
            ensure_ascii=False
        ))
