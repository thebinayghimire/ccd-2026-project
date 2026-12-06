import os
from pathlib import Path
import socket
import uuid

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.responses import HTMLResponse, Response
from sqlalchemy.orm import Session

from models import DATABASE_URL, ImageRecord, SessionLocal, init_db

S3_BUCKET = os.getenv("S3_BUCKET_NAME", "")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}

s3_client = boto3.client("s3", region_name=AWS_REGION)
app = FastAPI(title="SnapCloud API (EB + RDS)", version="0.3.0")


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


@app.get("/health")
def health_check():
    db_backend = "postgresql" if "postgresql" in DATABASE_URL else "sqlite"
    return {
        "status": "ok",
        "host": socket.gethostname(),
        "bucket": S3_BUCKET or "UNCONFIGURED",
        "database": db_backend,
    }


@app.post("/upload")
async def upload_image(file: UploadFile = File(...), db: Session = Depends(get_db)):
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
        "s3_key": record.s3_key,
        "size_bytes": record.size_bytes,
        "uploaded_at": record.uploaded_at.isoformat(),
        "url": f"/images/{record.id}",
    }


@app.get("/gallery")
def list_gallery(db: Session = Depends(get_db)):
    records = db.query(ImageRecord).order_by(ImageRecord.uploaded_at.desc()).all()
    return {
        "count": len(records),
        "images": [
            {
                "id": r.id,
                "filename": r.filename,
                "size_bytes": r.size_bytes,
                "uploaded_at": r.uploaded_at.isoformat(),
                "url": f"/images/{r.id}",
            }
            for r in records
        ],
    }


@app.get("/images/{image_id}")
def get_image(image_id: int, db: Session = Depends(get_db)):
    record = db.query(ImageRecord).filter(ImageRecord.id == image_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Image metadata not found")

    bucket = require_bucket()
    try:
        obj = s3_client.get_object(Bucket=bucket, Key=record.s3_key)
    except ClientError as exc:
        raise HTTPException(status_code=502, detail=f"S3 fetch failed: {exc}") from exc

    return Response(content=obj["Body"].read(), media_type=record.content_type)


@app.get("/", response_class=HTMLResponse)
def home():
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>SnapCloud · Lab 3 (EB + RDS)</title>
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0b0f19; color: #f8fafc; margin: 0; padding: 32px 16px; }
    .container { max-width: 820px; margin: 0 auto; }
    .card { background: #111827; border: 1px solid #1f2937; border-radius: 12px; padding: 24px; margin-bottom: 24px; }
    h1 { margin: 0 0 8px 0; color: #38bdf8; }
    button { background: #0284c7; color: #fff; border: none; padding: 10px 18px; border-radius: 8px; font-weight: 600; cursor: pointer; }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 16px; margin-top: 16px; }
    .thumb { background: #1e293b; border-radius: 8px; padding: 8px; font-size: 12px; }
    .thumb img { width: 100%; height: 140px; object-fit: cover; border-radius: 6px; display: block; margin-bottom: 6px; }
    #status { margin-top: 10px; color: #4ade80; font-size: 14px; }
  </style>
</head>
<body>
  <div class="container">
    <div class="card">
      <h1>SnapCloud v0.3 (Elastic Beanstalk + RDS)</h1>
      <form id="uploadForm">
        <input type="file" id="fileInput" accept="image/*" required />
        <button type="submit">Upload</button>
      </form>
      <div id="status"></div>
    </div>
    <div class="card">
      <h2 style="margin-top:0;">Gallery (Metadata from RDS)</h2>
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
        </div>
      `).join('');
    }
    document.getElementById('uploadForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const input = document.getElementById('fileInput');
      const fd = new FormData();
      fd.append('file', input.files[0]);
      const res = await fetch('/upload', { method: 'POST', body: fd });
      const data = await res.json();
      document.getElementById('status').textContent = res.ok ? `Saved #${data.id} to RDS + S3` : (data.detail || 'Error');
      input.value = '';
      loadGallery();
    });
    loadGallery();
  </script>
</body>
</html>"""
