# Practical Experience Report — Evidence Pack & Writing Plan

**Assessment:** Practical Experience Report, 3,000–4,000 words, 50%, **due 18 Dec 2026 16:30** via Turnitin (MyBeckett).
Write in **third person**. Distinction band needs: critical evaluation of cloud technologies, a deployed own service **with client**, well-structured report, **20+ references** (Merit 15+).
This file is *notes/evidence only* — write the prose yourself from these facts so the submission is your own work.

## Suggested structure (word allocation ≈ 3,400 words)
1. **Introduction / project overview** (~300) — SnapCloud photo-sharing SaaS; evolution from fragile single-VM prototype to automated cloud architecture; aims.
2. **Critical review of cloud technologies** (~800) — IaaS vs PaaS vs serverless vs containers; AWS service choices & trade-offs (EC2, S3, IAM, VPC/SG, EB, RDS PostgreSQL, Lambda, DynamoDB, CloudFront/OAC, Terraform, ECR/minikube/EKS); cost/performance/security comparisons. *This section carries the 40-mark Crit. Review criterion — compare, don't just describe.*
3. **Design & deployment process** (~900) — milestone-by-milestone implementation (table below), decisions made (why S3 over local disk, IAM roles over keys, presigned URLs, DynamoDB over RDS, Terraform state, 3-replica Deployment).
4. **Testing & results** (~500) — local TestClient/moto tests, live EC2/S3/Lambda/DynamoDB/Terraform/minikube verification results, durability proof, self-healing proof, SOAP/WCF lab results.
5. **Discussion: costs, security, limitations** (~500) — free-tier limits, CloudFront account-verification blocker + presigned fallback, secret handling (redacted/rotated RDS password, IAM roles, private bucket, OAC model), dependency vulnerability warnings (CoreWCF), remaining risks.
6. **Conclusion** (~200) + references.

## Factual evidence bank (all verified live, 6 & 16 Dec 2026, ap-southeast-2, account 070925672789)
| Milestone | What was done | Verified result |
|---|---|---|
| M1 EC2 prototype | FastAPI `/health /upload /gallery /docs` on t3.micro EC2, local `/tmp/uploads` | Live: health ok, upload→gallery count 1, `/docs` 200; instance then terminated (photo lost with it — the lesson) |
| M2 S3+IAM+VPC | boto3 S3 via IAM Instance Profile `SnapCloudEC2Role`, systemd service, SG 22(user IP)/8000 | Upload `uploads/2ee93b41_m2test.png` (23 B) to `snapcloud-binayghimire07-2026`; **instance terminated + recreated → photo still in gallery, downloads 200** |
| M3 EB+RDS | Elastic Beanstalk + RDS PostgreSQL metadata | Deployed 6 Dec, env `snapcloud-env` Ready (still live) |
| M4 REST+presigned | `GET /share/{id}`, `DELETE /image/{id}`, private bucket | Deployed 6 Dec; bucket 100% private, presigned access works |
| M5 Lambda | S3 ObjectCreated → Lambda tag/inspect + CloudWatch | Deployed 6 Dec (`snapcloud-image-processor`) |
| M6 DynamoDB+CDN | Table `snapcloud-images` PAY_PER_REQUEST; CloudFront OAC `snapcloud-oac` EUE7PCKZ6BU40 created | App vs real AWS: upload 201 → gallery 1 → delete cleaned S3+DynamoDB. ⛔ Distribution blocked: "account must be verified…contact AWS Support" → presigned-URL fallback; config in `.aws-deploy/cf-config.json` |
| M7 Terraform+CI/CD | `terraform apply` 9 resources: bucket `snapcloud-tf-binayghimire07-2026`, table `snapcloud-images-tf`, role `snapcloud-tf-lambda-role`, Lambda `snapcloud-tf-processor`, S3 `uploads/` notification; workflow `.github/workflows/snapcloud-ci.yml` | Trigger test: object tagged `snapcloud-processed=true, dimensions=100x100`; CloudWatch log line confirmed (455 ms) |
| M8 Docker+K8s | Dockerfile (non-root `appuser` uid 10001, HEALTHCHECK), image `snapcloud:v1`, 3-replica Deployment+Service on minikube v1.37.0 | 3 pods Running; `/health` round-robin across 3 pod hosts; **deleted pod auto-replaced** (self-healing). EKS/ECR push not done (minikube route) |
| W4 WCF lab (extra case study) | .NET 8 CoreWCF SOAP calculator (`ServiceCalc`/`ClientCalc`) on EB, zip+Procfile, single-instance t3.micro | Local + live AWS: health/WSDL 200, SOAP Add=20 Sub=4 Mul=96 Div=3, C# client vs AWS identical; env terminated & cleaned up same day. Good PaaS-vs-IaaS contrast + SOAP/WSDL discussion point |

## Client application point (handbook requires service **+ client**)
- SnapCloud: browser web UI (`/`, `/docs` Swagger) is the client; also exercised via curl/Postman-style requests in tests.
- WCF lab: separate C# console client (`ClientCalc`) calling the SOAP service — a clear "testbed client" example to describe.
- For originality marks, describe SnapCloud as your deployed service and be explicit about what *you* changed/extended beyond the starter (M6 DynamoDB migration, M7 Terraform stack, hardened Dockerfile, systemd unit).

## Screenshots available now
- `evidence/screenshots/m2-ec2-home.png`, `m2-ec2-docs.png` (live EC2)
- `evidence/screenshots/m34-eb-home.png`, `m34-eb-docs.png` (live Elastic Beanstalk)
- Week 4: `../ccd-week4-lab/evidence/screenshots/w4-eb-health.png`, `w4-eb-wsdl.png` + `../ccd-week4-lab/evidence/WEEK4_LAB_SUMMARY.md`
- Still to capture yourself if needed: AWS Console (S3 bucket, DynamoDB table, Lambda logs, Terraform outputs, minikube `kubectl get pods`)

## Known limitations to discuss honestly in the report
- CloudFront distribution not deployed — AWS account verification blocker (Support case required); mitigation = short-lived presigned URLs.
- EKS not used (cost); minikube demonstrates orchestration locally. Image not pushed to ECR.
- RDS password was stored in plain text in local notes (now redacted in repo); rotation in AWS still required — good security-lessons-learned paragraph (env vars/Secrets Manager, IAM roles).
- Starter CoreWCF 1.6.0 packages triggered NU1901–NU1904 vulnerability warnings — dependency patching discussion.

## References to gather (aim 20+)
AWS docs: EC2, S3 presigned URLs, IAM instance profiles, VPC security groups, Elastic Beanstalk (.NET/Python), RDS, Lambda S3 triggers, DynamoDB on-demand, CloudFront OAC, Terraform AWS provider, EKS/minikube; plus cloud-computing texts (IaaS/PaaS/FaaS definitions, NIST cloud model, cost optimisation). Cite properly; paraphrase — similarity is checked by Turnitin.
