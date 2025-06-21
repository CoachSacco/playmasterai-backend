import os
import json
from deep_sort_pytorch.deep_sort import DeepSort
import cv2
from tqdm import tqdm

# Paths
YOLO_LABELS_DIR = 'yolo_outputs9998/video_analysis/labels'
FRAME_IMAGES_DIR = 'yolo_outputs9998/video_analysis'
OUTPUT_TRACKS_PATH = 'deepsort_outputs/tracks.json'

# Initialize DeepSORT
deepsort = DeepSort(
    model_path='deep_sort_pytorch/deep_sort/deep/checkpoint/ckpt.t7',
    max_dist=0.2, min_confidence=0.3, nms_max_overlap=1.0,
    max_iou_distance=0.7, max_age=70, n_init=3, nn_budget=100,
    use_cuda=True
)

# Prepare storage for all tracks
all_tracks = []

# Get sorted frame list
frame_files = sorted([f for f in os.listdir(YOLO_LABELS_DIR) if f.endswith('.txt')])

for label_file in tqdm(frame_files, desc="Tracking frames"):
    frame_id = int(label_file.replace('frame_', '').replace('.txt', ''))
    label_path = os.path.join(YOLO_LABELS_DIR, label_file)
    frame_path = os.path.join(FRAME_IMAGES_DIR, f"frame_{str(frame_id).zfill(5)}.jpg")

    if not os.path.exists(frame_path):
        continue

    # Read detections from YOLO label file
    detections = []
    with open(label_path, 'r') as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) != 5:
                continue
            _, x_center, y_center, width, height = map(float, parts)
            # Convert from YOLO format to [x1, y1, x2, y2]
            x1 = x_center - width / 2
            y1 = y_center - height / 2
            x2 = x_center + width / 2
            y2 = y_center + height / 2
            detections.append([x1 * 1920, y1 * 1080, (x2 - x1) * 1920, (y2 - y1) * 1080, 0.9])  # dummy confidence

    if not detections:
        continue

    # Read the image
    frame = cv2.imread(frame_path)

    # Update DeepSORT tracker
    outputs = deepsort.update_tracks(detections, frame=frame)

    for track in outputs:
        all_tracks.append({
            'frame': frame_id,
            'track_id': track.track_id,
            'bbox': track.to_ltrb()
        })

# Save to JSON
with open(OUTPUT_TRACKS_PATH, 'w') as f:
    json.dump(all_tracks, f, indent=2)

print(f"Tracking complete. Results saved to {OUTPUT_TRACKS_PATH}")
