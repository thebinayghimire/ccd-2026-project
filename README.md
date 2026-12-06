# 📸 SnapCloud — Progressive AWS Cloud Project
**Module:** Cloud Computing Development (Level 6 · CRN 17561)  
**Institution:** Leeds Beckett University · Delivered at The British College Nepal  
**Lecturer:** Sudan Pudasaini

---

## 🎯 Project Overview
**SnapCloud** is a progressive photo-upload and gallery cloud application built using **FastAPI** and **AWS services**. You start with a minimal single-VM IaaS prototype and evolve it milestone by milestone into a durable, event-driven, cost-optimised, automated cloud system.

> [!NOTE]
> **Coursework Alignment:** Your Practical Experience Report (50%) requires an **original** cloud web service and client application for top marks in *Development*. Use SnapCloud as your learning scaffold and starter architecture, then extend or adapt it with your own features, UML diagrams, and tests.

---

## 📚 Core Documents
* **[MILESTONES.md](MILESTONES.md)** — Full 8-milestone roadmap with weekly deliverables and acceptance criteria.
* **[AWS_SERVICE_SELECTION_GUIDE.md](AWS_SERVICE_SELECTION_GUIDE.md)** — Decision matrix and exact AWS Console/CLI steps to choose regions, Free-Tier instance types, security groups, S3, RDS, Lambda, and DynamoDB.

---

## 🗺️ Labs & Starter Code (All 8 Milestones)

| Milestone | Lab Guide | Folder | Focus |
| :--- | :--- | :--- | :--- |
| **M1** | [Lab 1 Guide](week2-ec2-local/SNAPCLOUD_LAB_1_GUIDE.md) | `week2-ec2-local/` | FastAPI + local `/tmp/uploads` on EC2 |
| **M2** | [Lab 2 Guide](week3-s3-vpc/SNAPCLOUD_LAB_2_GUIDE.md) | `week3-s3-vpc/` | Private Amazon S3 + IAM Role + VPC |
| **M3** | [Lab 3 Guide](week4-eb-rds/SNAPCLOUD_LAB_3_GUIDE.md) | `week4-eb-rds/` | AWS Elastic Beanstalk + Amazon RDS PostgreSQL |
| **M4** | [Lab 4 Guide](week6-rest-api/SNAPCLOUD_LAB_4_GUIDE.md) | `week6-rest-api/` | REST CRUD + S3 Presigned URLs |
| **M5** | [Lab 5 Guide](week8-lambda/SNAPCLOUD_LAB_5_GUIDE.md) | `week8-lambda/` | S3 Event Notification → AWS Lambda |
| **M6** | [Lab 6 Guide](week9-dynamodb-cloudfront/SNAPCLOUD_LAB_6_GUIDE.md) | `week9-dynamodb-cloudfront/` | DynamoDB + CloudFront Cost Optimisation |
| **M7** | [Lab 7 Guide](week10-terraform-cicd/SNAPCLOUD_LAB_7_GUIDE.md) | `week10-terraform-cicd/` | Terraform IaC + GitHub Actions CI/CD |
| **M8** | [Lab 8 Guide](week11-kubernetes/SNAPCLOUD_LAB_8_GUIDE.md) | `week11-kubernetes/` | Docker + Kubernetes (`minikube` / AWS EKS) |

---

## 🚀 Quick Start (Milestone 1)
```bash
cd week2-ec2-local
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
Open `http://localhost:8000` for the web gallery client and `http://localhost:8000/docs` for the FastAPI Swagger API docs.
