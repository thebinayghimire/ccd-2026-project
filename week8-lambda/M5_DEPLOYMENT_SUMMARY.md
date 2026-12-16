# SnapCloud Milestone 5 (Lab 5) - Deployment Summary

## 📋 Overview
**Course:** Cloud Computing Development (Level 6 · CRN 17561)  
**Student:** Binay Ghimire (binayire@gmail.com)  
**Deployment Date:** December 6, 2026  
**Region:** ap-southeast-2 (Sydney)

---

## 🎯 Milestone Objectives - STATUS: ✅ COMPLETED

1. ✅ Deploy serverless AWS Lambda function (Python 3.12)
2. ✅ Configure S3 `ObjectCreated` event trigger for `uploads/` prefix
3. ✅ Tag uploaded S3 objects with metadata (`snapcloud-processed=true`)
4. ✅ Verify CloudWatch Logs capture processing events
5. ✅ Test end-to-end functionality with multiple image uploads

---

## 🏗️ Architecture Components

### 1. AWS Lambda Function
- **Function Name:** `snapcloud-image-processor`
- **ARN:** `arn:aws:lambda:ap-southeast-2:070925672789:function:snapcloud-image-processor`
- **Runtime:** Python 3.12
- **Handler:** `lambda_function.lambda_handler`
- **Memory:** 256 MB
- **Timeout:** 30 seconds
- **Code Size:** 959 bytes (compressed)
- **State:** Active
- **Environment Variables:**
  - `S3_BUCKET`: snapcloud-binayghimire07-2026

### 2. IAM Execution Role
- **Role Name:** `snapcloud-lambda-execution-role`
- **ARN:** `arn:aws:iam::070925672789:role/snapcloud-lambda-execution-role`
- **Trust Policy:** Allows `lambda.amazonaws.com` to assume role

**Attached Policies:**
1. **AWSLambdaBasicExecutionRole** (AWS Managed)
   - Provides CloudWatch Logs permissions for Lambda execution logs

2. **snapcloud-s3-access** (Inline Policy)
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": [
           "s3:GetObject",
           "s3:HeadObject",
           "s3:PutObjectTagging"
         ],
         "Resource": "arn:aws:s3:::snapcloud-binayghimire07-2026/*"
       }
     ]
   }
   ```

### 3. S3 Event Trigger
- **Bucket:** `snapcloud-binayghimire07-2026`
- **Trigger Configuration:**
  - **Event Types:** All object create events (`s3:ObjectCreated:*`)
  - **Prefix Filter:** `uploads/`
  - **Lambda Function:** `snapcloud-image-processor`
- **Permission:** S3 service principal allowed to invoke Lambda function

### 4. CloudWatch Logs
- **Log Group:** `/aws/lambda/snapcloud-image-processor`
- **Retention:** Default (Never expire)
- **Format:** Text format with structured JSON output

---

## 🔧 Lambda Function Implementation

### Core Functionality
The Lambda function implements the following processing pipeline:

1. **Event Reception:** Receives S3 `ObjectCreated` events via event source mapping
2. **Metadata Extraction:**
   - Object size (Content-Length)
   - Content type (MIME type)
   - PNG dimensions (width × height) via binary header parsing
3. **Image Analysis:** Parses PNG header structure without external dependencies
4. **Tagging:** Applies S3 object tags with processing metadata
5. **Logging:** Outputs structured JSON logs to CloudWatch

### Key Features
- **Zero External Dependencies:** Uses only Python standard library (`struct`, `json`, `urllib.parse`)
- **PNG Dimension Detection:** Binary parsing of PNG IHDR chunk (bytes 16-24)
- **Graceful Degradation:** Handles non-PNG files by marking dimensions as "non-png/unknown"
- **Structured Logging:** JSON-formatted output for easy log analysis
- **Idempotent Tagging:** Overwrites existing tags on repeated processing

### Code Structure
```python
def parse_png_dimensions(data: bytes) -> tuple[int, int] | None:
    """Extract width and height from PNG header (IHDR chunk)"""
    # Validates PNG signature (89 50 4E 47 0D 0A 1A 0A)
    # Unpacks width/height as big-endian 32-bit integers at bytes 16-24

