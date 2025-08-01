import cloudinary
import cloudinary.api
import json

# CONFIGURE CLOUDINARY CREDENTIALS
cloudinary.config(
    cloud_name="dbalijztp",
    api_key="187639757495464",
    api_secret="FJ54L3MilfTQr8KpumCFbPxLZBg",
    secure=True
)

OUTPUT_PATH = "cloudinary_filenames.txt"

def fetch_all_images():
    all_filenames = []
    next_cursor = None

    while True:
        response = cloudinary.api.resources(
            type="upload",
            resource_type="image",
            max_results=500,
            next_cursor=next_cursor
        )

        for item in response.get("resources", []):
            public_id = item.get("public_id", "")
            if public_id.startswith("frame_"):
                filename = public_id.split("/")[-1] + ".jpg"
                all_filenames.append(filename)

        next_cursor = response.get("next_cursor")
        if not next_cursor:
            break

    return all_filenames

print("📡 Fetching all Cloudinary image filenames...")
frames = fetch_all_images()

with open(OUTPUT_PATH, "w") as f:
    for name in frames:
        f.write(name + "\n")

print(f"✅ Done! Saved {len(frames)} filenames to {OUTPUT_PATH}")
