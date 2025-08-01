# Filename: export_yolo_to_json.py

import os
import json
import re
from pathlib import Path

# Input: All folders that start with 'yolo_outputs'
base_dir = Path(__file__).resolve().parent
output_dirs = [d for d in base_dir.iterdir() if d.is_dir() and d.name.startswith('yolo_outputs')]

# Output folder
export_dir = base_dir / "exports"
export_dir.mkdir(exist_ok=True)

# Output file
output_file = export_dir / "yolo_detections.json"

# Regex to extract frame number
frame_pattern = re.compile(r"frame_(\d+)\.txt")

# Gather data
all_detections = []

for out_dir in output_dirs:
    labels_dir = out_dir / "video_analysis" / "labels"
    if not labels_dir.exists():
        print(f"[WARNING] Skipping {out_dir} (no 'labels' folder found)")
        continue

    for label_file in labels_dir.glob("*.txt"):
        match = frame_pattern.search(label_file.name)
        if not match:
            continue
        frame_num = int(match.group(1))

        with open(label_file, "r") as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) < 5:
                    continue
                cls_id, x_center, y_center, width, height = map(float, parts[:5])
                detection = {
                    "frame": frame_num,
                    "class_id": int(cls_id),
                    "bbox": {
                        "x_center": x_center,
                        "y_center": y_center,
                        "width": width,
                        "height": height
                    },
                    "confidence": float(parts[5]) if len(parts) == 6 else None,
                    "source": out_dir.name
                }
                all_detections.append(detection)

# Save to JSON
with open(output_file, "w") as f:
    json.dump(all_detections, f, indent=2)

print(f"[INFO] Exported {len(all_detections)} detections to {output_file}")
