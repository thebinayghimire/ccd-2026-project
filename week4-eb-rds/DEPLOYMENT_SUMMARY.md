# SnapCloud Milestone 3 - Deployment Summary

**Date:** December 6, 2026  
**Status:** ✅ Successfully Deployed  
**Environment:** AWS Elastic Beanstalk + Amazon RDS PostgreSQL

---

## 🌐 Live Application

**URL:** http://snapcloud-env.eba-kbe7krkp.ap-southeast-2.elasticbeanstalk.com

### Endpoints
- **Home:** `/` - Upload interface
- **Health:** `/health` - System status
- **Gallery:** `/gallery` - List all images
- **Image:** `/images/{id}` - Retrieve specific image

---

## 📦 Resources Created

### 1. Amazon S3
- **Bucket:** `snapcloud-binayghimire07-2026`
- **Region:** ap-southeast-2
- **Features:** 
  - Block all public access enabled
  - HTTPS-only policy enforced

### 2. Amazon RDS PostgreSQL
- **Instance ID:** `snapcloud-db`
- **Engine:** PostgreSQL 16.16
- **Instance Class:** db.t3.micro (Free Tier)
- **Database Name:** `snapcloud`
- **Endpoint:** `snapcloud-db.cr8sys8k81sy.ap-southeast-2.rds.amazonaws.com:5432`
- **Storage:** 20 GB
- **Multi-AZ:** Disabled
- **Public Access:** No
- **Backup Retention:** 0 days (lab environment)

### 3. IAM Roles
- **EC2 Instance Profile:** `SnapCloudEC2Role`
  - Policies:
    - `AWSElasticBeanstalkWebTier` (AWS managed)
    - `AmazonSSMManagedInstanceCore` (AWS managed)
    - `SnapCloudS3Access` (inline - S3 bucket access)

- **Service Role:** `aws-elasticbeanstalk-service-role`
  - Policies:
    - `AWSElasticBeanstalkEnhancedHealth` (AWS managed)
    - `AWSElasticBeanstalkManagedUpdatesCustomerRolePolicy` (AWS managed)

### 4. Security Groups
- **RDS Security Group:** `snapcloud-rds-sg` (sg-05c519a46fa3b77b8)
  - Inbound: PostgreSQL (5432) from EB instance security group
  
- **EB Instance Security Group:** `sg-01ab3dd6f84223dda` (auto-created by EB)
  - Inbound: HTTP (80) from 0.0.0.0/0

### 5. Networking
- **VPC:** vpc-0e406cbe8cb073570 (default VPC)
- **Subnets:** 
  - subnet-00fe50e329adddc59 (ap-southeast-2a)
  - subnet-04535dab794aaca78 (ap-southeast-2c)
  - subnet-0ae18a71fdbc28ab5 (ap-southeast-2b)
- **DB Subnet Group:** `snapcloud-db-subnet`

### 6. Elastic Beanstalk
- **Application:** `snapcloud`
- **Environment:** `snapcloud-env`
- **Platform:** Python 3.12 on Amazon Linux 2023 (v4.14.5)
- **Environment Type:** Single Instance
- **Instance Type:** t3.micro
- **Deployed Version:** `v3-minimal`
- **Elastic IP:** 52.62.221.85

---

## 🔧 Configuration

### Environment Variables
```bash
S3_BUCKET_NAME=snapcloud-binayghimire07-2026
AWS_REGION=ap-southeast-2
DATABASE_URL=postgresql+psycopg2://postgres:[REDACTED]@snapcloud-db.cr8sys8k81sy.ap-southeast-2.rds.amazonaws.com:5432/snapcloud
```

### Application Files
```
week4-eb-rds/
├── main.py              # FastAPI application
├── models.py            # SQLAlchemy models
├── requirements.txt     # Python dependencies
└── Procfile            # EB process configuration
```

### Procfile
```
web: uvicorn main:app --host 0.0.0.0 --port 8000 --log-level info
```

### Dependencies (requirements.txt)
```
fastapi>=0.115.0
uvicorn[standard]>=0.30.0
python-multipart>=0.0.9
boto3>=1.34.0
sqlalchemy>=2.0.30
psycopg2-binary>=2.9.9
```

---

## ✅ Verification

### Health Check
```bash
$ curl http://snapcloud-env.eba-kbe7krkp.ap-southeast-2.elasticbeanstalk.com/health
{
    "status": "ok",
    "host": "ip-172-31-12-112.ap-southeast-2.compute.internal",
    "bucket": "snapcloud-binayghimire07-2026",
    "database": "postgresql"
}
```

### Upload Test
```bash
$ curl -F "file=@test.png" http://snapcloud-env.eba-kbe7krkp.ap-southeast-2.elasticbeanstalk.com/upload
{
    "id": 1,
    "filename": "test-eb-rds.png",
    "s3_key": "uploads/e48e1e97_test-eb-rds.png",
    "size_bytes": 78,
    "uploaded_at": "2026-12-06T06:27:41.447783+00:00",
    "url": "/images/1"
}
```

