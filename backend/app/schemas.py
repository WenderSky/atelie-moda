"""Schemas Pydantic v2 (entrada/saída da API)."""
from __future__ import annotations

from decimal import Decimal
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

# Tipo restrito aos tamanhos aceitos pelo ateliê.
Tamanho = Literal["PP", "P", "M", "G", "GG"]


class ProductSizeOut(BaseModel):
    """Tamanho disponível de uma peça (saída)."""

    model_config = ConfigDict(from_attributes=True)

    tamanho: Tamanho
    estoque: int


class ProductOut(BaseModel):
    """Peça resumida usada na listagem do catálogo."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    descricao: str
    preco: Decimal
    categoria: str
    imagem_url: str


class ProductDetailOut(ProductOut):
    """Detalhe da peça, incluindo os tamanhos disponíveis."""

    tamanhos: list[ProductSizeOut]


class BagItemIn(BaseModel):
    """Item enviado pelo cliente ao montar a sacola."""

    product_id: int
    tamanho: Tamanho
    qty: int = Field(gt=0, description="Quantidade desejada (maior que zero)")


class BagItemOut(BaseModel):
    """Item calculado da sacola (com preço unitário e subtotal)."""

    product_id: int
    nome: str
    tamanho: Tamanho
    qty: int
    preco_unitario: Decimal
    subtotal: Decimal


class BagOut(BaseModel):
    """Sacola calculada: itens + total geral."""

    itens: list[BagItemOut]
    total: Decimal


class ErrorOut(BaseModel):
    """Corpo padrão de erro."""

    detail: str


# Filtros/ordenação aceitos na listagem.
Ordenacao = Literal["price_asc", "price_desc"]


class ProductQuery(BaseModel):
    """Parâmetros de busca/ordenação do catálogo (uso interno)."""

    categoria: Optional[str] = None
    q: Optional[str] = None
    ordenacao: Optional[Ordenacao] = None
