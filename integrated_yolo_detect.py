import os
import torch
from pathlib import Path
from PIL import Image
from tqdm import tqdm
import shutil

# === CONFIGURATION ===
frames_dir = Path("frames")  # Folder where all video frames are stored
output_dir = Path("yolo_outputs")  # Where to store YOLO detection images

# === SETUP ===
# Load YOLOv5 model
model = torch.hub.load('ultralytics/yolov5', 'yolov5s', trust_repo=True)
model.conf = 0.25  # Confidence threshold
model.iou = 0.45   # IoU threshold

# Prepare output folder
if output_dir.exists():
    shutil.rmtree(output_dir)
output_dir.mkdir(parents=True, exist_ok=True)

# === RUN DETECTION ===
print(f"[INFO] Running YOLO detection on {len(list(frames_dir.glob('*.jpg')))} frames...")
for frame_path in tqdm(sorted(frames_dir.glob("*.jpg"))):
    img = Image.open(frame_path)
    results = model(img, size=640)
    results.save(save_dir=output_dir)

print(f"[INFO] YOLO detection complete. Results saved in '{output_dir}'.")
