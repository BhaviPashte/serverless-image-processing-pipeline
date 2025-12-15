import json
import os
import boto3
from datetime import datetime

s3 = boto3.client("s3")

INPUT_BUCKET = os.environ["INPUT_BUCKET"]

def lambda_handler(event, context):
    try:
        # Handle CORS preflight
        if event.get("httpMethod") == "OPTIONS":
            return build_response(200, {})

        body = json.loads(event.get("body", "{}"))
        filename = body.get("filename")

        if not filename:
            return build_response(400, {"message": "filename is required"})

        # Add timestamp prefix
        timestamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
        object_key = f"uploads/{timestamp}-{filename}"

        # Generate PUT URL (NO content-type)
        presigned_url = s3.generate_presigned_url(
            "put_object",
            Params={
                "Bucket": INPUT_BUCKET,
                "Key": object_key,
            },
            ExpiresIn=3600
        )

        return build_response(200, {
            "uploadUrl": presigned_url,
            "objectKey": object_key
        })

    except Exception as e:
        print("ERROR:", e)
        return build_response(500, {"message": str(e)})


def build_response(status, body):
    return {
        "statusCode": status,
        "headers": {
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type",
            "Access-Control-Allow-Methods": "OPTIONS,POST",
            "Content-Type": "application/json"
        },
        "body": json.dumps(body)
    }
