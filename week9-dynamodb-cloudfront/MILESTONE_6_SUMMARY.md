# SnapCloud Milestone 6 (Lab 6) — DynamoDB + CloudFront Cost Optimisation

**Date:** 16 December 2026
**Status:** ✅ DynamoDB LIVE + app verified against real AWS (16 Dec 2026) · ⛔ CloudFront blocked: account requires AWS Support verification (`Your account must be verified before you can add new CloudFront resources`) — presigned-URL fallback active until verified
**Folder:** `week9-dynamodb-cloudfront/` · **Version:** v0.6.0 · **Package:** `../snapcloud-m6.zip`

## What was built
RDS replaced by DynamoDB (`image_id` HASH key, PAY_PER_REQUEST/on-demand):
upload → S3 `put_object` + DynamoDB `put_item`; gallery = table `scan()`;
`DELETE /image/{id}` removes both S3 object and table item.
Delivery: if `CLOUDFRONT_DOMAIN` set, gallery URLs are `https://<cdn>/<key>`;
otherwise 15-minute S3 presigned URLs (M4 pattern) as fallback.

## Verification (16 Dec 2026 — moto-mocked S3 + DynamoDB; all passed)
- `GET /health` → `dynamodb://snapcloud-images`
- `POST /upload` → **201**, item written, presigned URL returned
- `GET /gallery` → 1 image from DynamoDB scan
- CloudFront URL builder: `build_image_url()` → `https://d123.cloudfront.net/uploads/x.png`
- `DELETE /image/{id}` → S3 + DynamoDB both cleaned; repeat delete → **404**

## Live verification (16 Dec 2026, real AWS ap-southeast-2)
- DynamoDB table `snapcloud-images` created (`PAY_PER_REQUEST`, **ACTIVE**)
- App run against real S3+DynamoDB: `POST /upload` → **201**, `GET /gallery` → count 1, `DELETE` → cleaned both
- CloudFront: OAC `snapcloud-oac` (EUE7PCKZ6BU40) created, but `create-distribution` =
  `AccessDenied: Your account must be verified… contact AWS Support`. **Owner action:** open a
  Support case / complete account verification in the Console, then re-run the distribution
  creation with `../.aws-deploy/cf-config.json` equivalent: origin
  `snapcloud-binayghimire07-2026.s3.ap-southeast-2.amazonaws.com`, OAC sigv4/always,
  PriceClass_100, CachingOptimized (658327ea-f89d-4fab-a63d-7e889acc80f5), then put the OAC
  bucket policy (SourceArn = distribution ARN) and set `CLOUDFRONT_DOMAIN`.

## Live AWS steps (after `aws login`) — completed for DynamoDB; CloudFront pending verification
```bash
export AWS_REGION=ap-southeast-2
aws dynamodb create-table --table-name snapcloud-images --region $AWS_REGION \
  --attribute-definitions AttributeName=image_id,AttributeType=S \
  --key-schema AttributeName=image_id,KeyType=HASH --billing-mode PAY_PER_REQUEST
# CloudFront: create distribution with S3 origin + Origin Access Control (Lab 6 guide §2),
# copy the d*.cloudfront.net domain, then:
export S3_BUCKET_NAME=snapcloud-binayghimire07-2026
export DYNAMODB_TABLE=snapcloud-images
export CLOUDFRONT_DOMAIN=dXXXX.cloudfront.net
uvicorn main:app --host 0.0.0.0 --port 8000
```

## Cost comparison (for report — get exact figures at calculator.aws)
| | RDS PostgreSQL (M3) | DynamoDB + CloudFront (M6) |
|---|---|---|
| Idle cost | db.t3.micro runs 24/7 (~730 h/mo) even at zero traffic | $0 idle — on-demand bills per request |
| Storage | 20 GB provisioned | Pay per GB stored, free tier 25 GB |
| Egress | From EC2/EB server | CloudFront free tier 1 TB/mo, edge-cached |
| Scaling | Manual instance sizing | Automatic, serverless |

## Screenshots checklist
- [ ] DynamoDB table `snapcloud-images` + a scanned item
- [ ] CloudFront distribution (OAC) Enabled
- [ ] Gallery loading images via `*.cloudfront.net` URLs
- [ ] Pricing Calculator before/after comparison
