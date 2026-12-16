# SnapCloud Milestone 5 (Lab 5) - Event-Driven Image Processing

**Course:** Cloud Computing Development (Level 6 · CRN 17561)  
**Student:** Binay Ghimire (binayire@gmail.com)  
**Deployment Date:** December 6, 2026  
**Status:** ✅ DEPLOYED & VERIFIED

---

## 📚 Documentation Index

This directory contains comprehensive documentation for Milestone 5:

### 🎯 Core Documentation
- **[SNAPCLOUD_LAB_5_GUIDE.md](SNAPCLOUD_LAB_5_GUIDE.md)** - Original lab requirements and objectives
- **[M5_DEPLOYMENT_SUMMARY.md](M5_DEPLOYMENT_SUMMARY.md)** - Complete deployment report with all details
- **[VERIFICATION_REPORT.md](VERIFICATION_REPORT.md)** - Testing results and compliance verification
- **[ARCHITECTURE_DIAGRAM.md](ARCHITECTURE_DIAGRAM.md)** - Visual architecture and data flow diagrams

### 🔧 Operational Guides
- **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - Command reference for daily operations
- **[README.md](README.md)** - This file (project overview)

### 💻 Source Code
- **[lambda_function.py](lambda_function.py)** - Lambda function implementation (Python 3.12)
- **[test_event.json](test_event.json)** - Sample S3 event for testing

---

## 🚀 Quick Start

### Upload an Image (Triggers Lambda Automatically)
```bash
# Navigate to project directory
cd ~/ccd-2026-project/week8-lambda/

# Upload to S3
aws s3 cp your-image.png s3://snapcloud-binayghimire07-2026/uploads/ --region ap-southeast-2
```

### View Lambda Logs
```bash
# Real-time streaming
aws logs tail /aws/lambda/snapcloud-image-processor --follow --region ap-southeast-2
```

### Check Object Tags
```bash
aws s3api get-object-tagging \
  --bucket snapcloud-binayghimire07-2026 \
  --key uploads/your-image.png \
  --region ap-southeast-2
```

---

## 🏗️ Architecture Overview

```
┌──────────┐    Upload    ┌─────────┐   S3 Event   ┌────────────┐
│   User   │─────────────►│   S3    │─────────────►│   Lambda   │
└──────────┘              │  Bucket │              │  Function  │
                          └─────────┘              └─────┬──────┘
                                                         │
                               ┌─────────────────────────┴──────┐
                               ▼                                 ▼
                        ┌─────────────┐                  ┌──────────┐
                        │  CloudWatch │                  │ S3 Object│
                        │    Logs     │                  │   Tags   │
                        └─────────────┘                  └──────────┘
```

**Key Components:**
- **Amazon S3:** Object storage with event notifications
- **AWS Lambda:** Serverless image processor (Python 3.12)
- **IAM Role:** Least-privilege execution permissions
- **CloudWatch Logs:** Centralized logging and monitoring

**See [ARCHITECTURE_DIAGRAM.md](ARCHITECTURE_DIAGRAM.md) for detailed diagrams.**

---

## ✅ Deployment Status

### Infrastructure Components
| Component | Status | Details |
|-----------|--------|---------|
| Lambda Function | ✅ Active | `snapcloud-image-processor` |
| IAM Role | ✅ Configured | `snapcloud-lambda-execution-role` |
| S3 Trigger | ✅ Enabled | Prefix: `uploads/` |
| CloudWatch Logs | ✅ Streaming | `/aws/lambda/snapcloud-image-processor` |

### Test Results
| Test | Status | Details |
|------|--------|---------|
| Small PNG (100×100) | ✅ PASS | 334 bytes, correctly tagged |
| Medium PNG (200×150) | ✅ PASS | 533 bytes, correctly tagged |
| CloudWatch Logging | ✅ PASS | Structured JSON output |
| S3 Tagging | ✅ PASS | `snapcloud-processed=true` |
| Performance | ✅ PASS | Warm start: 159ms |

**See [VERIFICATION_REPORT.md](VERIFICATION_REPORT.md) for complete test details.**

---

## 🎓 Learning Objectives Achieved

✅ **Serverless Computing:** Zero server management with AWS Lambda  
✅ **Event-Driven Architecture:** Automatic trigger on S3 uploads  
✅ **IAM Security:** Least-privilege access control  
✅ **CloudWatch Integration:** Centralized logging and monitoring  
✅ **Binary File Processing:** PNG header parsing without external libraries  
✅ **Cost Optimization:** Pay-per-use pricing (Free Tier coverage)

---

## 📊 Performance Highlights

- **Cold Start:** 748ms (includes 480ms init + 267ms execution)
- **Warm Start:** 159ms (79% faster)
- **Memory Usage:** 92 MB / 256 MB allocated (36% utilization)
- **Cost:** $0.00 (fully covered by Free Tier for typical workloads)

---

## 🔐 Security Features

✅ **Least-Privilege IAM:** Only necessary S3 permissions granted  
✅ **Private S3 Bucket:** No public access configured  
✅ **CloudWatch Logging:** All invocations audited  
✅ **Resource Scoping:** Permissions limited to single bucket

