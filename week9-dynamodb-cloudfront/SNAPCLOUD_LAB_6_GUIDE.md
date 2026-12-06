# 💰 SnapCloud Lab 6 (M6): NoSQL (DynamoDB) & CloudFront CDN Cost Optimisation

**Module:** Cloud Computing Development (Level 6 · CRN 17561)  
**Prerequisite:** Completed Lab 5 (`week8-lambda/`)

---

## 🎯 Lab Objectives
Running an RDS instance 24/7 costs money even when nobody uploads photos. In this lab you will:
1. Replace RDS PostgreSQL with serverless **Amazon DynamoDB** (On-Demand / Free Tier).
2. Place **Amazon CloudFront** (with Origin Access Control) in front of your private S3 bucket for fast edge caching.
3. Compare before-vs-after monthly costs in **AWS Pricing Calculator / Cost Explorer**.

---

## 1️⃣ Create the DynamoDB Table (5 Mins)
1. Open **AWS Console → DynamoDB → Create table**.
2. **Table name:** `snapcloud-images`
3. **Partition key:** `image_id` (`String`)
4. **Table settings:** `Customize settings` → **Read/write capacity mode:** `On-demand` (or Provisioned within Free Tier 25 WCU/RCU).
5. Click **Create table**.

---

## 2️⃣ Create a CloudFront Distribution (10 Mins)
1. Open **AWS Console → CloudFront → Create distribution**.
2. **Origin domain:** select your S3 bucket (`snapcloud-<your-username>-2026.s3...`).
3. **Origin access:** choose **Origin access control settings (recommended)** → create OAC → copy the generated bucket policy into your S3 bucket permissions when prompted.
4. Once deployed, copy the **Distribution domain name** (e.g., `d1234abcd.cloudfront.net`).

---

## 3️⃣ Run & Compare Costs (15 Mins)
```bash
cd week9-dynamodb-cloudfront
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export S3_BUCKET_NAME="snapcloud-<your-username>-2026"
export DYNAMODB_TABLE="snapcloud-images"
export CLOUDFRONT_DOMAIN="d1234abcd.cloudfront.net"
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
* Compare RDS (`db.t3.micro` 730 hrs/mo + storage) vs. DynamoDB On-Demand + CloudFront Free Tier (1 TB egress/month) in **calculator.aws** and record the cost reduction in your report!
