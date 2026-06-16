"""Configuração do banco de dados (SQLAlchemy 2.x + SQLite)."""
from __future__ import annotations

from collections.abc import Generator
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# Banco SQLite local em backend/app.db (caminho absoluto p/ não depender do cwd).
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_URL = f"sqlite:///{BASE_DIR / 'app.db'}"

# check_same_thread=False: necessário p/ SQLite servir várias threads do FastAPI.
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Classe base declarativa de todos os modelos ORM."""


def get_db() -> Generator[Session, None, None]:
    """Dependência do FastAPI: abre uma sessão por requisição e fecha ao final."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Cria as tabelas no banco caso ainda não existam."""
    # Import local p/ garantir que os modelos estejam registrados na metadata.
    from . import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
