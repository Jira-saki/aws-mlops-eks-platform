variable "role_name" {
  description = "Name of the IAM role to create."
  type        = string
}

variable "oidc_provider" {
  description = "The OIDC provider URL for the EKS cluster (without the https:// prefix)."
  type        = string
}

variable "namespace" {
  description = "Kubernetes namespace of the service account."
  type        = string
}

variable "service_account_name" {
  description = "Name of the Kubernetes service account that will assume this role."
  type        = string
}

variable "inline_policy_json" {
  description = "Optional JSON-encoded inline IAM policy to attach to the role."
  type        = string
  default     = null
}

variable "managed_policy_arns" {
  description = "List of managed IAM policy ARNs to attach to the role."
  type        = list(string)
  default     = []
}

variable "tags" {
  description = "A map of tags to assign to all resources."
  type        = map(string)
  default     = {}
}
