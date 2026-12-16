# SnapCloud M5 - Architecture Diagram

## 🏗️ System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        SnapCloud M5 Architecture                         │
│                     Event-Driven Image Processing                        │
└─────────────────────────────────────────────────────────────────────────┘

┌──────────────┐
│   End User   │
│   (Upload)   │
└───────┬──────┘
        │
        │ 1. Upload Image
        │    (AWS CLI / Console / SDK)
        ▼
┌────────────────────────────────────────────────────────────────────────┐
│                           Amazon S3                                     │
│  Bucket: snapcloud-binayghimire07-2026                                 │
│                                                                         │
│  ┌─────────────────────────────────────────────────────────────────┐  │
│  │  uploads/                                                        │  │
│  │  ├── test-image.png          (334 bytes, 100×100)              │  │
│  │  ├── test-image-2.png        (533 bytes, 200×150)              │  │
│  │  └── [future uploads...]                                        │  │
│  └─────────────────────────────────────────────────────────────────┘  │
│                                                                         │
│  Event Notification:                                                   │
│  ✓ Event: s3:ObjectCreated:*                                          │
│  ✓ Prefix Filter: uploads/                                            │
└───────┬─────────────────────────────────────────────────────────────────┘
        │
        │ 2. S3 Event Trigger
        │    (Automatic, <5 seconds)
        ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        AWS Lambda                                       │
│  Function: snapcloud-image-processor                                   │
│  Runtime: Python 3.12                                                  │
│  Memory: 256 MB | Timeout: 30s                                         │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐ │
│  │  Lambda Function Code                                            │ │
│  │  ┌────────────────────────────────────────────────────────────┐ │ │
│  │  │  def lambda_handler(event, context):                       │ │ │
│  │  │                                                             │ │ │
│  │  │    for record in event['Records']:                         │ │ │
│  │  │      ┌─────────────────────────────────────────────────┐  │ │ │
│  │  │      │  3a. s3.head_object()                           │  │ │ │
│  │  │      │      → Get size, content type                   │  │ │ │
│  │  │      │                                                  │  │ │ │
│  │  │      │  3b. s3.get_object(Range='bytes=0-63')         │  │ │ │
│  │  │      │      → Read PNG header                          │  │ │ │
│  │  │      │                                                  │  │ │ │
│  │  │      │  3c. parse_png_dimensions()                     │  │ │ │
│  │  │      │      → Extract width × height                   │  │ │ │
│  │  │      │                                                  │  │ │ │
│  │  │      │  3d. print(JSON)                                │  │ │ │
│  │  │      │      → Structured logs                          │  │ │ │
│  │  │      │                                                  │  │ │ │
│  │  │      │  3e. s3.put_object_tagging()                    │  │ │ │
│  │  │      │      → Tag with metadata                        │  │ │ │
│  │  │      └─────────────────────────────────────────────────┘  │ │ │
│  │  │                                                             │ │ │
│  │  │    return {'statusCode': 200, 'processed': [...]}         │ │ │
│  │  └────────────────────────────────────────────────────────────┘ │ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                         │
│  Execution Role: snapcloud-lambda-execution-role                       │
│  ✓ AWSLambdaBasicExecutionRole (CloudWatch Logs)                      │
│  ✓ snapcloud-s3-access (GetObject, HeadObject, PutObjectTagging)      │
└───────┬────────────────┬────────────────────────────────────────────────┘
        │                │
        │ 4. Write Logs  │ 5. Update Tags
        ▼                ▼
