
from pathlib import Path
from zipfile import ZipFile, BadZipFile

# Project root
BASE_DIR = Path.cwd()

# Downloaded ZIP files
RAW_DIR = BASE_DIR / "Alexandria-Transport-Analytics" / "data" / "raw"

# Extracted files destination
EXTRACT_DIR = BASE_DIR / "Alexandria-Transport-Analytics" / "data" / "extracted"

EXTRACT_DIR.mkdir(parents=True, exist_ok=True)

zip_files = list(RAW_DIR.glob("*.zip"))

print(f"Found {len(zip_files)} ZIP files\n")

for zip_path in zip_files:

    folder_name = zip_path.stem
    destination = EXTRACT_DIR / folder_name
    destination.mkdir(parents=True, exist_ok=True)

    print(f"Extracting: {zip_path.name}")

    try:
        with ZipFile(zip_path, "r") as zip_ref:

            # Protect against unsafe archive paths
            for member in zip_ref.infolist():
                target = (destination / member.filename).resolve()

                if not target.is_relative_to(destination.resolve()):
                    raise ValueError(
                        f"Unsafe archive path: {member.filename}"
                    )

            zip_ref.extractall(destination)

            print(f"Successfully extracted to: {destination}")

            print("Contents:")
            for item in destination.rglob("*"):
                if item.is_file():
                    print(f"  - {item.relative_to(destination)}")

    except BadZipFile:
        print(f"Invalid ZIP file: {zip_path.name}")

    except Exception as e:
        print(f"Error: {e}")

print("\nExtraction completed!")


# mkdir -p data/extracted/alex_gtfs/files

# unzip data/extracted/alex_gtfs/alex_gtfs.zip \
# -d data/extracted/alex_gtfs/files