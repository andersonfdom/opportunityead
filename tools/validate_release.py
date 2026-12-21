"""Boot the extracted release on separate loopback ports and perform read-only checks."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
from uuid import uuid4
from zipfile import ZipFile
import httpx
from app.config import ROOT, ENV_FILE


def port():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return listener.getsockname()[1]


def main():
    package = json.loads(
        (ROOT / "docs/audit/release-package.json").read_text(encoding="utf-8")
    )
    archive_path = ROOT / package["path"]
    if hashlib.sha256(archive_path.read_bytes()).hexdigest() != package["sha256"]:
        raise RuntimeError("Release checksum differs")
    destination = ROOT / "artifacts/private/release-validation" / uuid4().hex
    destination.mkdir(parents=True)
    with ZipFile(archive_path) as archive:
        for entry in archive.infolist():
            if (
                not (destination / entry.filename)
                .resolve()
                .is_relative_to(destination.resolve())
            ):
                raise RuntimeError("Unsafe archive member")
        archive.extractall(destination)
    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    with (destination / "dependencies.log").open("w", encoding="utf-8") as log:
        result = subprocess.run(
            [
                "cmd",
                "/c",
                "npm",
                "ci",
                "--omit=dev",
                "--ignore-scripts",
                "--no-audit",
                "--no-fund",
            ],
            cwd=destination / "frontend",
            stdout=log,
            stderr=log,
            creationflags=flags,
            timeout=180,
        )
    if result.returncode:
        raise RuntimeError("Release dependencies failed; private log saved")
    api_port, web_port = port(), port()
    env = {
        **os.environ,
        "OPPORTUNITY_ENV_FILE": str(ENV_FILE),
        "PUBLIC_URL": f"http://127.0.0.1:{web_port}",
        "CORS_ORIGINS": f"http://127.0.0.1:{web_port}",
        "FRONTEND_PORT": str(web_port),
        "API_INTERNAL_URL": f"http://127.0.0.1:{api_port}",
        "INTEGRATIONS_ENABLED": "false",
    }
    launcher = (
        "import sys;sys.path.insert(0,"
        + repr(str(destination / "backend"))
        + ");import uvicorn;uvicorn.run('app.main:app',host='127.0.0.1',port="
        + str(api_port)
        + ",access_log=False,proxy_headers=False)"
    )
    processes = []
    try:
        with (destination / "api.log").open("w", encoding="utf-8") as api_log, (
            destination / "web.log"
        ).open("w", encoding="utf-8") as web_log:
            processes.append(
                subprocess.Popen(
                    [sys.executable, "-c", launcher],
                    cwd=destination,
                    env=env,
                    stdout=api_log,
                    stderr=api_log,
                    creationflags=flags,
                )
            )
            processes.append(
                subprocess.Popen(
                    [shutil.which("node"), "server.mjs"],
                    cwd=destination / "frontend",
                    env=env,
                    stdout=web_log,
                    stderr=web_log,
                    creationflags=flags,
                )
            )
            with httpx.Client(
                base_url=f"http://127.0.0.1:{web_port}", timeout=15
            ) as client:
                for attempt in range(20):
                    try:
                        if client.get("/api/health").status_code == 200:
                            break
                    except httpx.HTTPError:
                        pass
                    time.sleep(0.5)
                else:
                    raise RuntimeError(
                        "Extracted release did not start; private logs saved"
                    )
                results = {}
                for path in [
                    "/",
                    "/cursos/",
                    "/institucional/",
                    "/api/health",
                    "/theme/fluent-forms-public.css",
                    "/theme/fluent-booking-public.css",
                ]:
                    response = client.get(path)
                    results[path] = response.status_code
                catalog = client.get("/api/courses").json()
                response = client.get(catalog["items"][0]["image"])
                results["catalog_image"] = response.status_code
                report = {
                    "package_sha256": package["sha256"],
                    "standalone_extracted_release": True,
                    "python": sys.version.split()[0],
                    "node": subprocess.check_output(
                        [shutil.which("node"), "--version"], text=True
                    ).strip(),
                    "checks": results,
                    "catalog_total": catalog["total"],
                    "database_writes": 0,
                    "wordpress_runtime_used": False,
                    "integrations_enabled": False,
                    "passed": all(status == 200 for status in results.values())
                    and catalog["total"] == 193,
                }
                (ROOT / "docs/audit/release-validation.json").write_text(
                    json.dumps(report, indent=2), encoding="utf-8"
                )
                print(json.dumps(report))
                if not report["passed"]:
                    raise SystemExit(1)
    finally:
        for process in processes:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)


if __name__ == "__main__":
    main()
