import os
from pathlib import Path
import socket
import uuid

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import HTMLResponse, Response

S3_BUCKET = os.getenv("S3_BUCKET_NAME", "")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}

s3_client = boto3.client("s3", region_name=AWS_REGION)
app = FastAPI(title="SnapCloud API (S3 Edition)", version="0.2.0")


def require_bucket() -> str:
    if not S3_BUCKET:
        raise HTTPException(
            status_code=500,
            detail="S3_BUCKET_NAME environment variable is not set.",
        )
    return S3_BUCKET


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "host": socket.gethostname(),
        "storage": f"s3://{S3_BUCKET}" if S3_BUCKET else "UNCONFIGURED",
        "region": AWS_REGION,
    }


@app.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    bucket = require_bucket()
    original_name = Path(file.filename or "").name
    ext = Path(original_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: {sorted(ALLOWED_EXTENSIONS)}",
        )

    key = f"uploads/{uuid.uuid4().hex[:8]}_{original_name}"
    contents = await file.read()
    try:
        s3_client.put_object(
            Bucket=bucket,
            Key=key,
            Body=contents,
            ContentType=file.content_type or "application/octet-stream",
        )
    except (BotoCoreError, ClientError) as exc:
        raise HTTPException(status_code=502, detail=f"S3 upload failed: {exc}") from exc

    return {
        "message": f"Uploaded durably to s3://{bucket}/{key}",
        "key": key,
        "size_bytes": len(contents),
        "url": f"/images/{key}",
    }


@app.get("/gallery")
def list_gallery():
    bucket = require_bucket()
    try:
        resp = s3_client.list_objects_v2(Bucket=bucket, Prefix="uploads/")
    except (BotoCoreError, ClientError) as exc:
        raise HTTPException(status_code=502, detail=f"S3 list failed: {exc}") from exc

    objects = sorted(
        resp.get("Contents", []),
        key=lambda obj: obj["LastModified"],
        reverse=True,
    )
    return {
        "count": len(objects),
        "images": [
            {
                "filename": Path(obj["Key"]).name,
                "key": obj["Key"],
                "size_bytes": obj["Size"],
                "url": f"/images/{obj['Key']}",
            }
            for obj in objects
        ],
    }


@app.get("/images/{key:path}")
def get_image(key: str):
    bucket = require_bucket()
    try:
        obj = s3_client.get_object(Bucket=bucket, Key=key)
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code")
        if code == "NoSuchKey":
            raise HTTPException(status_code=404, detail="Image not found") from exc
        raise HTTPException(status_code=502, detail=f"S3 fetch failed: {exc}") from exc

    return Response(
        content=obj["Body"].read(),
        media_type=obj.get("ContentType", "application/octet-stream"),
    )


@app.get("/", response_class=HTMLResponse)
def home():
    hostname = socket.gethostname()
    bucket_label = S3_BUCKET or "UNCONFIGURED (set S3_BUCKET_NAME)"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SnapCloud · Lab 2 (S3)</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0b0f19; color: #f8fafc; margin: 0; padding: 32px 16px; }}
    .container {{ max-width: 820px; margin: 0 auto; }}
    .card {{ background: #111827; border: 1px solid #1f2937; border-radius: 12px; padding: 24px; margin-bottom: 24px; }}
    h1 {{ margin: 0 0 6px 0; color: #38bdf8; }}
    .meta {{ color: #94a3b8; font-size: 14px; margin-bottom: 16px; }}
    .upload-row {{ display: flex; gap: 12px; flex-wrap: wrap; align-items: center; }}
    button {{ background: #0284c7; color: #fff; border: none; padding: 10px 18px; border-radius: 8px; font-weight: 600; cursor: pointer; }}
    button:hover {{ background: #0369a1; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 16px; margin-top: 16px; }}
    .thumb {{ background: #1e293b; border-radius: 8px; padding: 8px; font-size: 12px; word-break: break-all; }}
    .thumb img {{ width: 100%; height: 140px; object-fit: cover; border-radius: 6px; display: block; margin-bottom: 6px; }}
    #status {{ margin-top: 12px; font-size: 14px; color: #4ade80; }}
  </style>
</head>
<body>
  <div class="container">
    <div class="card">
      <h1>SnapCloud v0.2 (Amazon S3)</h1>
      <div class="meta">Host: <code>{hostname}</code> · Storage: <code>s3://{bucket_label}</code></div>
      <form id="uploadForm" class="upload-row">
        <input type="file" id="fileInput" accept="image/*" required />
        <button type="submit">Upload to S3</button>
      </form>
      <div id="status"></div>
    </div>
    <div class="card">
      <h2 style="margin-top: 0;">Durable Gallery</h2>
      <div id="gallery" class="grid">Loading...</div>
    </div>
  </div>
  <script>
    async function loadGallery() {{
      const res = await fetch('/gallery');
      const data = await res.json();
      const el = document.getElementById('gallery');
      if (!data.images || !data.images.length) {{
        el.innerHTML = '<p style="color:#94a3b8;">No photos in S3 yet.</p>';
        return;
      }}
      el.innerHTML = data.images.map(img => `
        <div class="thumb">
          <img src="${{img.url}}" alt="${{img.filename}}" />
          <div>${{img.filename}}</div>
        </div>
      `).join('');
    }}
    document.getElementById('uploadForm').addEventListener('submit', async (e) => {{
      e.preventDefault();
      const input = document.getElementById('fileInput');
      if (!input.files.length) return;
      const formData = new FormData();
      formData.append('file', input.files[0]);
      const status = document.getElementById('status');
      status.textContent = 'Uploading to S3...';
      const res = await fetch('/upload', {{ method: 'POST', body: formData }});
      const data = await res.json();
      status.textContent = res.ok ? data.message : (data.detail || 'Upload failed');
      input.value = '';
      loadGallery();
    }});
    loadGallery();
  </script>
</body>
</html>"""
