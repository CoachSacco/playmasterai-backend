import json
import os
from collections import defaultdict

DEEPSORT_OUTPUT_PATH = 'deepsort_outputs/tracks.json'
FRAMES_FOLDER = 'yolo_outputs9998/video_analysis/frames'
OUTPUT_PATH = 'final_analysis_input.json'

def load_tracks():
    with open(DEEPSORT_OUTPUT_PATH, 'r') as f:
        return json.load(f)

def generate_final_json(flat_tracks):
    # Group objects by frame number
    frames_dict = defaultdict(list)
    for obj in flat_tracks:
        frame_number = obj["frame"]
        frames_dict[frame_number].append(obj)

    final_data = []

    for frame_number in sorted(frames_dict.keys()):
        frame_filename = f"frame_{frame_number:05d}.jpg"
        frame_path = os.path.join(FRAMES_FOLDER, frame_filename)

        objects = []
        for obj in frames_dict[frame_number]:
            objects.append({
                "id": obj["track_id"],
                "class": obj.get("class", None),  # Optional, if not present
                "bbox": obj["bbox"],
                "jersey_number": obj.get("jersey_number", None)
            })

        final_data.append({
            "frame": frame_number,
            "frame_path": frame_path,
            "objects": objects
        })

    return final_data

if __name__ == "__main__":
    print("Loading DeepSORT tracking data...")
    tracks = load_tracks()

    print("Generating final_analysis_input.json...")
    result = generate_final_json(tracks)

    with open(OUTPUT_PATH, 'w') as f:
        json.dump(result, f, indent=2)

    print(f"Saved final analysis file to {OUTPUT_PATH}")
