"""Automated linter for asset provenance and licensing in README.md (Lab 1.5c).

Ensures that before release, every 3D/cultural asset has documented origin,
license, and recording date, directly addressing the lessons learned from
the ArtStation (2022) and Nefertiti scan (2016) provenance controversies.
"""
import sys
import os

REQUIRED_FIELDS = [
    "Provenance & License",
    "Source",
    "License",
    "Date recorded",
]

def check_readme_provenance(readme_path: str = "README.md") -> bool:
    if not os.path.exists(readme_path):
        print(f"[FAIL] {readme_path} not found.")
        return False
    
    with open(readme_path, "r", encoding="utf-8") as f:
        content = f.read()

    missing = []
    for field in REQUIRED_FIELDS:
        if field.lower() not in content.lower():
            missing.append(field)

    if missing:
        print(f"[FAIL] Provenance lint failed! Missing required fields in {readme_path}:")
        for m in missing:
            print(f"  - {m}")
        return False

    print(f"[ok] Provenance lint passed: all {len(REQUIRED_FIELDS)} required fields present in {readme_path}.")
    return True

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "README.md"
    ok = check_readme_provenance(path)
    sys.exit(0 if ok else 1)
