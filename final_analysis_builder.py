import os
import json
from tqdm import tqdm

# Paths
YOLO_LABELS_DIR = "yolo_outputs9998/video_analysis/labels"
OCR_RESULTS_PATH = "ocr_results.json"
DEEPSORT_TRACKS_PATH = "deepsort_outputs/tracks.json"
OUTPUT_JSON_PATH = "gpt_ready_analysis.json"

# Load OCR results
with open(OCR_RESULTS_PATH, 'r') as f:
    ocr_data = json.load(f)

# Load DeepSORT tracking results
with open(DEEPSORT_TRACKS_PATH, 'r') as f:
    tracking_data = json.load(f)

# Group tracks by frame
tracks_by_frame = {}
for item in tracking_data:
    frame = item['frame']
    if frame not in tracks_by_frame:
        tracks_by_frame[frame] = []
    tracks_by_frame[frame].append(item)

# Create final combined structure
combined_analysis = []

for filename in tqdm(sorted(os.listdir(YOLO_LABELS_DIR)), desc="Building final analysis"):
    if not filename.endswith('.txt'):
        continue

    frame_index = int(filename.split('_')[1].split('.')[0])
    label_path = os.path.join(YOLO_LABELS_DIR, filename)

    frame_data = {
        "frame_index": frame_index,
        "objects": []
    }

    # Load YOLO detections
    with open(label_path, 'r') as f:
        lines = f.readlines()

    for i, line in enumerate(lines):
        parts = line.strip().split()
        if len(parts) < 5:
            continue

        class_id, x_center, y_center, width, height = map(float, parts[:5])
        matched_track = tracks_by_frame.get(frame_index, [None]*len(lines))[i] if i < len(tracks_by_frame.get(frame_index, [])) else None

        # Match jersey crop: find the one with same frame and index
        ocr_key = f"crop_{i}_f{frame_index}.jpg"
        jersey_number = ocr_data.get(ocr_key, None)

        frame_data["objects"].append({
            "object_index": i,
            "class_id": int(class_id),
            "x_center": x_center,
            "y_center": y_center,
            "width": width,
            "height": height,
            "track_id": matched_track["track_id"] if matched_track else None,
            "jersey_number": jersey_number
        })

    combined_analysis.append(frame_data)

# Save output
with open(OUTPUT_JSON_PATH, 'w') as f:
    json.dump(combined_analysis, f, indent=2)

print(f"\n✅ Final combined analysis saved to {OUTPUT_JSON_PATH}")
