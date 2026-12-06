# 🔐 SnapCloud Lab 4 (M4): REST API Design & S3 Presigned URLs

**Module:** Cloud Computing Development (Level 6 · CRN 17561)  
**Prerequisite:** Completed Lab 3 (`week4-eb-rds/`)

---

## 🎯 Lab Objectives
In Lab 2–3, your server downloaded every image from S3 and proxied it through EC2/Elastic Beanstalk—wasting server bandwidth. In this lab you will:
1. Keep your S3 bucket **100% private** (Block Public Access = ON).
2. Generate **time-limited S3 Presigned URLs** (`GET /share/{id}`) so browsers download directly from S3 securely.
3. Implement full REST CRUD lifecycle with **`DELETE /image/{id}`** (deletes both the S3 object and DB row).
4. Test all endpoints via Swagger UI (`/docs`) and `curl`.

---

## 1️⃣ Run & Inspect the REST Endpoints
```bash
cd week6-rest-api
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export S3_BUCKET_NAME="snapcloud-<your-username>-2026"
export AWS_REGION="us-east-1"
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Open **`http://localhost:8000/docs`** to inspect the OpenAPI schema:
* `POST /upload` (`201 Created`) — uploads to S3 + saves metadata.
* `GET /gallery` — returns metadata + 15-minute presigned image URLs.
* `GET /share/{image_id}?expires_in=300` — generates a 5-minute shareable URL.
* `DELETE /image/{image_id}` — removes the object from S3 and deletes the DB record.

---

## 2️⃣ Verify Security of Presigned URLs
1. Click **Share** on any photo in `http://localhost:8000` and copy the signed URL (`https://...X-Amz-Signature=...`).
2. Paste it into an Incognito browser window → it loads!
3. Delete one character from `X-Amz-Signature` → S3 returns `403 Forbidden (SignatureDoesNotMatch)`.
4. Test `DELETE /image/{id}` via Swagger `/docs` or `curl -X DELETE http://localhost:8000/image/1` and verify the object is gone from S3.
