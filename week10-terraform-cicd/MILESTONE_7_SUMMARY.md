# SnapCloud Milestone 7 (Lab 7) — Terraform IaC & GitHub Actions CI/CD

**Date:** 16 December 2026
**Status:** ✅ LIVE — `terraform apply` completed 16 Dec 2026 (9 resources added), trigger tested end-to-end (see below)
**Folder:** `week10-terraform-cicd/terraform/`

## What was built
One-command stack (`main.tf`): private S3 bucket + Public Access Block,
DynamoDB table (`snapcloud-images`, PAY_PER_REQUEST), IAM Lambda execution
role (logs + least-privilege S3 Get/Tagging), Lambda function (zips
`week8-lambda/lambda_function.py` via `archive_file`), Lambda permission and
S3 `ObjectCreated` notification on `uploads/`.
Default region aligned to your account: **`ap-southeast-2`** (was `us-east-1`).
Outputs: bucket name, table name, Lambda name. Copy `terraform.tfvars.example` → `terraform.tfvars`.

## Verification (16 Dec 2026)
- `terraform fmt` ✅ · `terraform init -backend=false` ✅ · **`terraform validate` → "Success! The configuration is valid."**
- `terraform plan` fails only on credentials: `failed to refresh cached credentials… reauthenticate using 'aws login'` — expected until you re-login.

## CI/CD (now wired into this repo)
`.github/workflows/snapcloud-ci.yml` (copied from `github-actions-deploy.yml`)
runs on push/PR to `main`: Python `compileall` check → Terraform fmt-check,
init, validate. It activates on your next push to GitHub.

## Live results (16 Dec 2026)
- `terraform apply` → **9 added, 0 changed, 0 destroyed**: bucket `snapcloud-tf-binayghimire07-2026`,
  table `snapcloud-images-tf`, role `snapcloud-tf-lambda-role`, Lambda `snapcloud-tf-processor`, S3 notification on `uploads/`
- Trigger test: `aws s3 cp test-image.png s3://…-tf-…/uploads/tf-test.png` → Lambda tagged object
  `snapcloud-processed=true, dimensions=100x100`; CloudWatch: `Processed S3 upload … 100x100`, 455 ms

## Live steps (after `aws login`) — completed
```bash
cd week10-terraform-cicd/terraform
cp terraform.tfvars.example terraform.tfvars   # edit bucket if reusing snapcloud-binayghimire07-2026
terraform init
terraform plan    # review: S3 + DynamoDB + IAM role/policy + Lambda + permission + notification
terraform apply   # type yes
aws s3 cp ../../week8-lambda/test-image.png s3://<bucket-from-outputs>/uploads/test-image.png  # triggers Lambda (M5 pattern)
terraform destroy # cleanup when done (1 command)
```

## Screenshots checklist
- [ ] `terraform plan` output (resources to be created)
- [ ] `terraform apply` complete + `terraform output` values
- [ ] AWS Console: bucket/table/Lambda created by Terraform
- [ ] GitHub Actions tab: green `snapcloud-ci` run
