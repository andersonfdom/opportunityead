"""Entrada para cron/Executar script Python, sem depender de PYTHONPATH."""

import argparse
import json
from app.services.outbox import run_once


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--max-events", type=int, default=20, choices=range(1, 101), metavar="1..100"
    )
    args = parser.parse_args()
    for _ in range(args.max_events):
        result = run_once()
        print(json.dumps(result), flush=True)
        if result["status"] in {"idle", "disabled"}:
            break


if __name__ == "__main__":
    main()
