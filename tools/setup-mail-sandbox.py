"""Create a local TLS SMTP capture server. Never relay messages externally."""

import ipaddress
import json
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID
from dotenv import set_key

ROOT = Path(__file__).resolve().parents[1]
folder = ROOT / "artifacts/private/mail-sandbox"
folder.mkdir(parents=True, exist_ok=True)
statefile = folder / "current.json"
if statefile.exists():
    state = json.loads(statefile.read_text(encoding="utf-8"))
    subprocess.run(["docker", "start", state["name"]], check=True, capture_output=True)
else:
    name = "opportunity-mail-sandbox-" + datetime.now().strftime("%Y%m%d%H%M%S")
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    subject = x509.Name(
        [x509.NameAttribute(NameOID.COMMON_NAME, "Opportunity local SMTP sandbox")]
    )
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.now(timezone.utc) - timedelta(minutes=5))
        .not_valid_after(datetime.now(timezone.utc) + timedelta(days=365))
        .add_extension(
            x509.SubjectAlternativeName(
                [
                    x509.DNSName("localhost"),
                    x509.IPAddress(ipaddress.ip_address("127.0.0.1")),
                ]
            ),
            critical=False,
        )
        .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
        .sign(key, hashes.SHA256())
    )
    (folder / "smtp.key").write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )
    (folder / "smtp.crt").write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    image = "axllent/mailpit:v1.27.4"
    subprocess.run(["docker", "pull", image], check=True, capture_output=True)
    image_info = json.loads(
        subprocess.check_output(["docker", "image", "inspect", image], text=True)
    )[0]
    digest = image_info["RepoDigests"][0]
    command = [
        "docker",
        "run",
        "--detach",
        "--name",
        name,
        "--label",
        "opportunity.validation=true",
        "--publish",
        "127.0.0.1::1025",
        "--publish",
        "127.0.0.1::8025",
        "--mount",
        f"type=bind,src={folder},dst=/certs,readonly",
        "--volume",
        name + ":/data",
        "--env",
        "MP_DATABASE=/data/mailpit.db",
        "--env",
        "MP_SMTP_TLS_CERT=/certs/smtp.crt",
        "--env",
        "MP_SMTP_TLS_KEY=/certs/smtp.key",
        "--env",
        "MP_SMTP_REQUIRE_STARTTLS=true",
        digest,
    ]
    container = subprocess.check_output(command, text=True).strip()
    data = json.loads(
        subprocess.check_output(["docker", "inspect", container], text=True)
    )[0]
    ports = data["NetworkSettings"]["Ports"]
    state = {
        "name": name,
        "image": digest,
        "smtp_port": int(ports["1025/tcp"][0]["HostPort"]),
        "ui_port": int(ports["8025/tcp"][0]["HostPort"]),
    }
    statefile.write_text(json.dumps(state, indent=2), encoding="utf-8")
env = ROOT / "backend/opportunityead.env"
for key, value in {
    "SMTP_HOST": "127.0.0.1",
    "SMTP_PORT": str(state["smtp_port"]),
    "SMTP_CA_FILE": str(folder / "smtp.crt"),
    "SMTP_FROM": "sandbox@opportunityead.com",
    "SMTP_USERNAME": "",
    "SMTP_PASSWORD": "",
    "LEAD_EMAIL": "contato@opportunityead.com",
}.items():
    set_key(str(env), key, value)
print(
    json.dumps(
        {
            "smtp_configured": True,
            "tls": True,
            "relay": False,
            "inbox_url": "http://127.0.0.1:" + str(state["ui_port"]),
        }
    )
)
