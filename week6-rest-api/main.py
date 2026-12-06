import os
from pathlib import Path
import uuid

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import Depends, FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from models import ImageRecord, SessionLocal, init_db

S3_BUCKET = os.getenv("S3_BUCKET_NAME", "")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}

s3_client = boto3.client("s3", region_name=AWS_REGION)
app = FastAPI(title="SnapCloud REST API (Presigned URLs)", version="0.4.0")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def require_bucket() -> str:
    if not S3_BUCKET:
        raise HTTPException(status_code=500, detail="S3_BUCKET_NAME is not set.")
    return S3_BUCKET


def generate_presigned_url(bucket: str, key: str, expires_in: int = 3600) -> str:
    return s3_client.generate_presigned_url(
        "get_object",
        Params={"Bucket": bucket, "Key": key},
        ExpiresIn=expires_in,
    )


@app.get("/health")
def health_check():
    return {"status": "ok", "bucket": S3_BUCKET or "UNCONFIGURED"}


@app.post("/upload", status_code=201)
async def upload_image(file: UploadFile = File(...), db: Session = Depends(get_db)):
    bucket = require_bucket()
    original_name = Path(file.filename or "").name
    ext = Path(original_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file type '{ext}'.")

    key = f"uploads/{uuid.uuid4().hex[:8]}_{original_name}"
    contents = await file.read()
    content_type = file.content_type or "application/octet-stream"

    try:
        s3_client.put_object(Bucket=bucket, Key=key, Body=contents, ContentType=content_type)
    except (BotoCoreError, ClientError) as exc:
        raise HTTPException(status_code=502, detail=f"S3 upload failed: {exc}") from exc

    record = ImageRecord(
        filename=original_name,
        s3_key=key,
        content_type=content_type,
        size_bytes=len(contents),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "id": record.id,
        "filename": record.filename,
        "share_url": generate_presigned_url(bucket, record.s3_key, expires_in=3600),
    }


@app.get("/gallery")
def list_gallery(db: Session = Depends(get_db)):
    bucket = require_bucket()
    records = db.query(ImageRecord).order_by(ImageRecord.uploaded_at.desc()).all()
    return {
        "count": len(records),
        "images": [
            {
                "id": r.id,
                "filename": r.filename,
                "size_bytes": r.size_bytes,
                "uploaded_at": r.uploaded_at.isoformat(),
                "url": generate_presigned_url(bucket, r.s3_key, expires_in=900),
            }
            for r in records
        ],
    }


@app.get("/share/{image_id}")
def share_image(
    image_id: int,
    expires_in: int = Query(default=3600, ge=60, le=86400),
    db: Session = Depends(get_db),
):
    bucket = require_bucket()
    record = db.query(ImageRecord).filter(ImageRecord.id == image_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Image not found")
    return {
        "id": record.id,
        "filename": record.filename,
        "expires_in_seconds": expires_in,
        "presigned_url": generate_presigned_url(bucket, record.s3_key, expires_in=expires_in),
    }


@app.delete("/image/{image_id}")
def delete_image(image_id: int, db: Session = Depends(get_db)):
    bucket = require_bucket()
    record = db.query(ImageRecord).filter(ImageRecord.id == image_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Image not found")

    try:
        s3_client.delete_object(Bucket=bucket, Key=record.s3_key)
    except (BotoCoreError, ClientError) as exc:
        raise HTTPException(status_code=502, detail=f"S3 delete failed: {exc}") from exc

    db.delete(record)
    db.commit()
    return {"deleted": True, "id": image_id}


@app.get("/", response_class=HTMLResponse)
def home():
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>SnapCloud · Lab 4 (REST + Presigned URLs)</title>
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0b0f19; color: #f8fafc; margin: 0; padding: 32px 16px; }
    .container { max-width: 820px; margin: 0 auto; }
    .card { background: #111827; border: 1px solid #1f2937; border-radius: 12px; padding: 24px; margin-bottom: 24px; }
    h1 { margin: 0 0 8px 0; color: #38bdf8; }
    button { background: #0284c7; color: #fff; border: none; padding: 8px 14px; border-radius: 6px; font-weight: 600; cursor: pointer; }
    .btn-danger { background: #dc2626; }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 16px; margin-top: 16px; }
    .thumb { background: #1e293b; border-radius: 8px; padding: 10px; font-size: 12px; }
    .thumb img { width: 100%; height: 140px; object-fit: cover; border-radius: 6px; display: block; margin-bottom: 8px; }
    .actions { display: flex; gap: 6px; margin-top: 8px; }
    #status { margin-top: 10px; color: #4ade80; font-size: 13px; word-break: break-all; }
  </style>
</head>
<body>
  <div class="container">
    <div class="card">
      <h1>SnapCloud v0.4 (Presigned URLs + REST CRUD)</h1>
      <form id="uploadForm">
        <input type="file" id="fileInput" accept="image/*" required />
        <button type="submit">Upload</button>
      </form>
      <div id="status"></div>
    </div>
    <div class="card">
      <h2 style="margin-top:0;">Private S3 Gallery</h2>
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
          <div>#${img.id} · ${img.filename}</div>
          <div class="actions">
            <button onclick="shareImage(${img.id})">Share</button>
            <button class="btn-danger" onclick="deleteImage(${img.id})">Delete</button>
          </div>
        </div>
      `).join('');
    }
    async function shareImage(id) {
      const res = await fetch(`/share/${id}?expires_in=300`);
      const data = await res.json();
      document.getElementById('status').textContent = `5-min Presigned URL: ${data.presigned_url}`;
    }
    async function deleteImage(id) {
      await fetch(`/image/${id}`, { method: 'DELETE' });
      loadGallery();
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
