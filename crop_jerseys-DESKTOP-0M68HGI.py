import os
import json
import cv2

# Load detection data
with open("exports/yolo_detections.json", "r") as f:
    detections = json.load(f)

# Create output folder
output_dir = "cropped_jerseys"
os.makedirs(output_dir, exist_ok=True)

# Loop through each detection
for idx, det in enumerate(detections):
    frame_idx = det["frame"]
    bbox = det["bbox"]
    source_folder = det["source"]

    # Build path to frame image
    frame_filename = os.path.join(source_folder, "video_analysis", f"frame_{frame_idx:05}.jpg")
    if not os.path.exists(frame_filename):
        print(f"[WARNING] Frame not found: {frame_filename}")
        continue

    # Load the frame
    image = cv2.imread(frame_filename)
    if image is None:
        print(f"[WARNING] Failed to read image: {frame_filename}")
        continue

    height, width = image.shape[:2]

    # Convert normalized bbox to pixel values
    x_center = bbox["x_center"] * width
    y_center = bbox["y_center"] * height
    w = bbox["width"] * width
    h = bbox["height"] * height

    x1 = int(max(x_center - w / 2, 0))
    y1 = int(max(y_center - h / 2, 0))
    x2 = int(min(x_center + w / 2, width - 1))
    y2 = int(min(y_center + h / 2, height - 1))

    cropped = image[y1:y2, x1:x2]
    out_path = os.path.join(output_dir, f"crop_{idx}_f{frame_idx}.jpg")
    cv2.imwrite(out_path, cropped)

print(f"[INFO] Cropping complete. Saved to: {output_dir}")
