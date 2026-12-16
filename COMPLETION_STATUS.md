# SnapCloud — Overall Completion Status

**Updated:** 16 December 2026 · **Location:** `~/Cloud Computing/SnapCloud`

| Milestone | Folder | Code | Locally verified | Live on AWS |
|---|---|---|---|---|
| M1 EC2 local prototype | `week2-ec2-local/` | ✅ | ✅ TestClient (6 checks) | ✅ **Live EC2 16 Dec** (terminated after proof) |
| M2 S3 + IAM + VPC | `week3-s3-vpc/` | ✅ | ✅ moto S3 (5 checks) | ✅ **Live EC2 + S3, durability proven** (EC2 #3 left running for screenshots) |
| M3 Elastic Beanstalk + RDS | `week4-eb-rds/` | ✅ | ✅ Deployed 6 Dec (see DEPLOYMENT_SUMMARY.md) | ✅ Was live 6 Dec |
| M4 REST API + presigned URLs | `week6-rest-api/` | ✅ | ✅ Deployed 6 Dec (see MILESTONE_4_SUMMARY.md) | ✅ Was live 6 Dec |
| M5 Lambda event-driven | `week8-lambda/` | ✅ | ✅ Deployed 6 Dec (see M5_DEPLOYMENT_SUMMARY.md) | ✅ Was live 6 Dec |
| M6 DynamoDB + CloudFront | `week9-dynamodb-cloudfront/` | ✅ | ✅ moto DynamoDB+S3 (8 checks) | ✅ DynamoDB live + verified · ⛔ CloudFront blocked (account verification) |
| M7 Terraform + CI/CD | `week10-terraform-cicd/` | ✅ | ✅ `terraform validate` passes; workflow at `.github/workflows/snapcloud-ci.yml` | ✅ **`terraform apply` done (9 resources), trigger tested** |
| M8 Docker + Kubernetes | `week11-kubernetes/` | ✅ | ✅ `snapcloud:v1` built, container tested; manifests schema-checked | ✅ **Live on minikube: 3 pods, self-healing proven** |

Detailed per-milestone summaries sit in each lab folder
(`MILESTONE_1_SUMMARY.md` … `MILESTONE_8_SUMMARY.md` / `DEPLOYMENT_SUMMARY.md`).

## Remaining items (updated 16 Dec evening)
1. **Practical Experience Report (50%, 3,000–4,000 words) — due 18 Dec 2026 16:30**
   via Turnitin. Evidence pack + rubric-mapped plan: `REPORT_EVIDENCE_PACK.md`.
   Prose still to be written by the student.
2. **CloudFront (M6) — only real blocker:** AWS requires account verification
   (`contact AWS Support`, retried 16 Dec — still blocked). Open a Support case in
   the Console, then create the distribution (OAC `snapcloud-oac` already created:
   EUE7PCKZ6BU40; config in `../.aws-deploy/cf-config.json`).
3. **Security:** RDS password + credential URLs redacted from repo files
   (16 Dec); `terraform.tfvars` gitignored. **Still rotate the RDS password in AWS.**
4. **Screenshots:** captured to `evidence/screenshots/` (M2 EC2 home/docs, M3/M4 EB
   home/docs). Optional extras: AWS Console shots (S3/DynamoDB/Lambda/Terraform), minikube pods.
5. **Week 4 WCF lab: DONE** (local + live EB + cleaned up) —
   `../ccd-week4-lab/evidence/WEEK4_LAB_SUMMARY.md`.
6. Commit/push of M1–M8 evidence: done 16 Dec — org repo `ccd-2026-project` is
   **read-only** for students (`push:false`, push returned 403), so work is pushed to the
   personal fork **`github.com/thebinayghimire/ccd-2026-project`** (commit `e0b1182`).
   GitHub Actions (M7) run on the fork: **validate job passed** (Python compileall +
   `terraform fmt -check`/`validate`, 16s). Local `main` tracks fork; org remote kept as `origin`.
7. Cleanup when no longer needed: EC2 #3 (`i-024233c392fc812e5`, still serving M2),
   `minikube stop`, EB `snapcloud-env` (Dec 6, still Ready), optional `terraform destroy`.
