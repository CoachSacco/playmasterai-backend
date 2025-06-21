import os
import json
import cv2

# === CONFIGURATION ===
DETECTIONS_PATH = "exports/yolo_detections.json"
FRAMES_FOLDER = "yolo_outputs9998"
CROPPED_FOLDER = "cropped_jerseys"

# === SETUP OUTPUT FOLDER ===
os.makedirs(CROPPED_FOLDER, exist_ok=True)

# === LOAD DETECTIONS ===
with open(DETECTIONS_PATH, 'r') as f:
    detections = json.load(f)

jersey_counter = 0

# === LOOP THROUGH DETECTIONS ===
for detection in detections:
    frame_name = detection["frame"]
    label = detection["label"]

    if label.lower() != "jersey":
        continue

    # Bounding box
    x1, y1, x2, y2 = map(int, detection["bbox"])

    # Load corresponding frame image
    frame_path = os.path.join(FRAMES_FOLDER, frame_name)
    if not os.path.exists(frame_path):
        print(f"[WARN] Frame not found: {frame_path}")
        continue

    image = cv2.imread(frame_path)
    if image is None:
        print(f"[WARN] Could not read image: {frame_path}")
        continue

    # Crop the region and save
    cropped = image[y1:y2, x1:x2]
    output_path = os.path.join(CROPPED_FOLDER, f"{os.path.splitext(frame_name)[0]}_jersey_{jersey_counter}.jpg")
    cv2.imwrite(output_path, cropped)
    jersey_counter += 1

print(f"[INFO] Saved {jersey_counter} cropped jerseys to: {CROPPED_FOLDER}")