┌──────────────────┐  ┌────────────────────────────────────────────────┐
│  CloudWatch Logs │  │  S3 Object Tags                                │
│                  │  │                                                 │
│  Log Group:      │  │  uploads/test-image.png:                       │
│  /aws/lambda/    │  │  ┌──────────────────────────────────────────┐ │
│  snapcloud-      │  │  │  Key: snapcloud-processed                │ │
│  image-processor │  │  │  Value: true                             │ │
│                  │  │  │                                           │ │
│  ┌────────────┐  │  │  │  Key: dimensions                         │ │
│  │  LOGS:     │  │  │  │  Value: 100x100                          │ │
│  │            │  │  │  └──────────────────────────────────────────┘ │
│  │  START     │  │  │                                                 │
│  │  Processed │  │  │  uploads/test-image-2.png:                     │
│  │  S3 upload │  │  │  ┌──────────────────────────────────────────┐ │
│  │  END       │  │  │  │  Key: snapcloud-processed                │ │
│  │  REPORT    │  │  │  │  Value: true                             │ │
│  └────────────┘  │  │  │                                           │ │
│                  │  │  │  Key: dimensions                         │ │
│  Retention: ∞    │  │  │  Value: 200x150                          │ │
└──────────────────┘  │  └──────────────────────────────────────────┘ │
                      └────────────────────────────────────────────────┘

                              ▼
                   ┌────────────────────────┐
                   │   End User Verifies    │
                   │   • CloudWatch Logs    │
                   │   • S3 Object Tags     │
                   └────────────────────────┘
```

---

## 🔐 IAM Permission Flow

```
┌────────────────────────────────────────────────────────────────────────┐
│                        IAM Trust & Permissions                          │
└────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│  AWS Lambda Service                                               │
│  (lambda.amazonaws.com)                                           │
└───────┬──────────────────────────────────────────────────────────┘
        │
        │ 1. AssumeRole Request
        ▼
┌────────────────────────────────────────────────────────────────────────┐
│  IAM Role: snapcloud-lambda-execution-role                             │
│  Trust Policy:                                                         │
│  {                                                                      │
│    "Effect": "Allow",                                                  │
│    "Principal": {"Service": "lambda.amazonaws.com"},                   │
│    "Action": "sts:AssumeRole"                                          │
│  }                                                                      │
└───────┬────────────────────────────────────────────────────────────────┘
        │
        │ 2. Role Assumed
        │    (Temporary credentials issued)
        ▼
