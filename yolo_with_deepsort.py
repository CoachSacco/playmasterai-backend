import os
import cv2
import torch
import numpy as np
from pathlib import Path
from deep_sort_pytorch.utils.parser import get_config
from deep_sort_pytorch.deep_sort import DeepSort

# Path setup
BASE_DIR = Path(__file__).resolve().parent
YOLO_FOLDER = BASE_DIR / "yolo_outputs9998" / "video_analysis"
FRAMES_FOLDER = YOLO_FOLDER / "frames"
LABELS_FOLDER = YOLO_FOLDER / "labels"
OUTPUT_FOLDER = BASE_DIR / "deepsort_outputs"
OUTPUT_FOLDER.mkdir(exist_ok=True)

# Initialize DeepSort
cfg = get_config()
cfg.merge_from_file(BASE_DIR / "deep_sort_pytorch" / "configs" / "deep_sort.yaml")

deepsort = DeepSort(
    model_path=str(BASE_DIR / "deep_sort_pytorch" / "deep_sort" / "deep" / "checkpoint" / "ckpt.t7"),
    max_dist=cfg.DEEPSORT.MAX_DIST,
    min_confidence=cfg.DEEPSORT.MIN_CONFIDENCE,
    nms_max_overlap=cfg.DEEPSORT.NMS_MAX_OVERLAP,
    max_iou_distance=cfg.DEEPSORT.MAX_IOU_DISTANCE,
    max_age=cfg.DEEPSORT.MAX_AGE,
    n_init=cfg.DEEPSORT.N_INIT,
    nn_budget=cfg.DEEPSORT.NN_BUDGET,
    use_cuda=torch.cuda.is_available()
)

# Process each frame
frame_files = sorted(FRAMES_FOLDER.glob("*.jpg"))

for frame_path in frame_files:
    frame = cv2.imread(str(frame_path))
    frame_num = int(frame_path.stem.split('_')[1])

    label_path = LABELS_FOLDER / f"{frame_path.stem}.txt"
    detections = []

    if label_path.exists():
        with open(label_path, 'r') as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) < 5:
                    continue
                class_id, x_center, y_center, width, height = map(float, parts[:5])
                bbox = [
                    int((x_center - width / 2) * frame.shape[1]),  # x1
                    int((y_center - height / 2) * frame.shape[0]), # y1
                    int((x_center + width / 2) * frame.shape[1]),  # x2
                    int((y_center + height / 2) * frame.shape[0])  # y2
                ]
                detections.append((bbox, 0.99, class_id))  # confidence 0.99 placeholder

    # Run DeepSORT tracking
    bbox_xyxy = [d[0] for d in detections]
    confidences = [d[1] for d in detections]
    class_ids = [d[2] for d in detections]

    outputs = deepsort.update(np.array(bbox_xyxy), confidences, class_ids, frame)

    # Draw and save frame
    for x1, y1, x2, y2, track_id in outputs:
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(frame, f"ID: {track_id}", (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

    save_path = OUTPUT_FOLDER / f"tracked_{frame_path.name}"
    cv2.imwrite(str(save_path), frame)

print(f"[INFO] DeepSORT tracking complete. Output frames saved in: {OUTPUT_FOLDER}")