def lambda_handler(event, context):
    """Process S3 upload events and tag objects"""
    # Iterates through event records
    # Extracts metadata via head_object and get_object (Range read)
    # Tags object with snapcloud-processed=true and dimensions
```

---

## ✅ Testing & Verification

### Test Case 1: 100×100 Red PNG
**Upload Command:**
```bash
aws s3 cp test-image.png s3://snapcloud-binayghimire07-2026/uploads/test-image.png
```

**Lambda Log Output:**
```json
{
  "bucket": "snapcloud-binayghimire07-2026",
  "key": "uploads/test-image.png",
  "size_bytes": 334,
  "content_type": "image/png",
  "dimensions": "100x100"
}
```

**Execution Metrics:**
- Duration: 266.94 ms
- Billed Duration: 748 ms (includes cold start)
- Memory Used: 92 MB / 256 MB allocated
- Init Duration: 480.18 ms

**S3 Object Tags:**
- `snapcloud-processed`: `true`
- `dimensions`: `100x100`

### Test Case 2: 200×150 Green PNG
**Upload Command:**
```bash
aws s3 cp test-image-2.png s3://snapcloud-binayghimire07-2026/uploads/test-image-2.png
```

**Lambda Log Output:**
```json
{
  "bucket": "snapcloud-binayghimire07-2026",
  "key": "uploads/test-image-2.png",
  "size_bytes": 533,
  "content_type": "image/png",
  "dimensions": "200x150"
}
```

**Execution Metrics (Warm Start):**
- Duration: 158.01 ms
- Billed Duration: 159 ms (no cold start)
- Memory Used: 92 MB / 256 MB allocated

**S3 Object Tags:**
- `snapcloud-processed`: `true`
- `dimensions`: `200x150`

### Verification Summary
✅ Lambda function successfully invoked on S3 `ObjectCreated` events  
✅ CloudWatch Logs capture structured processing output  
✅ S3 object tags applied correctly with processing metadata  
✅ PNG dimensions extracted accurately via binary header parsing  
✅ Warm start latency reduced from 748ms to 159ms (79% improvement)  
✅ No errors or throttling observed  

---

## 📊 Performance Analysis

### Cold Start vs Warm Start
| Metric | Cold Start | Warm Start | Improvement |
|--------|-----------|------------|-------------|
| **Init Duration** | 480.18 ms | 0 ms | N/A |
| **Execution Duration** | 266.94 ms | 158.01 ms | 40.8% faster |
| **Billed Duration** | 748 ms | 159 ms | 78.7% reduction |
| **Memory Used** | 92 MB | 92 MB | Consistent |

### Cost Estimation (Free Tier)
- **Free Tier Allowance:** 1M requests/month + 400,000 GB-seconds compute
- **Request Cost:** $0.20 per 1M requests beyond free tier
- **Compute Cost:** $0.0000166667 per GB-second beyond free tier
- **Current Usage:** 2 invocations (negligible cost)

**Monthly Cost Projection (1000 uploads/month):**
- Requests: Free (within 1M limit)
- Compute: ~12 GB-seconds (within 400,000 limit)
- **Total: $0.00** (fully covered by Free Tier)

---

## 🔐 Security Posture

### Least-Privilege IAM Policy
✅ Lambda execution role limited to:
- Read-only access to S3 objects (`s3:GetObject`, `s3:HeadObject`)
- Tagging permission only (`s3:PutObjectTagging`, not full write access)
- Scoped to single bucket resource ARN

### S3 Bucket Security
✅ Private bucket (no public access)  
✅ Event notification scoped to `uploads/` prefix only  
✅ Lambda invocation permission restricted to source account  

### Logging & Monitoring
✅ All Lambda invocations logged to CloudWatch  
✅ Execution errors automatically captured  
✅ CloudTrail enabled for API call auditing (account-level)  

### Potential Improvements
- Enable S3 bucket versioning for upload history
- Add CloudWatch Alarms for Lambda errors/throttling
- Implement dead letter queue (DLQ) for failed invocations
- Enable X-Ray tracing for distributed request tracing

---

## 🚀 Deployment Steps Executed

### Phase 1: IAM Role Creation
```bash
1. Created IAM role: snapcloud-lambda-execution-role
2. Configured trust policy for lambda.amazonaws.com
3. Attached AWSLambdaBasicExecutionRole managed policy
4. Created inline policy for S3 access (GetObject, HeadObject, PutObjectTagging)
```

### Phase 2: Lambda Function Deployment
```bash
1. Packaged lambda_function.py into lambda-deployment.zip
2. Created Lambda function with Python 3.12 runtime
3. Configured 256 MB memory, 30-second timeout
4. Set S3_BUCKET environment variable
```

### Phase 3: S3 Event Trigger Configuration
```bash
1. Added Lambda invocation permission for S3 service principal
2. Configured S3 bucket notification for ObjectCreated:* events
3. Applied prefix filter: uploads/
4. Verified trigger activation in Lambda console
```

### Phase 4: Testing & Validation
```bash
1. Generated test PNG images (100×100, 200×150)
2. Uploaded to s3://snapcloud-binayghimire07-2026/uploads/
3. Monitored CloudWatch Logs for processing events
4. Verified S3 object tags applied successfully
5. Confirmed dimension extraction accuracy
```

---

## 📈 Monitoring & Observability

### CloudWatch Logs Insights Query
To analyze Lambda processing patterns:

```sql
fields @timestamp, @message
| filter @message like /Processed S3 upload/
| parse @message '"key": "*"' as object_key
| parse @message '"dimensions": "*"' as dimensions
| parse @message '"size_bytes": *,' as size_bytes
| stats count() as uploads, 
        avg(size_bytes) as avg_size,
        max(size_bytes) as max_size
  by bin(5m)
