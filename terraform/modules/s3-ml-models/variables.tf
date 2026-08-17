variable "bucket_name" {
  description = "Globally unique name for the ML model artefact S3 bucket."
  type        = string
}

variable "force_destroy" {
  description = "If true, the bucket will be destroyed even if it contains objects."
  type        = bool
  default     = false
}

variable "kms_deletion_window_days" {
  description = "Waiting period (in days) before KMS key deletion. Must be between 7 and 30."
  type        = number
  default     = 30

  validation {
    condition     = var.kms_deletion_window_days >= 7 && var.kms_deletion_window_days <= 30
    error_message = "kms_deletion_window_days must be between 7 and 30."
  }
}

variable "glacier_transition_days" {
  description = "Number of days after which non-current object versions are transitioned to GLACIER."
  type        = number
  default     = 90
}

variable "noncurrent_expiration_days" {
  description = "Number of days after which non-current object versions are permanently deleted."
  type        = number
  default     = 365
}

variable "tags" {
  description = "A map of tags to assign to all resources."
  type        = map(string)
  default     = {}
}
