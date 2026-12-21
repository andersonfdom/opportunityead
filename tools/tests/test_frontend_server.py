"""Run the real SSR server against isolated HTTP and verified HTTPS API fixtures."""

from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import ipaddress
import json
import os
from pathlib import Path
import shutil
import socket
import ssl
import subprocess
from threading import Thread
import time
from urllib.parse import urlsplit

import httpx
import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

ROOT = Path(__file__).resolve().parents[2]


def certificate(folder):
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "localhost")])
    now = datetime.now(timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(minutes=1))
        .not_valid_after(now + timedelta(days=1))
        .add_extension(
            x509.SubjectAlternativeName(
                [x509.IPAddress(ipaddress.ip_address("127.0.0.1"))]
            ),
            critical=False,
        )
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
        .sign(key, hashes.SHA256())
    )
    cert_file, key_file = folder / "test-ca.pem", folder / "test-key.pem"
    cert_file.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    key_file.write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )
    return cert_file, key_file


@pytest.mark.parametrize("scheme", ["http", "https"])
def test_frontend_proxy_and_ssr(tmp_path, scheme):
    node = shutil.which("node")
    if not node or not (ROOT / "frontend/dist/server/entry-server.js").is_file():
        pytest.skip(
            "Run npm --prefix frontend run build and install Node before this integration test"
        )
    requests = []

    class Api(BaseHTTPRequestHandler):
        def do_GET(self):
            route = urlsplit(self.path).path
            requests.append((self.command, self.path))
            payload = {"status": "ok"}
            content_type = "application/json"
            if route == "/api/site":
                payload = {
                    "name": "Opportunity fixture",
                    "description": "Fixture",
                    "menu": [],
                    "header_layout": "",
                    "footer_layout": "",
                    "public_settings": {},
                    "logo": "/media/logo.png",
                    "privacy_url": "",
                    "booking_url": "",
                    "login_url": "/minha-conta/",
                    "source_site": "",
                }
            elif route == "/api/pages/resolve":
                payload = {
                    "id": 1,
                    "legacy_id": 1,
                    "path": "/",
                    "slug": "home",
                    "title": "Fixture page",
                    "template": "content",
                    "content": "<p>Fixture page</p>",
                    "layout": "<p>Fixture page</p>",
                    "seo": {},
                    "kind": "page",
                }
            elif route == "/api/robots.txt":
                payload, content_type = "User-agent: *\n", "text/plain"
            elif route == "/api/sitemap.xml":
                payload, content_type = "<urlset></urlset>", "application/xml"
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.end_headers()
            self.wfile.write(
                (json.dumps(payload) if isinstance(payload, dict) else payload).encode()
            )

        def do_POST(self):
            payload = self.rfile.read(int(self.headers.get("Content-Length", "0")))
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header(
                "Set-Cookie",
                "oe_session=test-session; HttpOnly; Path=/; Secure; SameSite=lax",
            )
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, *args):
            pass

    api = ThreadingHTTPServer(("127.0.0.1", 0), Api)
    env_file = tmp_path / "empty.env"
    env_file.write_text("", encoding="utf-8")
    env = {
        **os.environ,
        "OPPORTUNITY_ENV_FILE": str(env_file),
        "MEDIA_DIR": str(tmp_path / "media"),
    }
    # Isolate the compiled entry's API export so tests never write to production.
    frontend = tmp_path / "frontend"
    entry = frontend / "dist/server/entry-server.js"
    entry.parent.mkdir(parents=True)
    shutil.copyfile(ROOT / "frontend/server.mjs", frontend / "server.mjs")
    shutil.copyfile(ROOT / "frontend/dist/index.html", frontend / "dist/index.html")
    (frontend / "package.json").write_text('{"type":"module"}', encoding="utf-8")
    actual_entry = (ROOT / "frontend/dist/server/entry-server.js").as_uri()
    fixture_origin = f"{scheme}://127.0.0.1:{api.server_port}"
    entry.write_text(
        f"export {{ loadBootstrap, render }} from {json.dumps(actual_entry)};\n"
        'export const apiBase = "/api";\n',
        encoding="utf-8",
    )
    env.pop("NODE_TLS_REJECT_UNAUTHORIZED", None)
    if scheme == "https":
        cert, key = certificate(tmp_path)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(cert, key)
        api.socket = context.wrap_socket(api.socket, server_side=True)
        env["NODE_EXTRA_CA_CERTS"] = str(cert)
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    env.update(
        {
            "PORT": str(port),
            "PUBLIC_URL": f"http://127.0.0.1:{port}",
            "API_INTERNAL_URL": fixture_origin,
        }
    )
    media = tmp_path / "media/new"
    media.mkdir(parents=True)
    (media / "probe.png").write_bytes(b"\x89PNG\r\n\x1a\n")
    thread = Thread(target=api.serve_forever, daemon=True)
    thread.start()
    with (tmp_path / "node.log").open("w") as log:
        process = subprocess.Popen(
            [node, "server.mjs"],
            cwd=frontend,
            env=env,
            stdout=log,
            stderr=log,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        try:
            with httpx.Client(
                base_url=env["PUBLIC_URL"], timeout=10, trust_env=False
            ) as client:
                for _ in range(100):
                    try:
                        response = client.get("/api/health")
                        if response.status_code == 200:
                            break
                    except httpx.TransportError:
                        pass
                    if process.poll() is not None:
                        pytest.fail(
                            "Frontend exited: " + (tmp_path / "node.log").read_text()
                        )
                    time.sleep(0.1)
                else:
                    pytest.fail("Frontend startup timed out")
                assert response.json()["status"] == "ok"
                assert client.get("/api").json()["status"] == "ok"
                assert client.get("/robots.txt").text == "User-agent: *\n"
                assert client.get("/sitemap.xml").text == "<urlset></urlset>"
                post = client.post(
                    "/api/auth/login", json={"message": "payload forwarded"}
                )
                assert post.json() == {"message": "payload forwarded"}
                assert "Secure" in post.headers["set-cookie"]
                page = client.get("/")
                assert page.status_code == 200 and "Fixture page" in page.text
                assert "window.__OPPORTUNITY__=" in page.text
                assert (
                    client.get("/media/new/probe.png").content == b"\x89PNG\r\n\x1a\n"
                )
                assert client.get("/media/missing.png").status_code == 404
                assert client.get("/media/..%2fserver.mjs").status_code == 404
                assert all(path.startswith("/api") for method, path in requests)
        finally:
            process.terminate()
            process.wait(timeout=10)
            api.shutdown()
            api.server_close()
            thread.join(timeout=5)
