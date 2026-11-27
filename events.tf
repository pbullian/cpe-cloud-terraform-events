data "aws_iam_policy_document" "delivery" {
  statement {
    sid       = "AllowEvidenceBucketToPublish"
    actions   = ["sqs:SendMessage"]
    resources = [aws_sqs_queue.audit.arn]

    principals {
      type        = "Service"
      identifiers = ["s3.amazonaws.com"]
    }

    condition {
      test     = "ArnEquals"
      variable = "aws:SourceArn"
      values   = ["arn:aws:s3:::${local.name}"]
    }

    condition {
      test     = "StringEquals"
      variable = "aws:SourceAccount"
      values   = [data.aws_caller_identity.lab.account_id]
    }
  }
}

resource "aws_sqs_queue_policy" "delivery" {
  queue_url = aws_sqs_queue.audit.url
  policy    = data.aws_iam_policy_document.delivery.json
}

resource "aws_s3_bucket_notification" "evidence" {
  bucket = local.name

  queue {
    queue_arn     = aws_sqs_queue.audit.arn
    events        = ["s3:ObjectCreated:*"]
    filter_prefix = "incoming/"
  }

  # S3 checks the destination policy when installing the notification.
  depends_on = [aws_sqs_queue_policy.delivery]
}
