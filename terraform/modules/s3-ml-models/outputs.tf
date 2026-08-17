output "bucket_id" {
  description = "ID (name) of the ML model artefact S3 bucket."
  value       = aws_s3_bucket.ml_models.id
}

output "bucket_arn" {
  description = "ARN of the ML model artefact S3 bucket."
  value       = aws_s3_bucket.ml_models.arn
}

output "kms_key_arn" {
  description = "ARN of the KMS key used to encrypt the S3 bucket."
  value       = aws_kms_key.s3_models.arn
}

output "kms_key_id" {
  description = "ID of the KMS key used to encrypt the S3 bucket."
  value       = aws_kms_key.s3_models.key_id
}

output "access_logs_bucket_id" {
  description = "ID (name) of the S3 access log bucket."
  value       = aws_s3_bucket.access_logs.id
}
