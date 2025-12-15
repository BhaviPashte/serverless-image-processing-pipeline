import json
import os
import boto3

s3 = boto3.client("s3")
OUTPUT_BUCKET = os.environ["OUTPUT_BUCKET"]

def lambda_handler(event, context):

    if event.get("httpMethod") == "OPTIONS":
        return build_response(200, {})

    base_key = event["queryStringParameters"]["baseKey"]
    name_without_ext = ".".join(base_key.split("/")[-1].split(".")[:-1])

    sizes = ["1080p", "720p", "480p"]

    urls = {}

    for label in sizes:
        key = f"{label}/{name_without_ext}.webp"

        url = s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": OUTPUT_BUCKET, "Key": key},
            ExpiresIn=3600
        )

        urls[label] = url

    return build_response(200, {"images": urls})


def build_response(status, body):
    return {
        "statusCode": status,
        "headers": {
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type",
            "Access-Control-Allow-Methods": "OPTIONS,GET",
            "Content-Type": "application/json"
        },
        "body": json.dumps(body)
    }
