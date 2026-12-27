
import requests
import os
from urllib.parse import urlparse

API = "https://ckan.transport-data.org/api/3/action/package_search"

OUTPUT = "/home/zyad/projects/Alexandria Public Transportation Analytics Platform/Alexandria-Transport-Analytics/data/raw"
#os.makedirs(OUTPUT, exist_ok=True)

params = {
    "fq": "groups:egy AND tags:Alexandria",
    "rows": 100
}

response = requests.get(API, params=params)
response.raise_for_status()

result = response.json()

if not result["success"]:
    raise Exception("CKAN API request failed")

datasets = result["result"]["results"]

print(f"Found {len(datasets)} datasets")

for dataset in datasets:
    print(f"\nDataset: {dataset['title']}")

    for resource in dataset.get("resources", []):

        url = resource.get("url")
        name = resource.get("name", "resource")
        fmt = resource.get("format", "").lower()

        if not url:
            continue

        # Download ZIP and GeoJSON resources
        if fmt not in ["zip", "geojson"]:
            continue

        filename = os.path.basename(urlparse(url).path)

        if not filename:
            filename = name.replace(" ", "_") + "." + fmt

        filepath = os.path.join(OUTPUT, filename)

        print(f"Downloading: {filename}")

        try:
            r = requests.get(url, stream=True, timeout=120)
            r.raise_for_status()

            with open(filepath, "wb") as f:
                for chunk in r.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        f.write(chunk)

            print("Downloaded successfully!")

        except Exception as e:
            print(f"Failed: {e}")

print("\nAll downloads completed!")
