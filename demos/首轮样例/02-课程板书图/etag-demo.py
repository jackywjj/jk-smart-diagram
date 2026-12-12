"""A local conditional-GET classroom demo for three known ETag scenarios."""

from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from threading import Thread


class DemoHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        version = {"/v1": "v1", "/v2": "v2", "/weak-v1": "v1"}.get(self.path)
        if version is None:
            self.send_error(404)
            return
        etag = f'"{version}"'
        if self.path == "/weak-v1":
            etag = f"W/{etag}"
        validator = self.headers.get("If-None-Match", "")
        matches = bool(validator) and validator.removeprefix("W/") == etag.removeprefix("W/")
        self.send_response(304 if matches else 200)
        self.send_header("ETag", etag)
        if matches:
            self.end_headers()
            return
        body = f"resource {version}".encode("ascii")
        self.send_header("Content-Type", "text/plain; charset=ascii")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


def run_demo():
    cases = [
        ("initial", "/v1", {}, 200, '"v1"', "resource v1"),
        ("matching", "/v1", {"If-None-Match": '"v1"'}, 304, '"v1"', ""),
        ("changed", "/v2", {"If-None-Match": '"v1"'}, 200, '"v2"', "resource v2"),
        ("weak-comparison", "/weak-v1", {"If-None-Match": '"v1"'}, 304, 'W/"v1"', ""),
    ]
    with HTTPServer(("127.0.0.1", 0), DemoHandler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            results = []
            for case, path, headers, status, etag, expected_body in cases:
                connection = HTTPConnection("127.0.0.1", server.server_port, timeout=3)
                try:
                    connection.request("GET", path, headers=headers)
                    response = connection.getresponse()
                    body = response.read().decode("ascii")
                    actual = (response.status, response.getheader("ETag"), body)
                    assert actual == (status, etag, expected_body), (case, actual)
                    results.append(dict(case=case, request_etag=headers.get("If-None-Match"),
                                        response_status=response.status, etag=response.getheader("ETag"),
                                        response_body=body))
                finally:
                    connection.close()
            return results
        finally:
            server.shutdown()
            thread.join(timeout=3)


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
