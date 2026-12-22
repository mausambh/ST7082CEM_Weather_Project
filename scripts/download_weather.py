import csv
import subprocess
import time
from pathlib import Path

# Project directories
project = Path.home() / "ST7082CEM_Weather_Project"
raw_dir = project / "data/raw"
manifest = project / "docs/download_manifest_updated.csv"
log_file = project / "output/logs/download_log.csv"

raw_dir.mkdir(parents=True, exist_ok=True)
log_file.parent.mkdir(parents=True, exist_ok=True)

# Read the download manifest
with manifest.open() as file:
    records = list(csv.DictReader(file))

downloaded = 0
skipped = 0
failed = 0

start_time = time.time()

# Create download log
with log_file.open("a", newline="") as log:

    writer = csv.writer(log)

    if log_file.stat().st_size == 0:
        writer.writerow(["filename", "status", "size_bytes"])

    for index, row in enumerate(records, start=1):

        filename = row["filename"]
        expected_size = int(row["size_bytes"])

        destination = raw_dir / filename
        temporary = raw_dir / (filename + ".part")

        # Skip previously completed files
        if (
            destination.exists()
            and destination.stat().st_size == expected_size
        ):
            skipped += 1
            print(f"[{index}/{len(records)}] Skipped: {filename}")
            continue

        print(f"[{index}/{len(records)}] Downloading: {filename}")

        success = False

        # Allow up to three download attempts
        for attempt in range(1, 4):

            result = subprocess.run([
                "aws", "s3", "cp",
                row["source"],
                str(temporary),
                "--no-sign-request",
                "--only-show-errors"
            ])

            # Verify downloaded file size
            if (
                result.returncode == 0
                and temporary.exists()
                and temporary.stat().st_size == expected_size
            ):
                temporary.replace(destination)
                success = True
                break

            print(f"Attempt {attempt} failed.")
            temporary.unlink(missing_ok=True)
            time.sleep(3)

        if success:
            downloaded += 1
            writer.writerow([filename, "Downloaded", expected_size])
        else:
            failed += 1
            writer.writerow([filename, "Failed", expected_size])

        log.flush()

elapsed = (time.time() - start_time) / 60

print("\n========== DOWNLOAD SUMMARY ==========")
print("Total files:", len(records))
print("Newly downloaded:", downloaded)
print("Previously completed:", skipped)
print("Failed:", failed)
print(f"Execution time: {elapsed:.2f} minutes")
print("Download directory:", raw_dir)
print("Download log:", log_file)
