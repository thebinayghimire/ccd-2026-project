output "s3_bucket_name" {
  value = aws_s3_bucket.uploads.bucket
}

output "dynamodb_table_name" {
  value = aws_dynamodb_table.images.name
}

output "lambda_function_name" {
  value = aws_lambda_function.processor.function_name
}
