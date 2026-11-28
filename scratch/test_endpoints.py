import urllib.request
import json
import sys
import threading
import time

sys.path.insert(0, ".")
from observatory.server import create_server

server = create_server(host="127.0.0.1", port=8182)
t = threading.Thread(target=server.serve_forever, daemon=True)
t.start()
time.sleep(0.3)

base = "http://127.0.0.1:8182"
endpoints = [
    ("/api/overview", "Overview"),
    ("/api/architectures", "Architecture Explorer"),
    ("/api/trial?seed=456&condition=C&attempt=0", "Trace Explorer (Success)"),
    ("/api/trial?seed=42&condition=B&attempt=0", "Trace Explorer (Absent Usage)"),
    ("/api/compare?seed=456", "Side-by-Side Comparison"),
    ("/api/state?seed=456", "Domain State Inspector"),
    ("/api/analytics", "Failure & Benchmark Analytics"),
    ("/api/manifest", "Manifest Verification")
]

for ep, name in endpoints:
    url = base + ep
    with urllib.request.urlopen(url) as res:
        assert res.status == 200
        data = json.loads(res.read().decode())
        print(f"PASS: {name} ({ep}) -> {len(data)} top-level keys")

# Check static assets
for asset in ["/", "/styles.css", "/app.js"]:
    url = base + asset
    with urllib.request.urlopen(url) as res:
        assert res.status == 200
        content = res.read().decode()
        print(f"PASS: Static asset {asset} -> {len(content)} bytes")

server.shutdown()
server.server_close()
print("All server endpoint tests passed!")
