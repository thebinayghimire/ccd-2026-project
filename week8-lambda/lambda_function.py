import json
import struct
from urllib.parse import unquote_plus

import boto3

s3 = boto3.client("s3")


def parse_png_dimensions(data: bytes) -> tuple[int, int] | None:
    if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
        width, height = struct.unpack(">II", data[16:24])
        return width, height
    return None


def lambda_handler(event, context):
    processed = []
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = unquote_plus(record["s3"]["object"]["key"])

        head = s3.head_object(Bucket=bucket, Key=key)
        size_bytes = head["ContentLength"]
        content_type = head.get("ContentType", "unknown")

        # Read first 64 bytes to inspect PNG header without external native libs
        partial = s3.get_object(Bucket=bucket, Key=key, Range="bytes=0-63")["Body"].read()
        dims = parse_png_dimensions(partial)

        summary = {
            "bucket": bucket,
            "key": key,
            "size_bytes": size_bytes,
            "content_type": content_type,
            "dimensions": f"{dims[0]}x{dims[1]}" if dims else "non-png/unknown",
        }
        print(f"Processed S3 upload: {json.dumps(summary)}")

        # Tag the object in S3 so we have visible proof Lambda ran
        s3.put_object_tagging(
            Bucket=bucket,
            Key=key,
            Tagging={
                "TagSet": [
                    {"Key": "snapcloud-processed", "Value": "true"},
                    {"Key": "dimensions", "Value": summary["dimensions"]},
                ]
            },
        )
        processed.append(summary)

    return {"statusCode": 200, "processed": processed}