```

### Key Metrics to Monitor
1. **Invocation Count:** Track upload volume trends
2. **Error Rate:** Monitor for processing failures
3. **Duration:** Detect performance degradation
4. **Throttles:** Watch for concurrency limit hits
5. **Cold Start Frequency:** Optimize if excessive

### CloudWatch Dashboard Recommendation
Create a dashboard with:
- Invocation count (line chart, 15-min intervals)
- Error rate (gauge, 5-min average)
- Duration percentiles (P50, P95, P99)
- Memory utilization (stacked area chart)

---

## 🎓 Learning Outcomes

### Technical Skills Demonstrated
1. **Serverless Architecture:** Event-driven processing without infrastructure management
2. **IAM Best Practices:** Least-privilege access with scoped resource policies
3. **S3 Event Notifications:** Automated trigger configuration with prefix filtering
4. **Lambda Optimization:** Understanding cold starts, memory sizing, timeout tuning
5. **CloudWatch Integration:** Structured logging and log analysis
6. **Binary File Parsing:** PNG header structure and dimension extraction
7. **AWS SDK (boto3):** S3 operations (GetObject, HeadObject, PutObjectTagging)

### Key Concepts Reinforced
- **Event-Driven Design:** Decoupled system components reacting to state changes
- **Serverless Benefits:** Zero server management, auto-scaling, pay-per-use
- **AWS Service Integration:** Lambda + S3 + CloudWatch + IAM orchestration
- **Idempotent Processing:** Safe to retry without side effects
- **Observability:** Structured logging for debugging and analytics

---

## 🔄 Comparison with Previous Milestones

| Milestone | Architecture | Compute Model | Storage | Scaling |
|-----------|-------------|---------------|---------|---------|
| **M1** | EC2 + Local Disk | Manual server provisioning | Instance-attached storage | Manual (single instance) |
| **M2** | EC2 + S3 | Manual server + VPC | Durable object storage | Manual |
| **M3** | Elastic Beanstalk + RDS | Managed platform | Managed PostgreSQL | Auto-scaling groups |
| **M4** | EB + RDS + S3 | Managed platform | Hybrid (SQL + object) | Auto-scaling with pre-signed URLs |
| **M5** | Lambda + S3 | Serverless (event-driven) | Object storage | Automatic per-request |

### Evolution Highlights
- **M1 → M2:** Transitioned from ephemeral to durable storage
- **M2 → M3:** Adopted managed platform services (EB, RDS)
- **M3 → M4:** Implemented REST API with pre-signed URL pattern
- **M4 → M5:** Achieved fully serverless event-driven architecture

---

## 📚 Additional Resources

### AWS Documentation
- [AWS Lambda Developer Guide](https://docs.aws.amazon.com/lambda/latest/dg/)
- [S3 Event Notifications](https://docs.aws.amazon.com/AmazonS3/latest/userguide/NotificationHowTo.html)
- [Lambda Best Practices](https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html)
- [CloudWatch Logs Insights Query Syntax](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CWL_QuerySyntax.html)

### Useful Commands
```bash
# View Lambda logs (last 10 minutes)
aws logs tail /aws/lambda/snapcloud-image-processor --follow --region ap-southeast-2

