#!/usr/bin/env python3
"""
ADLC Mission Control Center — Python Launcher
===============================================
Serves the MCC dashboard as a standalone HTML page.
No npm, no Node.js, no React build — just Python.

Usage:
    python3 run_mcc.py              # starts on port 8080
    python3 run_mcc.py --port 9090  # custom port
    python3 run_mcc.py --no-open    # don't auto-open browser
"""

import argparse
import http.server
import os
import signal
import socket
import sys
import threading
import webbrowser
from functools import partial
from pathlib import Path

DASHBOARD_FILE = "mcc_dashboard.html"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    """Serves files from the given directory with clean logging."""

    def log_message(self, fmt, *args):
        if self.path.endswith(".html") or self.path == "/":
            sys.stdout.write(f"  [MCC] {self.address_string()} -> {self.path}\n")

    def do_GET(self):
        if self.path == "/" or self.path == "":
            self.path = f"/{DASHBOARD_FILE}"
        return super().do_GET()


def find_free_port(preferred: int) -> int:
    """Return the preferred port if available, otherwise pick a free one."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("", preferred))
            return preferred
        except OSError:
            s.bind(("", 0))
            return s.getsockname()[1]


def main():
    parser = argparse.ArgumentParser(description="Launch ADLC Mission Control Center")
    parser.add_argument("--port", type=int, default=8080, help="Port to serve on (default: 8080)")
    parser.add_argument("--no-open", action="store_true", help="Don't auto-open browser")
    args = parser.parse_args()

    serve_dir = Path(__file__).resolve().parent
    html_path = serve_dir / DASHBOARD_FILE

    if not html_path.exists():
        print(f"ERROR: {DASHBOARD_FILE} not found in {serve_dir}")
        print("Make sure mcc_dashboard.html is in the same directory as this script.")
        sys.exit(1)

    port = find_free_port(args.port)
    url = f"http://localhost:{port}"

    handler = partial(QuietHandler, directory=str(serve_dir))
    server = http.server.HTTPServer(("", port), handler)

    signal.signal(signal.SIGINT, lambda *_: (server.shutdown(), sys.exit(0)))

    print()
    print("  ╔═══════════════════════════════════════════════════════╗")
    print("  ║       ADLC MISSION CONTROL CENTER                    ║")
    print("  ║       Enterprise Multi-Agent System Operations        ║")
    print("  ╠═══════════════════════════════════════════════════════╣")
    print(f"  ║  Dashboard: {url:<42} ║")
    print(f"  ║  Serving:   {str(serve_dir):<42} ║")
    print("  ║  Press Ctrl+C to stop                                ║")
    print("  ╚═══════════════════════════════════════════════════════╝")
    print()

    if not args.no_open:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()

    server.serve_forever()


if __name__ == "__main__":
    main()
