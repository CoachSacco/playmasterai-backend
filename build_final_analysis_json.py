import os
import json
from tqdm import tqdm

# === Paths ===
FILTERED_OCR_PATH = 'filtered_ocr_results.json'
DEEPSORT_TRACKS_PATH = 'deepsort_outputs/tracks.json'
OUTPUT_ANALYSIS_JSON = 'final_analysis_input.json'

# === Load Filtered OCR Results ===
with open(FILTERED_OCR_PATH, 'r') as f:
    ocr_data = json.load(f)

# === Load DeepSORT Tracks ===
with open(DEEPSORT_TRACKS_PATH, 'r') as f:
    deepsort_data = json.load(f)

# === Helper: Extract frame number from filename ===
def get_frame_number(filename):
    try:
        base = os.path.splitext(filename)[0]  # 'frame_01234'
        return int(base.split('_')[-1])
    except:
        return None

# === Build Index for DeepSORT by Frame ===
tracks_by_frame = {}
for entry in deepsort_data:
    frame = entry['frame']
    if frame not in tracks_by_frame:
        tracks_by_frame[frame] = []
    tracks_by_frame[frame].append(entry)

# === Match OCRs to Tracks ===
final_entries = []

for item in tqdm(ocr_data):
    jersey = item.get("ocr_result")
    if not jersey or not jersey.isdigit():
        continue  # Skip unreadable

    frame_num = get_frame_number(item["image_filename"])
    if frame_num is None:
        continue

    candidates = tracks_by_frame.get(frame_num, [])
    for track in candidates:
        # You can add a heuristic here later to match bbox if needed
        final_entries.append({
            "frame": frame_num,
            "player_id": track["id"],
            "jersey_number": jersey,
            "bbox": track["bbox"]
        })

# === Save Final JSON ===
with open(OUTPUT_ANALYSIS_JSON, 'w') as f:
    json.dump(final_entries, f, indent=2)

print(f"Final analysis input saved to: {OUTPUT_ANALYSIS_JSON}")
