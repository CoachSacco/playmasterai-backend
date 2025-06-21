import os
import json
from tqdm import tqdm

# Paths
YOLO_LABELS_DIR = "yolo_outputs9998/video_analysis/labels"
OCR_RESULTS_PATH = "ocr_results.json"
DEEPSORT_TRACKS_PATH = "deepsort_outputs/tracks.json"
OUTPUT_JSON_PATH = "gpt_ready_analysis.json"

# Load OCR results into a dict: {image_filename: jersey_number}
with open(OCR_RESULTS_PATH, 'r') as f:
    ocr_data = json.load(f)

ocr_lookup = {
    item["image_filename"]: item.get("ocr_result", None)
    for item in ocr_data if item.get("ocr_result")
}

# Load DeepSORT tracking results
with open(DEEPSORT_TRACKS_PATH, 'r') as f:
    tracking_data = json.load(f)

# Create lookup table: {frame_index: [track_info]}
tracks_by_frame = {}
for item in tracking_data:
    frame = item['frame']
    if frame not in tracks_by_frame:
        tracks_by_frame[frame] = []
    tracks_by_frame[frame].append(item)

# Build final combined JSON
combined_analysis = []

for filename in tqdm(sorted(os.listdir(YOLO_LABELS_DIR))):
    if not filename.endswith('.txt'):
        continue

    frame_index = int(filename.split('_')[1].split('.')[0])
    label_path = os.path.join(YOLO_LABELS_DIR, filename)
    frame_data = {
        "frame_index": frame_index,
        "objects": []
    }

    # Read YOLO label file
    with open(label_path, 'r') as f:
        lines = f.readlines()

    for i, line in enumerate(lines):
        parts = line.strip().split()
        if len(parts) != 5:
            continue
        class_id, x_center, y_center, width, height = map(float, parts)

        # Attempt to match with DeepSORT track
        matched_track = None
        if frame_index in tracks_by_frame:
            # Use centroid proximity (x_center/y_center match) in future refinement
            matched_track = tracks_by_frame[frame_index][i] if i < len(tracks_by_frame[frame_index]) else None

        # Attempt to find jersey number
        jersey_filename = f"frame_{frame_index:05}_{i}.jpg"
        jersey_number = ocr_lookup.get(jersey_filename, None)

        # Store object info
        frame_data["objects"].append({
            "object_index": i,
            "class_id": int(class_id),
            "x_center": x_center,
            "y_center": y_center,
            "width": width,
            "height": height,
            "track_id": matched_track["id"] if matched_track else None,
            "jersey_number": jersey_number
        })

    combined_analysis.append(frame_data)

# Save output
with open(OUTPUT_JSON_PATH, 'w') as f:
    json.dump(combined_analysis, f, indent=2)

print(f"✅ Final combined analysis saved to {OUTPUT_JSON_PATH}")
