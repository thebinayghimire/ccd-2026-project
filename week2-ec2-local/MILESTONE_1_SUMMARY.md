# SnapCloud Milestone 1 (Lab 1) — Single-VM IaaS Prototype

**Date:** 16 December 2026
**Status:** ✅ LIVE on EC2 (16 Dec 2026) — instance `i-00c25f4c9b10e885b` (t3.micro, ap-southeast-2, public IP was 16.179.103.129), then terminated after verification. Live checks: `/health` ok, upload → gallery count 1, `/docs` 200.
**Folder:** `week2-ec2-local/` · **Version:** v0.1.0

## What was built
FastAPI app (`main.py`) with `GET /health`, `POST /upload`, `GET /gallery`,
`GET /uploads/{filename}`, `GET /` (HTML client). Files stored on local disk
`/tmp/uploads` with extension allow-list (`.png/.jpg/.jpeg/.gif/.webp`).

## Local verification (16 Dec 2026, FastAPI TestClient — all passed)
- `GET /health` → `{"status":"ok","storage":"/tmp/uploads"}`
- `POST /upload` (PNG) → 200, correct `size_bytes`, filename returned
- `GET /gallery` lists the upload; `GET /uploads/{filename}` returns exact bytes
- Bad extension (`.exe`) → **400** rejected
- `GET /` home page renders ("SnapCloud v0.1")

## To finish the AWS EC2 step (after `aws login`)
```bash
# 1. Launch Ubuntu t2.micro (ap-southeast-2), SG: 22 from My IP, 8000 from 0.0.0.0/0
# 2. On the instance:
sudo apt update && sudo apt install -y python3-venv python3-pip
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000   # or run under systemd/tmux
# 3. Open http://<EC2_PUBLIC_IP>:8000 and /docs
```

## Reflection (required evidence)
See `REFLECTION.md` — why `/tmp/uploads` fails on restart/scale, motivating Lab 2 (S3).

## Screenshots checklist for submission
- [ ] Local UI + Swagger `/docs`
- [ ] Live EC2 UI at public IP
- [ ] `curl http://<IP>:8000/gallery` output
