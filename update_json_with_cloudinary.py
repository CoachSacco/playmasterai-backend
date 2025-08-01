import json
import re

# Load original final_analysis_input.json
with open("final_analysis_input.json", "r") as f:
    analysis_data = json.load(f)

# Load Cloudinary filenames
with open("cloudinary_filenames.txt", "r") as f:
    cloudinary_files = [line.strip() for line in f.readlines()]

# Map: frame number (with leading zeroes) -> Cloudinary filename
cloudinary_map = {}
pattern = re.compile(r"frame_(\d+)_.*\.jpg", re.IGNORECASE)

for filename in cloudinary_files:
    match = pattern.match(filename)
    if match:
        frame_num = match.group(1)  # e.g., "50232"
        cloudinary_map[frame_num] = filename

# Update JSON
CLOUDINARY_BASE = "https://res.cloudinary.com/dbalijztp/image/upload"

updated = []
skipped = 0

for item in analysis_data:
    frame_index = item.get("frame_index")
    if frame_index is None:
        skipped += 1
        continue

    frame_number = str(frame_index).zfill(5)
    match_filename = cloudinary_map.get(frame_number)

    if match_filename:
        item["image_path"] = f"{CLOUDINARY_BASE}/{match_filename}"
        updated.append(item)
    else:
        print(f"⚠️  No Cloudinary match for frame {frame_number}")
        updated.append(item)  # Still include item to retain full data

# Save updated JSON
with open("preview_final_analysis.json", "w") as f:
    json.dump(updated, f, indent=2)

print(f"\n✅ Updated {len(updated)} items with Cloudinary links.")
print(f"❌ Skipped {skipped} items due to missing frame_index.")
