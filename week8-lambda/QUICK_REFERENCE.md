# SnapCloud M5 - Quick Reference Guide

## 🚀 Quick Start

### Upload Test Image
```bash
# Navigate to project directory
cd ~/ccd-2026-project/week8-lambda/

# Upload to S3 (triggers Lambda automatically)
aws s3 cp your-image.png s3://snapcloud-binayghimire07-2026/uploads/ --region ap-southeast-2
```

### View Lambda Logs
```bash
# Real-time log streaming
aws logs tail /aws/lambda/snapcloud-image-processor --follow --region ap-southeast-2

# Last 10 minutes
aws logs tail /aws/lambda/snapcloud-image-processor --since 10m --region ap-southeast-2

# Last 5 invocations
aws logs tail /aws/lambda/snapcloud-image-processor --since 5m --format short --region ap-southeast-2
```

### Check S3 Object Tags
```bash
# View tags on uploaded object
aws s3api get-object-tagging \
  --bucket snapcloud-binayghimire07-2026 \
  --key uploads/your-image.png \
  --region ap-southeast-2
```

### List Processed Images
```bash
# List all files in uploads/ directory
aws s3 ls s3://snapcloud-binayghimire07-2026/uploads/ --recursive --region ap-southeast-2
```

---

## 🔧 Management Commands

### Lambda Function

#### Get Function Configuration
```bash
aws lambda get-function-configuration \
  --function-name snapcloud-image-processor \
  --region ap-southeast-2
```

#### Update Function Code
```bash
# Package new code
zip lambda-deployment.zip lambda_function.py

# Deploy update
aws lambda update-function-code \
  --function-name snapcloud-image-processor \
  --zip-file fileb://lambda-deployment.zip \
  --region ap-southeast-2
```

#### Invoke Function Manually
```bash
# Test with sample event
aws lambda invoke \
  --function-name snapcloud-image-processor \
  --payload file://test_event.json \
  --region ap-southeast-2 \
  response.json

# View response
cat response.json
```

#### Update Environment Variables
```bash
aws lambda update-function-configuration \
  --function-name snapcloud-image-processor \
  --environment "Variables={S3_BUCKET=snapcloud-binayghimire07-2026,NEW_VAR=value}" \
  --region ap-southeast-2
```

#### Update Memory/Timeout
```bash
# Increase memory to 512 MB
aws lambda update-function-configuration \
  --function-name snapcloud-image-processor \
  --memory-size 512 \
  --region ap-southeast-2

# Increase timeout to 60 seconds
aws lambda update-function-configuration \
  --function-name snapcloud-image-processor \
  --timeout 60 \
  --region ap-southeast-2
```

### IAM Role

#### View Role Policies
```bash
# List attached managed policies
aws iam list-attached-role-policies \
  --role-name snapcloud-lambda-execution-role

# List inline policies
aws iam list-role-policies \
  --role-name snapcloud-lambda-execution-role

# Get inline policy document
aws iam get-role-policy \
  --role-name snapcloud-lambda-execution-role \
  --policy-name snapcloud-s3-access
```

#### Update S3 Access Policy
```bash
# Create new policy document
cat > s3-policy.json << 'EOF'
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:HeadObject",
        "s3:PutObjectTagging",
        "s3:PutObject"
      ],
      "Resource": "arn:aws:s3:::snapcloud-binayghimire07-2026/*"
    }
  ]
}
EOF

# Update policy
aws iam put-role-policy \
  --role-name snapcloud-lambda-execution-role \
  --policy-name snapcloud-s3-access \
  --policy-document file://s3-policy.json
```

### S3 Event Notifications

#### View Current Notification Configuration
```bash
aws s3api get-bucket-notification-configuration \
  --bucket snapcloud-binayghimire07-2026 \
  --region ap-southeast-2
```

#### Update Notification Configuration
```bash
# Create notification config
cat > notification.json << 'EOF'
{
  "LambdaFunctionConfigurations": [
    {
      "Id": "snapcloud-uploads-processor",
      "LambdaFunctionArn": "arn:aws:lambda:ap-southeast-2:070925672789:function:snapcloud-image-processor",
      "Events": ["s3:ObjectCreated:*"],
      "Filter": {
        "Key": {
          "FilterRules": [
            {
              "Name": "prefix",
              "Value": "uploads/"
            },
            {
              "Name": "suffix",
              "Value": ".png"
            }
          ]
        }
      }
    }
  ]
}
EOF

# Apply configuration
aws s3api put-bucket-notification-configuration \
  --bucket snapcloud-binayghimire07-2026 \
  --notification-configuration file://notification.json \
  --region ap-southeast-2
```

---

## 📊 Monitoring & Metrics

### CloudWatch Metrics

