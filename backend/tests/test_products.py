"""Testes do catálogo de peças."""
from __future__ import annotations

from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_listar_produtos(client: TestClient) -> None:
    resp = client.get("/api/products")
    assert resp.status_code == 200
    dados = resp.json()
    assert len(dados) == 3
    assert {p["nome"] for p in dados} == {
        "Vestido Midi Linho",
        "Blazer Alfaiataria",
        "Calça Pantalona",
    }


def test_filtrar_por_categoria(client: TestClient) -> None:
    resp = client.get("/api/products", params={"categoria": "Casacos"})
    assert resp.status_code == 200
    dados = resp.json()
    assert len(dados) == 1
    assert dados[0]["nome"] == "Blazer Alfaiataria"


def test_busca_por_nome(client: TestClient) -> None:
    # Busca case-insensitive por trecho do nome.
    resp = client.get("/api/products", params={"q": "vestido"})
    assert resp.status_code == 200
    dados = resp.json()
    assert len(dados) == 1
    assert dados[0]["nome"] == "Vestido Midi Linho"


def test_ordenacao_por_preco(client: TestClient) -> None:
    asc = client.get("/api/products", params={"ordenacao": "price_asc"}).json()
    precos_asc = [p["preco"] for p in asc]
    assert precos_asc == sorted(precos_asc, key=float)

    desc = client.get("/api/products", params={"ordenacao": "price_desc"}).json()
    precos_desc = [p["preco"] for p in desc]
    assert precos_desc == sorted(precos_desc, key=float, reverse=True)


def test_detalhe_com_tamanhos(client: TestClient) -> None:
    resp = client.get("/api/products/1")
    assert resp.status_code == 200
    dados = resp.json()
    assert dados["nome"] == "Vestido Midi Linho"
    tamanhos = {t["tamanho"]: t["estoque"] for t in dados["tamanhos"]}
    assert tamanhos == {"P": 5, "M": 0}


def test_produto_inexistente_404(client: TestClient) -> None:
    resp = client.get("/api/products/9999")
    assert resp.status_code == 404
    assert resp.json()["detail"] == "Peça não encontrada."
