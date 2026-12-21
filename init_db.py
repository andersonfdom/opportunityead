"""Cria as tabelas próprias ausentes, sem apagar dados existentes."""
from sqlalchemy import inspect

from app import models  # noqa: F401  registra as tabelas no metadata
from app.database import Base, engine


def main():
    existing = set(inspect(engine).get_table_names())
    missing = sorted(set(Base.metadata.tables) - existing)
    Base.metadata.create_all(bind=engine)
    tables = sorted(name for name in inspect(engine).get_table_names() if name.startswith("opportunity_"))
    print(f"Banco inicializado. Tabelas criadas: {len(missing)}. Total opportunity_*: {len(tables)}")


if __name__ == "__main__":
    main()
