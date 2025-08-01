import json
import re
from tqdm import tqdm

INPUT_PATH = 'ocr_results.json'
OUTPUT_PATH = 'filtered_ocr_results.json'  # <-- Match this to what your final script expects

# Load the raw OCR results
with open(INPUT_PATH, 'r') as infile:
    raw_data = json.load(infile)

cleaned_results = []

# Common OCR misreads and fixes
corrections = {
    'O': '0',
    'D': '0',
    'I': '1',
    'L': '1',
    'Z': '2',
    'S': '5',
    'B': '8'
}

def clean_text(text):
    if not text:
        return ''
    text = text.strip().upper()
    for wrong, right in corrections.items():
        text = text.replace(wrong, right)
    text = re.sub(r'[^0-9]', '', text)  # Keep digits only
    return text

# Clean and filter loop
for item in tqdm(raw_data, desc="Filtering OCR results"):
    filename = item.get("image_filename", "")
    raw_text = item.get("ocr_result", "")
    cleaned_text = clean_text(raw_text)

    if cleaned_text:  # Only keep entries with valid numbers
        cleaned_results.append({
            "image_filename": filename,
            "jersey_number": cleaned_text
        })

# Save cleaned results
with open(OUTPUT_PATH, 'w') as outfile:
    json.dump(cleaned_results, outfile, indent=2)

print(f"Filtering complete. {len(cleaned_results)} valid entries saved to {OUTPUT_PATH}")
