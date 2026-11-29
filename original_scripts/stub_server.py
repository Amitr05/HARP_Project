#!/usr/bin/env python3
"""Tiny fake OpenAI-compatible server for testing the live pipeline offline.

  python3 stub_server.py 8765

Returns deterministic answers (first listed label for choice prompts) with token
usage so cost accounting, throttling, caching and the full run_v02.py --live path
can be verified without an API key. Dev/test helper — not part of the benchmark.
"""
import json
import re
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(n) or b"{}")
        prompt = (body.get("messages") or [{}])[0].get("content", "")
        m = re.search(r"label from:?\s*\[([^\]]*)\]", prompt)
        if m:
            first = m.group(1).split(",")[0].strip().strip("'\"")
            answer = f"{first} — the stub rationale for testing."
        else:
            answer = "stub free-text answer about " + prompt[:40]
        time.sleep(0.01)
        out = {
            "choices": [{"message": {"content": answer}}],
            "usage": {"prompt_tokens": max(1, len(prompt) // 4),
                      "completion_tokens": max(1, len(answer) // 4)},
        }
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    HTTPServer(("127.0.0.1", port), H).serve_forever()
