from datetime import datetime, timezone
import os
from pathlib import Path
import uuid

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import HTMLResponse

S3_BUCKET = os.getenv("S3_BUCKET_NAME", "")
DYNAMO_TABLE = os.getenv("DYNAMODB_TABLE", "snapcloud-images")
CLOUDFRONT_DOMAIN = os.getenv("CLOUDFRONT_DOMAIN", "").rstrip("/")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}

s3_client = boto3.client("s3", region_name=AWS_REGION)
dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
app = FastAPI(title="SnapCloud API (DynamoDB + CloudFront)", version="0.6.0")


def require_bucket() -> str:
    if not S3_BUCKET:
        raise HTTPException(status_code=500, detail="S3_BUCKET_NAME is not set.")
    return S3_BUCKET


def build_image_url(bucket: str, key: str) -> str:
    if CLOUDFRONT_DOMAIN:
        prefix = "" if CLOUDFRONT_DOMAIN.startswith("http") else "https://"
        return f"{prefix}{CLOUDFRONT_DOMAIN}/{key}"
    return s3_client.generate_presigned_url(
        "get_object",
        Params={"Bucket": bucket, "Key": key},
        ExpiresIn=900,
    )


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "database": f"dynamodb://{DYNAMO_TABLE}",
        "cdn": CLOUDFRONT_DOMAIN or "presigned-s3-fallback",
    }


@app.post("/upload", status_code=201)
async def upload_image(file: UploadFile = File(...)):
    bucket = require_bucket()
    original_name = Path(file.filename or "").name
    ext = Path(original_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file type '{ext}'.")

    image_id = uuid.uuid4().hex[:12]
    key = f"uploads/{image_id}_{original_name}"
    contents = await file.read()

    try:
        s3_client.put_object(
            Bucket=bucket,
            Key=key,
            Body=contents,
            ContentType=file.content_type or "application/octet-stream",
        )
        table = dynamodb.Table(DYNAMO_TABLE)
        item = {
            "image_id": image_id,
            "filename": original_name,
            "s3_key": key,
            "size_bytes": len(contents),
            "uploaded_at": datetime.now(timezone.utc).isoformat(),
        }
        table.put_item(Item=item)
    except (BotoCoreError, ClientError) as exc:
        raise HTTPException(status_code=502, detail=f"AWS error: {exc}") from exc

    return {**item, "url": build_image_url(bucket, key)}


@app.get("/gallery")
def list_gallery():
    bucket = require_bucket()
    try:
        items = dynamodb.Table(DYNAMO_TABLE).scan().get("Items", [])
    except (BotoCoreError, ClientError) as exc:
        raise HTTPException(status_code=502, detail=f"DynamoDB scan failed: {exc}") from exc

    items.sort(key=lambda x: x.get("uploaded_at", ""), reverse=True)
    return {
        "count": len(items),
        "images": [
            {
                "image_id": it["image_id"],
                "filename": it["filename"],
                "size_bytes": int(it["size_bytes"]),
                "uploaded_at": it["uploaded_at"],
                "url": build_image_url(bucket, it["s3_key"]),
            }
            for it in items
        ],
    }


@app.delete("/image/{image_id}")
def delete_image(image_id: str):
    bucket = require_bucket()
    table = dynamodb.Table(DYNAMO_TABLE)
    resp = table.get_item(Key={"image_id": image_id})
    item = resp.get("Item")
    if not item:
        raise HTTPException(status_code=404, detail="Image not found")

    s3_client.delete_object(Bucket=bucket, Key=item["s3_key"])
    table.delete_item(Key={"image_id": image_id})
    return {"deleted": True, "image_id": image_id}


@app.get("/", response_class=HTMLResponse)
def home():
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>SnapCloud · Lab 6 (DynamoDB + CloudFront)</title>
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0b0f19; color: #f8fafc; margin: 0; padding: 32px 16px; }
    .container { max-width: 820px; margin: 0 auto; }
    .card { background: #111827; border: 1px solid #1f2937; border-radius: 12px; padding: 24px; margin-bottom: 24px; }
    h1 { margin: 0 0 8px 0; color: #38bdf8; }
    button { background: #0284c7; color: #fff; border: none; padding: 8px 14px; border-radius: 6px; font-weight: 600; cursor: pointer; }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 16px; margin-top: 16px; }
    .thumb { background: #1e293b; border-radius: 8px; padding: 8px; font-size: 12px; }
    .thumb img { width: 100%; height: 140px; object-fit: cover; border-radius: 6px; display: block; margin-bottom: 6px; }
  </style>
</head>
<body>
  <div class="container">
    <div class="card">
      <h1>SnapCloud v0.6 (DynamoDB + CloudFront CDN)</h1>
      <form id="uploadForm">
        <input type="file" id="fileInput" accept="image/*" required />
        <button type="submit">Upload</button>
      </form>
    </div>
    <div class="card">
      <h2 style="margin-top:0;">CDN-Accelerated Gallery</h2>
      <div id="gallery" class="grid">Loading...</div>
    </div>
  </div>
  <script>
    async function loadGallery() {
      const res = await fetch('/gallery');
      const data = await res.json();
      const el = document.getElementById('gallery');
      if (!data.images.length) { el.innerHTML = '<p style="color:#94a3b8;">No photos yet.</p>'; return; }
      el.innerHTML = data.images.map(img => `
        <div class="thumb">
          <img src="${img.url}" alt="${img.filename}" />
          <div>${img.filename}</div>
        </div>
      `).join('');
    }
    document.getElementById('uploadForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const input = document.getElementById('fileInput');
      const fd = new FormData();
      fd.append('file', input.files[0]);
      await fetch('/upload', { method: 'POST', body: fd });
      input.value = '';
      loadGallery();
    });
    loadGallery();
  </script>
</body>
</html>"""
