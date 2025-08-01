import os
import json
from PIL import Image
import pytesseract
from tqdm import tqdm

# Configurations
CROPPED_IMAGES_DIR = r"C:\Users\John R Sacco\OneDrive\Desktop\PlayMasterAI-Backend\cropped_jerseys"
OUTPUT_JSON_PATH = 'ocr_results.json'

# Optional Tesseract config for digit-only recognition
tesseract_config = '--psm 8 -c tessedit_char_whitelist=0123456789'

# Storage for results
ocr_results = []

# Process each image
for filename in tqdm(os.listdir(CROPPED_IMAGES_DIR)):
    if not filename.lower().endswith(('.png', '.jpg', '.jpeg')):
        continue

    image_path = os.path.join(CROPPED_IMAGES_DIR, filename)
    try:
        image = Image.open(image_path)
        ocr_text = pytesseract.image_to_string(image, config=tesseract_config).strip()
        ocr_results.append({
            "image_filename": filename,
            "ocr_result": ocr_text
        })
    except Exception as e:
        ocr_results.append({
            "image_filename": filename,
            "ocr_result": None,
            "error": str(e)
        })

# Save to JSON
with open(OUTPUT_JSON_PATH, 'w') as f:
    json.dump(ocr_results, f, indent=2)

print(f"OCR complete. Results saved to {OUTPUT_JSON_PATH}")
