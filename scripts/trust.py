#!/usr/bin/env python3
"""Copy a public TLS certificate from the authenticated EC2 console of this instance."""
import argparse
import base64
import json
import hashlib
from pathlib import Path
import re
import subprocess
import tempfile
import time

parser = argparse.ArgumentParser()
parser.add_argument("tier", choices=["api", "web"])
tier = parser.parse_args().tier
instance = subprocess.check_output(["terraform", "output", "-raw", f"{tier}_instance_id"], text=True).strip()
if not re.fullmatch("i-[0-9a-f]+", instance):
    raise SystemExit("Apply this EC2 tier first.")

destination = Path("trust")
destination.mkdir(exist_ok=True)
for attempt in range(60):
    raw = subprocess.check_output(["aws", "ec2", "get-console-output", "--region", "us-east-1",
                                   "--instance-id", instance, "--latest", "--output", "json"], text=True)
    log = json.loads(raw).get("Output") or ""
    marker = f"CPE_TLS_{tier}_"
    if marker not in log:
        try:
            log = base64.b64decode(log, validate=True).decode(errors="replace")
        except ValueError:
            pass
    chunks = dict(re.findall(marker + r"(\d{3}):([A-Za-z0-9+/=]+)", log))
    digest = re.findall(f"CPE_END_{tier}:" + r"([a-f0-9]{64})", log)
    if chunks and digest:
        try:
            cert = base64.b64decode("".join(chunks[i] for i in sorted(chunks)), validate=True)
        except ValueError:
            cert = b""
        if hashlib.sha256(cert).hexdigest() != digest[-1]:
            time.sleep(5)
            continue
        with tempfile.NamedTemporaryFile(dir=destination, delete=False) as tmp:
            tmp.write(cert)
        path = Path(tmp.name)
        try:
            subprocess.run(["openssl", "verify", "-trusted", str(path), "-partial_chain", "-purpose", "sslserver",
                            "-verify_hostname", f"{tier}.lab", str(path)], check=True)
            subprocess.run(["openssl", "x509", "-in", str(path), "-noout", "-fingerprint", "-sha256"], check=True)
            path.replace(destination / f"{tier}.pem")
        finally:
            path.unlink(missing_ok=True)
        print(f"Saved public certificate in trust/{tier}.pem")
        break
    if attempt % 6 == 0:
        print("Waiting for cloud-init and the EC2 console certificate...", flush=True)
    time.sleep(5)
else:
    raise SystemExit("Certificate missing from current EC2 console. Check instance status, user data and console permissions.")
