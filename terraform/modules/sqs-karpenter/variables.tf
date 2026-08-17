variable "cluster_name" {
  description = "Name of the EKS cluster. Used to namespace all created resources."
  type        = string
}

variable "message_retention_seconds" {
  description = "The number of seconds SQS retains a message (default: 300s / 5 minutes)."
  type        = number
  default     = 300
}

variable "tags" {
  description = "A map of tags to assign to all resources."
  type        = map(string)
  default     = {}
}