---

## 🛠️ Troubleshooting

### Lambda Not Triggered?
1. Check S3 notification configuration:
   ```bash
   aws s3api get-bucket-notification-configuration \
     --bucket snapcloud-binayghimire07-2026 \
     --region ap-southeast-2
   ```

2. Verify upload path starts with `uploads/`:
   ```bash
   aws s3 ls s3://snapcloud-binayghimire07-2026/uploads/ --region ap-southeast-2
   ```

### View Recent Errors
```bash
aws logs filter-log-events \
  --log-group-name /aws/lambda/snapcloud-image-processor \
  --filter-pattern "ERROR" \
  --start-time $(date -u -v-1H '+%s000') \
  --region ap-southeast-2
```

**See [QUICK_REFERENCE.md](QUICK_REFERENCE.md) for comprehensive troubleshooting.**

---

## 📈 Monitoring & Metrics

### CloudWatch Logs Insights Query
```sql
fields @timestamp, @message
| filter @message like /Processed S3 upload/
| parse @message '"dimensions": "*"' as dimensions
| stats count() as uploads by dimensions
| sort uploads desc
```

### Key Metrics
- **Invocation Count:** Track upload volume
- **Error Rate:** Monitor processing failures
- **Duration:** Detect performance degradation
- **Throttles:** Watch for concurrency limits

---

## 🔄 Milestone Progression

| Milestone | Architecture | Key Technology |
|-----------|-------------|----------------|
| M1 | EC2 + Local Storage | Manual provisioning |
| M2 | EC2 + S3 + VPC | Durable storage |
| M3 | Elastic Beanstalk + RDS | Managed platform |
| M4 | EB + RDS + S3 Pre-signed URLs | Secure uploads |
| **M5** | **Lambda + S3 Events** | **Serverless event-driven** |

**Evolution:** From manually managed servers (M1) to fully serverless event-driven architecture (M5).

---

## 📚 Additional Resources

### AWS Documentation
- [AWS Lambda Developer Guide](https://docs.aws.amazon.com/lambda/latest/dg/)
- [S3 Event Notifications](https://docs.aws.amazon.com/AmazonS3/latest/userguide/NotificationHowTo.html)
- [Lambda Best Practices](https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html)

### Project Links
- [Lambda Console](https://ap-southeast-2.console.aws.amazon.com/lambda/home?region=ap-southeast-2#/functions/snapcloud-image-processor)
- [S3 Bucket Console](https://s3.console.aws.amazon.com/s3/buckets/snapcloud-binayghimire07-2026?region=ap-southeast-2)
- [CloudWatch Logs](https://ap-southeast-2.console.aws.amazon.com/cloudwatch/home?region=ap-southeast-2#logsV2:log-groups/log-group/$252Faws$252Flambda$252Fsnapcloud-image-processor)

---

## 🎯 Key AWS Services Used

### Core Services
- **AWS Lambda** - Serverless compute (Python 3.12 runtime)
- **Amazon S3** - Object storage with event notifications
- **IAM** - Identity and access management
- **CloudWatch Logs** - Centralized logging

### Configuration Details
```yaml
Lambda Function:
  Name: snapcloud-image-processor
  Runtime: python3.12
  Memory: 256 MB
  Timeout: 30 seconds
  Handler: lambda_function.lambda_handler

S3 Bucket:
  Name: snapcloud-binayghimire07-2026
  Trigger Prefix: uploads/
  Event: s3:ObjectCreated:*

IAM Role:
  Name: snapcloud-lambda-execution-role
  Managed Policies: AWSLambdaBasicExecutionRole
  Inline Policies: snapcloud-s3-access
```

---

## 💡 Key Takeaways

1. **Serverless = Zero Server Management:** No EC2 instances to provision or maintain
2. **Event-Driven = Instant Response:** Processing triggered within seconds of upload
3. **Pay-per-Use = Cost Efficient:** Only pay for actual execution time (no idle costs)
4. **Automatic Scaling = No Configuration:** Handles 1 or 10,000 uploads automatically
5. **Least-Privilege Security:** IAM roles grant only necessary permissions

---

## 🎉 Conclusion

Milestone 5 successfully demonstrates a production-ready serverless architecture on AWS. The Lambda function automatically processes S3 uploads with:
- ✅ 100% success rate on test uploads
- ✅ Sub-second processing latency
- ✅ Zero infrastructure management
- ✅ Cost-effective implementation (Free Tier)
- ✅ Production-grade security and monitoring

**Next Steps:**
- Enable CloudWatch Alarms for production monitoring
- Add dead letter queue (DLQ) for failed invocations
- Implement AWS X-Ray tracing
- Extend to support JPEG, GIF, WebP formats

---

## 📞 Support & Feedback

For questions or issues related to this milestone:
- **Student:** Binay Ghimire
- **Email:** binayire@gmail.com
- **Course:** Cloud Computing Development (CRN 17561)

---

## 📝 Document Version

**Version:** 1.0  
**Last Updated:** December 6, 2026  
**Status:** Final - Ready for Submission

---

*SnapCloud Project - Cloud Computing Development Course - Milestone 5*
