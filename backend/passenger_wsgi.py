"""Compatibilidade Passenger. No painel, configure o inicializador app_entry.py."""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from app_entry import application  # noqa: F401
