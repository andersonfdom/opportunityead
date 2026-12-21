import subprocess
import sys
from pathlib import Path


def main() -> int:
    current_version = ".".join(map(str, sys.version_info[:3]))
    target_file = Path(__file__).with_name(".python-version")
    target_version = target_file.read_text(encoding="utf-8").strip() if target_file.exists() else "3.13.17"
    print(f"Python em uso: {current_version}", flush=True)
    if current_version != target_version:
        print(
            f"Aviso: a versão alvo deste projeto é Python {target_version}. "
            "A instalação continuará com a versão em uso; este aviso não é uma falha de instalação.",
            flush=True,
        )

    result = subprocess.run([
        sys.executable,
        "-m",
        "pip",
        "--disable-pip-version-check",
        "--no-input",
        "install",
        "-r",
        str(Path(__file__).with_name("requirements.txt")),
    ])
    if result.returncode != 0:
        print(
            f"Falha na instalação das dependências (código {result.returncode}). "
            "Consulte as mensagens do pip acima.",
            file=sys.stderr,
            flush=True,
        )
        return result.returncode

    print("Dependências instaladas com sucesso.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
