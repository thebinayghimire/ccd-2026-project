# 🚀 SnapCloud Lab 3 (M3): Managed PaaS (Elastic Beanstalk) & Amazon RDS

**Module:** Cloud Computing Development (Level 6 · CRN 17561)  
**Prerequisite:** Completed Lab 2 (`week3-s3-vpc/`) with an existing S3 bucket

---

## 🎯 Lab Objectives
1. Stop managing EC2 OS packages manually—deploy SnapCloud via **AWS Elastic Beanstalk (PaaS)**.
2. Provision an **Amazon RDS (PostgreSQL Free Tier)** database to store structured image metadata (`id`, `filename`, `s3_key`, `size_bytes`, `uploaded_at`).
3. Connect Elastic Beanstalk to RDS via environment variables (`DATABASE_URL`, `S3_BUCKET_NAME`, `AWS_REGION`).

---

## 1️⃣ Create Amazon RDS PostgreSQL (Free Tier) (15 Mins)
1. Open **AWS Console → RDS → Create database**.
2. **Engine:** `PostgreSQL` · **Template:** `Free tier`.
3. **DB instance identifier:** `snapcloud-db` · **Master username:** `postgres` · **Password:** choose a strong password.
4. **Instance class:** `db.t3.micro` or `db.t4g.micro`.
5. **Connectivity → Public access:** `No` (private inside your VPC). Create a VPC Security Group `snapcloud-rds-sg` allowing inbound **PostgreSQL (`5432`)** from your Elastic Beanstalk security group.
6. Under **Additional configuration → Initial database name:** enter **`snapcloud`**.
7. Click **Create database** and copy the **Endpoint** once status becomes **Available**.

---

## 2️⃣ Deploy to AWS Elastic Beanstalk (15 Mins)
1. Zip the contents of `week4-eb-rds/` (include `main.py`, `models.py`, `requirements.txt`, `Procfile`):
   ```bash
   cd week4-eb-rds
   zip -r ../snapcloud-m3.zip main.py models.py requirements.txt Procfile
   ```
2. Open **AWS Console → Elastic Beanstalk → Create environment**:
   - **Platform:** `Python` (3.11 / 3.12 on Amazon Linux 2023)
   - **Application code:** Upload `snapcloud-m3.zip`
   - **Presets:** `Single instance (free tier eligible)`
   - **EC2 instance profile:** select `SnapCloudEC2Role` (from Lab 2, so EB can access S3).
3. After creation, go to **Configuration → Updates, monitoring, and logging → Environment properties** and add:
   - `S3_BUCKET_NAME` = `snapcloud-<your-username>-2026`
   - `AWS_REGION` = `us-east-1`
   - `DATABASE_URL` = `postgresql+psycopg2://postgres:<YOUR_PASSWORD>@<RDS_ENDPOINT>:5432/snapcloud`
4. Ensure your RDS Security Group (`snapcloud-rds-sg`) allows inbound TCP `5432` from the Elastic Beanstalk EC2 security group.

---

## 3️⃣ Verify Live Deployment & Cleanup
1. Open your Elastic Beanstalk URL (`http://<your-eb-domain>/`) and upload an image.
2. Check `/gallery` and `/health` (`"database": "postgresql"`).
3. **Cleanup after screenshots:** Terminate the Elastic Beanstalk environment and delete the RDS instance (choose *Skip final snapshot* for lab cleanup).
