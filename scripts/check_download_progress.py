import csv
from pathlib import Path

project = Path.home() / "ST7082CEM_Weather_Project"
raw_dir = project / "data/raw"
manifest = project / "docs/download_manifest_updated.csv"

with manifest.open() as file:
    records = list(csv.DictReader(file))

total_files = len(records)
total_bytes = sum(int(row["size_bytes"]) for row in records)

completed_files = 0
completed_bytes = 0

for row in records:
    path = raw_dir / row["filename"]
    expected_size = int(row["size_bytes"])

    # Count only files matching the expected size
    if path.exists() and path.stat().st_size == expected_size:
        completed_files += 1
        completed_bytes += expected_size

print("========== DOWNLOAD PROGRESS ==========")
print(f"Total files: {total_files}")
print(f"Completed files: {completed_files}")
print(f"Remaining files: {total_files - completed_files}")
print(f"Total dataset: {total_bytes / 1e9:.2f} GB")
print(f"Downloaded: {completed_bytes / 1e9:.2f} GB")
print(f"Remaining: {(total_bytes - completed_bytes) / 1e9:.2f} GB")
print(f"File completion: {completed_files / total_files * 100:.2f}%")
print(f"Data completion: {completed_bytes / total_bytes * 100:.2f}%")
