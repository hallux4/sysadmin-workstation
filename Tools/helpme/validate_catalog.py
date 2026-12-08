import argparse
import json
from pathlib import Path


TEXT_FIELDS = (
    "id", "name", "category", "type", "description",
    "detailed_description", "syntax",
)
PLATFORMS = {"bash", "powershell", "vim"}


def validate_catalog(catalog):
    if not isinstance(catalog, dict) or type(catalog.get("schema_version")) is not int:
        raise ValueError("Expected a catalog with an integer schema_version")
    if catalog["schema_version"] != 1:
        raise ValueError("Expected schema_version 1")

    entries = catalog.get("entries")
    if not isinstance(entries, list) or not entries:
        raise ValueError("Expected a non-empty entries list")

    seen_ids = set()
    for number, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict):
            raise ValueError(f"Entry {number} must be an object")

        for field in TEXT_FIELDS:
            value = entry.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Entry {number} needs a non-empty {field}")

        entry_id = entry["id"]
        if entry_id in seen_ids:
            raise ValueError(f"Duplicate command ID: {entry_id}")
        seen_ids.add(entry_id)

        platform = entry.get("platform")
        if not isinstance(platform, str) or platform not in PLATFORMS:
            raise ValueError(f"{entry_id}: unsupported platform {platform!r}")

        for field in ("examples", "notes"):
            values = entry.get(field)
            if not isinstance(values, list) or not all(
                isinstance(value, str) for value in values
            ):
                raise ValueError(f"{entry_id}: {field} must be a list of strings")


def main():
    parser = argparse.ArgumentParser(description="Validate a HelpMe catalog.")
    parser.add_argument("catalog", type=Path)
    args = parser.parse_args()

    try:
        catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
        validate_catalog(catalog)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{args.catalog}: {error}\n")

    print(f"Validated {len(catalog['entries'])} HelpMe entries.")


if __name__ == "__main__":
    main()
