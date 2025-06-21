import cv2
import os
import subprocess
import sys

# Step 1: Set paths
video_path = r"C:\Users\John R Sacco\OneDrive\Desktop\PlayMasterAI-Backend\yolo-defensive-cv\data\Jackson-Olin vs Bessemer City 09-27-2024 L 8-40 (8538398) (1)\output.mp4"
frames_folder = "frames"
output_folder = os.path.abspath(frames_folder)

# Step 2: Extract frames
def extract_frames(video_path, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    vidcap = cv2.VideoCapture(video_path)
    success, image = vidcap.read()
    count = 0
    while success:
        frame_path = os.path.join(output_folder, f"frame_{count:05d}.jpg")
        cv2.imwrite(frame_path, image)
        success, image = vidcap.read()
        count += 1
    print(f"[INFO] Extracted {count} frames to '{output_folder}'.")

# Step 3: Run YOLOv5 detection
def run_yolo_detection(frames_folder):
    yolo_command = [
        sys.executable, 'yolov5/detect.py',
        '--weights', 'yolov5s.pt',
        '--source', frames_folder,
        '--project', 'yolo_outputs9998',  # Ensure output folder is unified for all frames
        '--name', 'video_analysis',
        '--exist-ok',
        '--save-txt',       # Save raw label data
        '--save-conf'       # Include confidence scores
    ]
    subprocess.run(yolo_command)
    print("[INFO] YOLOv5 detection complete. Results in 'yolo_outputs9998'.")

# Step 4: Main flow
if __name__ == "__main__":
    extract_frames(video_path, output_folder)
    run_yolo_detection(output_folder)
