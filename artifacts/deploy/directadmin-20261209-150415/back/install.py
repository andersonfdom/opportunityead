"""Instala dependências na venv atual e valida o backend, sem publicar ou alterar dados.

No DirectAdmin também é possível usar 'Executar Pip Install' com requirements.txt.
O painel é responsável pela configuração do Passenger e pelo reinício.
"""

import argparse
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check-db", action="store_true", help="Valida o banco sem alterá-lo."
    )
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    print("Python: " + sys.version.split()[0], flush=True)
    if sys.version_info[:2] != (3, 13):
        print("Use Python 3.13.x no seletor da hospedagem.", flush=True)
        return 2
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pip",
            "--disable-pip-version-check",
            "--no-input",
            "install",
            "-r",
            str(root / "requirements.txt"),
        ],
        cwd=root,
    )
    if result.returncode:
        return result.returncode
    command = [sys.executable, str(root / "check_deploy.py")]
    if args.check_db:
        command.append("--check-db")
    return subprocess.run(command, cwd=root).returncode


if __name__ == "__main__":
    raise SystemExit(main())
