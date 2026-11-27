"""Small teaching service. The web tier forwards only two fixed operations over TLS."""
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import re
import ssl
import subprocess
import tempfile

TIER = os.environ["TIER"]
API_IP = os.environ["API_IP"]
BUCKET = os.environ["BUCKET"]

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def forward(self, payload=None):
        context = ssl.create_default_context(cafile="/opt/lab/api.pem")
        conn = http.client.HTTPSConnection(API_IP, 8443, context=context, timeout=9)
        try:
            conn.request(self.command, self.path, payload, {"Content-Type": "application/json"})
            response = conn.getresponse()
            return self.reply(response.status, json.loads(response.read(8192)))
        except (OSError, ValueError, http.client.HTTPException):
            return self.reply(502, {"error": "private API unavailable or TLS verification failed"})
        finally:
            conn.close()

    def do_GET(self):
        if self.path == "/live":
            return self.reply(200, {"tier": TIER})
        if self.path != "/health":
            return self.reply(404, {"error": "unknown path"})
        if TIER == "web":
            return self.forward()
        return self.reply(200, {"tier": "api", "healthy": True})

    def do_POST(self):
        if self.path not in ("/reports", "/control"):
            return self.reply(404, {"error": "unknown path"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 256:
                raise ValueError
            obj = json.loads(self.rfile.read(size))
            if not isinstance(obj, dict) or set(obj) != {"revision"} or type(obj["revision"]) is not int or not 1 <= obj["revision"] <= 10000:
                raise ValueError
        except (ValueError, UnicodeError):
            return self.reply(400, {"error": "expected a small JSON object with integer revision 1..10000"})
        payload = json.dumps(obj).encode()
        if TIER == "web":
            return self.forward(payload)
        key = "incoming/review.json" if self.path == "/reports" else "control/review.json"
        with tempfile.NamedTemporaryFile() as body:
            body.write(payload)
            body.flush()
            try:
                result = subprocess.run(["aws", "s3api", "put-object", "--bucket", BUCKET, "--key", key,
                                         "--region", "us-east-1", "--body", body.name, "--output", "json"],
                                        capture_output=True, text=True, timeout=8)
            except subprocess.TimeoutExpired:
                return self.reply(503, {"error": "storage timeout"})
        if result.returncode:
            error = result.stderr.strip()
            code = re.search(r"An error occurred \(([a-zA-Z0-9._-]+)\)", error)
            if code and code[1] in {"AccessDenied", "AccessDeniedException", "Forbidden"}:
                return self.reply(403, {"error": "storage access denied"})
            hints = {"Unable to locate credentials": "instance credentials unavailable",
                     "Could not connect to the endpoint": "S3 endpoint unreachable",
                     "Permission denied": "local file access denied",
                     "Read-only file system": "local writable directory unavailable",
                     "No such file or directory": "local file missing",
                     "Invalid endpoint": "bad S3 endpoint",
                     "AWS CRT": "CLI runtime error",
                     "does not exist": "storage resource missing",
                     "could not be found": "CLI configuration unavailable"}
            hint = next((v for k,v in hints.items() if k.lower() in error.lower()), "AWS CLI exit %d" % result.returncode)
            return self.reply(503, {"error": code[1] if code else hint})
        meta = json.loads(result.stdout)
        return self.reply(201, {"key": key, "version": meta.get("VersionId"), "encryption": meta.get("ServerSideEncryption")})

server = ThreadingHTTPServer(("0.0.0.0", 443 if TIER == "web" else 8443), Handler)
context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.minimum_version = ssl.TLSVersion.TLSv1_2
context.load_cert_chain("/opt/lab/server.pem", os.path.join(os.environ["CREDENTIALS_DIRECTORY"], "server.key"))
server.socket = context.wrap_socket(server.socket, server_side=True)
server.serve_forever()
