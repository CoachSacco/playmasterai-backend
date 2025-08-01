import os
import json
import pytesseract
from PIL import Image
from tqdm import tqdm

# === Paths ===
CROPS_DIR = 'cropped_jerseys'
OCR_RESULTS_PATH = 'ocr_results.json'

# === Load existing OCR results (if any) ===
if os.path.exists(OCR_RESULTS_PATH):
    with open(OCR_RESULTS_PATH, 'r') as f:
        ocr_results = json.load(f)
else:
    ocr_results = {}

# === Gather all crop files ===
all_crop_files = sorted([f for f in os.listdir(CROPS_DIR) if f.endswith('.jpg')])
total_files = len(all_crop_files)
already_processed = set(ocr_results.keys())

# === Run OCR ===
print(f"[INFO] OCR script started. Total crops: {total_files}. Already processed: {len(already_processed)}")
progress_bar = tqdm(all_crop_files, desc="Running OCR", unit="crop")
batch_counter = 0

for filename in progress_bar:
    if filename in already_processed:
        continue

    crop_path = os.path.join(CROPS_DIR, filename)

    try:
        img = Image.open(crop_path)
        text = pytesseract.image_to_string(img, config='--psm 7 -c tessedit_char_whitelist=0123456789').strip()
    except Exception as e:
        text = ""
        print(f"[WARN] Failed OCR on {filename}: {e}")

    ocr_results[filename] = text
    batch_counter += 1

    # Save every 500 new results
    if batch_counter >= 500:
        with open(OCR_RESULTS_PATH, 'w') as f:
            json.dump(ocr_results, f, indent=2)
        batch_counter = 0

# Final save
with open(OCR_RESULTS_PATH, 'w') as f:
    json.dump(ocr_results, f, indent=2)

print(f"\n✅ OCR complete. Total crops processed: {len(ocr_results)}")
