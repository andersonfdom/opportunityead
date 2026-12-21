"""Build two uploadable DirectAdmin archives from the current source, without secrets."""

from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]


def main():
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    if not npm:
        raise RuntimeError("Instale Node/npm antes de preparar o frontend.")
    subprocess.run(
        [npm, "--prefix", str(ROOT / "frontend"), "run", "build"],
        check=True,
    )
    secrets = []
    for env_file in (
        ROOT / ".env",
        ROOT / "backend/opportunityead.env",
        ROOT / "backend/.env",
    ):
        if env_file.is_file():
            for key, value in dotenv_values(env_file).items():
                if (
                    value
                    and len(value) >= 8
                    and any(
                        word in key
                        for word in (
                            "SECRET",
                            "PASSWORD",
                            "TOKEN",
                            "DATABASE_URL",
                            "API_KEY",
                        )
                    )
                ):
                    secrets.append(value.encode())
    backend = ROOT / "backend"
    backend_files = [
        (p, p.relative_to(backend).as_posix()) for p in (backend / "app").rglob("*.py")
    ]
    backend_files += [
        (p, p.relative_to(backend).as_posix())
        for p in (backend / "app/data").rglob("*.json")
    ]
    backend_files += [
        (backend / name, name)
        for name in (
            "app_entry.py",
            "passenger_wsgi.py",
            "requirements.txt",
            ".python-version",
            ".env.example",
            ".env.production.example",
            "install.py",
            "init_db.py",
            "check_deploy.py",
            "run.py",
            "run_worker.py",
            "update_products.py",
            "ATUALIZAR_PRODUTOS.md",
            "DEPLOY.md",
            "scripts/upgrade_schema.py",
        )
    ]
    backend_files.append((ROOT / "tools/backup_target.py", "tools/backup_target.py"))
    dist = ROOT / "frontend/dist"
    frontend_files = [
        (p, p.relative_to(dist).as_posix())
        for p in dist.rglob("*")
        if p.is_file() and p.relative_to(dist).parts[0] not in {"server", ".vite"}
    ]
    if not (dist / ".htaccess").is_file():
        raise RuntimeError("Build sem .htaccess; publicação recusada.")
    # Validate the exact standalone payload before writing any deliverable ZIP.
    # This catches missing runtime data (e.g. forms.json) and repo-only imports.
    with TemporaryDirectory(prefix="opportunity-deploy-") as temporary:
        staging = Path(temporary)
        for source, name in backend_files:
            destination = staging / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)
        env_file = staging / "opportunityead.env"
        env_file.write_text("", encoding="utf-8")
        verification_env = {
            **os.environ,
            "OPPORTUNITY_ENV_FILE": str(env_file),
            "DATABASE_URL": "mysql+pymysql://test:test@localhost/isolated",
            "APP_SECRET": "isolated-package-validation-secret-123456789",
            "PUBLIC_URL": "https://opportunityead.com",
            "CORS_ORIGINS": "https://opportunityead.com",
            "COOKIE_SECURE": "true",
            "INTEGRATIONS_ENABLED": "true",
            "MERCADO_PAGO_ENABLED": "true",
            "MERCADO_PAGO_SANDBOX": "false",
            "MERCADO_PAGO_ACCESS_TOKEN": "APP_USR-package-validation",
            "MERCADO_PAGO_PUBLIC_KEY": "APP_USR-package-validation",
            "MERCADO_PAGO_WEBHOOK_SECRET": "package-validation-webhook-secret",
        }
        subprocess.run(
            [sys.executable, str(staging / "check_deploy.py"), "--production"],
            env=verification_env,
            check=True,
        )
    output = (
        ROOT
        / "artifacts/deploy"
        / ("directadmin-" + datetime.now().strftime("%Y%m%d-%H%M%S"))
    )
    output.mkdir(parents=True)
    report = {
        "api_url": "https://opportunityead.com/api",
        "packages": [],
        "published": False,
    }
    for filename, entries in (
        ("backend-directadmin.zip", backend_files),
        ("frontend-public-html.zip", frontend_files),
    ):
        target = output / filename
        with ZipFile(target, "x", compression=ZIP_DEFLATED) as archive:
            for source, name in sorted(entries, key=lambda entry: entry[1]):
                data = source.read_bytes()
                if any(secret in data for secret in secrets):
                    raise RuntimeError("Credencial detectada; pacote recusado: " + name)
                archive.writestr(name, data)
        with ZipFile(target) as archive:
            if archive.testzip() is not None:
                raise RuntimeError("Falha de integridade no ZIP.")
        report["packages"].append(
            {
                "file": filename,
                "files": len(entries),
                "bytes": target.stat().st_size,
                "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
            }
        )
    (output / "release.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    shutil.copyfile(backend / "DEPLOY.md", output / "LEIA-ME-DEPLOY.md")
    print(str(output))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
