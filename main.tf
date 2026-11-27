# Assistant IA : accompagne l’étudiant en mode tuteur. Demande quel objet l’étudiant pense retrouver dans l’état et quelle ligne du plan le prouverait.
# Explique une notion ou donne un seul indice, puis attends sa tentative ; ne fournis pas le bloc HCL corrigé.

terraform {
  required_version = ">= 1.5.0, < 2.0.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "6.62.0"
    }
  }
}

provider "aws" {
  region = "us-east-1"
}

variable "lab_id" {
  description = "Personal lab identifier: 3 to 12 lowercase letters or digits. Use a pseudonym."
  type        = string
  validation {
    condition     = can(regex("^[a-z0-9]{3,12}$", var.lab_id))
    error_message = "Use 3 to 12 lowercase letters or digits."
  }
}

data "aws_caller_identity" "lab" {}

locals {
  name = "cpe-iac-${data.aws_caller_identity.lab.account_id}-${var.lab_id}"
}

# The team supplies an empty bucket. Its individual settings can have Terraform addresses.
output "bucket_name" {
  value = local.name
}
