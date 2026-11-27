#!/usr/bin/env bash
# One-time handover: model two resources owned by the team before the IaC project starts.
set -euo pipefail
export AWS_DEFAULT_REGION=us-east-1 AWS_REGION=us-east-1 AWS_PAGER=''
: "${TF_VAR_lab_id:?Set TF_VAR_lab_id to your 3-12 character lab identifier first}"
[[ $TF_VAR_lab_id =~ ^[a-z0-9]{3,12}$ ]] || { echo 'Invalid lab identifier.' >&2; exit 1; }
account=$(aws sts get-caller-identity --query Account --output text)
name="cpe-iac-${account}-${TF_VAR_lab_id}"
bucket=$(aws s3api list-buckets --query "Buckets[?Name=='$name'].Name" --output text)
queue=$(aws sqs list-queues --queue-name-prefix "$name" --query 'QueueUrls' --output text)
if [[ -n "$bucket" || ( -n "$queue" && "$queue" != None ) ]]; then
  echo 'An existing resource matches this identifier. If resuming, keep your state and skip this script. For a fresh lab, pick another identifier.' >&2
  exit 1
fi
aws s3api create-bucket --bucket "$name" >/dev/null
printf 'Created training bucket %s\n' "$name"
aws sqs create-queue --queue-name "$name" --attributes VisibilityTimeout=30,SqsManagedSseEnabled=true --query QueueUrl --output text
aws s3api get-public-access-block --bucket "$name" --query PublicAccessBlockConfiguration
