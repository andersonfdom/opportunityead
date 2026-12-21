"""Start a new local-only MySQL for restore and concurrency tests; never touch existing containers."""

import json, secrets, subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
folder = ROOT / "artifacts/private/mysql-validation"
folder.mkdir(exist_ok=True)
run = datetime.now().strftime("%Y%m%d%H%M%S")
name = "opportunity-validation-" + run
password = secrets.token_urlsafe(32)
secret = folder / (run + ".secret")
secret.write_text(password, encoding="utf-8")
database = "opportunity_restore_" + run
command = [
    "docker",
    "run",
    "--detach",
    "--name",
    name,
    "--label",
    "opportunity.validation=true",
    "--publish",
    "127.0.0.1::3306",
    "--mount",
    f"type=bind,src={secret},dst=/run/secrets/mysql-root,readonly",
    "--env",
    "MYSQL_ROOT_PASSWORD_FILE=/run/secrets/mysql-root",
    "--env",
    "MYSQL_ROOT_HOST=%",
    "--env",
    "MYSQL_DATABASE=" + database,
    "mysql@sha256:a81d043930e51745522bd5c430961cf8286f0a23f0a9a2a6e0108f7ea71b0902",
]
container = subprocess.check_output(command, text=True).strip()
state = json.loads(
    subprocess.check_output(["docker", "inspect", container], text=True)
)[0]
port = state["NetworkSettings"]["Ports"]["3306/tcp"][0]["HostPort"]
private = {
    "name": name,
    "container": container,
    "database": database,
    "port": int(port),
    "url": f"mysql+pymysql://root:{password}@127.0.0.1:{port}/{database}?charset=utf8mb4",
}
if (folder / "current.json").exists():
    old = json.loads((folder / "current.json").read_text(encoding="utf-8"))
    (folder / (old["name"] + ".json")).write_text(json.dumps(old), encoding="utf-8")
(folder / "current.json").write_text(json.dumps(private), encoding="utf-8")
print(
    json.dumps(
        {"name": name, "host": "127.0.0.1", "port": int(port), "database": database}
    )
)