┌────────────────────────────────────────────────────────────────────────┐
│  Attached Policies                                                     │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐ │
│  │  AWS Managed Policy: AWSLambdaBasicExecutionRole                 │ │
│  │  ┌────────────────────────────────────────────────────────────┐ │ │
│  │  │  Permissions:                                               │ │ │
│  │  │  • logs:CreateLogGroup                                      │ │ │
│  │  │  • logs:CreateLogStream                                     │ │ │
│  │  │  • logs:PutLogEvents                                        │ │ │
│  │  │                                                              │ │ │
│  │  │  Resource: arn:aws:logs:*:*:*                               │ │ │
│  │  └────────────────────────────────────────────────────────────┘ │ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐ │
│  │  Inline Policy: snapcloud-s3-access                              │ │
│  │  ┌────────────────────────────────────────────────────────────┐ │ │
│  │  │  Permissions:                                               │ │ │
│  │  │  • s3:GetObject         (Read object content)              │ │ │
│  │  │  • s3:HeadObject        (Get object metadata)              │ │ │
│  │  │  • s3:PutObjectTagging  (Tag objects)                      │ │ │
│  │  │                                                              │ │ │
│  │  │  Resource: arn:aws:s3:::snapcloud-binayghimire07-2026/*    │ │ │
│  │  └────────────────────────────────────────────────────────────┘ │ │
│  └──────────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────────┘
        │
        │ 3. API Calls with Temporary Credentials
        ▼
┌───────────────────────────┬─────────────────────────────────────┐
│   CloudWatch Logs API     │      Amazon S3 API                  │
│   • CreateLogGroup        │      • HeadObject                   │
│   • CreateLogStream       │      • GetObject                    │
│   • PutLogEvents          │      • PutObjectTagging             │
└───────────────────────────┴─────────────────────────────────────┘
```

---

## 🔄 Event Flow Timeline

```
Time: T+0s          User uploads image to S3
                    └─> aws s3 cp test-image.png s3://.../uploads/

Time: T+0.1s        S3 receives object
                    └─> Object stored in uploads/ prefix
                    └─> S3 event notification triggered

Time: T+0.5s        Lambda receives S3 event
                    └─> Event payload contains bucket + key
                    └─> Lambda execution environment starts

Time: T+0.5-0.98s   Cold Start (first invocation)
                    └─> Runtime initialization: 480ms
                    └─> Import boto3: ~200ms
                    └─> Ready to execute handler

Time: T+0.98s       Lambda handler executes
                    └─> Parse event['Records']
                    └─> Extract bucket + key

Time: T+1.0s        S3 HeadObject API call
                    └─> Latency: ~80ms
                    └─> Returns: ContentLength, ContentType

Time: T+1.08s       S3 GetObject (Range read)
                    └─> Range: bytes=0-63
                    └─> Latency: ~90ms
                    └─> Returns: First 64 bytes of PNG

Time: T+1.17s       PNG parsing (in-memory)
                    └─> Validate PNG signature
                    └─> Extract IHDR chunk
                    └─> Unpack width × height
                    └─> Duration: <1ms

Time: T+1.17s       Structured logging
                    └─> print(JSON)
                    └─> Buffered output to CloudWatch
                    └─> Duration: ~15ms

Time: T+1.19s       S3 PutObjectTagging API call
                    └─> Apply tags: snapcloud-processed, dimensions
                    └─> Latency: ~80ms

Time: T+1.27s       Lambda handler returns
                    └─> Total execution: 267ms
                    └─> Return: {'statusCode': 200, 'processed': [...]}

Time: T+1.27s       Lambda environment cleanup
                    └─> Logs flushed to CloudWatch
                    └─> Execution environment frozen (kept warm)

Time: T+1.5s        CloudWatch Logs ingestion
                    └─> Log events available for querying
                    └─> REPORT line shows metrics

Time: T+2s          S3 object tags visible
                    └─> Tags propagated to S3 API
                    └─> User can query with GetObjectTagging

════════════════════════════════════════════════════════════════════

Time: T+10s         Second image uploaded (warm start)
                    └─> No cold start penalty
                    └─> Execution: 158ms (41% faster)
```

---

## 📊 Data Flow Diagram

```
┌──────────────────────────────────────────────────────────────────────┐
│                         Data Transformations                          │
└──────────────────────────────────────────────────────────────────────┘

INPUT (S3 Event):
┌────────────────────────────────────────────────────────────────┐
│ {                                                               │
│   "Records": [{                                                 │
│     "eventVersion": "2.1",                                      │
│     "eventSource": "aws:s3",                                    │
│     "awsRegion": "ap-southeast-2",                              │
│     "eventName": "ObjectCreated:Put",                           │
│     "s3": {                                                      │
│       "bucket": {"name": "snapcloud-binayghimire07-2026"},     │
│       "object": {"key": "uploads/test-image.png"}              │
│     }                                                            │
│   }]                                                             │
│ }                                                                │
└────────────────────────────────────────────────────────────────┘
                            ▼
                    STEP 1: Extract Metadata
                            ▼
S3 HeadObject Response:
┌────────────────────────────────────────────────────────────────┐
│ {                                                               │
│   "ContentLength": 334,                                         │
│   "ContentType": "image/png",                                   │
│   "Metadata": {},                                               │
│   "LastModified": "2026-12-06T06:47:40Z"                        │
│ }                                                                │
└────────────────────────────────────────────────────────────────┘
                            ▼
                    STEP 2: Read PNG Header
                            ▼
S3 GetObject (Range) Response:
┌────────────────────────────────────────────────────────────────┐
│ Body: (first 64 bytes)                                          │
│                                                                  │
│ Bytes 0-7:   89 50 4E 47 0D 0A 1A 0A    (PNG signature)        │
│ Bytes 8-15:  00 00 00 0D 49 48 44 52    (IHDR chunk header)    │
│ Bytes 16-19: 00 00 00 64                (Width: 100)           │
│ Bytes 20-23: 00 00 00 64                (Height: 100)          │
│ Bytes 24+:   [remaining IHDR data]                             │
└────────────────────────────────────────────────────────────────┘
                            ▼
                    STEP 3: Parse Binary Data
                            ▼
Extracted Dimensions:
┌────────────────────────────────────────────────────────────────┐
│ width = struct.unpack('>I', bytes[16:20])[0]  → 100           │
│ height = struct.unpack('>I', bytes[20:24])[0] → 100           │
│ dimensions = f"{width}x{height}"               → "100x100"     │
└────────────────────────────────────────────────────────────────┘
                            ▼
                    STEP 4: Build Summary Object
                            ▼
Processing Summary:
┌────────────────────────────────────────────────────────────────┐
│ {                                                               │
│   "bucket": "snapcloud-binayghimire07-2026",                   │
│   "key": "uploads/test-image.png",                             │
│   "size_bytes": 334,                                            │
│   "content_type": "image/png",                                  │
│   "dimensions": "100x100"                                       │
│ }                                                                │
└────────────────────────────────────────────────────────────────┘
                            ▼
                    STEP 5: Log to CloudWatch
                            ▼
CloudWatch Log Entry:
┌────────────────────────────────────────────────────────────────┐
│ Processed S3 upload: {"bucket": "snapcloud-binayghimire07-...  │
└────────────────────────────────────────────────────────────────┘
                            ▼
                    STEP 6: Tag S3 Object
                            ▼
OUTPUT (S3 Object Tags):
┌────────────────────────────────────────────────────────────────┐
│ TagSet: [                                                       │
│   {Key: "snapcloud-processed", Value: "true"},                 │
│   {Key: "dimensions", Value: "100x100"}                        │
│ ]                                                                │
└────────────────────────────────────────────────────────────────┘
```

---

## 🌍 Regional Architecture

```
┌────────────────────────────────────────────────────────────────────────┐
│                    AWS Region: ap-southeast-2 (Sydney)                  │
└────────────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────────────┐
│  Availability Zone A          Availability Zone B                      │
│  ┌──────────────────────┐     ┌──────────────────────┐                │
│  │  S3 (AZ-replicated)  │◄────►│  S3 (AZ-replicated)  │                │
│  │  • 99.99% SLA        │     │  • Auto-replication  │                │
│  └──────────────────────┘     └──────────────────────┘                │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐ │
│  │  AWS Lambda (Multi-AZ by default)                                │ │
│  │  • Runs in AWS-managed VPC                                       │ │
│  │  • Automatic failover across AZs                                 │ │
│  │  • Scales independently per AZ                                   │ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐ │
│  │  CloudWatch Logs (Regional, AZ-redundant)                        │ │
│  │  • Log data replicated across AZs                                │ │
│  │  • 99.9% SLA                                                      │ │
│  └──────────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────────────┐
│  AWS IAM (Global service)                                              │
│  • Roles and policies replicated globally                             │
│  • Eventual consistency (<1 second)                                    │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 🎯 Comparison with Traditional Architecture

```
┌────────────────────────────────────────────────────────────────────────┐
│                    Traditional EC2-based Architecture                   │
└────────────────────────────────────────────────────────────────────────┘

┌──────────────┐      ┌───────────────────────────────────────────────┐
│   End User   │─────►│  EC2 Instance (Always running)                │
└──────────────┘      │  • Polling S3 for new files (cron job)        │
                       │  • 24/7 compute cost                          │
                       │  • Manual scaling                             │
                       │  • Idle resource waste                        │
                       │  • Requires OS patching                       │
                       │  • Single point of failure                    │
                       └───────────────────────────────────────────────┘
                                       │
                                       ▼
                       ┌───────────────────────────────────────────────┐
                       │  Process files every minute (cron)            │
                       │  • 1,440 checks/day                           │
                       │  • 99% idle time                              │
                       │  • Cost: $0.0116/hour × 24 × 30 = $8.35/month │
                       └───────────────────────────────────────────────┘

vs.

┌────────────────────────────────────────────────────────────────────────┐
│                    Serverless Event-driven Architecture                 │
└────────────────────────────────────────────────────────────────────────┘

┌──────────────┐      ┌───────────────────────────────────────────────┐
│   End User   │─────►│  S3 Event Notification (Free)                 │
└──────────────┘      │  • Instant trigger (<5 seconds)               │
                       │  • No polling overhead                        │
                       └───────────────────────────────────────────────┘
                                       │
                                       ▼
                       ┌───────────────────────────────────────────────┐
                       │  Lambda (Pay-per-invocation)                  │
                       │  • 0% idle time (scales to zero)              │
                       │  • Automatic scaling                          │
                       │  • No server management                       │
                       │  • Cost: $0.00 (Free Tier covers <1M/month)  │
                       └───────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────────────┐
│  Cost Comparison (1,000 uploads/month):                                │
│  • EC2: $8.35/month (t3.micro)                                         │
│  • Lambda: $0.00 (Free Tier)                                           │
│  Savings: 100%                                                         │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 🔍 Observability Stack

```
┌────────────────────────────────────────────────────────────────────────┐
│                         Monitoring & Logging                            │
└────────────────────────────────────────────────────────────────────────┘

                        ┌──────────────────────┐
                        │  Lambda Execution    │
                        └──────────┬───────────┘
                                   │
            ┌──────────────────────┼──────────────────────┐
            │                      │                      │
            ▼                      ▼                      ▼
┌────────────────────┐  ┌──────────────────┐  ┌───────────────────┐
│  CloudWatch Logs   │  │ CloudWatch       │  │ AWS X-Ray         │
│                    │  │ Metrics          │  │ (Optional)        │
│  • Invocation logs │  │                  │  │                   │
│  • Error traces    │  │ • Invocations    │  │ • Trace ID        │
│  • Duration data   │  │ • Errors         │  │ • Service map     │
│  • Memory usage    │  │ • Throttles      │  │ • Latency         │
│                    │  │ • Duration       │  │   breakdown       │
└────────────────────┘  └──────────────────┘  └───────────────────┘
            │                      │                      │
            └──────────────────────┼──────────────────────┘
                                   ▼
                     ┌──────────────────────────┐
                     │  CloudWatch Dashboard    │
                     │  (Optional)              │
                     │  • Visual metrics        │
                     │  • Custom graphs         │
                     │  • Real-time monitoring  │
                     └──────────────────────────┘
                                   │
                                   ▼
                     ┌──────────────────────────┐
                     │  CloudWatch Alarms       │
                     │  (Recommended)           │
                     │  • Error rate >1%        │
                     │  • Duration >500ms       │
                     │  • Throttles >0          │
                     └──────────────────────────┘
```

---

## 📈 Scaling Behavior

```
Upload Rate vs. Concurrent Lambda Executions

Invocations/sec
     │
  10 │                                    ┌────────────
     │                                    │
     │                            ┌───────┘
   8 │                            │
     │                     ┌──────┘
     │                     │
   6 │              ┌──────┘
     │              │
     │       ┌──────┘
   4 │       │
     │  ┌────┘
     │  │
   2 │──┘
     │
   0 └────┬────┬────┬────┬────┬────┬────┬────► Time (seconds)
         0   30   60   90  120  150  180  210

┌────────────────────────────────────────────────────────────────────────┐
│  Scaling Characteristics:                                              │
│  • Cold start: 748ms (first invocation)                                │
│  • Warm start: 159ms (subsequent invocations)                          │
│  • Max concurrency: 1,000 (account default, can be increased)          │
│  • Burst capacity: 1,000 immediate + 500/min sustained                 │
│  • No manual intervention required                                     │
└────────────────────────────────────────────────────────────────────────┘
```

---

*Architecture documentation for SnapCloud Milestone 5 - Generated December 6, 2026*
