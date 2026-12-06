# 🏗️ SnapCloud Lab 7 (M7): Infrastructure as Code (Terraform) & CI/CD

**Module:** Cloud Computing Development (Level 6 · CRN 17561)  
**Prerequisite:** Completed Lab 6 (`week9-dynamodb-cloudfront/`)

---

## 🎯 Lab Objectives
Clicking through AWS Console screens does not scale and is hard to reproduce. In this lab you will:
1. Provision SnapCloud's S3 bucket (private), DynamoDB table, IAM role, Lambda processor, and S3 trigger in **one command** using **Terraform**.
2. Set up a **GitHub Actions** pipeline that validates Python and Terraform on every `git push`.
3. Tear down the entire stack cleanly with `terraform destroy`.

---

## 1️⃣ Provision Infrastructure with Terraform (20 Mins)
```bash
cd week10-terraform-cicd/terraform

terraform init
terraform plan -var="bucket_name=snapcloud-tf-<your-username>-2026"
terraform apply -var="bucket_name=snapcloud-tf-<your-username>-2026"
```
Confirm with `yes`. In ~30 seconds, Terraform creates your S3 bucket, DynamoDB table, IAM roles, Lambda function, and S3 trigger!

---

## 2️⃣ Enable GitHub Actions CI/CD (10 Mins)
Copy `github-actions-deploy.yml` into `.github/workflows/snapcloud-ci.yml` at the root of your personal repo, commit, and push:
```bash
mkdir -p ../../.github/workflows
cp ../github-actions-deploy.yml ../../.github/workflows/snapcloud-ci.yml
```
Push to GitHub and inspect the **Actions** tab to verify Python compilation and `terraform validate` pass automatically.

---

## 🧹 Cleanup (1 Command!)
```bash
terraform destroy -var="bucket_name=snapcloud-tf-<your-username>-2026"
```