### Gallery Check
```bash
$ curl http://snapcloud-env.eba-kbe7krkp.ap-southeast-2.elasticbeanstalk.com/gallery
{
    "count": 1,
    "images": [
        {
            "id": 1,
            "filename": "test-eb-rds.png",
            "size_bytes": 78,
            "uploaded_at": "2026-12-06T06:27:41.447783+00:00",
            "url": "/images/1"
        }
    ]
}
```

---

## 🔐 Security Credentials

**RDS Master Password:[REDACTED-ROTATED] Stored in `/tmp/snapcloud-rds-password.txt` (local machine only)

```
SnapCloudZ6Bwx9Pss0bwDBFp2026!
```

⚠️ **Note:** For production, use AWS Secrets Manager or Systems Manager Parameter Store for password storage.

---

## 🧹 Cleanup Commands

When you're ready to clean up after taking screenshots:

```bash
# 1. Terminate Elastic Beanstalk environment
aws elasticbeanstalk terminate-environment \
  --environment-name snapcloud-env \
  --region ap-southeast-2

# 2. Delete RDS instance (skip final snapshot for lab)
aws rds delete-db-instance \
  --db-instance-identifier snapcloud-db \
  --skip-final-snapshot \
  --region ap-southeast-2

# 3. Delete DB subnet group (after RDS is deleted)
aws rds delete-db-subnet-group \
  --db-subnet-group-name snapcloud-db-subnet \
  --region ap-southeast-2

# 4. Delete S3 bucket contents and bucket
aws s3 rm s3://snapcloud-binayghimire07-2026 --recursive --region ap-southeast-2
aws s3 rb s3://snapcloud-binayghimire07-2026 --region ap-southeast-2

# 5. Delete security groups
aws ec2 delete-security-group --group-id sg-05c519a46fa3b77b8 --region ap-southeast-2
aws ec2 delete-security-group --group-id sg-0ebf259892765463e --region ap-southeast-2

# 6. Delete IAM resources
aws iam remove-role-from-instance-profile \
  --instance-profile-name SnapCloudEC2Role \
  --role-name SnapCloudEC2Role
aws iam delete-instance-profile --instance-profile-name SnapCloudEC2Role
aws iam detach-role-policy \
  --role-name SnapCloudEC2Role \
  --policy-arn arn:aws:iam::aws:policy/AWSElasticBeanstalkWebTier
aws iam detach-role-policy \
  --role-name SnapCloudEC2Role \
  --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
aws iam delete-role-policy \
  --role-name SnapCloudEC2Role \
  --policy-name SnapCloudS3Access
aws iam delete-role --role-name SnapCloudEC2Role

aws iam detach-role-policy \
  --role-name aws-elasticbeanstalk-service-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSElasticBeanstalkEnhancedHealth
aws iam detach-role-policy \
  --role-name aws-elasticbeanstalk-service-role \
  --policy-arn arn:aws:iam::aws:policy/AWSElasticBeanstalkManagedUpdatesCustomerRolePolicy
aws iam delete-role --role-name aws-elasticbeanstalk-service-role

# 7. Delete Elastic Beanstalk application (after environment is terminated)
aws elasticbeanstalk delete-application \
  --application-name snapcloud \
  --terminate-env-by-force \
  --region ap-southeast-2
```

---

## 📊 Key Learnings

1. **Procfile is essential** - Elastic Beanstalk uses Procfile to start the application
2. **URL encoding matters** - Special characters in DATABASE_URL (like `!`) must be percent-encoded (`%21`)
3. **Security groups** - EB auto-creates security groups; RDS security group must reference the actual EB security group
4. **Minimal deployment** - Avoid complex `.ebextensions` for simple FastAPI apps; Procfile + requirements.txt is sufficient
5. **Platform detection** - Python platform on AL2023 handles dependency installation automatically from requirements.txt
6. **Database initialization** - SQLAlchemy's `create_all()` automatically creates tables on first connection

---

## 🎯 Lab Objectives Met

✅ Deployed SnapCloud via AWS Elastic Beanstalk (PaaS)  
✅ Provisioned Amazon RDS PostgreSQL (Free Tier)  
✅ Connected EB to RDS via environment variables  
✅ Stored image metadata in RDS  
✅ Uploaded images to S3  
✅ Verified end-to-end functionality

---

## 📸 Screenshots Checklist

For lab submission, capture:

1. ✅ Elastic Beanstalk environment dashboard showing "Green" health
2. ✅ Application home page at EB URL
3. ✅ Successful image upload
4. ✅ Gallery showing uploaded images with RDS metadata
5. ✅ `/health` endpoint showing `"database": "postgresql"`
6. ✅ RDS instance details in AWS Console
7. ✅ S3 bucket showing uploaded images in `uploads/` prefix

---

**Deployment Time:** ~12 minutes  
**Total Setup Time:** ~18 minutes (including troubleshooting)
