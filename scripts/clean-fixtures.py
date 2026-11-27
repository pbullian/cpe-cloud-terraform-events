#!/usr/bin/env python3
"""Remove only the exercise's two keys, including old versions and delete markers."""
import json
import os
import re
import subprocess

def aws(*arguments):
    result = subprocess.run(["aws", "--region", "us-east-1", *arguments, "--output", "json"],
                            capture_output=True, text=True)
    if result.returncode:
        raise SystemExit(result.stderr.strip())
    return json.loads(result.stdout) if result.stdout.strip() else {}

lab_id = os.environ.get("TF_VAR_lab_id", "")
if not re.fullmatch("[a-z0-9]{3,12}", lab_id):
    raise SystemExit("Set TF_VAR_lab_id to the identifier used for this exercise.")
account = aws("sts", "get-caller-identity")["Account"]
bucket = f"cpe-iac-{account}-{lab_id}"
keys = {"incoming/review.json", "control/review.json"}
items = aws("s3api", "list-object-versions", "--bucket", bucket, "--expected-bucket-owner", account)
versions = items.get("Versions", []) + items.get("DeleteMarkers", [])
if any(item["Key"] not in keys for item in versions):
    raise SystemExit("Bucket contains other keys. Inspect it before cleanup; nothing was deleted.")
for item in versions:
    aws("s3api", "delete-object", "--bucket", bucket, "--expected-bucket-owner", account,
        "--key", item["Key"], "--version-id", item["VersionId"])
print(f"Removed {len(versions)} lab fixture versions/markers from {bucket}.")
