import sys
sys.path.append('deep_sort_pytorch')


import os
import json
import cv2
import numpy as np
from tqdm import tqdm
from deep_sort_pytorch.deep_sort import DeepSort

# === Paths ===
YOLO_LABELS_DIR = 'yolo_outputs9998/video_analysis/labels'
FRAME_IMAGES_DIR = 'yolo_outputs9998/video_analysis'
OUTPUT_TRACKS_PATH = 'deepsort_outputs/tracks.json'

# === Initialize DeepSORT ===
deepsort = DeepSort(
    model_path='deep_sort_pytorch/deep_sort/deep/checkpoint/ckpt.t7',
    max_dist=0.2, min_confidence=0.3, nms_max_overlap=1.0,
    max_iou_distance=0.7, max_age=70, n_init=3, nn_budget=100,
    use_cuda=True
)

all_tracks = []
frame_files = sorted([f for f in os.listdir(YOLO_LABELS_DIR) if f.endswith('.txt')])

for label_file in tqdm(frame_files, desc="Tracking frames"):
    frame_id = int(label_file.replace('frame_', '').replace('.txt', ''))
    label_path = os.path.join(YOLO_LABELS_DIR, label_file)
    frame_path = os.path.join(FRAME_IMAGES_DIR, f"frame_{str(frame_id).zfill(5)}.jpg")

    if not os.path.exists(frame_path):
        print(f"[SKIP] Frame {frame_id}: Missing image")
        continue

    frame = cv2.imread(frame_path)
    if frame is None:
        print(f"[SKIP] Frame {frame_id}: Failed to load image")
        continue

    bboxes, confidences, class_ids = [], [], []

    with open(label_path, 'r') as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) < 5:
                continue
            if len(parts) == 6:
                _, x_center, y_center, width, height, conf = map(float, parts)
            else:
                _, x_center, y_center, width, height = map(float, parts)
                conf = 0.9

            x = (x_center - width / 2) * 1920
            y = (y_center - height / 2) * 1080
            w = width * 1920
            h = height * 1080

            if w <= 1 or h <= 1 or x < 0 or y < 0 or x + w > frame.shape[1] or y + h > frame.shape[0]:
                continue

            bboxes.append([x, y, w, h])
            confidences.append(conf)
            class_ids.append(0)

    if not bboxes:
        print(f"[SKIP] Frame {frame_id}: No valid detections")
        continue

    try:
        tracks_raw, _ = deepsort.update(np.array(bboxes), confidences, class_ids, frame)
    except Exception as e:
        print(f"[ERROR] Frame {frame_id}: DeepSORT failed with error: {e}")
        continue

    print(f"→ Frame {frame_id}: {len(tracks_raw)} tracks returned")

    for track in tracks_raw:
        if isinstance(track, (list, np.ndarray)) and len(track) >= 6:
            x1, y1, x2, y2, _, track_id = track
            all_tracks.append({
                'frame': frame_id,
                'track_id': int(track_id),
                'bbox': [float(x1), float(y1), float(x2), float(y2)]
            })
        else:
            print(f"[WARN] Frame {frame_id}: Unexpected track format: {track}")

# === Save ===
os.makedirs(os.path.dirname(OUTPUT_TRACKS_PATH), exist_ok=True)
with open(OUTPUT_TRACKS_PATH, 'w') as f:
    json.dump(all_tracks, f, indent=2)

print(f"\n✅ Tracking complete. Results saved to {OUTPUT_TRACKS_PATH}")
