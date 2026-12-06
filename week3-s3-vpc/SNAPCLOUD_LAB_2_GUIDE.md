# 🪣 SnapCloud Lab 2 (M2): Durable Object Storage with Amazon S3 & IAM Role

**Module:** Cloud Computing Development (Level 6 · CRN 17561)  
**Prerequisite:** Completed Lab 1 (`week2-ec2-local/`)

---

## 🎯 Lab Objectives
In Lab 1, photos saved to `/tmp/uploads` disappeared whenever the EC2 instance was terminated. In this lab you will:
1. Create a **private Amazon S3 bucket** (with **Block all public access** enabled).
2. Create an **IAM Role (Instance Profile)** so EC2 accesses S3 **without hardcoding AWS keys**.
3. Configure a **VPC Security Group** (`TCP 22` from `My IP`, `TCP 8000` from `0.0.0.0/0`).
4. Upgrade SnapCloud to store and read photos directly from S3 via `boto3`.
5. **Prove durability:** Terminate EC2 #1, launch EC2 #2, and see your photos still appear!

---

## 1️⃣ Create a Private S3 Bucket (5 Mins)
1. Open **AWS Console → S3 → Create bucket**.
2. **Bucket name:** `snapcloud-<your-username>-2026` (must be globally unique lowercase).
3. **AWS Region:** Choose the **same region** as your EC2 instance (e.g., `us-east-1` or `ap-south-1`).
4. Keep **Block all public access = ON** (checked).
5. Click **Create bucket**.

---

## 2️⃣ Create an IAM Role for EC2 (10 Mins)
Never store `AWS_ACCESS_KEY_ID` inside source code or GitHub. Instead, attach an IAM Role to your EC2 instance:

1. Open **AWS Console → IAM → Roles → Create role**.
2. **Trusted entity type:** `AWS service` → **Use case:** `EC2` → click **Next**.
3. Click **Create policy** (opens a new tab) → choose **JSON** and paste (replace `<YOUR_BUCKET>`):
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": ["s3:ListBucket"],
         "Resource": "arn:aws:s3:::<YOUR_BUCKET>"
       },
       {
         "Effect": "Allow",
         "Action": ["s3:PutObject", "s3:GetObject", "s3:DeleteObject"],
         "Resource": "arn:aws:s3:::<YOUR_BUCKET>/*"
       }
     ]
   }
   ```
4. Name the policy `SnapCloudS3AccessPolicy`, return to the Role tab, refresh, attach `SnapCloudS3AccessPolicy`, and name the role **`SnapCloudEC2Role`**.

---

## 3️⃣ Launch EC2 with the IAM Role & Run SnapCloud (15 Mins)
1. Launch an **Ubuntu 22.04/24.04 LTS `t2.micro`** in your VPC with Security Group ports `22` (`My IP`) and `8000` (`0.0.0.0/0`).
2. Under **Advanced details → IAM instance profile**, select **`SnapCloudEC2Role`**.
3. Copy `main.py` and `requirements.txt` from `week3-s3-vpc/` to EC2 and start the app:
   ```bash
   scp -i ~/.ssh/<YOUR_KEY>.pem main.py requirements.txt ubuntu@<EC2_IP>:~/
   ssh -i ~/.ssh/<YOUR_KEY>.pem ubuntu@<EC2_IP>

   sudo apt-get update && sudo apt-get install -y python3-venv python3-pip
   python3 -m venv venv && source venv/bin/activate
   pip install -r requirements.txt

   export S3_BUCKET_NAME="snapcloud-<your-username>-2026"
   export AWS_REGION="us-east-1"
   nohup uvicorn main:app --host 0.0.0.0 --port 8000 > snapcloud.log 2>&1 &
   ```

---

## 4️⃣ Prove Durability Across Instance Replacement (10 Mins)
1. Open `http://<EC2_IP>:8000` and upload 2 photos. Verify they appear in your S3 bucket (`aws s3 ls s3://snapcloud-<your-username>-2026/uploads/`).
2. **Terminate** that EC2 instance.
3. Launch a **new** EC2 instance with `SnapCloudEC2Role`, run `week3-s3-vpc/main.py` with the same `S3_BUCKET_NAME`, and refresh the browser: **all previously uploaded photos are still there!**

---

## 🧹 Cleanup & Submission
* Terminate the EC2 instance when finished (keep the S3 bucket only while working on Lab 3, or empty/delete it after).
* Capture screenshots of your S3 bucket objects and the recovered gallery on EC2 #2.
