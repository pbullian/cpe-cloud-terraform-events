resource "aws_sqs_queue" "audit" {
  name                       = local.name
  sqs_managed_sse_enabled    = true
  visibility_timeout_seconds = 45
}

import {
  to = aws_sqs_queue.audit
  id = "https://sqs.us-east-1.amazonaws.com/${data.aws_caller_identity.lab.account_id}/${local.name}"
}

output "queue_url" {
  value = aws_sqs_queue.audit.url
}
