# ⚡ SnapCloud Lab 5 (M5): Event-Driven Image Processing with AWS Lambda

**Module:** Cloud Computing Development (Level 6 · CRN 17561)  
**Prerequisite:** Private S3 bucket from Lab 2 (`snapcloud-<your-username>-2026`)

---

## 🎯 Lab Objectives
1. Deploy a serverless **AWS Lambda** function (Python 3.12) with zero servers to manage.
2. Configure an **S3 `ObjectCreated` trigger** so Lambda runs automatically every time a photo is uploaded to `uploads/`.
3. Tag uploaded S3 objects with metadata (`snapcloud-processed=true`) and inspect **CloudWatch Logs**.

---

## 1️⃣ Create the Lambda Function (10 Mins)
1. Open **AWS Console → Lambda → Create function** → **Author from scratch**.
2. **Function name:** `snapcloud-image-processor` · **Runtime:** `Python 3.12`.
3. Click **Create function**.
4. Paste the code from `week8-lambda/lambda_function.py` into the code editor and click **Deploy**.

---

## 2️⃣ Grant Least-Privilege S3 Permissions (5 Mins)
1. In your Lambda function, go to **Configuration → Permissions** → click the **Role name** link.
2. Click **Add permissions → Create inline policy → JSON** and allow `s3:GetObject`, `s3:PutObjectTagging` on `arn:aws:s3:::snapcloud-<your-username>-2026/*`.

---

## 3️⃣ Add S3 Trigger & Verify (15 Mins)
1. In the Lambda Console overview, click **+ Add trigger**.
2. **Source:** `S3` · **Bucket:** `snapcloud-<your-username>-2026` · **Event types:** `All object create events` · **Prefix:** `uploads/`.
3. Upload a `.png` image to your S3 bucket (`uploads/`).
4. Verify:
   - **CloudWatch Logs:** Open **Monitor → View CloudWatch logs** and observe `"Processed S3 upload: ..."`.
   - **S3 Object Tags:** Open the uploaded object in S3 → **Properties → Tags** and confirm `snapcloud-processed = true`.
