#!/usr/bin/env python3
"""Serve this folder and open the game in the default browser.

Browser security stops the game from loading its .wasm file straight off the
disk, so the extracted folder has to be served over HTTP. This script does
that and opens the page.

    python play-local.py            # port 8765
    python play-local.py 9000       # other port

Press Ctrl+C in the console window to stop the server.
"""
import functools
import http.server
import os
import socketserver
import sys
import threading
import webbrowser

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".wasm": "application/wasm",
        ".js": "text/javascript",
        ".html": "text/html",
        ".ogg": "audio/ogg",
        ".png": "image/png",
    }

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        super().end_headers()

    def log_message(self, fmt, *args):
        pass


def main():
    handler = functools.partial(Handler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", PORT), handler) as httpd:
        url = "http://127.0.0.1:{}/play.html".format(PORT)
        print("Serving {}".format(ROOT))
        print("Opening {}".format(url))
        print("Keep this window open while you play. Press Ctrl+C to stop.")
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
        httpd.serve_forever()


if __name__ == "__main__":
    main()
