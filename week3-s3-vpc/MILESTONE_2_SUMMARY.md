# SnapCloud Milestone 2 (Lab 2) — Durable S3 Storage, IAM Role & VPC

**Date:** 16 December 2026
**Status:** ✅ LIVE on EC2 + durability proven (16 Dec 2026) — EC2 #2 `i-0c73dadc4f0f34f52` uploaded `uploads/2ee93b41_m2test.png` to S3 via IAM role `SnapCloudEC2Role` (no keys in code, systemd service `snapcloud`), was terminated; recreated EC2 #3 `i-024233c392fc812e5` (16.178.87.171) still shows the photo in `/gallery` and serves it (200). EC2 #3 left running for screenshots — terminate with `aws ec2 terminate-instances --instance-ids i-024233c392fc812e5 --region ap-southeast-2` when done.
**Folder:** `week3-s3-vpc/` · **Version:** v0.2.0

## What was built
Same FastAPI surface as Lab 1, but uploads go to Amazon S3 (`put_object`),
gallery reads `list_objects_v2`, images served via `get_object`.
Bucket from env `S3_BUCKET_NAME`; **no credentials in code** — boto3 uses the
EC2 IAM instance profile / AWS CLI profile.

## Verification (16 Dec 2026 — moto-mocked S3, region ap-southeast-2; all passed)
- `GET /health` → storage `s3://snapcloud-test-2026`
- `POST /upload` → stored under `uploads/<uuid>_photo.png`
- `GET /gallery` lists the S3 object; `GET /images/{key}` returns exact bytes
- Missing key → **404**; missing `S3_BUCKET_NAME` → 500 with clear message

## Live AWS steps (after `aws login`) — exact commands
```bash
export AWS_REGION=ap-southeast-2
export BUCKET=snapcloud-binayghimire07-2026   # reuse the M3 bucket, or create new
aws s3api create-bucket --bucket $BUCKET --region $AWS_REGION \
  --create-bucket-configuration LocationConstraint=$AWS_REGION   # skip if bucket exists
aws s3api put-public-access-block --bucket $BUCKET \
  --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true

# IAM role SnapCloudEC2Role (EC2 trust) + inline S3 policy — see SNAPCLOUD_LAB_2_GUIDE.md §2/§3,
# attach as instance profile, launch EC2 with it, SG: 22 (My IP) + 8000 (0.0.0.0/0),
# then run the app with: S3_BUCKET_NAME=$BUCKET AWS_REGION=$AWS_REGION uvicorn main:app --host 0.0.0.0 --port 8000

# Durability proof required by the lab:
# upload a photo -> terminate EC2 #1 -> launch EC2 #2 with same role -> photo still in gallery
```

## Screenshots checklist
- [ ] S3 bucket (Block Public Access ON) + object under `uploads/`
- [ ] IAM role `SnapCloudEC2Role` + instance profile attached to EC2
- [ ] Gallery after terminating/recreating the instance (photo survives)
