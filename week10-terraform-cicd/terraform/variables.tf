variable "aws_region" {
  description = "AWS region for SnapCloud resources"
  type        = string
  default     = "ap-southeast-2"
}

variable "bucket_name" {
  description = "Globally unique S3 bucket name"
  type        = string
}

variable "table_name" {
  description = "DynamoDB table name for image metadata"
  type        = string
  default     = "snapcloud-images"
}
