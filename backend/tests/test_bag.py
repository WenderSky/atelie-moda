"""Testes da sacola: cálculo com Decimal e validação de estoque."""
from __future__ import annotations

from decimal import Decimal

from fastapi.testclient import TestClient


def test_sacola_calculo_correto(client: TestClient) -> None:
    # Vestido (id 1, P, R$289,90 x2) + Calça (id 3, M, R$219,90 x1).
    payload = [
        {"product_id": 1, "tamanho": "P", "qty": 2},
        {"product_id": 3, "tamanho": "M", "qty": 1},
    ]
    resp = client.post("/api/bag", json=payload)
    assert resp.status_code == 200
    dados = resp.json()

    assert len(dados["itens"]) == 2

    item_vestido = dados["itens"][0]
    assert item_vestido["subtotal"] == "579.80"  # 289.90 * 2
    assert item_vestido["preco_unitario"] == "289.90"

    item_calca = dados["itens"][1]
    assert item_calca["subtotal"] == "219.90"

    # Total exato em Decimal: 579.80 + 219.90 = 799.70
    assert dados["total"] == "799.70"
    assert Decimal(dados["total"]) == Decimal("799.70")


def test_sacola_tamanho_sem_estoque(client: TestClient) -> None:
    # Tamanho M do vestido tem estoque 0 -> deve falhar com 422.
    payload = [{"product_id": 1, "tamanho": "M", "qty": 1}]
    resp = client.post("/api/bag", json=payload)
    assert resp.status_code == 422
    assert "Estoque insuficiente" in resp.json()["detail"]


def test_sacola_estoque_insuficiente_qty(client: TestClient) -> None:
    # Pede mais do que há em estoque (P tem 5).
    payload = [{"product_id": 1, "tamanho": "P", "qty": 99}]
    resp = client.post("/api/bag", json=payload)
    assert resp.status_code == 422


def test_sacola_produto_inexistente_404(client: TestClient) -> None:
    payload = [{"product_id": 9999, "tamanho": "P", "qty": 1}]
    resp = client.post("/api/bag", json=payload)
    assert resp.status_code == 404


def test_sacola_qty_invalida_422(client: TestClient) -> None:
    # qty <= 0 é barrado pelo schema (validação Pydantic).
    payload = [{"product_id": 1, "tamanho": "P", "qty": 0}]
    resp = client.post("/api/bag", json=payload)
    assert resp.status_code == 422