#### View Invocation Count
```bash
# Get invocations in last hour
aws cloudwatch get-metric-statistics \
  --namespace AWS/Lambda \
  --metric-name Invocations \
  --dimensions Name=FunctionName,Value=snapcloud-image-processor \
  --start-time $(date -u -v-1H '+%Y-%m-%dT%H:%M:%S') \
  --end-time $(date -u '+%Y-%m-%dT%H:%M:%S') \
  --period 300 \
  --statistics Sum \
  --region ap-southeast-2
```

#### View Error Rate
```bash
aws cloudwatch get-metric-statistics \
  --namespace AWS/Lambda \
  --metric-name Errors \
  --dimensions Name=FunctionName,Value=snapcloud-image-processor \
  --start-time $(date -u -v-1H '+%Y-%m-%dT%H:%M:%S') \
  --end-time $(date -u '+%Y-%m-%dT%H:%M:%S') \
  --period 300 \
  --statistics Sum \
  --region ap-southeast-2
```

#### View Duration Statistics
```bash
aws cloudwatch get-metric-statistics \
  --namespace AWS/Lambda \
  --metric-name Duration \
  --dimensions Name=FunctionName,Value=snapcloud-image-processor \
  --start-time $(date -u -v-1H '+%Y-%m-%dT%H:%M:%S') \
  --end-time $(date -u '+%Y-%m-%dT%H:%M:%S') \
  --period 300 \
  --statistics Average,Maximum \
  --region ap-southeast-2
```

### CloudWatch Logs Insights

#### Analyze Processing Patterns
```sql
-- Run this query in CloudWatch Logs Insights console
fields @timestamp, @message
| filter @message like /Processed S3 upload/
| parse @message '"key": "*"' as object_key
| parse @message '"dimensions": "*"' as dimensions
| parse @message '"size_bytes": *,' as size_bytes
| stats count() as uploads, 
        avg(size_bytes) as avg_size,
        max(size_bytes) as max_size,
        min(size_bytes) as min_size
  by dimensions
| sort uploads desc
```

#### Find Errors
```sql
fields @timestamp, @message
| filter @type = "ERROR" or @message like /ERROR/ or @message like /Exception/
| sort @timestamp desc
| limit 50
```

#### Performance Analysis
```sql
fields @timestamp, @duration, @billedDuration, @maxMemoryUsed
| filter @type = "REPORT"
| stats avg(@duration) as avg_duration,
        max(@duration) as max_duration,
        avg(@maxMemoryUsed) as avg_memory,
        max(@maxMemoryUsed) as max_memory
  by bin(5m)
```

---

## 🧪 Testing

### Create Test PNG Images

#### Small Red Image (100×100)
```bash
python3 << 'EOF'
import struct, zlib

sig = b'\x89PNG\r\n\x1a\n'
w, h = 100, 100
ihdr_data = struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)
ihdr = struct.pack('>I', len(ihdr_data)) + b'IHDR' + ihdr_data
ihdr += struct.pack('>I', zlib.crc32(b'IHDR' + ihdr_data) & 0xffffffff)

pixel = b'\x00' + b'\xff\x00\x00' * w
scanlines = pixel * h
compressed = zlib.compress(scanlines)
idat = struct.pack('>I', len(compressed)) + b'IDAT' + compressed
idat += struct.pack('>I', zlib.crc32(b'IDAT' + compressed) & 0xffffffff)

iend = struct.pack('>I', 0) + b'IEND'
iend += struct.pack('>I', zlib.crc32(b'IEND') & 0xffffffff)

with open('test-red.png', 'wb') as f:
    f.write(sig + ihdr + idat + iend)
print('Created test-red.png')
EOF
```

#### Large Blue Image (500×500)
```bash
python3 << 'EOF'
import struct, zlib

sig = b'\x89PNG\r\n\x1a\n'
w, h = 500, 500
ihdr_data = struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)
ihdr = struct.pack('>I', len(ihdr_data)) + b'IHDR' + ihdr_data
ihdr += struct.pack('>I', zlib.crc32(b'IHDR' + ihdr_data) & 0xffffffff)

pixel = b'\x00' + b'\x00\x00\xff' * w
scanlines = pixel * h
compressed = zlib.compress(scanlines)
idat = struct.pack('>I', len(compressed)) + b'IDAT' + compressed
idat += struct.pack('>I', zlib.crc32(b'IDAT' + compressed) & 0xffffffff)

iend = struct.pack('>I', 0) + b'IEND'
iend += struct.pack('>I', zlib.crc32(b'IEND') & 0xffffffff)

with open('test-blue.png', 'wb') as f:
    f.write(sig + ihdr + idat + iend)
print('Created test-blue.png')
EOF
```

### Batch Upload Test
```bash
# Upload multiple images
for img in test-red.png test-blue.png; do
  aws s3 cp $img s3://snapcloud-binayghimire07-2026/uploads/$img --region ap-southeast-2
  echo "Uploaded $img"
  sleep 2
done

# Wait for processing
sleep 5

# Check logs
aws logs tail /aws/lambda/snapcloud-image-processor --since 2m --format short --region ap-southeast-2
```

