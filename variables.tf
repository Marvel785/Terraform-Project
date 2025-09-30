variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "domain_name" {
  description = "Custom domain name for the URL shortener"
  type        = string
  default     = ""
}

variable "table_name" {
  description = "DynamoDB table name"
  type        = string
  default     = "url-shortener"
}

variable "api_name" {
  description = "API Gateway name"
  type        = string
  default     = "url-shortener-api"
}

variable "frontend_bucket_name" {
  description = "S3 bucket name for frontend"
  type        = string
  default     = "url-shortener-frontend"
}