# List recent invocations
aws lambda list-invocations --function-name snapcloud-image-processor --region ap-southeast-2

# Update Lambda function code
aws lambda update-function-code \
  --function-name snapcloud-image-processor \
  --zip-file fileb://lambda-deployment.zip \
  --region ap-southeast-2

# View S3 object tags
aws s3api get-object-tagging \
  --bucket snapcloud-binayghimire07-2026 \
  --key uploads/test-image.png \
  --region ap-southeast-2

# List objects in uploads/ prefix
aws s3 ls s3://snapcloud-binayghimire07-2026/uploads/ --recursive --region ap-southeast-2
```

---

## 🎉 Conclusion

Milestone 5 successfully demonstrates a production-ready serverless event-driven architecture on AWS. The Lambda function automatically processes S3 uploads with zero infrastructure management, while CloudWatch provides comprehensive observability.

**Key Achievements:**
- ✅ Zero-server architecture with automatic scaling
- ✅ Sub-second processing latency (warm start: 159ms)
- ✅ Cost-effective solution (fully covered by Free Tier)
- ✅ Secure implementation with least-privilege IAM policies
- ✅ Production-grade logging and monitoring

**Next Steps for Production Enhancement:**
1. Implement dead letter queue (DLQ) for failed processing
2. Add CloudWatch Alarms for error rate and throttling
3. Enable S3 bucket versioning and lifecycle policies
4. Implement AWS X-Ray tracing for distributed debugging
5. Add comprehensive unit and integration tests
6. Set up AWS CloudFormation/SAM for infrastructure-as-code

---

## 📝 Deployment Metadata

**Deployment Manifest:**
```yaml
Lambda Function:
  Name: snapcloud-image-processor
  ARN: arn:aws:lambda:ap-southeast-2:070925672789:function:snapcloud-image-processor
  Runtime: python3.12
  Handler: lambda_function.lambda_handler
  Memory: 256 MB
  Timeout: 30 seconds
  
IAM Role:
  Name: snapcloud-lambda-execution-role
  ARN: arn:aws:iam::070925672789:role/snapcloud-lambda-execution-role
  
S3 Configuration:
  Bucket: snapcloud-binayghimire07-2026
  Trigger Prefix: uploads/
  Event Types: s3:ObjectCreated:*
  
CloudWatch Logs:
  Log Group: /aws/lambda/snapcloud-image-processor
  
Test Results:
  Total Invocations: 2
  Success Rate: 100%
  Average Duration (warm): 158.01 ms
  Average Memory Used: 92 MB
```

**Deployment Date:** December 6, 2026  
**Deployment Status:** ✅ SUCCESSFUL  
**Verification Status:** ✅ PASSED  

---

*Document generated for Cloud Computing Development course (CRN 17561) - Milestone 5 submission*
