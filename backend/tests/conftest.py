"""Fixtures de teste: banco SQLite isolado por sessão + TestClient."""
from __future__ import annotations

from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Product, ProductSize

# Banco em memória compartilhado entre conexões (StaticPool) só p/ os testes.
engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def _override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client() -> TestClient:
    """Cria o schema, popula um catálogo previsível e devolve o TestClient.

    Sobrescreve get_db e desativa o lifespan (que populava o app.db real),
    garantindo isolamento total.
    """
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        db.add_all(
            [
                Product(
                    nome="Vestido Midi Linho",
                    descricao="Linho leve.",
                    preco=Decimal("289.90"),
                    categoria="Vestidos",
                    imagem_url="http://img/1",
                    tamanhos=[
                        ProductSize(tamanho="P", estoque=5),
                        ProductSize(tamanho="M", estoque=0),  # sem estoque
                    ],
                ),
                Product(
                    nome="Blazer Alfaiataria",
                    descricao="Estruturado.",
                    preco=Decimal("459.00"),
                    categoria="Casacos",
                    imagem_url="http://img/2",
                    tamanhos=[ProductSize(tamanho="G", estoque=3)],
                ),
                Product(
                    nome="Calça Pantalona",
                    descricao="Cintura alta.",
                    preco=Decimal("219.90"),
                    categoria="Calças",
                    imagem_url="http://img/3",
                    tamanhos=[ProductSize(tamanho="M", estoque=4)],
                ),
            ]
        )
        db.commit()

    app.dependency_overrides[get_db] = _override_get_db
    # TestClient SEM 'with': não dispara o lifespan (que populava o app.db real),
    # mantendo os testes isolados no banco em memória.
    c = TestClient(app)
    yield c
    app.dependency_overrides.clear()
