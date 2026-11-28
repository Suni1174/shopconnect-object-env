"""ShopConnect Agent Evaluation Observatory - Lightweight HTTP Server.

Provides REST API endpoints and static file serving for the observatory web application.
Zero external npm/Node or pip web-framework dependencies: runs cleanly on Python's
built-in standard library http.server.
"""

from __future__ import annotations

import argparse
import json
import logging
import mimetypes
import os
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any, Dict, Optional
from urllib.parse import parse_qs, urlparse

from observatory.data_loader import ObservatoryDataLoader

logger = logging.getLogger("observatory.server")


class ObservatoryRequestHandler(BaseHTTPRequestHandler):
    """Handles REST API and static asset requests for the observatory."""

    data_loader: ObservatoryDataLoader
    static_dir: Path

    def send_json(self, data: Any, status: int = 200) -> None:
        """Send a JSON HTTP response."""
        payload = json.dumps(data, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.end_headers()
        self.wfile.write(payload)

    def do_OPTIONS(self) -> None:
        """Handle CORS pre-flight requests."""
        self.send_response(HTTPStatus.NO_CONTENT)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self) -> None:
        """Route GET requests to API endpoints or static files."""
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        # 1. API Endpoints
        if path == "/api/overview":
            data = self.data_loader.get_overview_data()
            self.send_json(data)
            return

        if path == "/api/architectures":
            data = self.data_loader.get_architectures_data()
            self.send_json(data)
            return

        if path == "/api/trial":
            try:
                seed = int(query.get("seed", [456])[0])
                condition = query.get("condition", ["C"])[0].upper()
                attempt = int(query.get("attempt", [0])[0])
            except (ValueError, IndexError):
                self.send_json({"error": "Invalid seed, condition, or attempt parameter"}, status=400)
                return

            data = self.data_loader.get_trial_trace(seed, condition, attempt)
            if "error" in data:
                self.send_json(data, status=404)
            else:
                self.send_json(data)
            return

        if path == "/api/compare":
            try:
                seed = int(query.get("seed", [456])[0])
            except (ValueError, IndexError):
                seed = 456
            data = self.data_loader.get_comparison_data(seed)
            if "error" in data:
                self.send_json(data, status=404)
            else:
                self.send_json(data)
            return

        if path == "/api/state":
            try:
                seed = int(query.get("seed", [456])[0])
            except (ValueError, IndexError):
                seed = 456
            data = self.data_loader.get_state_inspector_data(seed)
            self.send_json(data)
            return

        if path == "/api/analytics":
            data = self.data_loader.get_analytics_data()
            self.send_json(data)
            return

        if path == "/api/manifest":
            data = {
                "manifest_version": self.data_loader.manifest.get("manifest_version"),
                "total_manifest_entries": len(self.data_loader.manifest.get("entries", {})),
                "cassette_verification": self.data_loader.cassette_hash_status
            }
            self.send_json(data)
            return

        # 2. Static File Serving
        # Default to index.html for root path
        if path in ("/", ""):
            rel_file = "index.html"
        else:
            rel_file = path.lstrip("/")

        target_file = (self.static_dir / rel_file).resolve()

        # Prevent directory traversal
        try:
            target_file.relative_to(self.static_dir.resolve())
        except ValueError:
            self.send_error(HTTPStatus.FORBIDDEN, "Access Denied")
            return

        if not target_file.exists() or not target_file.is_file():
            # Fallback to index.html for single-page client routing
            target_file = self.static_dir / "index.html"
            if not target_file.exists():
                self.send_error(HTTPStatus.NOT_FOUND, "File Not Found")
                return

        mime_type, _ = mimetypes.guess_type(str(target_file))
        if not mime_type:
            mime_type = "application/octet-stream"
        if mime_type.startswith("text/") or mime_type in ("application/javascript", "application/json"):
            mime_type += "; charset=utf-8"

        try:
            with open(target_file, "rb") as f:
                content = f.read()

            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", mime_type)
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            self.wfile.write(content)
        except Exception as e:
            logger.error(f"Error reading file {target_file}: {e}")
            self.send_error(HTTPStatus.INTERNAL_SERVER_ERROR, "Internal server error")

    def log_message(self, format: str, *args: Any) -> None:
        """Format request logging cleanly."""
        sys.stderr.write(f"[{self.log_date_time_string()}] {format % args}\n")


def create_server(host: str = "127.0.0.1", port: int = 8080) -> HTTPServer:
    """Initialize and configure the HTTP server."""
    base_dir = Path(__file__).resolve().parent
    static_dir = base_dir / "static"
    data_loader = ObservatoryDataLoader(workspace_root=base_dir.parent)

    class CustomHandler(ObservatoryRequestHandler):
        pass

    CustomHandler.data_loader = data_loader
    CustomHandler.static_dir = static_dir

    server = HTTPServer((host, port), CustomHandler)
    return server


def main() -> None:
    """Entry point for python -m observatory.server."""
    parser = argparse.ArgumentParser(description="ShopConnect Agent Evaluation Observatory Server")
    parser.add_argument("--host", default="127.0.0.1", help="Host address to bind (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8080, help="Port to listen on (default: 8080)")
    args = parser.parse_args()

    server = create_server(host=args.host, port=args.port)
    url = f"http://{args.host}:{args.port}"
    print(f"\n=======================================================")
    print(f"  ShopConnect Agent Evaluation Observatory")
    print(f"  Interactive Research UI running at:")
    print(f"  --> {url}")
    print(f"=======================================================\n")
    print("Press Ctrl+C to stop the server.\n")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nObservatory server shutting down gracefully.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
