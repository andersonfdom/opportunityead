"""Grava o passenger_wsgi.py correto na raiz da aplicação, sem terminal."""
import base64
import hashlib
import sys
from pathlib import Path

PAYLOAD = (
    "IiIiRW50cmFkYSBQYXNzZW5nZXIvV1NHSSBwYXJhIG8gRmFzdEFQSSBkbyBPcHBvcnR1bml0eSBF"
    "QUQuIiIiCmltcG9ydCBvcwppbXBvcnQgc3lzCmZyb20gcGF0aGxpYiBpbXBvcnQgUGF0aAoKQkFT"
    "RV9ESVIgPSBQYXRoKF9fZmlsZV9fKS5yZXNvbHZlKCkucGFyZW50CnN5cy5wYXRoLmluc2VydCgw"
    "LCBzdHIoQkFTRV9ESVIpKQoKaWYgbm90IG9zLmVudmlyb24uZ2V0KCJPUFBPUlRVTklUWV9FTlZf"
    "RklMRSIpOgogICAgZm9yIGNhbmRpZGF0ZSBpbiAoQkFTRV9ESVIgLyAib3Bwb3J0dW5pdHllYWQu"
    "ZW52IiwgQkFTRV9ESVIgLyAiLmVudiIpOgogICAgICAgIGlmIGNhbmRpZGF0ZS5pc19maWxlKCk6"
    "CiAgICAgICAgICAgIG9zLmVudmlyb25bIk9QUE9SVFVOSVRZX0VOVl9GSUxFIl0gPSBzdHIoY2Fu"
    "ZGlkYXRlKQogICAgICAgICAgICBicmVhawoKZnJvbSBhMndzZ2kgaW1wb3J0IEFTR0lNaWRkbGV3"
    "YXJlCmZyb20gYXBwLm1haW4gaW1wb3J0IGFwcAoKX3dzZ2lfYXBwID0gQVNHSU1pZGRsZXdhcmUo"
    "YXBwKQoKCmRlZiBhcHBsaWNhdGlvbihlbnZpcm9uLCBzdGFydF9yZXNwb25zZSk6CiAgICAiIiJN"
    "YW50w6ltIC9hcGkgdW1hIMO6bmljYSB2ZXogYW8gbW9udGFyIGEgYXBsaWNhw6fDo28gbmVzc2Eg"
    "VVJMIG5vIFBhc3Nlbmdlci4iIiIKICAgIGlmIGVudmlyb24uZ2V0KCJTQ1JJUFRfTkFNRSIsICIi"
    "KS5yc3RyaXAoIi8iKSA9PSAiL2FwaSI6CiAgICAgICAgZW52aXJvbiA9IGVudmlyb24uY29weSgp"
    "CiAgICAgICAgcGF0aCA9IGVudmlyb24uZ2V0KCJQQVRIX0lORk8iLCAiIikgb3IgIi8iCiAgICAg"
    "ICAgaWYgcGF0aCAhPSAiL2FwaSIgYW5kIG5vdCBwYXRoLnN0YXJ0c3dpdGgoIi9hcGkvIik6CiAg"
    "ICAgICAgICAgIHBhdGggPSAiL2FwaS8iICsgcGF0aC5sc3RyaXAoIi8iKQogICAgICAgICMgQXMg"
    "cm90YXMgZG8gcHJvamV0byBqw6EgaW5jbHVlbSAvYXBpLiBEZWl4YXIgU0NSSVBUX05BTUU9L2Fw"
    "aSBmYXJpYQogICAgICAgICMgbyByb3RlYWRvciByZW1vdmVyIG8gcHJlZml4byBlIG8gU3dhZ2dl"
    "ciBwcm9kdXppciAvYXBpL2FwaS8uLi4KICAgICAgICBlbnZpcm9uWyJTQ1JJUFRfTkFNRSJdID0g"
    "IiIKICAgICAgICBlbnZpcm9uWyJQQVRIX0lORk8iXSA9IHBhdGgKICAgIHJldHVybiBfd3NnaV9h"
    "cHAoZW52aXJvbiwgc3RhcnRfcmVzcG9uc2UpCg=="
)

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
TARGETS = {"passenger_wsgi.py": BASE / "passenger_wsgi.py", "asgi_app.py": BASE / "asgi_app.py"}

print("Diretório da aplicação: " + str(BASE))
for name, path in TARGETS.items():
    try:
        path.write_bytes(base64.b64decode(PAYLOAD))
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        print("OK: " + name + " gravado (" + str(path.stat().st_size) + " bytes, sha256=" + digest + ")")
    except OSError as exc:
        print("FALHA ao gravar " + name + ": " + type(exc).__name__ + " - " + str(exc))

print("Primeira linha: " + TARGETS["passenger_wsgi.py"].read_text(encoding="utf-8").splitlines()[0])
try:
    import passenger_wsgi  # noqa: F401
    print("OK: passenger_wsgi.application importado")
except Exception as exc:
    print("FALHA ao importar passenger_wsgi: " + type(exc).__name__ + " - " + str(exc))
