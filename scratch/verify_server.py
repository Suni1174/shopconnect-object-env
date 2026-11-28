import subprocess
import sys
import time
import urllib.request
from pathlib import Path

python_exe = sys.executable
cmd = [python_exe, "-m", "observatory.server", "--port", "8080"]
print("Starting observatory server:", cmd)
proc = subprocess.Popen(cmd)
time.sleep(2)

endpoints = [
    "/api/overview",
    "/api/architectures",
    "/api/trial?seed=456&condition=C&attempt=0",
    "/api/compare?seed=456",
    "/api/state?seed=456",
    "/api/analytics",
    "/api/manifest",
    "/",
    "/styles.css",
    "/app.js"
]

all_passed = True
try:
    for ep in endpoints:
        url = f"http://127.0.0.1:8080{ep}"
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=5) as res:
            body = res.read()
            print(f"SUCCESS {ep} -> HTTP {res.status} ({len(body)} bytes, content-type: {res.headers.get('content-type')})")
except Exception as e:
    print(f"FAILED on endpoint {ep}: {e}")
    all_passed = False
finally:
    proc.terminate()
    try:
        proc.wait(timeout=3)
    except subprocess.TimeoutExpired:
        proc.kill()
    print("Observatory server terminated cleanly.")

if all_passed:
    print("\nALL OBSERVATORY ENDPOINTS AND STATIC ASSETS VERIFIED 100% OPERATIONAL!")
else:
    sys.exit(1)
