#!/usr/bin/env python3
"""Minimal dev server for the TEI viewer."""
import os
import http.server
import socketserver

os.chdir(os.path.dirname(os.path.abspath(__file__)))
PORT = int(os.environ.get("PORT", 8080))

handler = http.server.SimpleHTTPRequestHandler
with socketserver.TCPServer(("", PORT), handler) as httpd:
    print(f"Serving TEI viewer at http://localhost:{PORT}")
    httpd.serve_forever()