### Verify Tagging
```bash
# Check tags on all uploaded images
for key in test-red.png test-blue.png; do
  echo "=== Tags for $key ==="
  aws s3api get-object-tagging \
    --bucket snapcloud-binayghimire07-2026 \
    --key uploads/$key \
    --region ap-southeast-2 \
    --query 'TagSet[*].[Key,Value]' \
    --output table
done
```

---

## 🐛 Troubleshooting

### Lambda Not Triggered

1. **Check S3 notification configuration:**
```bash
aws s3api get-bucket-notification-configuration \
  --bucket snapcloud-binayghimire07-2026 \
  --region ap-southeast-2
```

2. **Verify Lambda permission:**
```bash
aws lambda get-policy \
  --function-name snapcloud-image-processor \
  --region ap-southeast-2
```

3. **Check CloudWatch Logs exist:**
```bash
aws logs describe-log-groups \
  --log-group-name-prefix /aws/lambda/snapcloud-image-processor \
  --region ap-southeast-2
```

### Lambda Errors

1. **View recent errors:**
```bash
aws logs filter-log-events \
  --log-group-name /aws/lambda/snapcloud-image-processor \
  --filter-pattern "ERROR" \
  --start-time $(date -u -v-1H '+%s000') \
  --region ap-southeast-2
```

2. **Check function state:**
```bash
aws lambda get-function \
  --function-name snapcloud-image-processor \
  --region ap-southeast-2 \
  --query 'Configuration.[State,StateReason,LastUpdateStatus]'
```

3. **Test function directly:**
```bash
# Update test_event.json with correct region and bucket
aws lambda invoke \
  --function-name snapcloud-image-processor \
  --payload file://test_event.json \
  --region ap-southeast-2 \
  --log-type Tail \
  response.json \
  --query 'LogResult' \
  --output text | base64 -d
```

### Permission Issues

1. **Review IAM role trust policy:**
```bash
aws iam get-role \
  --role-name snapcloud-lambda-execution-role \
  --query 'Role.AssumeRolePolicyDocument'
```

2. **Check S3 bucket policy:**
```bash
aws s3api get-bucket-policy \
  --bucket snapcloud-binayghimire07-2026 \
  --region ap-southeast-2
```

3. **Verify Lambda execution role:**
```bash
aws lambda get-function-configuration \
  --function-name snapcloud-image-processor \
  --region ap-southeast-2 \
  --query 'Role'
```

---

## 🧹 Cleanup Commands

### Delete Lambda Function
```bash
aws lambda delete-function \
  --function-name snapcloud-image-processor \
  --region ap-southeast-2
```

### Remove S3 Notification
```bash
aws s3api put-bucket-notification-configuration \
  --bucket snapcloud-binayghimire07-2026 \
  --notification-configuration '{}' \
  --region ap-southeast-2
```

### Delete IAM Role
```bash
# Detach managed policies
aws iam detach-role-policy \
  --role-name snapcloud-lambda-execution-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole

# Delete inline policies
aws iam delete-role-policy \
  --role-name snapcloud-lambda-execution-role \
  --policy-name snapcloud-s3-access

# Delete role
aws iam delete-role \
  --role-name snapcloud-lambda-execution-role
```

### Delete CloudWatch Logs
```bash
aws logs delete-log-group \
  --log-group-name /aws/lambda/snapcloud-image-processor \
  --region ap-southeast-2
```

### Remove Test Images from S3
```bash
aws s3 rm s3://snapcloud-binayghimire07-2026/uploads/ --recursive --region ap-southeast-2
```

---

## 📌 Important ARNs

```
Lambda Function:
  arn:aws:lambda:ap-southeast-2:070925672789:function:snapcloud-image-processor

IAM Execution Role:
  arn:aws:iam::070925672789:role/snapcloud-lambda-execution-role

S3 Bucket:
  arn:aws:s3:::snapcloud-binayghimire07-2026

CloudWatch Log Group:
  /aws/lambda/snapcloud-image-processor
```

---

## 🔗 Useful Links

- [AWS Lambda Console](https://ap-southeast-2.console.aws.amazon.com/lambda/home?region=ap-southeast-2#/functions/snapcloud-image-processor)
- [S3 Bucket Console](https://s3.console.aws.amazon.com/s3/buckets/snapcloud-binayghimire07-2026?region=ap-southeast-2&tab=objects)
- [CloudWatch Logs Console](https://ap-southeast-2.console.aws.amazon.com/cloudwatch/home?region=ap-southeast-2#logsV2:log-groups/log-group/$252Faws$252Flambda$252Fsnapcloud-image-processor)
- [IAM Role Console](https://console.aws.amazon.com/iam/home#/roles/snapcloud-lambda-execution-role)

---

*Quick Reference for SnapCloud Milestone 5 - Generated December 6, 2026*
