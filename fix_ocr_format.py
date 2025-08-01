import json

# Load the current ocr_results.json
with open("ocr_results.json", "r") as f:
    data = json.load(f)

# If it's already a dict, do nothing
if isinstance(data, dict):
    print("No fix needed — already in dictionary format.")
else:
    # Convert list of dicts to a dictionary
    fixed_data = {
        item["image_filename"]: item["ocr_result"]
        for item in data if isinstance(item, dict) and "image_filename" in item and "ocr_result" in item
    }

    # Save the fixed version
    with open("ocr_results.json", "w") as f:
        json.dump(fixed_data, f, indent=2)

    print("✅ ocr_results.json format fixed and saved.")
