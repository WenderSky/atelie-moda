"""Modelos ORM (SQLAlchemy 2.x) do catálogo do ateliê."""
from __future__ import annotations

from decimal import Decimal

from sqlalchemy import ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base

# Tamanhos válidos do ateliê (ordem de exibição).
TAMANHOS_VALIDOS = ("PP", "P", "M", "G", "GG")


class Product(Base):
    """Peça do catálogo. Preço guardado como Numeric (Decimal) p/ precisão."""

    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nome: Mapped[str] = mapped_column(String(120), nullable=False)
    descricao: Mapped[str] = mapped_column(Text, nullable=False, default="")
    # Numeric(10, 2): dinheiro com 2 casas decimais, sem perda de precisão.
    preco: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    categoria: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    imagem_url: Mapped[str] = mapped_column(String(500), nullable=False, default="")

    # Tamanhos/estoque desta peça; deleta em cascata junto com o produto.
    tamanhos: Mapped[list[ProductSize]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
        order_by="ProductSize.id",
    )


class ProductSize(Base):
    """Estoque de um tamanho específico de uma peça."""

    __tablename__ = "product_sizes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True
    )
    tamanho: Mapped[str] = mapped_column(String(2), nullable=False)
    estoque: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    product: Mapped[Product] = relationship(back_populates="tamanhos")
