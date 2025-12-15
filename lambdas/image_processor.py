import os
import io
import boto3
from PIL import Image
from urllib.parse import quote

s3 = boto3.client("s3")
OUTPUT_BUCKET = os.environ["OUTPUT_BUCKET"]

TARGET_SIZES = [
    ("1080p", 1920),
    ("720p", 1280),
    ("480p", 854),
]

def lambda_handler(event, context):
    print("🔔 EVENT TRIGGERED:", event)

    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = record["s3"]["object"]["key"]
        print("📥 INPUT KEY:", key)

        if not key.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            print("⏭ Skipping non-image:", key)
            continue

        process_image(bucket, key)

    return {"statusCode": 200}


def process_image(input_bucket, input_key):

    base_filename = input_key.split("/")[-1]
    print("📌 BASE FILENAME:", base_filename)

    name_without_ext = ".".join(base_filename.split(".")[:-1])
    print("📌 NAME WITHOUT EXT:", name_without_ext)

    obj = s3.get_object(Bucket=input_bucket, Key=input_key)
    img_data = obj["Body"].read()

    image = Image.open(io.BytesIO(img_data)).convert("RGB")

    for label, width in TARGET_SIZES:
        resized = resize_image(image, width)
        upload_resized(resized, name_without_ext, label)


def resize_image(image, target_width):
    w, h = image.size

    if w <= target_width:
        print("⚠️ Not resizing (would upscale)")
        return image

    aspect = h / w
    new_height = int(target_width * aspect)

    print(f"📐 RESIZE → {target_width}x{new_height}")
    return image.resize((target_width, new_height), Image.LANCZOS)


def upload_resized(image, base_name, label):

    safe_name = quote(base_name)
    output_key = f"{label}/{safe_name}.webp"

    print("📤 OUTPUT KEY:", output_key)

    buffer = io.BytesIO()
    image.save(buffer, format="WEBP", quality=80)
    buffer.seek(0)

    s3.put_object(
        Bucket=OUTPUT_BUCKET,
        Key=output_key,
        Body=buffer,
        ContentType="image/webp"
    )

    print(f"✅ Uploaded: s3://{OUTPUT_BUCKET}/{output_key}")
